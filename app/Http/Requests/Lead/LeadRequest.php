<?php

declare(strict_types=1);

namespace App\Http\Requests\Lead;

use Closure;
use Illuminate\Foundation\Http\FormRequest;

abstract class LeadRequest extends FormRequest
{
    protected function prepareForValidation(): void
    {
        $phone = $this->input('phone');
        if (is_string($phone) && preg_match('/\A\+?[0-9().\s-]+\z/', $phone)) {
            $digits = preg_replace('/\D/', '', $phone);
            // Preserve the supplied country code; local numbers are not guessed.
            $this->merge(['phone' => (str_starts_with(trim($phone), '+') ? '+' : '').$digits]);
        }
    }

    final public function rules(): array
    {
        return [
            'submission_id' => ['required', 'uuid'],
            'website' => ['nullable', 'string', 'max:0'],
            ...$this->leadRules(),
            'phone' => ['bail', 'required', 'string', 'max:32', function (string $attribute, mixed $value, Closure $fail): void {
                $digits = preg_replace('/\D/', '', (string) $value);
                if (! preg_match('/\A\+?[0-9().\s-]+\z/', (string) $value) || strlen($digits) < 10 || strlen($digits) > 15) {
                    $fail('Enter a valid phone number with 10 to 15 digits.');
                }
            }],
        ];
    }

    abstract public function leadRules(): array;
}
