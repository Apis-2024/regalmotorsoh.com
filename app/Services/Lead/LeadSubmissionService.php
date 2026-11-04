<?php

declare(strict_types=1);

namespace App\Services\Lead;

use App\Models\Lead;
use App\Models\LeadSubmission;
use App\Support\PrivacyConsent;
use Closure;
use Illuminate\Contracts\Cache\LockTimeoutException;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\DB;
use Illuminate\Validation\ValidationException;

final readonly class LeadSubmissionService
{
    public function __construct(private UseBasinService $basin, private LeadTrackingService $tracking, private LeadNotificationService $notifications) {}

    public static function ownerHash(Request $request): string
    {
        return hash_hmac('sha256', $request->session()->getId(), (string) config('app.key'));
    }

    /** @param Closure(): Lead $create */
    public function accept(Request $request, array $data, string $formType, Closure $create, array $trackingData = []): array
    {
        $id = $data['submission_id'];
        $fingerprint = hash_hmac('sha256', json_encode([$request->path(), $data], JSON_THROW_ON_ERROR), (string) config('app.key'));

        try {
            return Cache::lock('lead-submission:'.$id, 45)->block(2, function () use ($request, $data, $formType, $create, $trackingData, $id, $fingerprint): array {
                $submission = DB::transaction(function () use ($request, $id, $fingerprint, $create): LeadSubmission {
                    $submission = LeadSubmission::query()->firstOrCreate(['submission_id' => $id], [
                        'owner_hash' => self::ownerHash($request),
                        'payload_hash' => $fingerprint,
                    ]);
                    if (! hash_equals($submission->owner_hash, self::ownerHash($request)) || ! hash_equals($submission->payload_hash, $fingerprint)) {
                        throw ValidationException::withMessages(['submission' => 'This request has changed. Please reopen the form to send a new request.']);
                    }
                    if (! $submission->lead_id) {
                        $submission->update(['lead_id' => $create()->id]);
                    }

                    return $submission;
                });

                if ($submission->status === 'accepted') {
                    return $submission->meta_event ?? [];
                }
                if (in_array($submission->status, ['sending', 'unknown'], true)) {
                    throw ValidationException::withMessages(['submission' => 'Your request is saved, but delivery could not be confirmed. Please call our team before submitting again.']);
                }

                // Persist the uncertain state before the network call to make crash/retry safe.
                $submission->update(['status' => 'sending']);
                $lead = Lead::query()->findOrFail($submission->lead_id);
                $payload = array_diff_key($data, array_flip(['submission_id', 'website']));
                $payload = [...$payload, ...($lead->payload ?? []), 'form_type' => $formType, 'event_id' => $id];
                if (PrivacyConsent::allowsMarketing($request)) {
                    foreach (['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', '_fbp', '_fbc'] as $key) {
                        $payload[ltrim($key, '_')] = $request->cookie($key);
                    }
                }
                $result = $this->basin->submit($payload);
                if ($result !== 'accepted') {
                    $submission->update(['status' => $result]);
                    throw ValidationException::withMessages(['submission' => $result === 'unknown'
                        ? 'Your request is saved, but delivery could not be confirmed. Please call our team before submitting again.'
                        : 'We could not deliver your request. Your details are preserved; please try again or call our team.']);
                }

                $event = $this->tracking->track($request, $formType, [
                    ...$data,
                    ...$trackingData,
                    'event_id' => $id,
                    'vehicle_id' => $lead->vehicle_id,
                ]);
                $submission->update(['status' => 'accepted', 'meta_event' => $event]);
                $this->notifications->send($formType, $payload);

                return $event;
            });
        } catch (LockTimeoutException) {
            throw ValidationException::withMessages(['submission' => 'This request is already being processed. Please wait.']);
        }
    }
}
