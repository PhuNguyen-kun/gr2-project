<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

/**
 * Form request for essay scoring endpoint
 * Validates input before processing
 */
class ScoreRequest extends FormRequest
{
    /**
     * Determine if the user is authorized to make this request.
     */
    public function authorize(): bool
    {
        return true;
    }

    /**
     * Get the validation rules that apply to the request.
     */
    public function rules(): array
    {
        return [
            'essay_text' => ['required', 'string', 'min:50', 'max:5000'],
            'topic_text' => ['required', 'string', 'min:10', 'max:1000'],
            'topic_id' => ['nullable', 'integer', 'min:1'],
        ];
    }

    /**
     * Get custom messages for validator errors.
     */
    public function messages(): array
    {
        return [
            'essay_text.required' => 'Essay text is required',
            'essay_text.min' => 'Essay text must be at least 50 characters',
            'essay_text.max' => 'Essay text must not exceed 5000 characters',
            'topic_text.required' => 'Topic text is required',
            'topic_text.min' => 'Topic text must be at least 10 characters',
            'topic_text.max' => 'Topic text must not exceed 1000 characters',
            'topic_id.integer' => 'Topic ID must be an integer',
            'topic_id.min' => 'Topic ID must be at least 1',
        ];
    }
}
