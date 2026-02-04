# Setup Guide - AI4IELTS Backend

Quick setup guide for the Laravel backend API gateway.

## Prerequisites

- PHP 8.2+
- Composer
- Laravel 12
- `ai4ielts-ai-service` running (or configure `AI4IELTS_AI_BASE_URL`)

## Installation Steps

### 1. Install Dependencies

```bash
cd ai4ielts-backend
composer install
```

### 2. Configure Environment

```bash
cp .env.example .env
php artisan key:generate
```

Edit `.env` and configure:

```env
AI4IELTS_AI_BASE_URL=http://ai-service:8000
AI4IELTS_AI_TIMEOUT=10
```

### 3. Run Development Server

```bash
php artisan serve
```

The API will be available at `http://localhost:8000`

## Project Structure

```
app/
├── Enums/                    # Error code enums
├── Http/
│   ├── Controllers/Api/      # API controllers
│   └── Requests/             # FormRequest validators
└── Services/AiScoring/       # AI service integration
routes/
└── api.php                   # API routes
config/
└── services.php              # Service configuration
```

## API Endpoint

### POST /api/score

**Request:**

```json
{
  "essay_text": "Your essay...",
  "topic_text": "Topic...",
  "topic_id": 1
}
```

**Response:**

```json
{
  "success": true,
  "data": { ... },
  "error": null
}
```

## Testing

Test the endpoint with curl:

```bash
curl -X POST http://localhost:8000/api/score \
  -H "Content-Type: application/json" \
  -d '{
    "essay_text": "Your essay text here...",
    "topic_text": "Your topic text here..."
  }'
```

## Troubleshooting

### AI service connection failed

- Check `AI4IELTS_AI_BASE_URL` in `.env`
- Ensure `ai4ielts-ai-service` is running
- Check network connectivity between services

### Validation errors

- Ensure `essay_text` has at least 50 characters
- Ensure `topic_text` has at least 10 characters

### Timeout errors

- Increase `AI4IELTS_AI_TIMEOUT` in `.env` if AI service is slow
- Check AI service logs for performance issues
