<?php

declare(strict_types=1);

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

final class LeadSubmission extends Model
{
    protected $guarded = ['id'];

    protected function casts(): array
    {
        return ['meta_event' => 'array'];
    }
}
