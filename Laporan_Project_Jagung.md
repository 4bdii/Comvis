# Laporan Arsitektur dan Alur Sistem: Project Jagung
**Sistem Deteksi Penyakit Daun Jagung Berbasis AI**

---

## 1. Pendahuluan
**Project Jagung** adalah sebuah sistem cerdas (AI) berbasis web yang dirancang untuk mengklasifikasikan kondisi daun jagung ke dalam dua kategori: **Sehat** atau **Terinfeksi** penyakit. Sistem ini dibangun secara *end-to-end*, mulai dari pemrosesan data, pelatihan model kecerdasan buatan, hingga antarmuka web interaktif yang dapat langsung digunakan oleh pengguna (petani atau peneliti). 

Fokus utama dari proyek ini tidak hanya pada akurasi deteksi, tetapi juga pada **Interpretability (kemampuan untuk dijelaskan)**, sehingga sistem dapat menunjukkan bagian daun mana yang difokuskan oleh AI saat mengambil keputusan menggunakan teknik Grad-CAM.

---

## 2. Struktur Folder & 4 Bagian Utama Proyek
Proyek ini memiliki arsitektur modular yang sangat rapi. Terdapat 4 komponen/direktori paling krusial dalam sistem ini:

### A. Manajemen Dataset (`dataset`, `dataset_cropped`, `dataset_final`)
Ini adalah fondasi dari model AI. Data gambar daun jagung diproses melalui beberapa tahap sebelum masuk ke model:
- **`dataset/`**: Berisi sekumpulan gambar mentah/asli (raw data) daun jagung sehat dan terinfeksi.
- **`dataset_cropped/`**: Berisi gambar yang sudah melalui tahap pemotongan (cropping) untuk menghilangkan latar belakang (background noise) yang tidak relevan.
- **`dataset_final/`**: Merupakan dataset akhir yang telah dibagi menjadi folder pelatihan (*train*) dan validasi (*val*), siap untuk disuapkan ke dalam algoritma AI.

### B. Pipeline Model AI (`model_pipeline/`)
Folder ini bertugas sebagai "otak" di balik layar yang melatih model kecerdasan buatan. Di dalamnya terdapat pemisahan tugas:
- **`training/`**: Berisi skrip (`train_mobilenetv2.py`) untuk membangun, mengkompilasi, dan melatih model saraf tiruan.
- **`evaluation/`**: Berisi skrip (`gradcam_generator.py`) untuk menghasilkan visualisasi Grad-CAM guna melihat area yang dianalisis oleh AI.
- **`models/`**: Tempat penyimpanan model `.keras` atau `.h5` terbaik hasil proses pelatihan.

### C. Backend Server (`app/`)
Ini adalah komponen pelayan (server) yang menjembatani antara tampilan layar pengguna dan model AI. Dibangun menggunakan framework **FastAPI** (Python).
- Di dalam `app/main.py`, server diinisialisasi untuk menerima permintaan (request) melalui titik akhir API (contoh: `/api/predict`).
- Backend ini memuat model AI ke dalam memori. Saat menerima unggahan foto daun, backend akan melakukan prediksi, menjalankan Grad-CAM, dan mengembalikan hasilnya dalam bentuk data JSON (label, persentase kepercayaan, dan gambar hasil Grad-CAM).

### D. Frontend Antarmuka Web (`frontend/`)
Ini adalah bagian yang berinteraksi langsung dengan pengguna. Dibangun tanpa framework JavaScript berat (Vanilla HTML, CSS, JS) namun menggunakan desain modern.
- **`index.html` & `script.js`**: Menyediakan area *drag & drop* untuk mengunggah foto. Skrip bertugas mengirim foto ke Backend FastAPI secara asinkron (menggunakan `fetch`) dan memproses respons balasan.
- **`style.css`**: Menerapkan gaya visual **Glassmorphism** (efek kaca transparan) yang premium, elegan, dan dilengkapi animasi memuat (*loading*) serta *progress bar* keyakinan (confidence).

---

## 3. Metodologi yang Digunakan
Project Jagung memanfaatkan metode-metode *state-of-the-art* dalam pengembangan perangkat lunak dan kecerdasan buatan:

1. **Transfer Learning dengan MobileNetV2**
   Daripada melatih AI dari nol yang membutuhkan waktu dan daya komputasi raksasa, sistem ini menggunakan **MobileNetV2**. Ini adalah arsitektur *Convolutional Neural Network* (CNN) yang sudah pintar mengenali jutaan bentuk umum. Model ini kemudian diadaptasi (Transfer Learning) dan difokuskan khusus hanya untuk mengenali pola penyakit pada daun jagung. Model ini dipilih karena sangat ringan dan cepat.

