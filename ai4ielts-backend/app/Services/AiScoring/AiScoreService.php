<?php

namespace App\Services\AiScoring;

use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;
use App\Enums\ApiErrorCode;
use Throwable;

/**
 * Service for calling ai4ielts-ai-service
 * Handles HTTP communication, timeout, and error handling
 */
class AiScoreService
{
    /**
     * Call AI service to score an essay
     *
     * @param array $payload Request payload with essay_text, topic_text, topic_id
     * @return array Response from AI service (preserves original contract)
     * @throws AiServiceException
     */
    public function score(array $payload): array
    {
        $baseUrl = config('services.ai4ielts.base_url');
        $timeout = (int) config('services.ai4ielts.timeout', 10);

        try {
            $response = Http::timeout($timeout)
                ->acceptJson()
                ->post($baseUrl . '/api/v1/score', $payload);

            if (!$response->successful()) {
                Log::warning('AI service non-2xx response', [
                    'status' => $response->status(),
                    'body' => $response->body(),
                ]);

                throw new AiServiceException(
                    'AI service returned error: ' . $response->status(),
                    ApiErrorCode::AI_SERVICE_UNAVAILABLE
                );
            }

            return $response->json();
        } catch (AiServiceException $e) {
            throw $e;
        } catch (\Illuminate\Http\Client\ConnectionException $e) {
            Log::error('AI service connection failed', [
                'message' => $e->getMessage(),
                'base_url' => $baseUrl,
            ]);

            throw new AiServiceException(
                'Failed to connect to AI service',
                ApiErrorCode::AI_SERVICE_UNAVAILABLE,
                $e
            );
        } catch (\Illuminate\Http\Client\RequestException $e) {
            Log::error('AI service request failed', [
                'message' => $e->getMessage(),
                'payload' => $payload,
            ]);

            // Check if it's a timeout
            if (str_contains($e->getMessage(), 'timeout') || str_contains($e->getMessage(), 'timed out')) {
                throw new AiServiceException(
                    'AI service request timed out',
                    ApiErrorCode::AI_SERVICE_TIMEOUT,
                    $e
                );
            }

            throw new AiServiceException(
                'AI service request failed',
                ApiErrorCode::AI_SERVICE_UNAVAILABLE,
                $e
            );
        } catch (Throwable $e) {
            Log::error('Unexpected error calling AI service', [
                'message' => $e->getMessage(),
                'trace' => $e->getTraceAsString(),
            ]);

            throw new AiServiceException(
                'Unexpected error calling AI service',
                ApiErrorCode::AI_SERVICE_UNAVAILABLE,
                $e
            );
        }
    }
}
