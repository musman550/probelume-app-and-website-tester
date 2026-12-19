#!/usr/bin/env python3
"""Builds the static website.  Usage: python3 site/build.py [https://your-domain.com]
With a domain it also writes canonical tags, sitemap.xml and the sitemap line in robots.txt."""
import html, json, shutil, sys
from pathlib import Path
OUT = Path(__file__).resolve().parent
BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else ""
NAME, BY, YT = "AppTester", "Automate With Musfira AI", "https://www.youtube.com/@AutomateWithMusfiraai"

# name, type, how you get it, best at
C = [
("BrowserStack","Device + browser cloud","Paid, trial","Very large real-device lab"),
("TestMu AI (LambdaTest)","Device + browser cloud","Freemium","Cross-browser cloud, AI agents"),
("Sauce Labs","Device + browser cloud","Paid, trial","Enterprise automation"),
("TestingBot","Device + browser cloud","Paid, trial","Selenium/Appium cloud"),
("pCloudy","Device cloud","Paid, trial","Real devices, AI features"),
("Kobiton","Device cloud","Paid, trial","Real-device mobile testing"),
("HeadSpin","Device cloud","Paid","Performance on real networks"),
("Perfecto","Device cloud","Paid, trial","Enterprise web + mobile"),
("BitBar","Device cloud","Paid, trial","Automated mobile runs"),
("AWS Device Farm","Device cloud","Pay per use","Runs inside AWS"),
("Firebase Test Lab","Device cloud","Free quota + paid","Android/iOS tests, Robo crawler"),
("Genymotion","Emulator","Freemium / paid","Fast Android virtual devices"),
("Appetize","Emulator streaming","Freemium","Apps embedded in a web page"),
("DeviceFarmer STF","Self-hosted farm","Open source","Remote control of your own phones"),
("Android Studio Emulator","Emulator","Free","Official Android emulator"),
("Appium","Automation framework","Open source","Scripted mobile tests"),
("Maestro","Automation framework","Open source + paid cloud","Simple mobile UI flows"),
("Playwright","Automation framework","Open source","Scripted tests, 3 engines"),
("Cypress","Automation framework","Open source + paid cloud","Front-end E2E tests"),
("Selenium","Automation framework","Open source","Standard browser automation"),
("Katalon","QA platform","Freemium","Low-code web/API/mobile"),
("mabl","AI QA","Paid, trial","Self-healing E2E tests"),
("Testim","AI QA","Paid","AI-assisted test authoring"),
("QA Wolf","AI QA service","Paid","Tests written and maintained for you"),
("Applitools","Visual testing","Freemium / paid","AI visual regression"),
("Percy","Visual testing","Freemium","Screenshot diffs in CI"),
("Polypane","Responsive browser","Paid, trial","Multi-viewport dev browser"),
("Responsively App","Responsive browser","Open source","Multi-device desktop app"),
("Lighthouse / PageSpeed","Audit","Free","Performance and basic SEO"),
("MobSF","APK security","Open source","Deep mobile security analysis"),
("Checkly","Synthetic monitoring","Freemium","Monitoring as code with Playwright"),
("Ghost Inspector","No-code testing","Paid, trial","Recorded browser tests"),
("Better Stack","Monitoring","Freemium","Uptime, incidents, status pages"),
("UptimeRobot","Monitoring","Freemium","Simple uptime checks"),
("Datadog Synthetics","Monitoring","Paid, trial","Checks tied to full observability"),
("Pingdom","Monitoring","Paid, trial","Uptime and page speed"),
("GTmetrix","Performance","Freemium","Speed reports"),
("WebPageTest","Performance","Freemium","Deep waterfall analysis"),
("DebugBear","Performance","Paid, trial","Core Web Vitals tracking"),
("WAVE","Accessibility","Free + paid","Visual accessibility review"),
("Screaming Frog","SEO crawler","Freemium","Full-site technical SEO crawls"),
("Sitebulb","SEO crawler","Paid, trial","Visual SEO audits"),
("Semrush Site Audit","SEO suite","Freemium / paid","SEO audit plus keyword data"),
("Ahrefs Site Audit","SEO suite","Freemium / paid","SEO audit plus backlink data"),
("BugHerd","Website feedback","Paid, trial","Client feedback pinned on pages"),
("Marker.io","Website feedback","Paid, trial","Bug reports into Jira and similar"),
("Chromatic","Visual testing","Freemium","Storybook component review"),
("BackstopJS","Visual testing","Open source","Scripted screenshot diffs"),
("Browserling","Live browsers","Freemium","Quick live browser sessions"),
("testRigor","AI QA","Freemium / paid","Tests written in plain English"),
]
Y, N = "Yes", "No"
MATRIX = [ # feature, AppTester, device clouds, responsive browsers, Lighthouse, MobSF
("Self-hosted, no minute cap",Y,N,"Local app","Yes","Yes"),
("APK upload + manifest report",Y,"Upload yes",N,N,Y),
("APK security checks","Basic","Varies",N,N,"Deep"),
("Run on your own phone / emulator",Y,"Their devices",N,N,"Dynamic mode"),
("Real-device lab with 1000s of phones",N,Y,N,N,N),
("iOS app testing",N,Y,N,N,"Static + limited"),
("Chromium + Firefox + WebKit runs",Y,Y,"Partial",N,N),
("Multi-device side-by-side preview","Yes (100+ sizes)","Some",Y,N,N),
("Accessibility scan","axe-core","Add-on / varies","Yes","Yes",N),
("SEO + GEO + AEO checks in one report",Y,N,N,"SEO basics",N),
("AI explanation with your own model","Yes, incl. local","Their AI, varies",N,N,N),
("Visual regression","Two-URL diff","Often an add-on",N,N,N),
("No-code test flows","Yes (step builder)","Some",N,N,N),
("Scheduled checks + alerts","Yes (webhook)","Some",N,N,N),
("Printable client report","Yes","Varies",N,"Report export","Yes"),
]
FAQ = [
("Is AppTester free?","Yes. You run it on your own computer or server, so there are no plans, credits or minute limits. You pay only for your own hardware, and for an AI API if you choose a paid one."),
("Do I need to create an account?","No. There is no signup."),
("Are my APK files uploaded to you?","No. Files stay on the machine where you run AppTester. If you turn on AI explanations with a hosted provider, the test report is sent to that provider."),
("Can it test iPhone apps?","No. iOS apps need macOS. Websites can be tested in WebKit, the engine behind Safari, with iPhone and iPad profiles."),
("Are the devices real?","Browser tests use Playwright device profiles (screen size, pixel ratio, user agent, touch). Android apps run on the emulator or on a real phone you connect yourself."),
("Do I need AI for the bug finder?","No. All checks are rule-based and work without AI. AI is optional and only explains the findings."),
("Can it test a site on localhost?","Yes. When running with Docker, use host.docker.internal in place of localhost."),
("Which app files are supported?",".apk, .apks, .xapk and .apkm uploads, plus Play Store links or package names (fetched from the APKPure mirror), F-Droid and direct APK links."),
]
def table(head, rows):
    return '<div class="scroll"><table><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>"
