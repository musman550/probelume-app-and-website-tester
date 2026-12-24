#!/usr/bin/env python3
"""Builds the static website.  Usage: python3 site/build.py [https://your-domain.com]
With a domain it also writes canonical tags, sitemap.xml and the sitemap line in robots.txt."""
import html, json, shutil, sys
from pathlib import Path
OUT = Path(__file__).resolve().parent
BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else ""
NAME, BY, YT = "Probelume", "Automate With Musfira AI", "https://www.youtube.com/@AutomateWithMusfiraai"
WEB = "https://musfiraai.com"
SOCIAL = [("YouTube", YT), ("LinkedIn", "https://www.linkedin.com/in/musfira-ai-b3218b39b"), ("Instagram", "https://instagram.com/musma_n55"), ("GitHub", "https://github.com/musman550"), ("Website", WEB)]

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
MATRIX = [ # feature, Probelume, device clouds, responsive browsers, Lighthouse, MobSF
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
("Is Probelume free?","Yes. You run it on your own computer or server, so there are no plans, credits or minute limits. You pay only for your own hardware, and for an AI API if you choose a paid one."),
("Do I need to create an account?","No. There is no signup."),
("Are my APK files uploaded to you?","No. Files stay on the machine where you run Probelume. If you turn on AI explanations with a hosted provider, the test report is sent to that provider."),
("Can it test iPhone apps?","No. iOS apps need macOS. Websites can be tested in WebKit, the engine behind Safari, with iPhone and iPad profiles."),
("Are the devices real?","Browser tests use Playwright device profiles (screen size, pixel ratio, user agent, touch). Android apps run on the emulator or on a real phone you connect yourself."),
("Do I need AI for the bug finder?","No. All checks are rule-based and work without AI. AI is optional and only explains the findings."),
("Can it test a site on localhost?","Yes. When running with Docker, use host.docker.internal in place of localhost."),
("Which app files are supported?",".apk, .apks, .xapk and .apkm uploads, plus Play Store links or package names (fetched from the APKPure mirror), F-Droid and direct APK links."),
]
import math
DEV = {n: (w, h) for n, w, h in json.loads((OUT.parent/"web/src/devices.json").read_text())}
def esc(s): return html.escape(str(s), quote=True)
def table(head, rows, label, cls=""):
    return (f'<div class="tablewrap" tabindex="0" role="region" aria-label="{esc(label)}"><table class="{cls}"><thead><tr>'
            + "".join(f"<th scope=col>{esc(h)}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")
def items(rows): return '<div class="items">' + "".join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a, b in rows) + "</div>"
def qa(rows): return "".join(f"<h2>{q}</h2><p>{a}</p>" for q, a in rows)
def href(s): return f"{s}.html"

def gauge(score):
    r, c = 84, 2 * math.pi * 84
    ticks = ""
    for i in range(60):
        a = math.radians(i * 6 - 90); major = i % 5 == 0
        r1, r2 = 112, 112 - (14 if major else 7)
        ticks += f'<line class="tick{" major" if major else ""}" x1="{120+r1*math.cos(a):.2f}" y1="{120+r1*math.sin(a):.2f}" x2="{120+r2*math.cos(a):.2f}" y2="{120+r2*math.sin(a):.2f}"/>'
    return (f'<svg class="gauge" viewBox="0 0 240 240" role="img" aria-label="Sample overall score: {score} out of 100">{ticks}'
            f'<circle class="track" cx="120" cy="120" r="{r}"/>'
            f'<circle class="arc" cx="120" cy="120" r="{r}" transform="rotate(-90 120 120)" style="--c:{c:.1f};--o:{c*(1-score/100):.1f}"/>'
            f'<text class="num" x="120" y="134">{score}</text><text class="sub" x="120" y="164">out of 100</text></svg>')

SAMPLE = [("Bugs",96),("UI and UX",88),("Mistakes",100),("Accessibility",84),("SEO",90),("GEO",94),("AEO",82),("Performance",97),("Security",78)]
OVERALL = round(sum(v for _, v in SAMPLE) / len(SAMPLE))
def cls(v): return "good" if v >= 90 else "mid" if v >= 80 else "low"
LEDGER = [
("Bugs","Console errors, failed requests, 4xx and 5xx responses, broken images and broken internal links."),
("UI and UX","Horizontal scrolling, tap targets under 24 pixels, text under 12 pixels, a missing mobile viewport."),
("Mistakes","Leftover placeholder copy, developer notes, raw template values on screen, dead links, duplicate IDs."),
("Accessibility","The axe-core rule set: contrast, labels, landmarks, headings, alternative text."),
("SEO","Title, description, H1, canonical, Open Graph, robots.txt, sitemap and noindex."),
("GEO","Whether AI crawlers are allowed in, whether content exists without JavaScript, structured data."),
("AEO","Question headings, direct answers, lists and tables, thin content."),
("Performance","Largest Contentful Paint, layout shift, time to first byte, page weight."),
("Security","HTTPS, mixed content and the main response headers."),
]
SCALE = [("iPhone SE",14),("iPhone 15 Pro Max",16),("Pixel 7",14),("iPad Mini",10),("iPad Pro 11",10),("Desktop Chrome",6)]
def scale():
    out = '<div class="scale" role="group" aria-label="Device sizes drawn to scale">'
    for n, r in SCALE:
        w, h = DEV[n]
        out += f'<figure style="--w:{w};--h:{h};--r:{r}"><div class="dev"></div><figcaption>{esc(n)}<span>{w} by {h} viewport</span></figcaption></figure>'
    return out + "</div>"

