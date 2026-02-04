# AI4IELTS Backend (Laravel 12)

Laravel API gateway for IELTS Writing Task 2 scoring, acting as a proxy to `ai4ielts-ai-service`.

## 🎯 Overview

This backend provides a clean REST API layer (`POST /api/score`) that:

- Validates input (essay_text, topic_text, topic_id)
- Proxies requests to `ai4ielts-ai-service`
- Handles errors and timeouts gracefully
- Returns standardized JSON responses with error codes (not Vietnamese text)
- Logs requests/responses for debugging

## 📁 Project Structure

```
ai4ielts-backend/
├── routes/
│   └── api.php                    # API routes
├── app/
│   ├── Enums/
│   │   └── ApiErrorCode.php       # Error code constants
│   ├── Http/
│   │   ├── Controllers/Api/
│   │   │   └── ScoreController.php
│   │   └── Requests/
│   │       └── ScoreRequest.php   # FormRequest validation
│   └── Services/AiScoring/
│       ├── AiScoreService.php     # HTTP client for AI service
│       └── AiServiceException.php # Custom exception
├── config/
│   └── services.php               # AI service configuration
└── .env.example                   # Environment template
```

## 🔧 Configuration

Copy `.env.example` to `.env` and configure:

```env
AI4IELTS_AI_BASE_URL=http://ai-service:8000
AI4IELTS_AI_TIMEOUT=10
```

## 📡 API Endpoint

### POST /api/score

**Request:**

```json
{
  "essay_text": "Your essay text here...",
  "topic_text": "Topic text here...",
  "topic_id": 1 // optional
}
```

**Response (Success):**

```json
{
  "success": true,
  "data": {
    "overall_band": 7.5,
    "scores": {
      "task_response": 7.5,
      "coherence_cohesion": 7.5,
      "lexical_resource": 7.5,
      "grammatical_range_accuracy": 7.5
    },
    "sub_scores": {...},
    "feedback": {...},
    "grammar_errors": [...]
  },
  "error": null
}
```

**Response (Error):**

```json
{
  "success": false,
  "data": null,
  "error": {
    "code": 1001,
    "message": "AI_SERVICE_UNAVAILABLE"
  }
}
```

## 🚀 Development

### Prerequisites

- PHP 8.2+
- Composer
- Laravel 12

### Setup

```bash
# Install dependencies
composer install

# Copy environment file
cp .env.example .env

# Generate app key
php artisan key:generate

# Configure .env with AI service URL
```

### Running

```bash
# Development server
php artisan serve
```

## 📝 Notes

- All error messages are codes (e.g., `AI_SERVICE_UNAVAILABLE`), not Vietnamese text
- Frontend maps these codes to Vietnamese messages
- See `IMPLEMENT_PROGRESS.md` for detailed implementation status
