# Implementation Roadmap - AI Service

Roadmap chi tiết để implement AI service cho IELTS Writing Scoring.

---

## 🎯 Mục tiêu

Build AI service (`ai4ielts-ai-service`) với các chức năng:
1. ✅ Nhận essay text + topic → Trả về band scores + feedback
2. ✅ Feature extraction với spaCy + LanguageTool
3. ✅ Scoring với Fine-tuned model + Rule-based hybrid
4. ✅ Feedback generation với RAG (Gemini API)
5. ✅ Grammar error detection
6. ✅ Vocabulary extraction
7. ✅ Grammar structure analysis

---

## 📋 Implementation Steps

### **Phase 1: Setup Project Structure** (Day 1)

#### 1.1. Tạo cấu trúc folder
```
ai4ielts-ai-service/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── score.py        # POST /api/v1/score
│   │       └── health.py        # GET /health
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py          # Pydantic models
│   ├── nlp/
│   │   ├── __init__.py
│   │   ├── preprocessing.py    # Text preprocessing
│   │   ├── features.py         # Feature extraction
│   │   ├── scoring.py          # Scoring logic
│   │   └── feedback.py         # Feedback generation
│   ├── ml/
│   │   ├── __init__.py
│   │   ├── model_loader.py     # Load fine-tuned models
│   │   └── predictor.py        # ML prediction
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── knowledge_base.py    # Load IELTS guidelines
│   │   ├── retriever.py         # Vector store retrieval
│   │   └── generator.py         # RAG generation với Gemini
│   └── utils/
│       ├── __init__.py
│       └── helpers.py           # Helper functions
├── data/
│   ├── ielts_guidelines/        # IELTS guidelines documents
│   └── models/                   # Fine-tuned models (gitignore)
├── tests/
│   ├── __init__.py
│   ├── test_preprocessing.py
│   ├── test_features.py
│   ├── test_scoring.py
│   └── test_feedback.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

#### 1.2. Setup dependencies
- Tạo `requirements.txt`
- Tạo `Dockerfile`
- Tạo `.env.example`

#### 1.3. Setup FastAPI app
- Tạo `app/main.py` với FastAPI app cơ bản
- Setup CORS, logging
- Tạo health check endpoint

**Deliverable**: Project structure + FastAPI app chạy được

---

### **Phase 2: Preprocessing & Feature Extraction** (Day 2-3)

#### 2.1. Preprocessing Module
- Load spaCy model
- Text cleaning
- Sentence segmentation
- Tokenization

#### 2.2. Feature Extraction Module
- Word count, sentence count
- Grammar errors (LanguageTool)
- Linking words detection
- Paragraph structure analysis
- Vocabulary diversity (type-token ratio)
- Advanced vocabulary detection

**Deliverable**: Module extract được tất cả features cần thiết

---

### **Phase 3: Scoring Module** (Day 4-6)

#### 3.1. Rule-based Scoring
- Implement scoring rules cho 4 tiêu chí
- Calculate sub-scores
- Overall band score calculation

#### 3.2. ML Model Setup
- Setup HuggingFace transformers
- Load pre-trained BERT/RoBERTa
- Fine-tune trên dataset (nếu có)
- Hoặc dùng pre-trained model có sẵn

#### 3.3. Hybrid Scoring
- Combine rule-based + ML scores
- Weighted average
- Calibration

**Deliverable**: Scoring module trả về band scores chính xác

---

### **Phase 4: Feedback Generation** (Day 7-9)

#### 4.1. Knowledge Base Setup
- Collect IELTS guidelines documents
- Process và chunk documents
- Create vector store (FAISS)

#### 4.2. RAG Implementation
- Setup Gemini API
- Implement retrieval
- Implement generation với Gemini
- Template-based fallback

#### 4.3. Feedback Components
- Paragraph-level feedback
- Rewrite suggestions
- Tips và structure suggestions
- Vocabulary extraction
- Grammar structure analysis

**Deliverable**: Feedback generation module hoàn chỉnh

---

### **Phase 5: Integration & Testing** (Day 10-12)

#### 5.1. API Integration
- Integrate tất cả modules
- Create `/api/v1/score` endpoint
- Error handling
- Response formatting

#### 5.2. Testing
- Unit tests cho từng module
- Integration tests
- Test với sample essays
- Performance testing

#### 5.3. Documentation
- API documentation (Swagger)
- Code comments
- README với examples

**Deliverable**: AI service hoàn chỉnh, tested, documented

---

## 🚀 Quick Start Guide

### Step 1: Setup Environment với Docker

```bash
# Vào folder ai-service
cd ai4ielts-ai-service

# Setup environment variables
cp .env.example .env
# Edit .env và thêm GEMINI_API_KEY của bạn
```

### Step 2: Build và chạy với Docker

```bash
# Build và chạy (lần đầu sẽ mất vài phút)
docker-compose up --build

# Hoặc chạy ở background
docker-compose up -d --build
```

Service sẽ chạy tại: `http://localhost:8001`

### Step 3: Test API

```bash
# Health check
curl http://localhost:8001/health

# Hoặc mở browser:
# http://localhost:8001/docs (Swagger UI)

# Score essay (test với placeholder)
curl -X POST http://localhost:8001/api/v1/score \
  -H "Content-Type: application/json" \
  -d '{
    "essay_text": "Your essay here...",
    "topic_text": "Topic here...",
    "topic_id": 1
  }'
```

### Development Commands

```bash
# Xem logs
docker-compose logs -f

# Stop service
docker-compose down

# Rebuild sau khi thay đổi code/dependencies
docker-compose up --build

# Vào container để debug
docker-compose exec ai-service bash
```

---

## 📝 Checklist Implementation

### Phase 1: Setup
- [ ] Tạo cấu trúc folder
- [ ] Setup requirements.txt
- [ ] Setup Dockerfile
- [ ] Setup .env.example
- [ ] Tạo FastAPI app cơ bản
- [ ] Health check endpoint

### Phase 2: Preprocessing & Features
- [ ] Preprocessing module
- [ ] Feature extraction module
- [ ] Grammar error detection
- [ ] Vocabulary analysis
- [ ] Paragraph structure analysis

### Phase 3: Scoring
- [ ] Rule-based scoring
- [ ] ML model setup
- [ ] Fine-tuning (nếu có dataset)
- [ ] Hybrid scoring
- [ ] Sub-scores calculation

### Phase 4: Feedback
- [ ] Knowledge base setup
- [ ] RAG implementation
- [ ] Gemini API integration
- [ ] Feedback generation
- [ ] Template fallback

### Phase 5: Integration
- [ ] API endpoint integration
- [ ] Error handling
- [ ] Unit tests
- [ ] Integration tests
- [ ] Documentation

---

## 🎯 Success Criteria

AI service được coi là hoàn thành khi:

1. ✅ API endpoint `/api/v1/score` hoạt động
2. ✅ Trả về đúng format như EXAMPLE.md
3. ✅ Band scores hợp lý (test với sample essays)
4. ✅ Feedback chi tiết và hữu ích
5. ✅ Error handling tốt
6. ✅ Performance acceptable (< 10s per request)
7. ✅ Có tests và documentation

---

## 📚 Next Steps

Sau khi AI service hoàn thành:
1. Integrate với Backend (Laravel)
2. Build Frontend (Vue3)
3. End-to-end testing
4. Deployment

---

**Let's start coding! 🚀**
