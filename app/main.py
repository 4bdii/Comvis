import os
import sys

# Tambahkan direktori utama proyek ke dalam path Python agar modul 'app' terdeteksi
base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(base_dir)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

# Import router pelayan kita
from app.presentation.api import router as api_router

# Inisialisasi Aplikasi (Restoran)
app = FastAPI(
    title="Sistem Deteksi Penyakit Jagung",
    description="API untuk klasifikasi penyakit daun jagung menggunakan MobileNetV2 dan Grad-CAM",
    version="1.0.0"
)

# Konfigurasi CORS (Agar Web Browser/Frontend diizinkan mengambil data dari Server ini)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Dalam produksi, ganti "*" dengan nama domain asli
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mendaftarkan rute (menu) pelayan
app.include_router(api_router, prefix="/api")

# (Tahap 5 Nanti) Menyajikan file Web HTML statis jika sudah ada
base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
frontend_dir = os.path.join(base_dir, "frontend")

# Mount folder frontend agar index.html bisa diakses langsung via browser
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")

if __name__ == "__main__":
    print("Menyalakan Server FastAPI...")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
