# Backend Implementation Progress Tracker

Tracking progress of the Laravel API gateway for IELTS Writing Task 2, acting as a proxy to `ai4ielts-ai-service`.

---

## 📊 Overall Progress

**Status**: 🟢 Core Implementation Complete  
**Current Phase**: Phase 3 - Error Handling & Logging (Complete), Phase 4 - Docker pending  
**Started**: 2026-01-29

---

## 🎯 Goals (Backend)

- Provide a clean Laravel 12 REST API layer in front of `ai4ielts-ai-service`.
- Expose a stable endpoint for the frontend (Vue3) to consume.
- Centralize error handling, logging, and configuration (env-based).
- Keep response contract stable so that all user-facing messages are controlled at the frontend in Vietnamese.

---

## ✅ Completed Tasks

- [x] High-level API design for `/api/score` proxying to `/api/v1/score` (AI service)
- [x] Initialize Laravel 12 project structure (`ai4ielts-backend`)
- [x] Define `routes/api.php` for scoring endpoint (`POST /api/score`)
- [x] Create `ScoreController` under `App\Http\Controllers\Api`
- [x] Create `ScoreRequest` (FormRequest) for input validation:
  - `essay_text: string` (required, min: 50, max: 5000)
  - `topic_text: string` (required, min: 10, max: 1000)
  - `topic_id?: int` (optional)
- [x] Standardize JSON response envelope:
  - `success: boolean`
  - `data: {... AI service payload ...} | null`
  - `error: { code: number; message: string; details?: any } | null`
- [x] Add configuration in `config/services.php`:
  - `services.ai4ielts.base_url`
  - `services.ai4ielts.timeout`
- [x] Read base URL and timeout from `.env`:
  - `AI4IELTS_AI_BASE_URL`
  - `AI4IELTS_AI_TIMEOUT`
- [x] Implement `AiScoreService` for calling `ai4ielts-ai-service`:
  - Use `Http::timeout(...)->acceptJson()->post(...)`
  - Log non-2xx responses and unexpected payloads
  - Surface clean exceptions for the controller
- [x] Define backend error codes (`App\Enums\ApiErrorCode`):
  - `AI_SERVICE_UNAVAILABLE` (1001)
  - `AI_SERVICE_TIMEOUT` (1002)
  - `VALIDATION_ERROR` (1003)
  - `UNKNOWN_ERROR` (1999)
- [x] Implement `AiServiceException` with error code support
- [x] Handle network/timeout errors when calling AI service
- [x] Map internal exceptions to consistent HTTP status codes:
  - 422 for validation errors
  - 503 for AI service unavailable / timeout
  - 500 for unknown errors
- [x] Ensure no user-facing Vietnamese text in backend responses:
  - `error.message` returns machine-friendly codes (e.g. `AI_SERVICE_UNAVAILABLE`, `VALIDATION_ERROR`)
  - Frontend maps these codes to Vietnamese messages
- [x] Add basic structured logging for:
  - AI service request/response status
  - Error traces (without leaking essay content in logs where possible)
- [x] Create `.env.example` with AI service configuration

---

## 🚧 In Progress / Planned

### Phase 4: Docker & Local Dev

- [ ] Add Dockerfile for Laravel (PHP-FPM) and Nginx config
- [ ] Extend project-level `docker-compose.yml` (or new one) to include:
  - `backend` service
  - Shared network with `ai4ielts-ai-service`
  - MySQL / database service (if needed later for user accounts, history, etc.)
- [ ] Document local dev workflow:
  - `docker compose up backend`
  - `.env` sample for backend

### Phase 4: Docker & Local Dev

- [ ] Add Dockerfile for Laravel (PHP-FPM) and Nginx config
- [ ] Extend project-level `docker-compose.yml` (or new one) to include:
  - `backend` service
  - Shared network with `ai4ielts-ai-service`
  - MySQL / database service (if needed later for user accounts, history, etc.)
- [ ] Document local dev workflow:
  - `docker compose up backend`
  - `.env` sample for backend

---

## 📝 Notes

- Keep `/api/score` contract stable once FE integration starts.
- Do not embed any UI text or Vietnamese messages in Laravel backend responses; only use codes and structured fields.
- Future phases (after demo):
  - Authentication / user accounts
  - Persisting essay history and scoring logs
  - Rate limiting and basic protection against abuse

---

---

## 📁 File Structure

```
ai4ielts-backend/
├── routes/
│   └── api.php                    # API routes (POST /api/score)
├── app/
│   ├── Enums/
│   │   └── ApiErrorCode.php       # Error code constants
│   ├── Http/
│   │   ├── Controllers/
│   │   │   └── Api/
│   │   │       └── ScoreController.php  # Main scoring controller
│   │   └── Requests/
│   │       └── ScoreRequest.php   # FormRequest validation
│   └── Services/
│       └── AiScoring/
│           ├── AiScoreService.php      # HTTP client for AI service
│           └── AiServiceException.php  # Custom exception
├── config/
│   └── services.php               # AI service config
└── .env.example                   # Environment template
```

---

**Last Updated**: 2026-01-29 - Completed core API gateway implementation (routes, controller, service, error handling). Ready for Docker setup and FE integration.
