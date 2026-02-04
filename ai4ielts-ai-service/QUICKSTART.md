# Quick Start Guide - Docker

Hướng dẫn nhanh để chạy AI service với Docker.

## 🚀 Setup trong 3 bước

### Step 1: Setup Environment Variables

```bash
cd ai4ielts-ai-service
cp .env.example .env
```

Edit file `.env` và thêm Gemini API key:
```bash
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

### Step 2: Build và chạy với Docker

```bash
docker-compose up --build
```

Lần đầu build sẽ mất vài phút để:
- Download Python base image
- Install dependencies
- Download spaCy model
- Download NLTK data

### Step 3: Test API

Mở terminal khác và test:

```bash
# Health check
curl http://localhost:8001/health

# Hoặc mở browser:
# http://localhost:8001/docs (Swagger UI)
```

## 📝 Development Workflow

### Chạy ở background
```bash
docker-compose up -d
```

### Xem logs
```bash
docker-compose logs -f
```

### Stop service
```bash
docker-compose down
```

### Rebuild sau khi thay đổi dependencies
```bash
docker-compose up --build
```

### Chạy commands trong container
```bash
# Vào container
docker-compose exec ai-service bash

# Chạy tests
docker-compose exec ai-service pytest

# Install package mới
docker-compose exec ai-service pip install package_name
```

## 🔧 Troubleshooting

### Port 8001 đã được sử dụng
```bash
# Đổi port trong docker-compose.yml
ports:
  - "8002:8001"  # Thay 8001 thành 8002
```

### Container không start
```bash
# Xem logs
docker-compose logs

# Rebuild từ đầu
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### Thay đổi code không được reflect
- Đảm bảo volume mount đúng: `.:/app` trong docker-compose.yml
- Restart container: `docker-compose restart`

## ✅ Verify Setup

Sau khi chạy `docker-compose up`, bạn sẽ thấy:

```
ai-service  | INFO:     Started server process [1]
ai-service  | INFO:     Waiting for application startup.
ai-service  | INFO:     Application startup complete.
ai-service  | INFO:     Uvicorn running on http://0.0.0.0:8001
```

Mở browser: http://localhost:8001/docs để xem Swagger UI.

## 🎯 Next Steps

1. ✅ Service đã chạy → Test health endpoint
2. ✅ Implement preprocessing module
3. ✅ Implement feature extraction
4. ✅ Implement scoring logic
5. ✅ Setup RAG với Gemini

Xem [IMPLEMENTATION_ROADMAP.md](../docs/IMPLEMENTATION_ROADMAP.md) để biết chi tiết.
