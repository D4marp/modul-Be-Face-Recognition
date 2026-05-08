import base64
import io
import json
import os
from typing import Optional

import face_recognition
import numpy as np
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from pydantic import BaseModel

# Load environment variables
load_dotenv()

# Configuration from environment
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
MATCH_THRESHOLD = float(os.getenv("MATCH_THRESHOLD", "0.6"))
DATA_PATH = os.getenv("DATA_PATH", "/app/data")
EMBEDDINGS_FILE = os.path.join(DATA_PATH, "embeddings.json")

app = FastAPI(
    title="Face Recognition API",
    description="Demo MVP: daftar wajah dan test kemiripan",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS if CORS_ORIGINS != ["*"] else ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Storage helpers ----------

def load_embeddings() -> dict[str, list[list[float]]]:
    """Load embeddings dari file JSON. Setiap nama bisa punya banyak foto."""
    if not os.path.exists(EMBEDDINGS_FILE):
        return {}
    with open(EMBEDDINGS_FILE, "r") as f:
        return json.load(f)


def save_embeddings(data: dict[str, list[list[float]]]) -> None:
    os.makedirs(os.path.dirname(EMBEDDINGS_FILE), exist_ok=True)
    with open(EMBEDDINGS_FILE, "w") as f:
        json.dump(data, f)


# ---------- Image helpers ----------

def decode_base64_image(b64: str) -> np.ndarray:
    """Decode base64 string (dengan atau tanpa prefix data URI) ke numpy array RGB."""
    if "," in b64:
        b64 = b64.split(",", 1)[1]
    img_bytes = base64.b64decode(b64)
    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    return np.array(img)


# ---------- Schemas ----------

class RegisterRequest(BaseModel):
    name: str
    image: str  # base64 encoded image


class VerifyRequest(BaseModel):
    image: str  # base64 encoded image


class MatchResult(BaseModel):
    name: str
    similarity: float   # 0–100 persen
    distance: float
    match: bool


# ---------- Endpoints ----------

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/faces")
def list_faces():
    data = load_embeddings()
    return {
        "faces": [
            {"name": name, "photos": len(encs)}
            for name, encs in data.items()
        ],
        "count": len(data),
    }


@app.post("/register")
def register_face(req: RegisterRequest):
    if not req.name.strip():
        raise HTTPException(status_code=400, detail="Nama tidak boleh kosong")

    img_array = decode_base64_image(req.image)
    encodings = face_recognition.face_encodings(img_array)

    if not encodings:
        raise HTTPException(status_code=400, detail="Wajah tidak terdeteksi. Pastikan foto frontal dan cukup terang.")

    data = load_embeddings()
    name = req.name.strip()

    if name not in data:
        data[name] = []

    # Simpan semua encoding (bisa daftar beberapa foto per orang)
    data[name].extend([enc.tolist() for enc in encodings])
    save_embeddings(data)

    return {
        "success": True,
        "message": f"Wajah '{name}' berhasil didaftarkan ({len(encodings)} wajah terdeteksi)",
        "total_photos": len(data[name]),
    }


@app.post("/verify")
def verify_face(req: VerifyRequest):
    img_array = decode_base64_image(req.image)
    query_encodings = face_recognition.face_encodings(img_array)

    if not query_encodings:
        raise HTTPException(status_code=400, detail="Wajah tidak terdeteksi pada gambar yang dikirim.")

    query_enc = query_encodings[0]  # ambil wajah pertama yang terdeteksi

    data = load_embeddings()
    if not data:
        return {"matches": [], "best_match": None, "message": "Belum ada wajah terdaftar"}

    results: list[MatchResult] = []

    for name, enc_list in data.items():
        stored_encs = [np.array(e) for e in enc_list]
        distances = face_recognition.face_distance(stored_encs, query_enc)
        best_dist = float(np.min(distances))  # ambil jarak terpendek dari semua foto
        similarity = round(max(0.0, (1.0 - best_dist)) * 100, 2)

        results.append(
            MatchResult(
                name=name,
                similarity=similarity,
                distance=round(best_dist, 4),
                match=best_dist < MATCH_THRESHOLD,
            )
        )

    results.sort(key=lambda x: x.similarity, reverse=True)
    best = results[0] if results and results[0].match else None

    return {
        "matches": [r.model_dump() for r in results],
        "best_match": best.model_dump() if best else None,
    }


@app.delete("/faces/{name}")
def delete_face(name: str):
    data = load_embeddings()
    if name not in data:
        raise HTTPException(status_code=404, detail=f"Wajah '{name}' tidak ditemukan")
    del data[name]
    save_embeddings(data)
    return {"success": True, "message": f"Wajah '{name}' berhasil dihapus"}
