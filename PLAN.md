# App Tester — Plan

Free, self-hosted app + website tester. No accounts, no minute caps, no paywall. Poora code is folder me hai, GitHub-ready.

## 1. Research (Dec 2026)

| Platform | Free limit | Kya acha hai |
|---|---|---|
| BrowserStack | sirf trial (~1 min/device), paid $12.50/mo se | 3500+ real devices, automation |
| TestMu AI (ex-LambdaTest) | 5 sessions x 2 min/month (real device) | cross-browser, AI tests |
| Appetize.io | 30 min/month, 3-min sessions | APK browser me stream |
| DeviceFarmer STF | free, self-hosted | real phones remote control, logs, adb |
| docker-android | free, self-hosted | Android emulator in Docker, adb, KVM chahiye |

Gap: koi aik free tool nahi jo APK analysis + emulator + multi-browser web testing + history aik dashboard me de, bina minute limit ke. Ye project wahi hai.

## 2. Stack

| Layer | Tech |
|---|---|
| UI (website + installable app) | React + Vite, HTML, CSS, JavaScript |
| API | Python, Flask |
| Job queue | Redis |
| History / reports | MongoDB |
| Web testing engine | Node.js + Playwright (Chromium, Firefox, WebKit) |
| Android runtime | docker-android emulator + adb |
| APK analysis | androguard |
| Play Store / F-Droid fetch | EFF apkeep |
| Deploy | Docker Compose + Bash |

## 3. Features

### v1 — is code me likha hua
- APK upload, split bundles (.apks / .xapk / .apkm), koi app-level size cap nahi
- Play Store link ya package name (apkeep, APKPure mirror), F-Droid, direct APK URL
- Offline APK (disk se upload, internet ke baghair analysis + install)
- APK report: package, version, min/target SDK, permissions, dangerous permissions, activities, SHA-256
- Emulator / USB / WiFi device: install, launch, live screen, tap, swipe, text, keys, uninstall
- Logcat, crash lines, Monkey stress test
- Website test: Chromium + Firefox + WebKit x phones, tablets, desktops
- Har combo: screenshot, load time, HTTP status, console errors, failed requests, horizontal overflow
- Dark mode aur locale testing
- Instant device-frame preview (backend ke baghair bhi, preview.html)
- Job queue, history, JSON report download, delete
- PWA manifest (install as app)

### v2 — next
- Screen recording + video reports
- Visual regression (before/after diff)
- Lighthouse performance + accessibility score
- Maestro / Appium script runner
- Network throttling (3G/4G), GPS mock
- Scheduled tests + Telegram/email alerts

### v3 — scale
- Parallel emulator pool, multiple workers
- STF integration (real phone farm)
- AI crawler: app khud explore kare, bugs report kare
- Teams, share links, CI webhook / GitHub Action

## 4. Architecture

```
React UI  ──>  Flask API :8000  ──>  Redis queue ──> Python worker
                    │                                  │        │
                    └──> MongoDB (history)             │        └─> Node + Playwright :3000
                                                       └─> adb ──> Android emulator / real phone
```

## 5. Real limits (software se remove nahi hote)

1. **iOS apps (.ipa)** Linux/Windows pe nahi chalti. Apple simulator sirf macOS pe hai. iPhone pe *website* testing WebKit emulation se hoti hai.
2. **Android emulator ko KVM chahiye** (Linux + virtualization). Baghair KVM: real phone USB/WiFi adb se lagao.
3. **ARM-only APKs** x86 emulator pe fail ho sakti hain. Real phone use karo.
4. **Paid apps, Play Integrity / banking apps** fetch ya emulator pe run nahi hongi.
5. **"Unlimited"** = koi artificial cap nahi. Speed aur parallel count tumhari RAM/CPU par hai (emulator ~4-6 GB RAM).
6. **GitHub Pages** sirf `preview.html` host karega. Backend ko PC ya VPS chahiye.
7. **Public internet pe expose mat karo** jab tak auth add na ho. Default bind `127.0.0.1`.

## Status (v3)
Done: bug / UI-UX / mistakes / accessibility / SEO / GEO / AEO / performance / security audit, 210 device profiles,
APK security scan, AI explanations, visual regression, no-code flows, monitors + webhook alerts, client reports,
password, CI script, 14-page website.
Still missing: hosted multi-user version, real iOS/device lab, click-to-record, full-site crawler, keyword/backlink data,
feedback widget, multi-region checks, public status page (see COMPETITORS.md).
