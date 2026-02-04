<?php

namespace App\Services\AiScoring;

use Exception;

/**
 * Custom exception for AI service errors
 * Includes error code for frontend mapping
 */
class AiServiceException extends Exception
{
    protected int $errorCode;

    public function __construct(string $message, int $errorCode, ?Exception $previous = null)
    {
        parent::__construct($message, 0, $previous);
        $this->errorCode = $errorCode;
    }

    public function getErrorCode(): int
    {
        return $this->errorCode;
    }
}