HOME = f"""
<section class="hero"><div class="wrap">
<div><h1>Find what breaks before your users do.</h1>
<p class="lead">Probelume checks Android apps and websites from one dashboard that runs on your own machine. No signup, no credits, no minute limits.</p>
<div class="cta-row" style="margin-top:36px"><a class="btn" href="demo.html">Open the live preview</a><a class="btn ghost" href="docs.html">Read the install guide</a></div>
<p class="hero-note">Free and self-hosted. Runs on Windows, macOS and Linux with Docker.</p></div>
<div class="panel" aria-label="Example report"><div class="panel-top"><span>Sample report</span><span>Example data, iPhone 15</span></div>
<div class="gauge-wrap">{gauge(OVERALL)}<ul class="scores">{"".join(f'<li><span>{n}</span><b class="{cls(v)}">{v}</b></li>' for n, v in SAMPLE)}</ul></div>
<ul class="found"><li><i class="sev high"></i><span>2 JavaScript errors in the console</span></li><li><i class="sev medium"></i><span>3 tap targets under 24 pixels</span></li><li><i class="sev low"></i><span>No canonical link</span></li></ul></div>
</div></section>

<section class="section"><div class="wrap">
<div class="section-head"><h2>Nine checks in every report</h2><p>Each finding shows its evidence and the fix. Nothing sits behind a plan.</p></div>
<dl class="ledger">{"".join(f'<div class="row"><dt>{a}</dt><dd>{b}</dd></div>' for a, b in LEDGER)}</dl>
<p class="note"><a href="bug-finder.html">See exactly what each check covers</a>, or read how <a href="seo-geo-aeo.html">SEO, GEO and AEO</a> differ.</p>
</div></section>

<section class="section"><div class="wrap">
<div class="section-head"><h2>Every screen, drawn to scale</h2><p>{len(DEV)} device profiles plus any custom width and height, previewed side by side.</p></div>
{scale()}
<p class="note">Profiles set screen size, pixel ratio, user agent and touch. They are not physical phones. For Android apps, use the emulator or connect your own phone.</p>
</div></section>

<section class="section"><div class="wrap">
<div class="section-head"><h2>From link to fix in three steps</h2><p>The same flow for a website and for an Android app.</p></div>
<ol class="steps">
<li><span class="n">1</span><h3>Paste a link or drop an app</h3><p>A website address, a Play Store link, or an .apk, .xapk, .apks or .apkm file from your disk.</p></li>
<li><span class="n">2</span><h3>Read the scored report</h3><p>Bugs, design, accessibility, search visibility, speed and security, each with evidence.</p></li>
<li><span class="n">3</span><h3>Fix it, then check again</h3><p>Compare before and after with a visual diff, or schedule the check and get an alert when it fails.</p></li>
</ol></div></section>

<section class="section"><div class="wrap">
<div class="section-head"><h2>More than a one-off test</h2><p>Tools for the second and the hundredth run.</p></div>
<div class="pairs">
<div><h3>Visual regression</h3><p>Compare two URLs, such as live and staging, and see every changed pixel in a diff image.</p></div>
<div><h3>No-code flows</h3><p>Build a login or checkout from steps. Probelume runs it in a browser and shows the step that broke.</p></div>
<div><h3>Scheduled monitors</h3><p>Run a check every few minutes. A Slack or Discord message arrives when it fails and when it recovers.</p></div>
<div><h3>Build gate for CI</h3><p>One command fails your pipeline when the score drops or the page returns an HTTP error.</p></div>
<div><h3>Client reports</h3><p>Turn any finished test into a clean, printable report with your own name on it.</p></div>
<div><h3>Plain-language fixes</h3><p>Connect a local or hosted model and have each finding explained in Roman Urdu or English.</p></div>
</div></div></section>

<section class="section"><div class="wrap limits">
<h2>What Probelume does not do</h2>
<dl>
<dt>It cannot run iPhone apps</dt><dd>iOS apps need macOS and Apple's simulator. Websites can still be tested in WebKit, the engine behind Safari.</dd>
<dt>It is not a lab of real phones</dt><dd>Browser tests use device profiles. Android apps run on an emulator or on a phone you connect yourself.</dd>
<dt>It checks one page per audit</dt><dd>It is not a full-site crawler. Run it on the pages that matter.</dd>
<dt>It will not catch wrong business logic</dt><dd>A wrong price or a confusing checkout step still needs a person to notice.</dd>
<dt>It is not ready to host for the public</dt><dd>It opens any address it is given, so keep it on your machine or behind a VPN.</dd>
</dl></div></section>

<section class="section faq"><div class="wrap">
<div class="section-head"><h2>Questions people ask</h2><p>More on the <a href="faq.html">FAQ page</a>.</p></div>
{"".join(f'<details><summary><h3>{q}</h3></summary><p>{a}</p></details>' for q, a in FAQ[:5])}
</div></section>

<section class="final"><div class="wrap"><div class="final-box">
<div><h2>Run it on your own machine</h2><p>One command starts the dashboard, the browsers and the database. Your files stay where you run it.</p>
<div class="cta-row" style="margin-top:28px"><a class="btn" href="docs.html">Install guide</a><a class="btn ghost" href="compare.html">Compare with 50 tools</a></div></div>
<div class="cmd"><pre><span class="c"># unzip, open the folder, then</span>
bash run.sh start
<span class="c"># dashboard: http://localhost:8000</span></pre><button type="button" data-copy="bash run.sh start">Copy</button></div>
</div></div></section>
"""

P = {}
def page(slug, nav, title, desc, h1, lead, body, raw=False): P[slug] = dict(nav=nav, title=title, desc=desc, h1=h1, lead=lead, body=body, raw=raw)

page("index","Home","Probelume: Free App and Website Tester | APK, Bug, SEO Audit","Test APKs and websites, preview on 100+ devices and find bugs, UI/UX, SEO, GEO and AEO issues. Free and self-hosted.","","",HOME,raw=True)

