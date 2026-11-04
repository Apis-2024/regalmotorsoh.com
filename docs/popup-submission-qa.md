# Popup submission state regression

The shared LeadFormProtection error message remains the single source of submission errors. Contact and trade-in popups now move keyboard focus to that existing alert after server validation returns a general submission error. Trade-in confirmation is announced as a status, and its heading receives focus after successful submission.

Local Chrome/Playwright checks cover contact, warranty and trade-in popups at 390px and 1440px. Each scenario simulates a delivery rejection followed by success using intercepted Inertia responses: six scenarios and twelve mocked POSTs. No lead data was sent to Laravel POST endpoints, Basin, email or Meta.

Verified: one submission alert; error focus; retained entered values; stable submission_id during retry; correct warranty subject and stock reference; correct trade-in vehicle fields; success confirmation and focus; zero JavaScript page errors. Screenshots and machine-readable results are in artifacts/popup-submission-qa.

Backend lead validation, provider behavior and deduplication are covered separately by the existing PHPUnit suite (91 passing tests, 843 assertions). Frontend test files and production build passed.
