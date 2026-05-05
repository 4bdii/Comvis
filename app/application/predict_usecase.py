from app.infrastructure.model_service import ModelService

class PredictUseCase:
    """
    Application Layer (Clean Architecture).
    Di sini adalah tempat menaruh 'Business Logic'.
    Manajer yang mengatur kapan harus memanggil Koki (ModelService).
    """
    def __init__(self, model_service: ModelService):
        self.model_service = model_service
        
    def execute(self, image_bytes: bytes) -> dict:
        # Jika di masa depan ada logika tambahan (misal menyimpan log ke database, 
        # atau memvalidasi ukuran file), bisa dimasukkan di sini tanpa merusak Koki atau Pelayan.
        
        # Panggil Koki untuk memasak/memprediksi
        prediction_result = self.model_service.predict(image_bytes)
        
        return prediction_result