page("features","Features","Features | Probelume","Full feature list: APK analysis, emulator control, cross-browser tests, bug finder, visual regression, monitors and reports.","Features","Everything included in the current version, grouped by what you are testing.",
"<h2>What can Probelume test on Android?</h2>"+items([("Upload and fetch","APK, APKS, XAPK and APKM files, or a Play Store link, F-Droid link, package name or direct link. Offline files work without internet."),("Manifest report","Package, version, SDK levels, activities, permissions with the dangerous ones marked, and a SHA-256 of the file."),("Security scan","Debuggable builds, cleartext traffic, exported components without permission, and leaked keys in every split of a bundle."),("Device control","Install, launch, tap, swipe, type, logcat, crash log and a Monkey stress test on an emulator or a phone connected over USB or WiFi.")])
+"<h2>What can Probelume test on a website?</h2>"+items([("Three engines","Chromium, Firefox and WebKit runs with screenshots, load time, HTTP status, console errors and failed requests."),("Many screens","210 Playwright device profiles are available to tests, and 104 appear in the side-by-side preview."),("Dark mode and locale","Run the same page in light or dark mode and in English, Urdu, Hindi, Arabic or German."),("Nine-category audit","Bugs, UI and UX, mistakes, accessibility, SEO, GEO, AEO, performance and security in one scored report.")])
+"<h2>How do I keep a site healthy over time?</h2>"+items([("Visual regression","Compare two URLs and see what changed, pixel by pixel."),("No-code flows","Click, type and check text or the URL step by step, on a test account."),("Scheduled monitors","Repeat a flow or an audit on a timer with Slack or Discord alerts when it fails and recovers."),("CI build gate","A dependency-free script that exits with an error below your score or on an HTTP error.")])
+"<h2>What is new in v3.2?</h2>"+items([("AI crawler view","Which AI bots robots.txt allows, bot by bot, and how much of your text is in the HTML before JavaScript runs."),("Privacy before consent","Tracking cookies and analytics requests present on first load, listed by name."),("Accessibility extras","Layout at 320 px, endless animations under reduced motion, and language or direction that does not match the script on the page."),("Carbon estimate","Grams of CO2 per page view from the transferred size. It is an estimate, and the model is shown with it."),("Audit comparison","See what is new, fixed or unchanged since the last run of the same page and device."),("CI budgets","A JSON file sets minimum scores, limits and devices, and fails the build with the reasons."),("APK extras","64-bit libraries, 16 KB alignment, network security config, deep links and known ad or analytics SDKs.")])
+"<h2>How do I share results?</h2><p>Every finished test has a JSON export and a printable client report with your own brand name. Reports escape page content, so a hostile page cannot inject script into them. An optional AI button explains the findings in Roman Urdu or English with the model you choose.</p>")
page("devices","Devices","Supported devices and screen sizes | Probelume","Phones, tablets and desktops available for website preview and testing in Probelume.","Supported devices","Device profiles for previews and browser tests, plus any custom width and height.",
"<h2>Are these real phones?</h2><p>No. A profile sets the screen size, pixel ratio, user agent and touch support in a real browser engine. That catches layout, responsive and touch problems. It does not reproduce a particular phone's hardware, fonts or performance. For that, test on a physical phone.</p><h2>Which devices are included?</h2><p>Every profile below can be selected in the app. The side-by-side preview shows "+str(len(DEV))+" of them.</p>"
+table(["Device","Width","Height"],[(a,str(b),str(c)) for a,b,c in json.loads((OUT.parent/"web/src/devices.json").read_text())],"Device profiles"))
page("bug-finder","Bug finder","Website bug finder and UI/UX checker | Probelume","Find JavaScript errors, broken links, UI problems and accessibility issues on any page.","Bug finder and UI/UX checker","One run opens your page in a real browser engine and checks nine areas.",
"<h2>What does the bug finder check?</h2>"+table(["Category","What is checked"],[("Bugs","Console errors, failed requests, 4xx and 5xx responses, broken images, broken internal links"),("UI/UX","Horizontal scroll, tap targets under 24px, text under 12px, missing viewport"),("Mistakes","Leftover placeholder copy, developer notes, raw template values on screen, dead links, duplicate IDs"),("Accessibility","axe-core rules"),("SEO","Title, description, H1, canonical, Open Graph, robots.txt, sitemap, noindex"),("GEO","AI crawler rules, JavaScript-only content, structured data"),("AEO","Question headings, lists and tables, thin content"),("Performance","LCP, CLS, TTFB, page weight"),("Security","HTTPS, mixed content, key security headers")],"Bug finder checks")
+"<h2>Does the bug finder change anything on my site?</h2><p>It loads the page and requests its same-site links with GET. It skips links that look like logout, delete, remove, unsubscribe or cancel.</p><h2>What can it not find?</h2><p>Automated checks do not know your business rules. A wrong price or a confusing checkout step still needs a person to notice. One run checks one page on one device profile. The text checks read what is visible, so a page that discusses placeholder text can be flagged by mistake.</p><h2>How do I read the results?</h2><p>Each category gets a score from 0 to 100 and an overall score. Every finding has a severity, a plain explanation and a suggested fix, and the evidence behind it, such as the failing request or the element. Start with critical and high findings, then work down.</p><h2>Which devices can it run on?</h2><p>Any of the 104 built-in device profiles or a custom width and height. A profile sets screen size, pixel ratio, user agent and touch, so layout problems that only appear on a small phone show up here.</p><h2>Can I run it in my build pipeline?</h2><p>Yes. The CI script runs the same audit and exits with an error when the score is too low or the page returns an HTTP error. See the <a href='docs.html'>install guide</a> for the command.</p>")
page("seo-geo-aeo","SEO, GEO, AEO","SEO, GEO and AEO explained | Probelume","What SEO, GEO and AEO mean, how they differ and what Probelume checks for each.","SEO, GEO and AEO, explained simply","Three names for being found: by search engines, by AI assistants and by answer boxes.",
qa([("What is SEO?","Search engine optimisation: making pages easy for Google and Bing to crawl, understand and rank."),("What is GEO?","Generative engine optimisation: making content available and clear enough for AI assistants to use and cite."),("What is AEO?","Answer engine optimisation: structuring content so a direct question gets a direct, extractable answer."),("Do I need special tricks for AI search?","Google's guidance is that normal SEO fundamentals apply to its AI features, and that it does not require llms.txt or special markup. Crawlable pages with original, useful content come first."),("What does Probelume check for each?","SEO: title, description, H1, canonical, Open Graph, sitemap and noindex. GEO: whether AI crawlers are blocked in robots.txt, whether content exists without JavaScript, and structured data. AEO: question headings, lists and tables, and thin content."),("Can a tool guarantee a number one ranking?","No. Rankings also depend on content, links, competition and time. Probelume finds technical problems that hold a page back; it cannot promise a position."),("Where should I start?","Fix SEO first, because every other channel builds on a page that can be crawled and has a clear title, description and heading. Then check that AI crawlers are not blocked by mistake, and add question headings with short direct answers where people really ask those questions."),("Does Probelume write the content for me?","No. It reports what is missing or unclear and suggests a fix. If you connect an AI model, it can explain a finding in plain words, but you decide what to publish.")]))
# ---- v3.2: gap table computed from the saved research (docs/research/tools-2026-12.json) ----
import re as _re
TOOLS = json.loads((OUT.parent/"docs/research/tools-2026-12.json").read_text())
CHECKED = [t for t in TOOLS if t["verified"]]
GAPS = [("Reflow at 320 px (WCAG 1.4.10) or text zoom", r"reflow|320\s?px|text.?zoom", "Yes"),
        ("prefers-reduced-motion or forced-colors", r"reduced.?motion|forced.?colou?rs", "Yes (reduced motion)"),
        ("Language and right-to-left checks (Urdu, Arabic, Hindi)", r"\brtl\b|right-to-left|hreflang|lang attribute", "Yes"),
        ("Cookies or consent banners", r"consent|cookie", "Yes, tracking before consent"),
        ("Carbon estimate per page view", r"carbon|co2|emission", "Yes"),
        ("Score tracking or comparing two versions", r"score tracking|compare two versions|over time", "Yes, run against previous run"),
        ("Budgets, thresholds or quality gates", r"budget|threshold|quality gate", "Yes, per device"),
        ("AI crawler or robots.txt checks", r"ai.?(bot|crawler)|gptbot|robots", "Yes, per bot"),
        ("JavaScript or rendered-page content", r"javascript|rendered|js-only|raw html", "Yes, raw HTML vs rendered"),
        ("APK: 16 KB page-size alignment", r"16\s?KB|page.?size|p_align", "Yes, in browser and server"),
        ("APK: network security config", r"network.?security", "Yes (server)"),
        ("APK: 64-bit libraries", r"64.?bit", "Yes"),
        ("APK: tracker or SDK detection", r"embedded tracker|tracker detection|detects? (\w+ )?trackers|third-party tracker|tracker.{0,20}(sdk|signature)|trackers? (found|list|database)", "Yes, short list"),
        ("APK: deep links and autoVerify", r"deep.?link|assetlinks|app link", "Yes")]
