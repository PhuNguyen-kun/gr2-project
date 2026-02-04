<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Http\Requests\ScoreRequest;
use App\Services\AiScoring\AiScoreService;
use App\Services\AiScoring\AiServiceException;
use App\Enums\ApiErrorCode;
use Illuminate\Http\JsonResponse;
use Illuminate\Validation\ValidationException;

/**
 * API controller for essay scoring
 * Acts as a proxy/gateway to ai4ielts-ai-service
 */
class ScoreController extends Controller
{
    public function __construct(
        private readonly AiScoreService $aiScoreService
    ) {}

    /**
     * Score an IELTS Writing Task 2 essay
     *
     * @param ScoreRequest $request Validated request with essay_text, topic_text, topic_id
     * @return JsonResponse Standardized response with success/data/error structure
     */
    public function score(ScoreRequest $request): JsonResponse
    {
        $payload = $request->only(['essay_text', 'topic_text', 'topic_id']);

        try {
            $data = $this->aiScoreService->score($payload);

            return response()->json([
                'success' => true,
                'data' => $data, // Preserves original AI service contract
                'error' => null,
            ]);
        } catch (AiServiceException $e) {
            return response()->json([
                'success' => false,
                'data' => null,
                'error' => [
                    'code' => $e->getErrorCode(),
                    'message' => $this->getErrorMessageCode($e->getErrorCode()),
                ],
            ], 503);
        } catch (ValidationException $e) {
            return response()->json([
                'success' => false,
                'data' => null,
                'error' => [
                    'code' => ApiErrorCode::VALIDATION_ERROR,
                    'message' => 'VALIDATION_ERROR',
                    'details' => $e->errors(),
                ],
            ], 422);
        } catch (\Throwable $e) {
            \Log::error('Unexpected error in ScoreController', [
                'message' => $e->getMessage(),
                'trace' => $e->getTraceAsString(),
            ]);

            return response()->json([
                'success' => false,
                'data' => null,
                'error' => [
                    'code' => ApiErrorCode::UNKNOWN_ERROR,
                    'message' => 'UNKNOWN_ERROR',
                ],
            ], 500);
        }
    }

    /**
     * Map error code to message code string
     * Frontend will translate these codes to Vietnamese
     *
     * @param int $errorCode
     * @return string
     */
    private function getErrorMessageCode(int $errorCode): string
    {
        return match ($errorCode) {
            ApiErrorCode::AI_SERVICE_UNAVAILABLE => 'AI_SERVICE_UNAVAILABLE',
            ApiErrorCode::AI_SERVICE_TIMEOUT => 'AI_SERVICE_TIMEOUT',
            ApiErrorCode::VALIDATION_ERROR => 'VALIDATION_ERROR',
            default => 'UNKNOWN_ERROR',
        };
    }
}
