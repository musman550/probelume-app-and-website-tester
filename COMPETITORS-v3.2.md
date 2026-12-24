# Tools read for Probelume v3.2 (December 2026)

185 unique tools in 5 groups. 'Page read' means features come from the vendor's own page or README; 'Existence only' means the tool was confirmed to exist but its features were not verified, so none are listed.

## web_qa

| Tool | Page read | Hosting | Cost or licence | Notable |
|---|---|---|---|---|
| [BrowserStack](https://www.browserstack.com/) | yes | saas | Free trial; open-source program for qualifying projects | Claims 3,500+ browsers/real devices and 150+ integrations |
| [TestMu AI (formerly LambdaTest)](https://www.testmuai.com/) | yes | saas | Free tier (e.g. 100 automation min); paid from $17/mo annual | Sealed .evidence file per run; separate AI agents verify coding-agent output; CLI exit codes for CI gating |
| [Sauce Labs](https://saucelabs.com/) | yes | saas | Not stated on page | Founders created Selenium and Appium; ISO/IEC 42001 certified |
| [Percy (BrowserStack)](https://www.browserstack.com/percy/features) | yes | saas | Free trial/free sign-up; plans on pricing page | Proprietary snapshot stabilization + Visual Review Agent |
| [Chromatic](https://www.chromatic.com/) | yes | saas | Free signup; tiers on pricing page | Made by Storybook maintainers; supplies component context to AI agents |
| [Applitools](https://applitools.com/) | yes | both | Free trial; no permanent free tier described | SaaS, dedicated cloud, or on-prem; 'Deterministic Language Model' paired with Visual AI |
| [Playwright](https://github.com/microsoft/playwright) | yes | self-hosted | Open source (Apache-2.0) | MCP server uses accessibility snapshots instead of screenshots; bindings for Python/.NET/Java |
| [Cypress](https://github.com/cypress-io/cypress) | yes | both | Open source (MIT); Cypress Cloud pricing not listed | Time-travel debugging; UI Coverage in Cloud |
| [Checkly](https://www.checklyhq.com/) | yes | saas | Free signup, no card; tiers on pricing page | Monitoring-as-code with Playwright; private locations mentioned |
| [Testim](https://www.testim.io/) | yes | saas | Free account advertised; no prices on page | Runs on Testim cloud or your Selenium grid; SeaLights-based impacted-test selection |
| [mabl](https://www.mabl.com/) | yes | saas | 14-day free trial | Positioned as independent verification layer for coding-agent code |
| [Ghost Inspector](https://ghostinspector.com/) | yes | saas | 14-day free trial | 18 cloud regions; AI agents get own tokens, covered by enterprise audit log; since 2014 |
| [Reflect (SmartBear)](https://smartbear.com/product/reflect) | yes | saas | Free trial | Tests creatable from Claude Code/Cursor; failed runs give repro steps, video, console/network logs |
| [Momentic](https://momentic.ai/) | yes | saas | Free to start; no tiers on page | Finds bugs without a pre-existing suite; vendor-claimed QA Bench lead |
| [Octomind](https://octomind.dev/) | yes | saas | Pricing not listed; demo to start | Output is standard Playwright code, no lock-in; uses no source code access |
| [Shortest](https://github.com/antiwork/shortest) | yes | self-hosted | Open source (MIT) | Tests are English descriptions; needs your own LLM API key |
| [Stagehand](https://github.com/browserbase/stagehand) | yes | both | Open source (MIT); Browserbase cloud optional | observe returns real selectors so credentials need not pass through the model |
| [Browser Use](https://github.com/browser-use/browser-use) | yes | both | Open source (MIT); cloud paid | Agent is just model + REPL + CDP |
| [Skyvern](https://github.com/Skyvern-AI/skyvern) | yes | both | Open source (AGPL-3.0); anti-bot only in cloud | Can drive your local Chrome via tunnel |
| [Argos CI](https://github.com/argos-ci/argos) | existence only |  |  |  |
| [Lost Pixel](https://github.com/lost-pixel/lost-pixel) | yes | both | Open source (MIT) | Repo archived Apr 2026; team joining Figma and sunsetting product |
| [Happo](https://happo.io/) | yes | saas | 14-day trial then 5,000 snapshots/mo free; $4/1,000 after | Only-new-a11y-violations gating; bootstrapped |
| [BackstopJS](https://github.com/garris/BackstopJS) | yes | self-hosted | Open source (MIT) | README says project needs a new maintainer |
| [Meticulous](https://www.meticulous.ai/) | yes | saas | Not stated; Book a Demo | Zero-maintenance generated tests; claims deterministic Chromium-level scheduling |
| [Blisk](https://blisk.io/) | yes | desktop | Free trial; prices on separate page | Synced multi-device view with per-device error flagging |
| [Sizzy](https://sizzy.co/) | yes | desktop | Paid: $15/mo, $12/mo annual, $499 lifetime; 7-day trial | Per-device isolated sessions (admin/customer/guest at once) |
| [Responsively App](https://github.com/responsively-org/responsively-app) | yes | desktop | Open source (AGPL-3.0), free | Built-in MCP server for AI agents to switch devices and screenshot |
| [Uptime Kuma](https://github.com/louislam/uptime-kuma) | yes | self-hosted | Open source (MIT) | WebSocket SPA instead of REST API; ~95k stars |
| [Gatus](https://github.com/TwiN/gatus) | existence only |  |  |  |
| [Upptime](https://github.com/upptime/upptime) | yes | self-hosted | Open source (MIT) | No server needed; git-native audit trail |
| [Healthchecks.io](https://healthchecks.io/) | yes | saas | Free for up to 20 checks | Dead-man's-switch model (alerts on missing pings); self-host not confirmed on page |
| [Jam](https://jam.dev/) | yes | saas | Free to start; plans on pricing page | Jam MCP/CLI for coding agents; SOC 2 Type II |
| [Userback](https://userback.io/) | yes | saas | Free Forever plan | MCP integration giving AI tools feedback context |
| [Marker.io](https://marker.io/) | yes | saas | 15-day trial; from $39/mo; first 10 monitored pages free | Bundles feedback widget with scheduled a11y/broken-link/content scans; EU data centers; MCP |
| [BugHerd](https://bugherd.com/) | yes | saas | 7-day trial; from $42/mo | Browser extension or JS snippet; MCP; beta Prototypes feedback |
| [Kiwi TCMS](https://github.com/kiwitcms/Kiwi) | yes | self-hosted | Open source (GPL-2.0) | Forked from Red Hat's Nitrate; 2M+ Docker pulls |
| [Qase](https://qase.io/) | yes | saas | Free plan up to 4 users | Hosted/self-run MCP and QA skills for coding agents; TestRail import wizard |
| [Selenium](https://github.com/SeleniumHQ/selenium) | yes | self-hosted | Open source (Apache-2.0) | Includes Grid for self-hosted distributed execution |
| [Lighthouse CI](https://github.com/GoogleChrome/lighthouse-ci) | yes | self-hosted | Open source (Apache-2.0) | CI gate on Lighthouse categories (closest overlap with multi-category audit) |
| [Better Stack Uptime](https://betterstack.com/uptime) | yes | saas | Free plan: 10 monitors, 10 heartbeats, status page | Unlimited voice-call alerts; MCP/API/CLI |

## seo_geo

| Tool | Page read | Hosting | Cost or licence | Notable |
|---|---|---|---|---|
| [Screaming Frog SEO Spider](https://www.screamingfrog.co.uk/seo-spider/) | yes | desktop | Free Lite (500 URLs/crawl); paid £99/yr | Custom source code search (paid) |
| [Sitebulb](https://sitebulb.com/) | yes | both | 14-day trial; paid | MCP integration bringing crawl data into Claude/ChatGPT; audit comparison |
| [Ahrefs Site Audit](https://ahrefs.com/site-audit) | yes | saas | Included in Ahrefs Free (5K pages/month); paid plans | AI-bot access + JS-only content detection; publish SEO fixes live via Patches |
| [Semrush Site Audit](https://www.semrush.com/features/site-audit/) | yes | saas | 7-day trial; paid | Lists pages that block AI bots |
| [Seobility](https://www.seobility.net/en/) | yes | saas | 14-day trial; free no-signup SEO tools; paid | Seobility MCP for AI assistants; uptime monitoring |
| [Sitechecker](https://sitechecker.pro/) | yes | saas | Free instant homepage audit + Chrome extension; paid | Site changes annotated on GSC/GA4 charts; single alert feed incl. AI visibility |
| [Lumar](https://www.lumar.io/) | yes | saas | Paid enterprise; free AI visibility scan | CI/CD gate that halts builds when metrics drop below thresholds |
| [JetOctopus](https://jetoctopus.com/) | yes | saas | Free JS SEO checker and robots.txt tester; paid platform | Tracks Googlebot and AI crawlers via logs; rendered-vs-raw view |
| [Netpeak Spider](https://netpeaksoftware.com/spider) | yes | desktop | 3-day trial; from $20/month | Internal PageRank calculator; built-in scraper with XPath/CSS/Regex |
| [Google Rich Results Test](https://search.google.com/test/rich-results) | yes | saas | Free | Official Google verdict on rich-result eligibility |
| [Schema Markup Validator](https://validator.schema.org/) | yes | saas | Free | Vocabulary-wide validation not limited to Google rich results |
| [Unlighthouse](https://unlighthouse.dev/) | yes | self-hosted | MIT open source | CI score budgets exit code 1; agentic-browsing checks; static HTML dashboard export |
| [SiteOne Crawler](https://github.com/janreges/siteone-crawler) | yes | self-hosted | MIT open source | Optional AI assistant generates llms.txt; Markdown site export; offline clones |
| [PageSpeed Insights](https://developers.google.com/speed/docs/insights/v5/about) | yes | saas | Free | Combines real-user CrUX and Lighthouse lab data in one report |
| [Profound](https://www.tryprofound.com/) | yes | saas | Paid; demo (no prices on page) | FactCheck traces inaccurate AI claims to source publishers and drafts corrections |
| [OtterlyAI](https://otterly.ai/) | yes | saas | 7-day free trial; from $29/month | Tracks 11 engines incl. Naver, DeepSeek; Agent Analytics; ChatGPT Ads tracking |
| [Peec AI](https://peec.ai/) | yes | saas | Free trial; paid | Shows which pages AI bots cannot read; tracks to city level |
| [Scrunch](https://scrunch.com/) | yes | saas | 7-day trial; Core $250/mo | Agent Experience Platform serves clean server-rendered HTML to AI bots at CDN edge |
| [AthenaHQ](https://www.athenahq.ai/) | yes | saas | Free Essential tier; Starter $295/mo | Ask Athena agentic copilot over own visibility data |
| [Ahrefs Brand Radar](https://ahrefs.com/brand-radar) | yes | saas | Paid from $50/mo; free checker preview and Bot Analytics (beta) | 625M+ prompt index tied to keyword demand; shows which AI crawlers visit pages |
| [HubSpot AI Search Grader (AEO Grader)](https://www.hubspot.com/aeo-grader) | yes | saas | Free; HubSpot AEO $50/mo for tracking | Brand-perception score from model training data, not a site crawl |
| [Cloudflare AI Crawl Control](https://developers.cloudflare.com/ai-crawl-control/) | yes | saas | Available on all plans | Enforces robots.txt at the edge and shows which crawlers comply; pay-per-crawl |
| [Firecrawl llms.txt Generator](https://github.com/firecrawl/llmstxt-generator) | yes | both | Open source (license not shown); API deprecated after Jun 30 2025 in favor of create-llmstxt-py | Generates llms-full.txt; repo flagged deprecated |
| [Semrush AI Visibility Toolkit](https://www.semrush.com/ai-seo/overview/) | yes | saas | Paid; no pricing on page | Links AI visibility analysis directly to Site Audit |
| [Rankscale](https://www.rankscale.ai/) | yes | saas | Paid from $99/mo | Query fanout view and AI-readiness page audit |
| [Yoast llms.txt](https://yoast.com/features/llms-txt/) | yes | self-hosted | Free in Yoast | Built into a mainstream WordPress SEO plugin at no cost |
| [Known Agents (Dark Visitors)](https://knownagents.com/) | yes | saas | Free tier (1 project, 100K events); paid from $29/mo | Auto-updating robots.txt; free AI bot robots.txt checker; agent readiness |
| [Botify](https://www.botify.com/) | yes | saas | Paid; demo only | AI agent and bot management layer |
| [Oncrawl](https://www.oncrawl.com/) | yes | saas | Paid; demo only | AI Search Lens built on server-log AI bot activity; Prism runs prompts on every page |
| [Mintlify llms.txt](https://www.mintlify.com/docs/ai/llmstxt) | yes | saas | Feature of Mintlify (pricing not on page) | Advertises llms.txt via HTTP headers; per-agent/human visibility |
| [Airefs](https://www.getairefs.com/) | yes | saas | 7-day trial; $49/mo yearly | Flat pricing for unlimited clients; imports prompts from Profound/Peec/Ahrefs/Semrush |
| [Evertune](https://www.evertune.ai/) | yes | saas | Paid (no prices) | Statistical sampling approach; combines GEO with in-chat ads |
| [Cloudflare Radar AI Insights](https://radar.cloudflare.com/ai-insights) | yes | saas | Free | Crawl-to-refer ratio and agent-standard adoption benchmarks |
| [Search Atlas](https://www.searchatlas.com/) | yes | saas | 7-day trial; from $99/mo | OTTO applies technical/on-page fixes automatically |
| [SE Visible (SE Ranking)](https://seranking.com/ai-visibility-tracker.html) | yes | saas | Free checker (5/day); paid | Records answers from real browser sessions; 42 countries |
| [Conductor](https://www.conductor.com/) | yes | saas | Paid; free AI Visibility Report | Site monitoring of how AI bots crawl |
| [seoClarity](https://www.seoclarity.net/) | yes | saas | Paid; no prices on page | Deploys schema/page changes without dev via automation |
| [AIOSEO llms.txt Generator](https://aioseo.com/llms-txt/) | yes | self-hosted | Lite: llms.txt; Pro: llms-full and markdown | Granular taxonomy include/exclude for llms.txt |
| [Knowatoa](https://www.knowatoa.com/) | yes | saas | Free tier (2 audits/mo); paid from $99/mo | Prospect audit reports whether site blocks AI bots; no per-client fees |
| [Bluefish](https://bluefishai.com/) | yes | saas | Paid enterprise | Traces AI recommendations to specific pages and passages; retailer shopping agents |

## a11y_perf_sec

| Tool | Page read | Hosting | Cost or licence | Notable |
|---|---|---|---|---|
| [axe-core](https://github.com/dequelabs/axe-core) | yes | self-hosted | OSS (MPL-2.0) | Stated goal of zero false positives; claims ~57% of WCAG issues found automatically |
| [WAVE](https://wave.webaim.org/) | yes | both | Free web tool/extensions stated as available; API subscription (pricing not on page) | Stand-alone engine can run in your own infrastructure for secure pages |
| [Pa11y](https://github.com/pa11y/pa11y) | yes | self-hosted | OSS (LGPL-3.0) | Scripted actions before testing; combine two rule engines |
| [Accessibility Insights](https://accessibilityinsights.io/) | yes | desktop | Free to get; open source on GitHub (license not stated on page) | Guided manual assessment plus Windows desktop-app testing |
| [WebPageTest](https://docs.webpagetest.org/) | yes | saas | Not stated on fetched page | Arbitrary JS custom metrics at end of test (license/self-host not verified on page) |
| [sitespeed.io](https://github.com/sitespeedio/sitespeed.io) | yes | self-hosted | OSS (MIT) | Real iPhone testing over USB; keeps all data local |
| [GTmetrix](https://gtmetrix.com/) | yes | saas | Free sign-up; paid PRO tier (details not on page) | 33 locations, 55+ simulated mobile/tablet devices; AI assistant integration |
| [Yellow Lab Tools](https://github.com/YellowLabTools/YellowLabTools) | yes | both | OSS (GPL-2.0) | Combines perf with front-end code quality; self-hostable for localhost/private testing |
| [OWASP ZAP](https://github.com/zaproxy/zaproxy) | yes | self-hosted | OSS (Apache-2.0) | Maintained under Checkmarx; both automated and manual workflows |
| [Nuclei](https://github.com/projectdiscovery/nuclei) | yes | both | OSS (MIT); paid Pro/Enterprise cloud exists | Community template repo; write your own checks in YAML |
| [Nikto](https://github.com/sullo/nikto) | yes | self-hosted | OSS (GPL-3.0; database files separately licensed) | Built-in evasion techniques; Docker images available |
| [Wapiti](https://github.com/wapiti-scanner/wapiti) | yes | self-hosted | OSS (GPL-2.0) | Fuzzer-style; uses Nikto DB and Wappalyzer fingerprints for CVEs |
| [testssl.sh](https://github.com/testssl/testssl.sh) | yes | self-hosted | OSS (GPL-2.0) | Results stay local; works on any port |
| [Mozilla HTTP Observatory](https://developer.mozilla.org/en-US/observatory) | yes | saas | Pricing not stated on page | Launched 2016; claims 47M scans of 6.9M sites |
| [SecurityHeaders.com](https://securityheaders.com/) | yes | saas | Public scanner; API terms not on page | Snyk-sponsored; author Scott Helme; 418M+ scans |
| [Qualys SSL Labs Server Test](https://www.ssllabs.com/ssltest/) | yes | saas | Free online service | Public Recent Best/Worst boards unless you opt out |
| [Blacklight](https://themarkup.org/blacklight) | yes | both | Web tool; Blacklight Query CLI is open source | Choose scan location (Ohio/California/Europe) and device; batch CLI |
| [Webbkoll](https://github.com/andersju/webbkoll) | yes | self-hosted | Repo archived (Nov 2022); license not stated on page | Archived/read-only; page lists no detailed features |
| [Cookiebot Cookie Checker](https://www.cookiebot.com/en/cookie-checker/) | yes | saas | Free scanner; paid CMP separate | Claims patented scan that detects cookies set during interaction |
| [CookieYes Cookie Checker](https://www.cookieyes.com/cookie-checker/) | yes | saas | Free; paid CMP separate | Open-source CookieSearch cookie dictionary |
| [Siteimprove Accessibility](https://www.siteimprove.com/platform/accessibility/) | yes | saas | Commercial; demo only, no pricing | Fixes underlying code vs overlays (vendor claim); covers PDFs/documents |
| [SortSite](https://www.powermapper.com/products/sortsite/) | yes | both | Commercial; free trial | Claims 1,300 rules/page; desktop (Win/macOS) plus OnDemand cloud app |
| [Stark](https://www.getstark.co/) | yes | saas | Free sign-up/trial; pricing on separate page | Design-stage accessibility checks in Figma/Sketch |
| [IBM Equal Access Accessibility Checker](https://github.com/IBMa/equal-access) | yes | self-hosted | OSS (Apache-2.0) | Baseline comparison of results for CI |
| [Calibre](https://calibreapp.com/) | yes | saas | Commercial; 15-day trial, plans from US$75/mo | Cookie-free, no-IP RUM; MCP for AI coding agents |
| [SpeedCurve](https://www.speedcurve.com/) | yes | saas | Commercial; pricing on separate page | INP element diagnostics; expert consulting |
| [DebugBear](https://www.debugbear.com/) | yes | saas | Commercial; free trial | Generates prompts for AI coding agents; side-by-side comparison videos |
| [Website Carbon Calculator](https://www.websitecarbon.com/) | yes | saas | Free | Carbon estimate per page view |
| [Lighthouse](https://github.com/GoogleChrome/lighthouse) | yes | self-hosted | OSS (Apache-2.0) | Runs locally; results not sent to a remote server |
| [webhint](https://github.com/webhintio/hint) | yes | self-hosted | OSS (Apache-2.0) | Same engine in CLI, browser and editor |
| [SSLyze](https://github.com/nabla-c0d3/sslyze) | yes | self-hosted | OSS (AGPL-3.0) | Checks post-quantum key exchange and Heartbleed/ROBOT |
| [sqlmap](https://github.com/sqlmapproject/sqlmap) | yes | self-hosted | OSS (GPLv2 per badge) | Exploitation, not just detection |
| [Retire.js](https://github.com/RetireJS/retire.js) | yes | self-hosted | OSS (Apache-2.0) | Finds vendored libs not in package manifests |
| [httpx](https://github.com/projectdiscovery/httpx) | yes | self-hosted | OSS (MIT) | Optional ML page-type classifier |
| [ffuf](https://github.com/ffuf/ffuf) | yes | self-hosted | OSS (MIT) | Interactive mode to change filters mid-run |
| [axe DevTools](https://www.deque.com/axe/devtools/) | yes | both | Commercial with free extension and OSS axe-core | Mobile testing and guided manual tests |
| [GreenFrame CLI](https://github.com/marmelab/greenframe-cli) | yes | self-hosted | Free to use (Elastic License v2.0) | Full-stack carbon estimate (browser, screen, network, server) |

## platforms

| Tool | Page read | Hosting | Cost or licence | Notable |
|---|---|---|---|---|
| [WebCEO](https://www.webceo.com/) | yes | saas | Paid from $99/mo; 14-day free trial | Lead-gen widget lets site visitors request SEO reports |
| [AgencyAnalytics](https://agencyanalytics.com/) | yes | saas | 14-day free trial; paid | Branded 24/7 client portal with AI insights over multi-source data |
| [WooRank](https://www.woorank.com/) | yes | saas | Free trial; no permanent free tier stated | Lead-generation tool for sales; accessibility scan powered by accessiBe |
| [HubSpot Website Grader](https://website.grader.com/) | existence only |  |  |  |
| [Pingdom](https://www.pingdom.com/) | yes | saas | 30-day free trial; no permanent free tier stated | Synthetic and RUM data in one dashboard |
| [UptimeRobot](https://uptimerobot.com/) | yes | saas | Free tier: 50 monitors at 5-minute checks | Re-checks failures from a second provider before alerting |
| [Datadog Synthetic Monitoring](https://www.datadoghq.com/product/synthetic-monitoring/) | yes | saas | Paid, usage-based per test run | Automatic SLO per test suite and AI failure classification; mobile tests on real devices |
| [Sentry](https://sentry.io/welcome/) | yes | both | Free Developer plan; paid from $29/mo; source on GitHub | Seer opens root-cause fix pull requests; OTLP ingest without a collector |
| [OpenReplay](https://github.com/openreplay/openreplay) | yes | both | Self-host free (mostly AGPLv3; ee/ commercial) | Data masked in browser before leaving it |
| [PostHog](https://github.com/PostHog/posthog) | yes | both | Free monthly allowances (1M events, 5k recordings); MIT except ee/ | Self-driving feature turns product signals into reports and PRs |
| [LogRocket](https://logrocket.com/) | yes | saas | 14-day free trial; prices not on page | Galileo AI proactively finds and ranks issues |
| [Hotjar (Contentsquare)](https://contentsquare.com/hotjar/) | yes | saas | Free tier: 200k sessions/mo with heatmaps and replay | Attention Maps show engagement beyond clicks |
| [Microsoft Clarity](https://clarity.microsoft.com/) | yes | saas | Free, no traffic limits | Fully free with mobile SDKs (Android, iOS, Flutter, React Native) and MCP server |
| [Visualping](https://visualping.io/) | yes | saas | Free personal plan; paid Teams/Enterprise | AI decides whether a detected change is important; embeddable Visualping Button |
| [changedetection.io](https://github.com/dgtlmoon/changedetection.io) | yes | both | Apache-2.0 self-host; hosted SaaS $8.99/mo | Optional AI change summaries incl. local Ollama |
| [Allure Report](https://github.com/allure-framework/allure2) | yes | self-hosted | Apache-2.0 | Unified report format across dozens of test frameworks |
| [ReportPortal](https://github.com/reportportal/reportportal) | yes | self-hosted | Apache-2.0 | Analyzer auto-classifies likely cause of test failures |
| [TestRail](https://www.testrail.com/) | yes | saas | Paid; prices not on page | AI risk-ranking of tests with human approval; data residency options |
| [SonarQube](https://github.com/SonarSource/sonarqube) | yes | both | Community Build free (LGPL-3.0); commercial editions | Pass/fail Quality Gates scoped to new code |
| [Codacy](https://www.codacy.com/) | yes | saas | 14-day free trial; prices not on page | Enforces policy on AI-generated code before it reaches Git |
| [Explorbot](https://github.com/testomatio/explorbot) | yes | self-hosted | Free to self-host under Elastic License 2.0 | Learns 'experience' per site; everything stays local; page doesn't mention local models |
| [KaneAI](https://www.testmuai.com/kane-ai/) | yes | saas | Paid; separate free Embody plan with 500 credits | Human-in-the-loop plan review and exports to Selenium/Playwright/Appium code; on-prem option referenced |
| [Arbigent](https://github.com/takahirom/arbigent) | yes | self-hosted | Apache-2.0 | Replay-with-fallback cuts AI cost; supports Ollama via OpenAI-compatible API |
| [Maestro](https://github.com/mobile-dev-inc/Maestro) | yes | both | Apache-2.0; Cloud paid | Interpreted flows with no compile step |
| [QA Wolf](https://www.qawolf.com/) | yes | saas | Paid; contact sales | Built on open-source Playwright/Appium; fully managed Coverage-as-a-Service option |
| [Ahrefs Webmaster Tools (Ahrefs Free)](https://ahrefs.com/webmaster-tools) | yes | saas | Free (5K crawl credits/mo, 1M analytics events) | Free Site Audit plus cookieless analytics to fill Search Console gaps |
| [Pa11y Dashboard](https://github.com/pa11y/pa11y-dashboard) | yes | self-hosted | GPL-3.0 | Self-hosted scheduled accessibility monitoring dashboard |
| [Testsigma](https://testsigma.com/) | yes | both | Free trial; paid; enterprise on-prem/hybrid | Release gate that says whether it is safe to ship, not just green |

## mobile

| Tool | Page read | Hosting | Cost or licence | Notable |
|---|---|---|---|---|
| [Exodus Privacy](https://exodus-privacy.eu.org) | yes | both (public instance + Docker self-host) | Free; code AGPLv3, data ODbL | Open tracker signature DB (ETIP) reusable via API |
| [Exodus self-host platform (εxodus)](https://github.com/Exodus-Privacy/exodus) | yes | self-hosted | Open source AGPLv3 | Reusable open tracker-signature engine |
| [Android Studio APK Analyzer / 16 KB tooling](https://developer.android.com/guide/practices/page-sizes) | yes | local tools | Free | Only official 16 KB alignment checker; no hosted/browser version found |
| [ImmuniWeb Mobile App Scanner](https://www.immuniweb.com/mobile/about/) | yes | SaaS | Free community edition w/ limits; paid Neuron | Free hosted static+dynamic scan with ~10 min turnaround |
| [jadx](https://github.com/skylot/jadx) | yes | local (desktop/CLI) | Open source Apache-2.0 | Handles AAB/XAPK; has web ports but not official |
| [Androguard](https://github.com/androguard/androguard) | yes | local library | Open source Apache-2.0 | Ships an MCP server for AI agents |
| [Waydroid](https://github.com/waydroid/waydroid) | yes | self-hosted (Linux) | Open source GPL-3.0 | Near-native speed emulation without QEMU |
| [Guardsquare AppSweep](https://platform.guardsquare.com/) | existence only |  |  |  |
| [Pithus](https://beta.pithus.org) | existence only |  |  |  |
| [Apktool](https://github.com/iBotPeaches/Apktool) | existence only |  |  |  |
| [Frida](https://frida.re) | existence only |  |  |  |
| [Objection](https://github.com/sensepost/objection) | existence only |  |  |  |
| [drozer](https://github.com/WithSecureLabs/drozer) | existence only |  |  |  |
| [Quark Engine](https://github.com/quark-engine/quark-engine) | existence only |  |  |  |
| [APKiD](https://github.com/rednaga/APKiD) | existence only |  |  |  |
| [Redroid](https://github.com/remote-android/redroid-doc) | existence only |  |  |  |
| [MobSF-alternative: Oversecured](https://oversecured.com) | existence only |  |  |  |
| [NowSecure](https://www.nowsecure.com) | existence only |  |  |  |
| [Zimperium zScan](https://zimperium.com/maps/zscan/zscan-trial) | existence only |  |  |  |
| [Data Theorem Mobile Secure](https://www.datatheorem.com) | existence only |  |  |  |
| [Appdome](https://www.appdome.com) | existence only |  |  |  |
| [Quixxi](https://www.quixxi.com) | existence only |  |  |  |
| [Diawi](https://www.diawi.com) | existence only |  |  |  |
| [TestFlight](https://developer.apple.com/testflight/) | existence only |  |  |  |
| [Firebase App Distribution](https://firebase.google.com/docs/app-distribution) | existence only |  |  |  |
| [TestApp.io](https://testapp.io) | existence only |  |  |  |
| [Firebase Crashlytics](https://firebase.google.com/products/crashlytics) | existence only |  |  |  |
| [Sentry (Mobile)](https://sentry.io) | existence only |  |  |  |
| [Bugsnag](https://www.bugsnag.com) | existence only |  |  |  |
| [Instabug](https://www.instabug.com) | existence only |  |  |  |
| [TestFairy](https://www.testfairy.com) | existence only |  |  |  |
| [Corellium](https://www.corellium.com) | existence only |  |  |  |
| [Detox](https://github.com/wix/Detox) | existence only |  |  |  |
| [Flank](https://github.com/Flank/flank) | existence only |  |  |  |
| [Android Lint](https://developer.android.com/studio/write/lint) | existence only |  |  |  |
| [bundletool](https://developer.android.com/tools/bundletool) | existence only |  |  |  |
| [Mitmproxy](https://mitmproxy.org) | existence only |  |  |  |
| [Flashlight (Bam)](https://github.com/bamlab/flashlight) | existence only |  |  |  |
| [Android Macrobenchmark / Perfetto](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview) | existence only |  |  |  |
| [Google Play Console pre-launch report](https://play.google.com/console) | existence only |  |  |  |