def _n(rx): return sum(1 for t in CHECKED if _re.search(rx, json.dumps(t), _re.I))
GAP_ROWS = [(a, str(_n(rx)) + " of " + str(len(CHECKED)), c) for a, rx, c in GAPS]
GAP_HTML = ("<h2>What did " + str(len(TOOLS)) + " more tools show?</h2><p>In December 2026 the saved summaries of " + str(len(TOOLS)) + " tools were read, " + str(len(CHECKED)) + " of them from the vendor's own page. The other " + str(len(TOOLS)-len(CHECKED)) + " (mostly Android security and crash tools) were only confirmed to exist, and they are not counted below. The table counts how many summaries mention each check. A zero does not prove nobody offers it, only that the page we read did not say so.</p>"
  + table(["Check","Summaries that mention it","Probelume v3.2"], GAP_ROWS, "Checks and how often they appear in the research", "matrix")
  + "<p>Several of these exist elsewhere: AI crawler access checks and JavaScript-only content detection are in Ahrefs Site Audit, and score tracking, version comparison and budgets are in Lighthouse CI. What Probelume adds is putting them in one free tool that you run yourself, with the Android checks beside them. The full list is in <a href='https://github.com/musman550/probelume-app-and-website-tester/blob/main/COMPETITORS-v3.2.md' rel='noopener'>COMPETITORS-v3.2.md</a>.</p>")
_md = ["# Tools read for Probelume v3.2 (December 2026)", "", f"{len(TOOLS)} unique tools in 5 groups. 'Page read' means features come from the vendor's own page or README; 'Existence only' means the tool was confirmed to exist but its features were not verified, so none are listed.", ""]
for _g in ["web_qa", "seo_geo", "a11y_perf_sec", "platforms", "mobile"]:
    _md += [f"## {_g}", "", "| Tool | Page read | Hosting | Cost or licence | Notable |", "|---|---|---|---|---|"]
    for t in TOOLS:
        if t["category"] != _g: continue
        _f = lambda v: str(v or "").replace("|", "/").replace("\n", " ")
        _md.append(f"| [{_f(t['name'])}]({t['url']}) | {'yes' if t['verified'] else 'existence only'} | {_f(t.get('hosting')) if t['verified'] else ''} | {_f(t.get('free_or_oss')) if t['verified'] else ''} | {_f(t.get('notable_unique')) if t['verified'] else ''} |")
    _md.append("")
(OUT.parent/"COMPETITORS-v3.2.md").write_text("\n".join(_md))

page("compare","Compare","Probelume vs 50 testing tools, plus 185 more read","An honest comparison of Probelume with 50 app and website testing tools, plus what 185 more tools show, including where they are better.","How Probelume compares","Where it is a good choice, and where another tool is the better one.",
"<h2>How does Probelume compare feature by feature?</h2>"+table(["Feature","Probelume","Device clouds","Responsive browsers","Lighthouse","MobSF"],MATRIX,"Feature comparison","matrix")
+"<h2>Which 50 tools are in this space?</h2>"+table(["Tool","Type","Access","Best at"],C,"List of 50 tools")+"<p class=fine>Summary as of December 2026, from public information. Plans change, so check each vendor before buying. Product names belong to their owners, and Probelume is not affiliated with any of them.</p>"
+GAP_HTML+"<h2>When should you pick another tool?</h2><ul><li>You need real iPhones: use a device cloud.</li><li>You need hundreds of parallel runs in CI: use a device cloud or your own grid.</li><li>You need a full mobile penetration test: use MobSF and a security professional.</li></ul>")

