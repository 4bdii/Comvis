const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const uploadBox = document.getElementById('upload-box');

const loadingSection = document.getElementById('loading');
const resultSection = document.getElementById('result-section');

const originalPreview = document.getElementById('original-preview');
const gradcamPreview = document.getElementById('gradcam-preview');

const statusCard = document.getElementById('status-card');
const resultLabel = document.getElementById('result-label');
const resultConfidence = document.getElementById('result-confidence');
const confidenceFill = document.getElementById('confidence-fill');
const btnReset = document.getElementById('btn-reset');

// --- Event Listeners untuk Drag & Drop ---
uploadBox.addEventListener('click', () => fileInput.click());

uploadBox.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadBox.classList.add('dragover');
});

uploadBox.addEventListener('dragleave', () => {
    uploadBox.classList.remove('dragover');
});

uploadBox.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadBox.classList.remove('dragover');
    if (e.dataTransfer.files.length > 0) {
        handleFile(e.dataTransfer.files[0]);
    }
});

fileInput.addEventListener('change', function() {
    if (this.files.length > 0) {
        handleFile(this.files[0]);
    }
});

btnReset.addEventListener('click', () => {
    resultSection.classList.add('hidden');
    dropZone.classList.remove('hidden');
    fileInput.value = '';
    
    // Reset bar animasi
    confidenceFill.style.width = '0%';
});

// --- Fungsi Pemrosesan Utama ---
function handleFile(file) {
    if (!file.type.startsWith('image/')) {
        alert('Tolong unggah file berupa gambar (JPG/PNG).');
        return;
    }

    // Tampilkan gambar asli sementara di layar
    const reader = new FileReader();
    reader.onload = (e) => {
        originalPreview.src = e.target.result;
    };
    reader.readAsDataURL(file);

    // Ganti tampilan ke Loading
    dropZone.classList.add('hidden');
    loadingSection.classList.remove('hidden');

    // Kirim gambar ke Pelayan (FastAPI Backend)
    predictDisease(file);
}

async function predictDisease(file) {
    const formData = new FormData();
    formData.append('file', file);

    try {
        // Panggil endpoint API kita (Pastikan port sama dengan uvicorn)
        const response = await fetch('http://127.0.0.1:8000/api/predict', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const jsonResponse = await response.json();
        const data = jsonResponse.data;

        displayResult(data);

    } catch (error) {
        console.error("Error:", error);
        alert('Terjadi kesalahan saat menghubungi Koki AI. Pastikan server FastAPI menyala.');
        
        // Kembalikan UI
        loadingSection.classList.add('hidden');
        dropZone.classList.remove('hidden');
    }
}

function displayResult(data) {
    // Sembunyikan loading, munculkan hasil
    loadingSection.classList.add('hidden');
    resultSection.classList.remove('hidden');

    const isHealthy = data.label === "Healthy";
    const percent = (data.confidence * 100).toFixed(1);

    // Ganti Label dan Warna
    if (isHealthy) {
        statusCard.className = 'status-card status-healthy';
        resultLabel.innerText = "SEHAT";
    } else {
        statusCard.className = 'status-card status-infected';
        resultLabel.innerText = "TERINFEKSI";
    }

    // Animasi Bar
    setTimeout(() => {
        confidenceFill.style.width = `${percent}%`;
    }, 100); // Sedikit delay agar transisi CSS terlihat
    
    resultConfidence.innerText = `${percent}%`;

    // Tampilkan gambar Grad-CAM dari Base64
    // Tambahkan prefix data URI agar browser tahu ini gambar jpeg dari teks base64
    gradcamPreview.src = `data:image/jpeg;base64,${data.gradcam_base64}`;
}
