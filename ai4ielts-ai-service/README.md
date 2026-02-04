# AI4IELTS AI Service

AI service for IELTS Writing Scoring using NLP and Machine Learning.

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose

### Setup với Docker (Recommended)

1. **Setup environment variables**
```bash
cd ai4ielts-ai-service
cp .env.example .env
# Edit .env và thêm GEMINI_API_KEY của bạn
```

2. **Build và chạy với Docker Compose**
```bash
docker-compose up --build
```

Service sẽ chạy tại: `http://localhost:8001`

### Development với Docker

```bash
# Build và chạy (với hot reload)
docker-compose up --build

# Chạy ở background
docker-compose up -d

# Xem logs
docker-compose logs -f

# Stop service
docker-compose down
```

### Run Locally (Optional - chỉ khi không dùng Docker)

Nếu bạn muốn chạy local (không dùng Docker):

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Run
uvicorn app.main:app --reload --port 8001
```

## 📡 API Endpoints

### Health Check
```bash
GET /health
```

### Score Essay
```bash
POST /api/v1/score
Content-Type: application/json

{
  "essay_text": "Your essay text here...",
  "topic_text": "Topic text here...",
  "topic_id": 1
}
```

## 📁 Project Structure

```
ai4ielts-ai-service/
├── app/
│   ├── main.py              # FastAPI app
│   ├── api/                 # API routes
│   ├── models/              # Pydantic schemas
│   ├── nlp/                 # NLP processing
│   ├── ml/                  # ML models
│   ├── rag/                 # RAG for feedback
│   └── utils/               # Utilities
├── data/                    # Data files
├── tests/                   # Tests
└── requirements.txt         # Dependencies
```

## 🧪 Testing

```bash
pytest tests/
```

## 📚 Documentation

- API docs: http://localhost:8001/docs (Swagger UI)
- ReDoc: http://localhost:8001/redoc

## 🔧 Development

See [IMPLEMENTATION_ROADMAP.md](../docs/IMPLEMENTATION_ROADMAP.md) for detailed implementation steps.

## 📝 License

MIT