page("docs","Docs","Install and use Probelume","Install Probelume with Docker, connect a phone, enable the emulator, AI explanations, alerts and the CI check.","Documentation","From download to first report.",
"<h2>How do I install it?</h2><ol><li>Install Docker with Compose v2.</li><li>Unzip the project and open the folder.</li><li>Run <code>bash run.sh start</code></li><li>Open <code>http://localhost:8000</code></li></ol>"
"<h2>Which commands are there?</h2>"+table(["Command","What it does"],[("bash run.sh start","Start the dashboard, browsers, database and queue"),("bash run.sh android","Start with an Android emulator (Linux with KVM)"),("bash run.sh status","Show what is running"),("bash run.sh logs","Follow the logs, optionally for one service"),("bash run.sh update","Pull the latest code and rebuild"),("bash run.sh site URL","Build this website with a sitemap and canonical links"),("bash run.sh reset","Delete all history and files, after confirmation")],"Commands")
+"<h2>How do I test on an emulator?</h2><p>On Linux with KVM enabled run <code>bash run.sh android</code>. Booting takes a few minutes.</p><h2>How do I connect my phone?</h2><p>Enable Wireless debugging in Developer options, pair the phone with adb if Android asks for it, then enter its IP:port in the Devices tab.</p><h2>How do I enable AI?</h2><p>Copy <code>.env.example</code> to <code>.env</code>, set <code>AI_BASE_URL</code> and <code>AI_MODEL</code>, then run <code>bash run.sh start</code> again. Any OpenAI-compatible endpoint works, including Ollama.</p><h2>How do I set a password?</h2><p>Put <code>APP_PASSWORD=your-password</code> in <code>.env</code> and run <code>bash run.sh start</code>. Any username works. To reach it from another computer also set <code>ALLOWED_HOSTS</code> to the host name you use.</p><h2>How do I get alerts?</h2><p>Create a Slack or Discord incoming webhook, set <code>ALERT_WEBHOOK_URL</code> in <code>.env</code>, restart, then add a monitor in the Monitors tab.</p><h2>How do I fail a build on a bad score?</h2><p>Run <code>python3 ci/check.py https://staging.example.com --min 80</code>. Set <code>APPTESTER_URL</code> if the server is not on localhost. The exit code is 1 when the score is too low or the page returns an HTTP error.</p><h2>How do I publish this website?</h2><p>Run <code>python3 site/build.py https://your-domain.com</code> and upload the <code>site</code> folder to any static host.</p>")
page("faq","FAQ","Probelume FAQ","Answers about price, privacy, iOS support, devices and AI in Probelume.","Frequently asked questions","Short, direct answers.",qa(FAQ))
page("about","About","About Probelume","Who builds Probelume and why.","About Probelume",f"An independent project by {BY}.",
f"<h2>Why was Probelume built?</h2><p>Most app and browser testing clouds charge per minute or per seat. Students, freelancers and solo developers in Pakistan, India and elsewhere often just need to check their work properly before they hand it over. Probelume puts the everyday checks into one tool they can run themselves.</p><h2>Who is behind it?</h2><p>A solo developer and content creator who publishes automation work on <a href='{YT}' rel='noopener'>YouTube</a>. There is no team and no investor, so there is also no sales call.</p><h2>What principles does it follow?</h2><ul><li>Your files stay on your machine.</li><li>Every finding shows its evidence, so you can check it yourself.</li><li>Limits are written down in plain words, on the <a href='faq.html'>FAQ</a> and in the <a href='compare.html'>comparison</a>.</li><li>Numbers, quotes and reviews on this site are never invented. If something is not measured, it is not claimed.</li></ul><h2>How can I help?</h2><p>Report bugs from the <a href='contact.html'>contact page</a>, and tell the author which checks you want next. The <a href='changelog.html'>changelog</a> shows what has shipped.</p><h2>Is it really free?</h2><p>Yes. You run it on your own computer or server, so there are no credits, minutes or seats to pay for. The only costs are your own hardware and, if you choose to connect one, any AI service you pay for yourself.</p><h2>What is it not?</h2><p>It is not a lab of real phones and it cannot run iPhone apps. These limits are listed openly on the <a href='faq.html'>FAQ</a> so you can choose the right tool for each job.</p>")
page("contact","Contact","Contact | Probelume","How to get help with Probelume or report a problem.","Contact","Found a bug or want a feature?",
f"<h2>How do I reach the author?</h2><p>Through <a href='{YT}' rel='noopener'>{BY} on YouTube</a>, <a href='https://www.linkedin.com/in/musfira-ai-b3218b39b' rel='noopener'>LinkedIn</a>, <a href='https://instagram.com/musma_n55' rel='noopener'>Instagram</a> or <a href='https://github.com/musman550/probelume-app-and-website-tester/issues' rel='noopener'>GitHub issues</a>. The author's website is <a href='{WEB}' rel='noopener'>musfiraai.com</a>.</p><h2>What should a bug report include?</h2><ul><li>What you did, step by step</li><li>What you expected and what happened</li><li>Your operating system and Docker version</li><li>Output of <code>bash run.sh logs</code></li></ul><p>Remove passwords and API keys from logs before you share them.</p><h2>How do I report a security problem?</h2><p>Contact the author privately first, and give a reasonable time to fix it before publishing details. See the <a href='security.html'>security page</a> for what is in scope.</p><h2>Can I request a feature?</h2><p>Yes. The most useful request names the problem you are trying to solve, not only the feature you imagine. The gaps already known are listed in the <a href='compare.html'>comparison</a>.</p>")
page("privacy","Privacy","Privacy policy | Probelume","What data Probelume stores and where it goes.","Privacy policy","Last updated 18 December 2026.",
"<h2>What does Probelume store?</h2><p>APK files, screenshots and reports are stored on the machine running Probelume. You can delete each test from History or everything with <code>bash run.sh reset</code>. Flow steps are saved with the test, so use test accounts and never real passwords.</p><h2>What leaves your machine?</h2><ul><li>Requests to the websites you test.</li><li>Requests to APKPure, F-Droid or a link you enter, when you fetch an app.</li><li>The test report, to your configured AI provider, only when you press the AI button.</li><li>Alert messages, to your webhook, when you configure one.</li></ul><h2>Does this website track me?</h2><p>No. The pages load no analytics, no advertising and no third-party fonts or scripts. The light or dark choice is saved in your own browser and never sent anywhere. If you host this website, your host may keep access logs.</p><h2>Who is responsible for the data?</h2><p>You are. Probelume runs on your hardware and the author never receives your files, reports or settings.</p>")
page("terms","Terms","Terms of use | Probelume","Terms for using Probelume.","Terms of use","Last updated 18 December 2026.",
"<h2>What may I test?</h2><p>Only apps and websites that you own or have permission to test. You are responsible for following the law and the terms of any service you connect to or download from.</p><h2>Is there a warranty?</h2><p>No. Probelume is provided as is. Reports can miss problems and can contain false positives. Verify important findings yourself before you rely on them.</p><h2>What about third-party tools and names?</h2><p>Probelume builds on open-source software such as Playwright, axe-core, Flask and androguard, under their own licences. Product names in the comparison belong to their owners and are used only to describe them.</p><h2>Can the terms change?</h2><p>Yes. The date at the top shows the last update, and the changelog records changes to the software.</p>")
page("security","Security","Security and data handling | Probelume","How Probelume handles your files, what it protects against and how to host it safely.","Security","What Probelume does with your data, and what you must do before you put it on a server.",
qa([("Where is my data?","On the machine that runs Probelume: uploads and screenshots in its data volume, reports in its MongoDB."),("Who can open the dashboard?","By default it listens on 127.0.0.1 only. You can also set APP_PASSWORD to require a password."),("What does the bug finder do to my site?","It loads the page and requests its same-site links with GET. It skips links that look like logout, delete, remove, unsubscribe or cancel. Flows do exactly the steps you write, so point them at a test account."),("Is it safe to offer as a public service?","Not as is. Probelume opens any URL it is given, including addresses on its own network. A public service needs per-user accounts, private-network blocking and rate limits first."),("How do I report a vulnerability?","Contact the author privately from the contact page before publishing details."),("What does Probelume store?","Uploaded app files, screenshots, test results and the monitors you create. Flow steps are saved in history, so use test accounts and never real passwords."),("How do I delete my data?","Delete a single test from the History tab, or run bash run.sh reset to remove all history and files after a confirmation."),("Does this website track me?","No. It sets no cookies, loads no third-party scripts and sends no analytics. The only thing it stores is your light or dark theme choice in your own browser.")]))
page("changelog","Changelog","Changelog | Probelume","Release history of Probelume.","Changelog","What changed in each version.",
"<h2>What changed in each release?</h2><h3>v3.2, 23 December 2026</h3><ul><li>Research: 185 more tools were read and compared (149 from the vendor's own page). The gaps they left became this release</li><li>Audit: a table of what AI crawlers may fetch, bot by bot, plus a check for content that only appears after JavaScript runs</li><li>Audit: tracking cookies and tracker requests that load before any consent click</li><li>Audit: layout at 320 px wide, endless animations that ignore reduced-motion settings, and a carbon estimate per page view</li><li>Audit: page language against the script on the page (Urdu, Arabic, Hindi), and missing right-to-left direction</li><li>Compare any audit with the previous run of the same page: new, fixed and unchanged findings, and the score change</li><li>CI: a budget file with per-category scores, per-device runs, limits on critical and high findings, page weight and carbon, and a check for new serious findings</li><li>APK: 64-bit libraries, 16 KB page-size alignment, network security config, deep links and autoVerify, and a list of known ad and analytics SDKs. The browser analyzer and the server give the same findings</li></ul><h3>v3.1, 18 December 2026</h3><ul><li>New premium design for this website and for the app, with a light and a dark theme</li><li>Website: every page now passes the built-in accessibility checks, tables scroll with the keyboard, headings no longer skip levels</li><li>Website: fonts are bundled, so pages make no third-party requests</li><li>New name, Probelume. Four new guides: APK analyzer, accessibility checker, responsive tester and visual regression</li><li>App: device previews now fit the screen (Fit, 100%, 75%, 50%, 33%) and All devices has Small, Medium and Large sizes</li><li>App: APK picker no longer hides files on phones, wrong file types get a clear message, and a file dropped outside the drop zone no longer leaves the app</li><li>App: APK test works with no server. Files are checked in your browser (manifest, permissions, exported components, debuggable builds, leaked keys) and give the same findings as the server scan</li><li>App: file pickers no longer filter out your files; the theme no longer flashes on load</li><li>Search and AI readiness: structured data, llms.txt, llms-full.txt, facts.json, crawler rules, sitemap dates</li></ul><h3>v3.0, 17 December 2026</h3><ul><li>Visual regression testing</li><li>No-code test flows</li><li>Scheduled monitors with Slack or Discord alerts</li><li>Printable client reports</li><li>Password protection and a CI check script</li><li>Fixes: audits no longer hang on frozen pages or follow logout links; split APKs are fully scanned; a 404 page can no longer pass a CI or monitor check</li></ul><h3>v2.0, 17 December 2026</h3><ul><li>Bug finder with 9 audit categories</li><li>All-devices preview</li><li>APK security scan</li><li>Optional AI explanations</li><li>This website</li></ul><h3>v1.0, 17 December 2026</h3><ul><li>APK analysis, device control, cross-browser tests, history</li></ul>")


