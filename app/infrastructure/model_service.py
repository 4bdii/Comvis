import os
import cv2
import numpy as np
import base64
import tensorflow as tf
from tensorflow.keras.models import load_model

class ModelService:
    def __init__(self):
        """
        Inisialisasi: Membangunkan 'Koki' dengan memuat model saat server menyala.
        """
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
        self.model_path = os.path.join(base_dir, "model_pipeline", "models", "mobilenetv2_corn_best.keras")
        
        print("Memuat Model AI ke dalam memori server...")
        self.model = load_model(self.model_path)
        self.last_conv_layer_name = "out_relu"
        
        # Buat model khusus Grad-CAM satu kali di awal agar proses cepat
        self.grad_model = tf.keras.models.Model(
            self.model.inputs, 
            [self.model.get_layer(self.last_conv_layer_name).output, self.model.output]
        )
        print("Model AI siap melayani pesanan!")

    def _generate_gradcam_base64(self, img_array, original_img):
        """
        Membuat Grad-CAM dan mengubahnya menjadi format teks (Base64) 
        agar bisa dikirim lewat internet/API tanpa harus disimpan di harddisk.
        """
        with tf.GradientTape() as tape:
            inputs = tf.cast(img_array, tf.float32)
            last_conv_layer_output, preds = self.grad_model(inputs)
            class_channel = preds[:, 0]

        grads = tape.gradient(class_channel, last_conv_layer_output)
        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))

        last_conv_layer_output = last_conv_layer_output[0]
        heatmap = last_conv_layer_output @ pooled_grads[..., tf.newaxis]
        heatmap = tf.squeeze(heatmap)

        heatmap = tf.maximum(heatmap, 0) / tf.math.reduce_max(heatmap)
        heatmap_numpy = heatmap.numpy()

        # Gabungkan heatmap dengan gambar asli
        heatmap_resized = cv2.resize(heatmap_numpy, (original_img.shape[1], original_img.shape[0]))
        heatmap_color = np.uint8(255 * heatmap_resized)
        jet = cv2.applyColorMap(heatmap_color, cv2.COLORMAP_JET)

        superimposed_img = jet * 0.4 + original_img
        superimposed_img = np.clip(superimposed_img, 0, 255).astype("uint8")

        # Encode gambar gabungan menjadi Base64 string
        _, buffer = cv2.imencode('.jpg', superimposed_img)
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        
        return img_base64

    def predict(self, image_bytes):
        """
        Menerima gambar mentah dari pelayan (FastAPI), memprosesnya,
        dan mengembalikan hasil prediksi beserta buktinya.
        """
        # 1. Ubah bytes gambar menjadi array OpenCV
        np_arr = np.frombuffer(image_bytes, np.uint8)
        original_img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        
        # 2. Sesuaikan ukuran untuk AI (224x224)
        resized_img = cv2.resize(original_img, (224, 224))
        
        # 3. Format untuk Keras (tambah dimensi batch dan skala 0-1)
        img_array = np.expand_dims(resized_img, axis=0)
        img_array = img_array / 255.0

        # 4. Tebak Penyakit
        prediction_score = self.model.predict(img_array)[0][0]
        
        if prediction_score > 0.5:
            label = "Infected"
            confidence = float(prediction_score)
        else:
            label = "Healthy"
            confidence = float(1 - prediction_score)

        # 5. Buat Bukti Visusal Grad-CAM
        gradcam_base64 = self._generate_gradcam_base64(img_array, resized_img)

        # Kembalikan pesanan dalam bentuk Dictionary
        return {
            "label": label,
            "confidence": confidence,
            "gradcam_base64": gradcam_base64
        }