2. **Strategi Pelatihan Dua Tahap (Two-Stage Training)**
   - **Tahap 1 (Feature Extraction)**: Membekukan (*freeze*) lapisan-lapisan dasar MobileNetV2 dan hanya melatih lapisan klasifikasi teratas (Custom Head) yang baru dibuat untuk mengenali Daun Jagung Sehat/Sakit.
   - **Tahap 2 (Fine-Tuning)**: Membuka kunci (*unfreeze*) sebagian lapisan atas MobileNetV2 dan melatih ulang keseluruhan model dengan kecepatan belajar (*learning rate*) yang sangat kecil untuk memperhalus keakuratan tanpa merusak pengetahuan dasar model.

3. **Explainable AI (XAI) dengan Grad-CAM**
   *(Gradient-weighted Class Activation Mapping)* adalah metode agar AI tidak menjadi "Kotak Hitam". Grad-CAM menghasilkan peta panas (heatmap). Bagian gambar daun yang menyala (merah/kuning) adalah titik di mana model menemukan bercak atau tanda penyakit yang mendasari keputusannya.

4. **Augmentasi Data Terotomasi**
   Untuk mencegah model menghafal data (overfitting), digunakan `ImageDataGenerator`. Setiap kali gambar dilatih, sistem secara virtual memutar, menggeser, memperbesar, atau membalik gambar daun, sehingga seolah-olah jumlah variasi dataset bertambah banyak.

5. **Arsitektur Pemisahan Tugas (Decoupled Architecture)**
   Memisahkan antara bagian backend (API FastAPI) dan antarmuka web (Vanilla JS) agar sistem lebih modular, mudah diperbarui (scalable), dan API dapat digunakan kembali untuk aplikasi seluler (Mobile App) di masa depan.

---

## 4. Alur Sistem (Workflow) dari Awal Sampai Selesai

Berikut adalah alur bagaimana sistem bekerja jika dilihat dari kacamata seorang Pengguna:

1. **Akses Aplikasi (Frontend):** 
   Pengguna membuka halaman web. Mereka disambut dengan UI modern berdesain *Glassmorphism*. Di tengah layar, terdapat area unggah (*upload box*).
2. **Unggah Foto Daun:** 
   Pengguna mengambil foto daun jagung dan men-drag/drop foto tersebut ke dalam area unggah, atau mengkliknya untuk memilih file gambar dari komputer/hp.
3. **Proses Pengiriman ke Server:** 
   File gambar ditangkap oleh `script.js` di sisi Frontend, layar berubah menampilkan animasi putar memuat (*loading*), dan gambar dikemas lalu dikirim ke server FastAPI (Backend) melalui protokol HTTP POST ke rute `/api/predict`.
4. **Pemrosesan oleh AI (Backend):**
   - Backend FastAPI menerima gambar, melakukan standarisasi ukuran gambar menjadi 224x224 piksel, dan mengubah warnanya ke skala (1./255) yang dipahami oleh model.
   - Gambar dimasukkan ke dalam model **MobileNetV2** yang sudah terlatih.
   - Model mengevaluasi gambar dan mengeluarkan prediksi berupa skor probabilitas (misalnya: 98.5% kemungkinan Terinfeksi).
   - Skrip **Grad-CAM** di backend dijalankan untuk melacak balik dan memetakan bagian piksel gambar mana yang memicu prediksi 98.5% tersebut, menghasilkan gambar *heatmap*.
   - Gambar *heatmap* tersebut diubah kodenya menjadi format teks *string* (Base64) agar mudah dikirim.
5. **Respons & Menampilkan Hasil:**
   Backend mengirim balik data ke Frontend dalam bentuk JSON (Label: "Terinfeksi", Confidence: 0.985, GradCamBase64: "..."). 
   `script.js` kemudian menerima dan memproses data ini, menghentikan animasi loading, dan memunculkan panel hasil evaluasi. Panel hasil menunjukkan:
   - **Status (Sehat/Terinfeksi)** dengan teks dan warna khusus (Hijau untuk Sehat/Merah untuk Sakit).
   - ***Progress Bar*** yang dianimasikan sesuai persentase keyakinan model.
   - **Perbandingan Gambar** menampilkan gambar daun asli (*Original Image*) bersebelahan dengan gambar visualisasi analisis AI (*AI Analysis / Grad-CAM*).
   
Terdapat juga tombol reset yang memungkinkan pengguna untuk segera mengunggah gambar daun baru lainnya tanpa perlu me-refresh seluruh halaman.