page("free-apk-analyzer","APK analyzer","Free APK Analyzer and Security Scanner | Probelume","Analyze any Android APK for free: manifest, permissions, debuggable builds, cleartext traffic, exported components and leaked keys. Runs offline on your machine.","Free APK analyzer and security scanner","Upload an APK, XAPK, APKS or APKM file, or paste a Play Store link, and get a clear report in seconds.",
"<h2>What does the APK analyzer show?</h2>"+items([("App facts","Package name, version, minimum and target SDK, activities, services and a SHA-256 hash of the file."),("Permissions","Every permission, with the dangerous ones marked so you can see what the app asks users for."),("Build mistakes","A debuggable release build, cleartext HTTP allowed, backups left on, and a target SDK that is too old for Google Play."),("Exposed components","Activities, services, receivers and providers that are exported without a permission."),("Leaked secrets","Google API keys, AWS access keys, private key blocks, GitHub tokens and live Stripe keys found inside the app, including every split of a bundle.")])
+"<h2>Which file types are supported?</h2><p>APK, XAPK, APKS and APKM. Bundles are unpacked and every split is scanned, not only the base file. Files work offline and never leave your machine.</p><h2>Can it download an app from Google Play?</h2><p>It can fetch from a Play Store link, a package name, F-Droid or a direct link through a public mirror. Paid, region-locked and some split apps may not be available, so keep the APK file as a fallback.</p><h2>Is this a full penetration test?</h2><p>No. It is a static check of the manifest and bundled files. It does not run the app, inspect server APIs or replace a security professional. Use it to catch common mistakes before a release.</p><h2>How do I run it?</h2><ol><li>Start Probelume with <code>bash run.sh start</code>.</li><li>Open the APK test tab.</li><li>Drop the file or paste the link.</li><li>Open the History tab to read, export or print the report.</li></ol>")
page("website-accessibility-checker","Accessibility checker","Free Website Accessibility Checker (axe-core) | Probelume","Check any page for accessibility problems with axe-core: contrast, labels, ARIA, alt text and headings. Free, self-hosted and scored.","Free website accessibility checker","Find the problems that stop people using assistive technology, with a fix for each one.",
"<h2>What does the accessibility check cover?</h2><p>Probelume runs the open-source axe-core rules in a real browser and reports each failing rule with the element, the severity and a suggested fix. Typical findings are low colour contrast, form fields without labels, images without alt text, buttons without names and headings that skip levels.</p><h2>Does passing mean my site is fully accessible?</h2><p>No. Automated tools find only part of the problems. You still need keyboard testing, a screen reader pass and real users. Treat a clean report as a good floor, not a certificate.</p><h2>How is it different from a browser extension?</h2><ul><li>It scores the page together with SEO, bugs and performance in one report.</li><li>It runs on many device profiles, so mobile-only problems show up.</li><li>It can run on a schedule and in your build pipeline, and fail a build below your score.</li></ul><h2>How do I check a page?</h2><ol><li>Open the Bug finder tab.</li><li>Paste the page address and choose a device.</li><li>Read the Accessibility category and open each finding for the fix.</li></ol><h2>Which standards does it relate to?</h2><p>The axe-core rules map to the Web Content Accessibility Guidelines (WCAG) 2.1 and 2.2 at levels A and AA. A report is evidence for your own review. It does not prove legal compliance with any law or standard.</p><h2>Can it check pages behind a login?</h2><p>Use a no-code flow with a test account to sign in first. Never put a real password in a flow, because steps are saved in history.</p><h2>How often should I run it?</h2><p>Run it on every release, and add a scheduled monitor for your most important pages so a regression sends you an alert.</p>")
page("responsive-design-tester","Responsive tester","Responsive Design Tester for 100+ Devices | Probelume","Preview any website on 100+ device sizes side by side and find horizontal scrolling, tiny tap targets and layout bugs. Free and self-hosted.","Responsive design tester","See one page at every screen size and catch layout problems before your users do.",
"<h2>How does the responsive preview work?</h2><p>Enter a page address or open a local HTML file. Probelume draws it inside frames at the exact width and height of each chosen device, to scale, side by side. Rotate a device, or enter any custom size.</p><h2>What layout problems does it find?</h2>"+items([("Horizontal scrolling","Content wider than the screen, one of the most common mobile bugs."),("Small tap targets","Buttons and links under 24 pixels that are hard to hit with a thumb."),("Tiny text","Text under 12 pixels that is hard to read on a phone."),("Missing viewport tag","Pages that do not scale on mobile at all.")])
+"<h2>What are the limits?</h2><p>Some sites block being shown inside a frame, so their preview stays blank. Use the Bug finder or Web test for those, which load the page in a real browser engine instead. Device profiles are not real phones, so confirm important screens on hardware.</p><h2>Which screen sizes should I check first?</h2><p>Start with a small phone such as the iPhone SE (320 by 568), a large phone, a tablet in portrait and a laptop. Most layout breaks appear at the smallest width and at the point where the design switches between layouts.</p><h2>Does it test touch and orientation?</h2><p>Device profiles include touch support, and you can rotate any device to landscape. Gestures such as pinch and long-press are better confirmed on a real phone.</p>")
page("visual-regression-testing","Visual regression","Free Visual Regression Testing Tool | Probelume","Compare a live page with a staging page and see exactly which pixels changed. Free, self-hosted visual diff with client reports.","Visual regression testing","Compare two versions of a page and see exactly what changed.",
"<h2>What is visual regression testing?</h2><p>It means taking a screenshot of a page before and after a change and highlighting the difference. It catches layout shifts, missing images and style changes that unit tests do not see.</p><h2>How does Probelume do it?</h2><ol><li>Enter a before address and an after address, for example live and staging.</li><li>Choose a device and the share of changed pixels you accept.</li><li>Probelume loads both in the same browser, shows both screenshots and a diff with changes in red, and gives a pass or fail verdict.</li></ol><h2>Can I use it in a pipeline?</h2><p>Yes. Pair it with the CI script and monitors, so a change that breaks the layout is caught before release. Dynamic content such as ads, clocks and carousels can cause differences, so test stable pages.</p><h2>When does the comparison stop?</h2><p>Both pages must render at the same height. If the two screenshots differ in size, the test stops with an error that gives both sizes, because a pixel comparison is not meaningful then. Fix the length difference or compare the same page state.</p><h2>What threshold should I choose?</h2><p>Start with a small allowance such as 0.5 percent of pixels, so font smoothing does not cause false alarms, and raise it only for pages with changing content. A real layout break normally changes far more than that.</p><h2>What does the report include?</h2><p>The before and after screenshots, the diff image with changes in red, the percentage changed and a pass or fail verdict. It can be exported as JSON or printed as a client report.</p>")
PRIMARY = ["features","bug-finder","devices","compare","docs","faq"]
SPARK = '<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="20" fill="none" stroke="currentColor" stroke-opacity=".3" stroke-width="2"/><path d="M32 12a20 20 0 1 1-18.1 11.5" fill="none" stroke="var(--brass)" stroke-width="4" stroke-linecap="round"/><path d="M24 33l6 6 11-13" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
SUN = '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
MOON = '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5z"/></svg>'
BURG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
def foot_links(slugs): return "".join(f'<li><a href="{href(s)}">{esc(P[s]["nav"])}</a></li>' for s in slugs)

