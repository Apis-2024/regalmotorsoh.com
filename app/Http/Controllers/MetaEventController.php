<?php

declare(strict_types=1);

namespace App\Http\Controllers;

use App\Models\LeadSubmission;
use App\Services\Lead\LeadSubmissionService;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;

final class MetaEventController extends Controller
{
    /** Compatibility receipt. Only the accepted lead flow originates conversions. */
    public function receipt(Request $request): JsonResponse
    {
        abort_if(strlen($request->getContent()) > 4096, 413);
        $data = $request->validate([
            'event_name' => ['required', 'in:Lead'],
            'event_id' => ['required', 'uuid'],
            'pixel_id' => ['prohibited'],
            'access_token' => ['prohibited'],
            'user_data' => ['prohibited'],
            'custom_data' => ['prohibited'],
        ]);
        abort_if(array_diff(array_keys($request->except('_token')), ['event_name', 'event_id']) !== [], 422);
        $submission = LeadSubmission::query()->where('submission_id', $data['event_id'])
            ->where('owner_hash', LeadSubmissionService::ownerHash($request))
            ->where('status', 'accepted')->first();
        abort_unless($submission, 404);

        return response()->json(['accepted' => true, 'event_id' => $submission->submission_id]);
    }
}
