# Probelume v3.2 plan

## Goal
Add checks that few testing tools offer, found by reading 185 more tools (December 2026), and keep everything free, self-hosted and usable offline.

## Research
- 200 entries in 5 groups, 185 unique tools. 149 were read from the vendor's own page or README. 36 Android security and crash tools were only confirmed to exist, so no features are claimed for them.
- Method: for each tool, fetch the official page, record features, pricing and hosting. Data is in `docs/research/tools-2026-12.json`, the readable list in `COMPETITORS-v3.2.md`.
- Limits: a summary that does not mention a check does not prove the tool lacks it. Some pages gave no price or hosting.

## What the research showed
| Gap (few or no summaries mention it) | Decision |
|---|---|
| Reflow at 320 px, reduced motion, text zoom | Built: reflow and reduced-motion. Text zoom and forced colors are not built |
| Language and right-to-left checks for Urdu, Arabic, Hindi | Built |
| Cookies before consent, carbon estimate | Built, with the model shown |
| Android 16 KB pages, 64-bit, network security config, deep links | Built, in the server and in the browser analyzer (network security config: server only) |
| Compare a run with the previous run | Built (History tab and API) |
| CI budgets per device | Built (`ci/check.py --budget`) |
| AI crawler access, JavaScript-only content | Exists in Ahrefs Site Audit. Built here so it is free and self-hosted |

## Not built, and why
- Form fuzzing: needs safe payload rules to avoid harming the tested site. Planned for v3.3.
- Forced-colors and text-zoom checks: the results need a visual judgement that a script cannot make reliably.
- assetlinks.json verification: needs network access from the server to the tested domain. The deep-link list is built, the verification is not.
- AGI: no such check exists. The llms files and structured data from v3 stay.

## Verification
Unit tests (APK checks, budgets), end-to-end audit tests against pages built to trigger each check and a clean page that must not, UI tests in both themes and on a phone screen with axe, and a comparison of server and browser APK findings.

## Honest limits
- Not tested: Docker build, real MongoDB, real phone or emulator, Firefox and WebKit, the live GitHub Pages site.
- The tracker list is a short list of class prefixes, not the full Exodus database.
- Carbon figures are estimates from page size.
