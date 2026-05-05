from fastapi import APIRouter, UploadFile, File, HTTPException
from app.application.predict_usecase import PredictUseCase
from app.infrastructure.model_service import ModelService

router = APIRouter()

# --- Dependency Injection (Menghubungkan Manajer dan Koki) ---
# Memuat model Keras (butuh waktu beberapa detik, tapi hanya jalan 1x saat server start)
model_service = ModelService()
predict_usecase = PredictUseCase(model_service)

@router.post("/predict")
async def predict_disease(file: UploadFile = File(...)):
    """
    Endpoint (Pelayan) untuk menerima unggahan gambar dari pengguna.
    """
    # Validasi Dasar: Pastikan yang diupload adalah gambar
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File yang diunggah harus berupa gambar!")
        
    try:
        # Membaca isi file gambar menjadi bytes
        image_bytes = await file.read()
        
        # Serahkan ke Manajer (Use Case) untuk diproses ke Koki
        result = predict_usecase.execute(image_bytes)
        
        # Kembalikan ke pengguna dalam piring JSON
        return {
            "status": "success",
            "message": "Gambar berhasil dianalisis",
            "data": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Terjadi kesalahan internal: {str(e)}")