for slug, p in P.items():
    ORG = {"@type":"Organization","@id":BASE+"/#org","name":BY,"sameAs":[u for _,u in SOCIAL],"url":WEB}
    APP = {"@type":"SoftwareApplication","@id":BASE+"/#app","name":NAME,"applicationCategory":"DeveloperApplication","applicationSubCategory":"Software testing, website audit, APK analysis","operatingSystem":"Linux, macOS, Windows (Docker)","description":p["desc"],"offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},"author":{"@id":BASE+"/#org"},"isAccessibleForFree":True,"inLanguage":"en","featureList":["APK security scan","Responsive preview on 100+ devices","Bug finder and UI/UX checker","Accessibility audit (axe-core)","SEO, GEO and AEO audit","Visual regression","Scheduled monitors","CI build gate"],"softwareVersion":"3.2"}
    graph = [ORG, APP, {"@type":"WebSite","@id":BASE+"/#site","name":NAME,"url":BASE+"/","publisher":{"@id":BASE+"/#org"},"inLanguage":"en"}]
    pageurl = f"{BASE}/{'' if slug=='index' else href(slug)}"
    graph.append({"@type":"WebPage","@id":pageurl+"#page","url":pageurl,"name":p["title"],"description":p["desc"],"isPartOf":{"@id":BASE+"/#site"},"about":{"@id":BASE+"/#app"},"dateModified":"2026-12-19","inLanguage":"en"})
    if slug != "index": graph.append({"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":BASE+"/"},{"@type":"ListItem","position":2,"name":p["nav"],"item":pageurl}]})
    if slug in ("faq","index"): graph.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in (FAQ if slug=="faq" else FAQ[:5])]})
    if slug == "docs": graph.append({"@type":"HowTo","name":"How to install and run "+NAME,"step":[{"@type":"HowToStep","name":t} for t in ("Install Docker with Compose v2","Unzip the project and open the folder","Run bash run.sh start","Open http://localhost:8000")]})
    ld = {"@context":"https://schema.org","@graph":graph}
    url = f"{BASE}/{'' if slug=='index' else href(slug)}"
    canon = (f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/og.png">'
             f'<meta name="twitter:card" content="summary_large_image">') if BASE else ""
    nav = "".join(f'<a href="{href(s)}"{" aria-current=page" if s==slug else ""}>{esc(P[s]["nav"])}</a>' for s in PRIMARY)
    if p["raw"]:
        main = f'<main id="main">{p["body"]}</main>'
    else:
        main = f'<main id="main"><div class="wrap"><div class="pagehead"><h1>{p["h1"]}</h1><p class="lead">{p["lead"]}</p></div><div class="prose{" wide" if slug in ("devices","compare") else ""}">{p["body"]}</div></div></main>'
    (OUT/href(slug)).write_text(f'''<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(p["title"])}</title><meta name="description" content="{esc(p["desc"])}">{canon}
<meta name="author" content="{esc(BY)}"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1"><meta name="theme-color" content="#0A0D12"><link rel="icon" href="favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(p["title"])}"><meta property="og:description" content="{esc(p["desc"])}">
<script>try{{var t=localStorage.getItem('apptester-theme')||(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="preload" href="fonts/manrope.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="fonts/cormorant-500.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css"><script type="application/ld+json">{json.dumps(ld)}</script></head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap"><a class="brand" href="index.html" aria-label="Probelume home">{SPARK}<span>Probelume</span></a>
<nav id="primary-nav" aria-label="Main" data-open="false">{nav}</nav>
<div class="actions"><a class="btn small" href="demo.html">Open preview</a>
<button class="icon-btn" id="theme" type="button" aria-pressed="false" aria-label="Light theme">{SUN}{MOON}</button>
<button class="icon-btn" id="burger" type="button" aria-expanded="false" aria-controls="primary-nav" aria-label="Menu">{BURG}</button></div></div></header>
{main}
<footer class="site-foot"><div class="wrap"><div class="foot">
<div><a class="brand" href="index.html" aria-label="Probelume home">{SPARK}<span>Probelume</span></a><p>Free, self-hosted testing for Android apps and websites.</p></div>
<nav aria-label="Product"><h2>Product</h2><ul>{foot_links(["features","bug-finder","seo-geo-aeo","devices","compare"])}</ul></nav>
<nav aria-label="Learn"><h2>Learn</h2><ul>{foot_links(["docs","faq","changelog","free-apk-analyzer","website-accessibility-checker","responsive-design-tester","visual-regression-testing"])}</ul></nav>
<nav aria-label="Trust"><h2>Trust</h2><ul>{foot_links(["about","security","privacy","terms","contact"])}</ul></nav>
<nav aria-label="Follow"><h2>Follow</h2><ul>{"".join(f'<li><a href="{u}" rel="me noopener" target="_blank">{n}</a></li>' for n,u in SOCIAL)}</ul></nav></div>
<div class="legal"><span>© 2026 {esc(BY)}</span><span>Product names in the comparison belong to their owners.</span></div></div></footer>
<script src="site.js" defer></script></body></html>''', encoding="utf-8")

