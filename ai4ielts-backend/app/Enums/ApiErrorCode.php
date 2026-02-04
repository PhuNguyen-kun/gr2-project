<?php

namespace App\Enums;

/**
 * API error codes for consistent error handling
 * Frontend will map these codes to Vietnamese messages
 */
class ApiErrorCode
{
    public const AI_SERVICE_UNAVAILABLE = 1001;
    public const AI_SERVICE_TIMEOUT = 1002;
    public const VALIDATION_ERROR = 1003;
    public const UNKNOWN_ERROR = 1999;
}
