> v3.2 adds a second research round with 185 more tools: see [COMPETITORS-v3.2.md](COMPETITORS-v3.2.md).

# Probelume vs 50 tools (Dec 2026)

| # | Tool | Type | Access | Best at |
|---|---|---|---|---|
| 1 | BrowserStack | Device + browser cloud | Paid, trial | Very large real-device lab |
| 2 | TestMu AI (LambdaTest) | Device + browser cloud | Freemium | Cross-browser cloud, AI agents |
| 3 | Sauce Labs | Device + browser cloud | Paid, trial | Enterprise automation |
| 4 | TestingBot | Device + browser cloud | Paid, trial | Selenium/Appium cloud |
| 5 | pCloudy | Device cloud | Paid, trial | Real devices, AI features |
| 6 | Kobiton | Device cloud | Paid, trial | Real-device mobile testing |
| 7 | HeadSpin | Device cloud | Paid | Performance on real networks |
| 8 | Perfecto | Device cloud | Paid, trial | Enterprise web + mobile |
| 9 | BitBar | Device cloud | Paid, trial | Automated mobile runs |
| 10 | AWS Device Farm | Device cloud | Pay per use | Runs inside AWS |
| 11 | Firebase Test Lab | Device cloud | Free quota + paid | Android/iOS tests, Robo crawler |
| 12 | Genymotion | Emulator | Freemium / paid | Fast Android virtual devices |
| 13 | Appetize | Emulator streaming | Freemium | Apps embedded in a web page |
| 14 | DeviceFarmer STF | Self-hosted farm | Open source | Remote control of your own phones |
| 15 | Android Studio Emulator | Emulator | Free | Official Android emulator |
| 16 | Appium | Automation framework | Open source | Scripted mobile tests |
| 17 | Maestro | Automation framework | Open source + paid cloud | Simple mobile UI flows |
| 18 | Playwright | Automation framework | Open source | Scripted tests, 3 engines |
| 19 | Cypress | Automation framework | Open source + paid cloud | Front-end E2E tests |
| 20 | Selenium | Automation framework | Open source | Standard browser automation |
| 21 | Katalon | QA platform | Freemium | Low-code web/API/mobile |
| 22 | mabl | AI QA | Paid, trial | Self-healing E2E tests |
| 23 | Testim | AI QA | Paid | AI-assisted test authoring |
| 24 | QA Wolf | AI QA service | Paid | Tests written and maintained for you |
| 25 | Applitools | Visual testing | Freemium / paid | AI visual regression |
| 26 | Percy | Visual testing | Freemium | Screenshot diffs in CI |
| 27 | Polypane | Responsive browser | Paid, trial | Multi-viewport dev browser |
| 28 | Responsively App | Responsive browser | Open source | Multi-device desktop app |
| 29 | Lighthouse / PageSpeed | Audit | Free | Performance and basic SEO |
| 30 | MobSF | APK security | Open source | Deep mobile security analysis |
| 31 | Checkly | Synthetic monitoring | Freemium | Monitoring as code with Playwright |
| 32 | Ghost Inspector | No-code testing | Paid, trial | Recorded browser tests |
| 33 | Better Stack | Monitoring | Freemium | Uptime, incidents, status pages |
| 34 | UptimeRobot | Monitoring | Freemium | Simple uptime checks |
| 35 | Datadog Synthetics | Monitoring | Paid, trial | Checks tied to full observability |
| 36 | Pingdom | Monitoring | Paid, trial | Uptime and page speed |
| 37 | GTmetrix | Performance | Freemium | Speed reports |
| 38 | WebPageTest | Performance | Freemium | Deep waterfall analysis |
| 39 | DebugBear | Performance | Paid, trial | Core Web Vitals tracking |
| 40 | WAVE | Accessibility | Free + paid | Visual accessibility review |
| 41 | Screaming Frog | SEO crawler | Freemium | Full-site technical SEO crawls |
| 42 | Sitebulb | SEO crawler | Paid, trial | Visual SEO audits |
| 43 | Semrush Site Audit | SEO suite | Freemium / paid | SEO audit plus keyword data |
| 44 | Ahrefs Site Audit | SEO suite | Freemium / paid | SEO audit plus backlink data |
| 45 | BugHerd | Website feedback | Paid, trial | Client feedback pinned on pages |
| 46 | Marker.io | Website feedback | Paid, trial | Bug reports into Jira and similar |
| 47 | Chromatic | Visual testing | Freemium | Storybook component review |
| 48 | BackstopJS | Visual testing | Open source | Scripted screenshot diffs |
| 49 | Browserling | Live browsers | Freemium | Quick live browser sessions |
| 50 | testRigor | AI QA | Freemium / paid | Tests written in plain English |

## Feature matrix

| Feature | Probelume | Device clouds | Responsive browsers | Lighthouse | MobSF |
|---|---|---|---|---|---|
| Self-hosted, no minute cap | Yes | No | Local app | Yes | Yes |
| APK upload + manifest report | Yes | Upload yes | No | No | Yes |
| APK security checks | Basic | Varies | No | No | Deep |
| Run on your own phone / emulator | Yes | Their devices | No | No | Dynamic mode |
| Real-device lab with 1000s of phones | No | Yes | No | No | No |
| iOS app testing | No | Yes | No | No | Static + limited |
| Chromium + Firefox + WebKit runs | Yes | Yes | Partial | No | No |
| Multi-device side-by-side preview | Yes (100+ sizes) | Some | Yes | No | No |
| Accessibility scan | axe-core | Add-on / varies | Yes | Yes | No |
| SEO + GEO + AEO checks in one report | Yes | No | No | SEO basics | No |
| AI explanation with your own model | Yes, incl. local | Their AI, varies | No | No | No |
| Visual regression | Two-URL diff | Often an add-on | No | No | No |
| No-code test flows | Yes (step builder) | Some | No | No | No |
| Scheduled checks + alerts | Yes (webhook) | Some | No | No | No |
| Printable client report | Yes | Varies | No | Report export | Yes |

## Jo v1 me missing tha, v2 me add hua
- Bug finder, mistakes finder, UI/UX finder
- Accessibility scan
- SEO + GEO + AEO audit
- Performance metrics (LCP, CLS, TTFB)
- APK security scan
- Har device ka side-by-side preview
- AI explanation
- Trust pages: about, privacy, terms, FAQ, compare, docs

## Jo v3 me add hua
- Visual regression (2 URLs ka pixel diff)
- No-code test flows
- Scheduled monitors + Slack/Discord alerts
- Printable client report
- Password protection
- CI check script (ci/check.py)
- Security page

## Jo abhi bhi missing hai
| Gap | Kis ke paas hai | Kya chahiye |
|---|---|---|
| Hosted SaaS, user accounts, billing | BrowserStack, Checkly, etc. | Server + multi-user auth + private-network blocking |
| Real iPhone / device lab | BrowserStack, Sauce Labs | Hardware |
| Click-to-record tests | Ghost Inspector | Browser extension |
| Full-site crawl (1000s of pages) | Screaming Frog, Sitebulb | Crawler + queue scaling |
| Keyword + backlink data | Semrush, Ahrefs | Paid data source |
| Client pins feedback on live page | BugHerd, Marker.io | Embeddable widget + accounts |
| Multi-region checks | Datadog, Pingdom | Servers in several countries |
| Public status page | Better Stack | Hosted domain
