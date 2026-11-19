# AUTOSHOP-REGALMOTORS-003 verification

The public Inertia resolver now assigns SiteLayout to pages without an explicit layout. This restores the single shared header/footer and the injected contact-modal handler on all public pages.

## Local checks

- PHPUnit: 91 tests passed, 842 assertions.
- Frontend Node runner: 2 test files passed.
- Deployment unittest: 20 tests passed; no production connection.
- Composer validation, shell syntax, changed PHP Pint and diff whitespace checks passed.
- Vite production build passed.

## Browser evidence

`tests/Browser/premium-smoke.mjs` ran in real headless Google Chrome with Playwright against a locally running Laravel server. It checked Home, About, Inventory, Contact, Trade-in, Delivery, Warranty, Guarantee, Privacy, Terms, Cookie Policy and an existing Vehicle Details page at 375, 390, 768, 1024, 1440 and 1920px.

72 page/viewport combinations plus inquiry verification passed. Every page had one public header and one footer, no horizontal overflow, no broken loaded images and no JavaScript page errors. Mobile navigation, Home Contact CTA, Home year search and filter drawer were exercised. Screenshots are under `artifacts/premium-qa/` and machine-readable results are in `results.json`.

`tests/Browser/gallery-smoke.mjs` separately exercised gallery open/next/close and inquiry at all six widths with an explicitly labeled QA fixture in a temporary SQLite database at `/tmp/regal-premium-qa.sqlite`, served on port 8124. Existing inventory was not modified by the fixture. All six passed, with zero JavaScript page errors. The fixture uses editorial imagery solely to exercise the gallery and is not seeded into the application database.

Screenshots visually reviewed: desktop Home and Inventory, mobile About, and desktop Vehicle Details. Generated hero and eight-person contact sheet were also directly inspected.

## Remaining external data

Existing local listing records have no usable uploaded photographs; shared branded image placeholders are shown. Approved inventory photographs remain a dealer-supplied input. Mail/tracking provider delivery and production infrastructure were not exercised. No deployment or push occurred.

## Repeat browser tests

Install/use Playwright outside production dependencies, then set `PLAYWRIGHT_MODULE` to its module entry if it is not in node_modules. Start Laravel on 8123 and run `node tests/Browser/premium-smoke.mjs`. Gallery fixture verification additionally needs an isolated seeded QA SQLite database and Laravel on 8124, as described above.