def cards(items): return '<div class="cards">' + "".join(f"<div class=card><h3>{a}</h3><p>{b}</p></div>" for a, b in items) + "</div>"
def qa(items): return "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in items)

P = {}
def page(slug, nav, title, desc, h1, lead, body): P[slug] = dict(nav=nav, title=title, desc=desc, h1=h1, lead=lead, body=body)

page("index","Home","AppTester: free self-hosted app and website tester","Test APKs and websites, preview on 100+ devices and find bugs, UI/UX, SEO, GEO and AEO issues. Free and self-hosted.",
"Test your app and website before your users do","AppTester checks Android apps and websites from one dashboard that runs on your own machine. No signup, no credits, no minute limits.",
'<p class="cta"><a class="btn" href="demo.html">Try the preview</a> <a class="btn ghost" href="docs.html">Install guide</a></p>'
+"<h2>What can AppTester do?</h2>"+cards([("APK testing","Read package, permissions, SDK levels and security mistakes. Install and control the app on an emulator or your phone."),("Bug finder","JavaScript errors, broken links, broken images, failed requests."),("UI/UX finder","Horizontal overflow, small tap targets, tiny text, accessibility problems."),("SEO, GEO, AEO","See what search engines, AI crawlers and answer engines will struggle with."),("Every screen","Preview a page on 100+ phones, tablets and desktops, or any custom size."),("AI fixes","Connect a local or hosted model and get each finding explained with a fix.")])
+"<h2>How does it work?</h2><ol><li>Start it with one command: <code>bash run.sh start</code></li><li>Paste a URL or drop an APK.</li><li>Read the scored report and fix the items in priority order.</li></ol>"
+"<h2>Why trust it?</h2><ul><li>Your files stay on your machine.</li><li>The source code is yours to read and change.</li><li>Every finding shows the evidence behind it.</li><li>The limits are written down: see the <a href='faq.html'>FAQ</a> and the <a href='compare.html'>honest comparison</a>.</li></ul>")
page("features","Features","Features | AppTester","Full feature list: APK analysis, emulator control, cross-browser tests, bug finder and audits.","Features","Everything included in the current version.",
"<h2>Android apps</h2><ul><li>APK, APKS, XAPK, APKM upload</li><li>Play Store link, F-Droid and direct link fetch</li><li>Permissions, SDK levels, activities, SHA-256</li><li>Security scan: debuggable builds, cleartext traffic, exported components, leaked keys</li><li>Install, launch, tap, swipe, type, logcat, crash log, Monkey stress test</li></ul><h2>Websites</h2><ul><li>Chromium, Firefox and WebKit runs with screenshots</li><li>Dark mode and locale testing</li><li>Device profiles from Playwright</li><li>Side-by-side responsive preview</li></ul><h2>Reports</h2><ul><li>Scores for 9 categories</li><li>History and JSON export</li><li>Printable client report for any finished test</li><li>Optional AI explanation in Roman Urdu</li></ul><h2>Regression and monitoring</h2><ul><li>Visual regression: compare two URLs and see changed pixels</li><li>No-code flows: click, type, check text or URL step by step</li><li>Scheduled monitors with Slack or Discord alerts when a check fails and when it recovers</li><li>CI script that fails a build below a score or on an HTTP error</li></ul><h2>Access</h2><ul><li>Optional password for the dashboard and API</li></ul>")
page("devices","Devices","Supported devices and screen sizes | AppTester","Phones, tablets and desktops available for website preview and testing in AppTester.","Supported devices","Device profiles available for previews and browser tests. You can also enter any custom width and height.",
table(["Device","Width","Height"],[(a,str(b),str(c)) for a,b,c in json.loads((OUT.parent/"web/src/devices.json").read_text())]))
page("bug-finder","Bug finder","Website bug finder and UI/UX checker | AppTester","Find JavaScript errors, broken links, UI problems and accessibility issues on any page.","Bug finder and UI/UX checker","One run opens your page in a real browser engine and checks nine areas.",
table(["Category","What is checked"],[("Bugs","Console errors, failed requests, 4xx/5xx, broken images, broken internal links"),("UI/UX","Horizontal scroll, tap targets under 24px, text under 12px, missing viewport"),("Mistakes","Lorem ipsum, TODO text, undefined or NaN on screen, dead links, duplicate IDs"),("Accessibility","axe-core rules"),("SEO","Title, description, H1, canonical, Open Graph, robots.txt, sitemap, noindex"),("GEO","AI crawler rules, JavaScript-only content, structured data"),("AEO","Question headings, lists and tables, thin content"),("Performance","LCP, CLS, TTFB, page weight"),("Security","HTTPS, mixed content, key security headers")])
+"<h2>What can it not find?</h2><p>Automated checks do not know your business rules. A wrong price or a confusing checkout step still needs a person to notice it. One run checks one page, on one device profile.</p>")
page("seo-geo-aeo","SEO / GEO / AEO","SEO, GEO and AEO explained | AppTester","What SEO, GEO and AEO mean, how they differ and what AppTester checks for each.","SEO, GEO and AEO, explained simply","Three names for being found: by search engines, by AI assistants and by answer boxes.",
qa([("What is SEO?","Search engine optimisation: making pages easy for Google and Bing to crawl, understand and rank."),("What is GEO?","Generative engine optimisation: making content available and clear enough for AI assistants to use and cite."),("What is AEO?","Answer engine optimisation: structuring content so a direct question gets a direct, extractable answer."),("Do I need special tricks for AI search?","Google's guidance is that normal SEO fundamentals apply to its AI features, and that it does not require llms.txt or special markup. Crawlable pages with original, useful content come first."),("Can a tool guarantee a number one ranking?","No. Rankings also depend on content, links, competition and time.")]))
page("compare","Compare","AppTester vs 50 testing tools","An honest comparison of AppTester with 50 app and website testing tools, including where they are better.","How AppTester compares","Where it is a good choice, and where another tool is the better one.",
"<h2>Feature comparison</h2>"+table(["Feature","AppTester","Device clouds","Responsive browsers","Lighthouse","MobSF"],MATRIX)
+"<h2>50 tools in this space</h2>"+table(["Tool","Type","Access","Best at"],C)+"<p class=dim>Summary as of December 2026. Plans change, so check each vendor before buying. Product names belong to their owners.</p>"
+"<h2>When should you pick another tool?</h2><ul><li>You need real iPhones: use a device cloud.</li><li>You need hundreds of parallel runs in CI: use a device cloud or your own grid.</li><li>You need a full mobile penetration test: use MobSF and a security professional.</li></ul>")
page("docs","Docs","Install and use AppTester","Install AppTester with Docker, connect a phone, enable the emulator and AI explanations.","Documentation","From download to first report.",
"<h2>How do I install it?</h2><ol><li>Install Docker with Compose v2.</li><li>Unzip the project and open the folder.</li><li>Run <code>bash run.sh start</code></li><li>Open <code>http://localhost:8000</code></li></ol><h2>How do I test on an emulator?</h2><p>On Linux with KVM enabled run <code>bash run.sh android</code>. Booting takes a few minutes.</p><h2>How do I connect my phone?</h2><p>Enable Wireless debugging in Developer options, pair the phone with adb if Android asks for it, then enter its IP:port in the Devices tab.</p><h2>How do I enable AI?</h2><p>Copy <code>.env.example</code> to <code>.env</code>, set <code>AI_BASE_URL</code> and <code>AI_MODEL</code>, then run <code>bash run.sh start</code> again. Any OpenAI-compatible endpoint works, including Ollama.</p><h2>How do I set a password?</h2><p>Put <code>APP_PASSWORD=your-password</code> in <code>.env</code> and run <code>bash run.sh start</code>. Any username works. To reach it from another computer also set <code>ALLOWED_HOSTS</code> to the host name you use.</p><h2>How do I get alerts?</h2><p>Create a Slack or Discord incoming webhook, set <code>ALERT_WEBHOOK_URL</code> in <code>.env</code>, restart, then add a monitor in the Monitors tab.</p><h2>How do I fail a build on a bad score?</h2><p>Run <code>python3 ci/check.py https://staging.example.com --min 80</code>. Set <code>APPTESTER_URL</code> if the server is not on localhost. The exit code is 1 when the score is too low or the page returns an HTTP error.</p><h2>How do I publish this website?</h2><p>Run <code>python3 site/build.py https://your-domain.com</code> and upload the <code>site</code> folder to any static host.</p>")
page("faq","FAQ","AppTester FAQ","Answers about price, privacy, iOS support, devices and AI in AppTester.","Frequently asked questions","Short, direct answers.",qa(FAQ))
page("about","About","About AppTester","Who builds AppTester and why.","About AppTester",f"AppTester is an independent project by {BY}.",
f"<h2>Why was it built?</h2><p>Most app and browser testing clouds charge per minute or per seat. Students, freelancers and solo developers in Pakistan, India and elsewhere often just need to check their work properly. AppTester puts the everyday checks into one tool they can run themselves.</p><h2>Who is behind it?</h2><p>A solo developer and content creator who publishes automation work on <a href='{YT}' rel='noopener'>YouTube</a>.</p>")
page("contact","Contact","Contact | AppTester","How to get help with AppTester or report a problem.","Contact","Found a bug or want a feature?",
f"<p>Reach the author through <a href='{YT}' rel='noopener'>{BY} on YouTube</a>.</p><h2>What should a bug report include?</h2><ul><li>What you did, step by step</li><li>What you expected and what happened</li><li>Output of <code>bash run.sh logs</code></li></ul><p>Remove passwords and API keys from logs before you share them.</p>")
page("privacy","Privacy","Privacy policy | AppTester","What data AppTester stores and where it goes.","Privacy policy","Last updated 17 December 2026.",
"<h2>What is stored?</h2><p>APK files, screenshots and reports are stored on the machine running AppTester. You can delete each test from History or everything with <code>bash run.sh reset</code>.</p><h2>What leaves your machine?</h2><ul><li>Requests to the websites you test.</li><li>Requests to APKPure, F-Droid or a link you enter, when you fetch an app.</li><li>The test report, to your configured AI provider, only when you press the AI button.</li></ul><h2>Analytics</h2><p>The app contains no analytics or tracking code. If you host this website, your host may keep access logs.</p>")
page("terms","Terms","Terms of use | AppTester","Terms for using AppTester.","Terms of use","Last updated 17 December 2026.",
"<h2>Acceptable use</h2><p>Only test apps and websites that you own or have permission to test. You are responsible for following the law and the terms of any service you connect to or download from.</p><h2>No warranty</h2><p>AppTester is provided as is. Reports can miss problems and can contain false positives. Verify important findings yourself.</p>")
page("security","Security","Security and data handling | AppTester","How AppTester handles your files, what it protects against and how to host it safely.","Security","What AppTester does with your data, and what you must do before you put it on a server.",
qa([("Where is my data?","On the machine that runs AppTester: uploads and screenshots in its data volume, reports in its MongoDB."),("Who can open the dashboard?","By default it listens on 127.0.0.1 only. You can also set APP_PASSWORD to require a password."),("What does the bug finder do to my site?","It loads the page and requests its same-site links with GET. It skips links that look like logout, delete, remove, unsubscribe or cancel. Flows do exactly the steps you write, so point them at a test account."),("Is it safe to offer as a public service?","Not as is. AppTester opens any URL it is given, including addresses on its own network. A public service needs per-user accounts, private-network blocking and rate limits first."),("How do I report a vulnerability?","Contact the author privately from the contact page before publishing details.")]))
page("changelog","Changelog","Changelog | AppTester","Release history of AppTester.","Changelog","What changed in each version.",
"<h2>v3.0, 17 December 2026</h2><ul><li>Visual regression testing</li><li>No-code test flows</li><li>Scheduled monitors with Slack or Discord alerts</li><li>Printable client reports</li><li>Password protection and a CI check script</li><li>Fixes: audits no longer hang on frozen pages or follow logout links; split APKs are fully scanned</li></ul><h2>v2.0, 17 December 2026</h2><ul><li>Bug finder with 9 audit categories</li><li>All-devices preview</li><li>APK security scan</li><li>Optional AI explanations</li><li>This website</li></ul><h2>v1.0, 17 December 2026</h2><ul><li>APK analysis, device control, cross-browser tests, history</li></ul>")