shutil.copy(OUT.parent/"preview.html", OUT/"demo.html")
AI_BOTS = ["GPTBot","OAI-SearchBot","ChatGPT-User","ClaudeBot","Claude-SearchBot","Claude-User","PerplexityBot","Perplexity-User","Google-Extended","Applebot-Extended","CCBot","Bingbot","DuckDuckBot","Amazonbot","Meta-ExternalAgent","cohere-ai","MistralAI-User"]
robots = "User-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in AI_BOTS)
if BASE:
    robots += f"Sitemap: {BASE}/sitemap.xml\n"
    (OUT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}/{'' if s=='index' else href(s)}</loc><lastmod>2026-12-19</lastmod></url>\n" for s in P) + "</urlset>\n")
(OUT/"robots.txt").write_text(robots)
(OUT/"llms.txt").write_text(f"# {NAME}\n> {P['index']['desc']}\n\nProbelume is a free, self-hosted tester for Android apps and websites. It is not a hosted service: users run it with Docker. Full text: {BASE}/llms-full.txt . Facts as JSON: {BASE}/facts.json\n\n## Pages\n" + "".join(f"- [{p['nav']}]({(BASE+'/') if BASE else ''}{href(s)}): {p['desc']}\n" for s,p in P.items()))

import re as _re
def _text(h):
    h=_re.sub(r"<(script|style)[^>]*>.*?</\1>","",h,flags=_re.S); h=_re.sub(r"</(h[1-6]|p|li|tr|div|section)>","\n",h); h=_re.sub(r"<h([1-6])[^>]*>",lambda m:"\n"+"#"*int(m.group(1))+" ",h)
    h=_re.sub(r"<[^>]+>"," ",h); h=html.unescape(h); return _re.sub(r"[ \t]+"," ",_re.sub(r"\n\s*\n+","\n\n",h)).strip()
full=[f"# {NAME} full documentation\n> {P['index']['desc']}\n\nSource: {BASE or '.'}/ . Updated 2026-12-19. Free, self-hosted, MIT licensed.\n"]
for sl,pg in P.items():
    if sl=="index": continue
    full.append(f"\n---\n\n# {pg['h1'] or pg['nav']}\nURL: {BASE}/{href(sl)}\n\n"+_text(pg["body"]))
(OUT/"llms-full.txt").write_text("\n".join(full)+"\n")
facts={"name":NAME,"category":"software testing","summary":P["index"]["desc"],"price":"free","license":"MIT","hosting":"self-hosted (Docker Compose)","platforms":["Linux","macOS","Windows"],
 "inputs":["APK","XAPK","APKS","APKM","Play Store link","website URL","local HTML file"],"audits":["bugs","ui-ux","mistakes","accessibility","seo","geo","aeo","performance","security"],
 "device_profiles_in_preview":len(DEV),"cannot":["run iOS apps","replace real-device labs","audit more than one page per run","be exposed publicly without extra hardening"],
 "pages":{sl:f"{BASE}/{href(sl)}" for sl in P},"llms":f"{BASE}/llms.txt","llms_full":f"{BASE}/llms-full.txt","updated":"2026-12-19","author":{"name":BY,"links":dict(SOCIAL)}}
(OUT/"facts.json").write_text(json.dumps(facts,indent=1)+"\n")
(OUT/"humans.txt").write_text(f"/* TEAM */\nBuilder: {BY}\nSite: {WEB}\nYouTube: {YT}\nLinkedIn: https://www.linkedin.com/in/musfira-ai-b3218b39b\nInstagram: https://instagram.com/musma_n55\n/* SITE */\nStandards: HTML5, CSS3, schema.org JSON-LD\nLast update: 2026/12/19\n")
(OUT/".nojekyll").write_text("")
md = ["# Probelume vs 50 tools (Dec 2026)\n", "| # | Tool | Type | Access | Best at |", "|---|---|---|---|---|"] + [f"| {i} | {' | '.join(r)} |" for i,r in enumerate(C,1)]
md += ["\n## Feature matrix\n", "| Feature | Probelume | Device clouds | Responsive browsers | Lighthouse | MobSF |", "|---|---|---|---|---|---|"] + ["| " + " | ".join(r) + " |" for r in MATRIX]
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
