# Face Recognition API - Backend

FastAPI backend untuk face recognition dengan `face_recognition` library (dlib).

## � Related Repositories

- **Web Frontend**: [Modul-Web-Face-recognition](https://github.com/D4marp/Modul-Web-Face-recognition)
- **Mobile App**: [apps-modul-face](https://github.com/D4marp/apps-modul-face)

## �🚀 Quick Start

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Copy .env
cp .env.example .env

# Run server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Docker

```bash
docker build -t face-api .
docker run -p 8000:8000 -v $(pwd)/data:/app/data face-api
```

## 📡 API Endpoints

Base URL: `http://localhost:8000`

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `GET` | `/faces` | List semua wajah terdaftar |
| `POST` | `/register` | Daftarkan wajah baru |
| `POST` | `/verify` | Verifikasi kemiripan wajah |
| `DELETE` | `/faces/{name}` | Hapus wajah |

**Interactive Docs**: `http://localhost:8000/docs`

## 🔧 Environment Variables

Copy `.env.example` → `.env` dan sesuaikan:

```env
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000,https://your-frontend.com
MATCH_THRESHOLD=0.6
DATA_PATH=/app/data
```

## 🚢 Deploy ke Production

Lihat [DEPLOYMENT.md](../DEPLOYMENT.md) untuk panduan lengkap.

### Railway
```bash
railway up
```

### Render
- Connect GitHub repo
- Set env vars di dashboard
- Auto-deploy dari Dockerfile

### Fly.io
```bash
fly launch
fly deploy
```

## 🧪 Testing

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test register (pakai base64 image)
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","image":"data:image/jpeg;base64,...}'
```