CSS = """:root{--bg:#0b1020;--panel:#131b33;--line:#263154;--text:#e8edfb;--dim:#a3afd0;--ok:#3ddc97}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(900px 460px at 80% -10%,#123a33 0,transparent 65%),var(--bg);color:var(--text);font:17px/1.65 system-ui,sans-serif}
a{color:var(--ok)}header,main,footer{max-width:1080px;margin:auto;padding:18px}
header{display:flex;gap:14px;align-items:center;flex-wrap:wrap}header b a{color:var(--text);text-decoration:none;font-size:20px}
nav{display:flex;gap:2px;flex-wrap:wrap}nav a{color:var(--dim);text-decoration:none;padding:8px 9px;font-size:15px;border-radius:8px}nav a[aria-current]{color:var(--text);background:var(--panel)}
h1{font-size:clamp(30px,5vw,50px);line-height:1.15;margin:44px 0 12px;max-width:820px}.lead{font-size:20px;color:var(--dim);max-width:720px}
h2{margin-top:46px;line-height:1.3}h3{margin-bottom:4px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:6px 20px}
.btn{display:inline-block;background:var(--ok);color:#062015;padding:12px 22px;border-radius:10px;font-weight:600;text-decoration:none;margin:6px 4px}.btn.ghost{background:none;color:var(--text);border:1px solid var(--line)}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:15px}th,td{text-align:left;padding:10px;border-bottom:1px solid var(--line)}th{background:var(--panel)}
code{background:var(--panel);padding:2px 6px;border-radius:6px;font-size:.9em}.dim{color:var(--dim);font-size:14px}
footer{border-top:1px solid var(--line);margin-top:60px;color:var(--dim);font-size:14px}"""
def href(s): return f"{s}.html"
for slug, p in P.items():
    ld = [{"@context":"https://schema.org","@type":"SoftwareApplication","name":NAME,"applicationCategory":"DeveloperApplication","operatingSystem":"Linux, macOS, Windows (Docker)","description":p["desc"],"offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},"author":{"@type":"Organization","name":BY,"sameAs":[YT]}}]
    if slug == "faq": ld.append({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]})
    url = f"{BASE}/{'' if slug=='index' else href(slug)}"
    canon = f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">' if BASE else ""
    nav = "".join(f'<a href="{href(s)}"{" aria-current=page" if s==slug else ""}>{x["nav"]}</a>' for s,x in P.items() if s not in ("privacy","terms","changelog","contact","security"))
    foot = " · ".join(f'<a href="{href(s)}">{P[s]["nav"]}</a>' for s in ("contact","security","privacy","terms","changelog"))
    (OUT/href(slug)).write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{p["title"]}</title><meta name="description" content="{p["desc"]}">{canon}
<meta property="og:type" content="website"><meta property="og:title" content="{p["title"]}"><meta property="og:description" content="{p["desc"]}">
<link rel="stylesheet" href="style.css"><script type="application/ld+json">{json.dumps(ld)}</script></head><body>
<header><b><a href="index.html">App<span style="color:var(--ok)">Tester</span></a></b><nav>{nav}</nav></header>
<main><h1>{p["h1"]}</h1><p class="lead">{p["lead"]}</p>{p["body"]}</main>
<footer>{foot}<br>© 2026 {BY}</footer></body></html>''', encoding="utf-8")
(OUT/"style.css").write_text(CSS)
shutil.copy(OUT.parent/"preview.html", OUT/"demo.html")
robots = "User-agent: *\nAllow: /\n"
if BASE:
    robots += f"Sitemap: {BASE}/sitemap.xml\n"
    (OUT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}/{'' if s=='index' else href(s)}</loc></url>\n" for s in P) + "</urlset>\n")
(OUT/"robots.txt").write_text(robots)
(OUT/"llms.txt").write_text(f"# {NAME}\n> {P['index']['desc']}\n\n## Pages\n" + "".join(f"- [{p['nav']}]({(BASE+'/') if BASE else ''}{href(s)}): {p['desc']}\n" for s,p in P.items()))
md = ["# AppTester vs 50 tools (Dec 2026)\n", "| # | Tool | Type | Access | Best at |", "|---|---|---|---|---|"] + [f"| {i} | {' | '.join(r)} |" for i,r in enumerate(C,1)]
md += ["\n## Feature matrix\n", "| Feature | AppTester | Device clouds | Responsive browsers | Lighthouse | MobSF |", "|---|---|---|---|---|---|"] + ["| " + " | ".join(r) + " |" for r in MATRIX]
md += ["""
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
"""]
(OUT.parent/"COMPETITORS.md").write_text("\n".join(md))
print(f"{len(P)} pages -> {OUT}")
