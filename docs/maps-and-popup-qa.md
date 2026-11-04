# Map and popup follow-up

- MapEmbed now renders Google Maps immediately with loading=eager. A fixed 380px wrapper bounds the iframe and prevents it from extending into the footer. Cookie and privacy copy now reflects automatic map loading.
- Contact, Trade-in, Warranty, Guarantee and Delivery have CTA buttons instead of inline lead forms. The shared ContactModal supports contact/vehicle/topic requests and the existing TradeInForm. Topic and vehicle-reference fields remain attached to requests; trade-in still posts to /trade-in. Focus trapping includes selects, Escape closes the popup, and submission prevents closing while processing.
- Warranty heading is 90-Day / 3,000-Mile Limited Warranty, with whichever-comes-first language for qualifying vehicles and written coverage terms. This condition was explicitly requested by the owner.

Verification: 30 route/viewport checks across 375, 390, 768, 1024, 1440 and 1920px passed in local Chrome/Playwright. Checked immediate iframe source, eager loading, map bounds before footer, absence of inline lead forms, modal fields, native validation, focus trapping, Escape and retained warranty reference draft. Zero JavaScript page errors. Screenshots and results: artifacts/maps-popups-qa. Google Maps also rendered in a separate loaded-iframe visual check.

Backend: 91 tests passed, 843 assertions. Frontend: 2 test files passed. Production build and changed PHP Pint checks passed. No production form submissions or deployment were performed.
