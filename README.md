<div align="center">

# Probelume

**Free, self-hosted testing for Android apps and websites.**
Bug, UI/UX, accessibility, SEO, GEO and AEO audits on 100+ device profiles. No signup, no credits, no limits.

[![CI](https://github.com/musman550/probelume-app-and-website-tester/actions/workflows/ci.yml/badge.svg)](https://github.com/musman550/probelume-app-and-website-tester/actions/workflows/ci.yml)
[![Website](https://github.com/musman550/probelume-app-and-website-tester/actions/workflows/pages.yml/badge.svg)](https://github.com/musman550/probelume-app-and-website-tester/actions/workflows/pages.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-c6a667.svg)](LICENSE)

[**Website**](https://musman550.github.io/probelume-app-and-website-tester/) &nbsp;|&nbsp; [**Live app preview**](https://musman550.github.io/probelume-app-and-website-tester/demo.html) &nbsp;|&nbsp; [Install guide](https://musman550.github.io/probelume-app-and-website-tester/docs.html)

<img src="docs/screenshots/website-dark.png" alt="Probelume website, dark theme" width="49%"> <img src="docs/screenshots/app-dark.png" alt="Probelume app, dark theme" width="49%">

</div>

> The live preview runs without a server, so only the device preview works there. For real tests run the app yourself (below).

## Tech stack
| Layer | Technology |
|---|---|
| App UI | React 18, Vite, single-file build |
| API and workers | Python, Flask, Redis queue |
| Browser engine | Node.js, Playwright, axe-core |
| Database | MongoDB |
| Android | androguard, adb, optional emulator |
| Website | Python static generator, CSS, vanilla JS |
| Packaging and CI | Docker Compose, Bash, GitHub Actions |

# Probelume

Free, self-hosted app and website tester: APK analysis, Android device control, cross-browser runs,
100+ device previews, bug / UI-UX / accessibility / SEO / GEO / AEO audit, visual regression,
no-code flows, scheduled monitors with alerts, client reports, optional AI explanations.

## New in v3.2

Research: 185 more tools were read (149 from the vendor's own page). The gaps they left became this release. The list is in [COMPETITORS-v3.2.md](COMPETITORS-v3.2.md) and the data in `docs/research/`. The plan is in [PLAN-v3.2.md](PLAN-v3.2.md).

- **AI crawler view**: robots.txt verdict for 11 AI bots, and how much text exists before JavaScript runs.
- **Privacy before consent**: tracking cookies and tracker requests present on first load.
- **Accessibility extras**: layout at 320 px, endless animations under reduced motion, page language or direction that does not match the script (Urdu, Arabic, Hindi).
- **Carbon estimate** per page view (an estimate, with the model shown).
- **Compare with previous run**: new, fixed and unchanged findings (History tab, or `GET /api/jobs/<id>/diff`).
- **CI budgets**: `python3 ci/check.py URL --budget ci/budget.example.json` checks scores, limits and devices, and fails the build with reasons.
- **APK extras**: 64-bit libraries, 16 KB page-size alignment, network security config, deep links, and known ad or analytics SDKs. The in-browser analyzer gives the same findings as the server.

Tests: `python3 tests/test_budget.py` and `python3 tests/test_apk_v32.py`.

## Run
```bash
bash run.sh start      # http://localhost:8000   (website: /site/)
bash run.sh android    # also start an Android emulator (Linux + KVM)
bash run.sh help
```
Needs Docker with Compose v2. Copy `.env.example` to `.env` to set a password, alert webhook or AI model.

## Limits
- iOS apps (.ipa) cannot run: Apple's simulator needs macOS. Websites can be tested in WebKit.
- Not safe to expose publicly as-is: it opens any URL it is given. Keep it on 127.0.0.1 or behind a VPN.
- Device previews are Playwright profiles (size, pixel ratio, user agent), not real hardware.

## Layout
`api/` Flask + worker, `browser/` Node + Playwright, `web/` React UI, `site/` static website
(`python3 site/build.py https://your-domain.com`), `ci/check.py` build gate, `COMPETITORS.md` research.

## Tokens and passwords (`token.sh`)
`./token.sh password` sets the dashboard password, `./token.sh ai` the AI key, `./token.sh webhook` the alert URL, `./token.sh github <repo-url>` pushes with a GitHub token that is never saved, and `./token.sh show` lists the values masked. Values go to `.env` (permissions 600, git-ignored). Run `./run.sh restart` afterwards.

## "Unexpected token '<'" error
It means the page was opened without the backend (for example `preview.html` from disk). Start the app with `./run.sh start` and open http://localhost:8000.

## Author
Built by **Automate With Musfira AI**. [Website](https://musfiraai.com) | [YouTube](https://www.youtube.com/@AutomateWithMusfiraai) | [LinkedIn](https://www.linkedin.com/in/musfira-ai-b3218b39b) | [Instagram](https://instagram.com/musma_n55) | [GitHub](https://github.com/musman550)

<!-- BRANDING:START -->

---

🌐 Website: [musfiraai.com](https://musfiraai.com/)

* ▶️ YouTube: [Automate With Musfira AI](https://www.youtube.com/@automatewithmusfiraai)
* 💼 LinkedIn: [Musfira AI](https://www.linkedin.com/in/musfira-ai-b3218b39b)
* 📸 Instagram: [@musma_n55](https://instagram.com/musma_n55)

<!-- BRANDING:END -->
