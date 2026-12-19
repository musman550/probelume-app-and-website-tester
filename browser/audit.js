// Bug finder + UI/UX finder + mistakes finder + SEO / GEO / AEO / performance / security audit
import fs from 'node:fs/promises';
import path from 'node:path';
import { createRequire } from 'node:module';
const req_ = createRequire(import.meta.url);

const PENALTY = { critical: 25, high: 12, medium: 6, low: 2 };
const CATS = ['bugs', 'uiux', 'mistakes', 'accessibility', 'seo', 'geo', 'aeo', 'performance', 'security'];
const AI_BOTS = ['GPTBot', 'OAI-SearchBot', 'ClaudeBot', 'PerplexityBot', 'Google-Extended'];

function blockedBots(robots) {
  const groups = []; let cur = null, lastUA = false;
  for (const raw of robots.split('\n')) {
    const m = raw.replace(/#.*/, '').trim().match(/^([\w-]+)\s*:\s*(.*)$/);
    if (!m) continue;
    const k = m[1].toLowerCase(), v = m[2].trim();
    if (k === 'user-agent') {
      if (!lastUA) groups.push(cur = { agents: [], rootBlocked: false });
      cur.agents.push(v.toLowerCase()); lastUA = true;
    } else {
      lastUA = false;
      if (cur && k === 'disallow' && v === '/') cur.rootBlocked = true;
    }
  }
  return AI_BOTS.filter(b => {
    const own = groups.filter(g => g.agents.includes(b.toLowerCase()));
    return (own.length ? own : groups.filter(g => g.agents.includes('*'))).some(g => g.rootBlocked);
  });
}

async function audit(pw, devices, o, dir) {
  const browser = await pw.chromium.launch();
  // a page whose JS never yields would otherwise hang page.evaluate() and block the job queue forever
  const limit = Number(process.env.AUDIT_TIMEOUT_MS || 180000);
  let timedOut = false;
  const timer = setTimeout(() => { timedOut = true; browser.close().catch(() => {}); }, limit);
  try {
    const { defaultBrowserType, ...dev } = devices[o.device];
    const ctx = await browser.newContext(dev);
    const page = await ctx.newPage();
    const findings = [], consoleErrors = [], failed = [], badResponses = [];
    const add = (category, severity, title, detail, fix) => findings.push({ category, severity, title, detail: String(detail || ''), fix });
    page.on('console', m => { if (m.type() === 'error') consoleErrors.push(m.text()); });
    page.on('pageerror', e => consoleErrors.push(String(e)));
    page.on('requestfailed', q => failed.push(`${q.failure()?.errorText} ${q.url()}`));
    page.on('response', s => { if (s.status() >= 400) badResponses.push(`${s.status()} ${s.url()}`); });
    await page.addInitScript(() => {
      window.__vitals = { lcp: 0, cls: 0 };
      new PerformanceObserver(l => { for (const e of l.getEntries()) window.__vitals.lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__vitals.cls += e.value; }).observe({ type: 'layout-shift', buffered: true });
    });
    const res = await page.goto(o.url, { waitUntil: 'load', timeout: 90000 });
    if (!res) throw new Error('page returned no response');
    await page.waitForTimeout(1500);
    const raw = await res.text().catch(() => '');
    const headers = res.headers();

    const d = await page.evaluate(() => {
      const q = s => [...document.querySelectorAll(s)];
      const vis = e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && c.display !== 'none'; };
      const tag = e => (e.outerHTML || '').replace(/\s+/g, ' ').slice(0, 180);
      const meta = n => document.querySelector(`meta[name="${n}" i],meta[property="${n}" i]`)?.content || '';
      const ids = q('[id]').map(e => e.id), text = document.body?.innerText || '';
      const ld = q('script[type="application/ld+json"]').map(s => { try { JSON.parse(s.textContent); return s.textContent; } catch { return null; } });
      const nav = performance.getEntriesByType('navigation')[0], rs = performance.getEntriesByType('resource');
      return {
        title: document.title, description: meta('description'), viewport: meta('viewport'),
        ogTitle: meta('og:title'), ogImage: meta('og:image'), robotsMeta: meta('robots'),
        canonical: document.querySelector('link[rel=canonical]')?.href || '', lang: document.documentElement.lang,
        h1: q('h1').length, text, scrollWidth: document.documentElement.scrollWidth,
        dupIds: [...new Set(ids.filter((x, i) => ids.indexOf(x) !== i))],
        brokenImages: q('img').filter(i => i.complete && i.currentSrc && !i.naturalWidth).map(tag),
        noAlt: q('img:not([alt])').map(tag),
        smallTargets: q('button,[role=button],input:not([type=hidden]),select,a').filter(e => vis(e) && !(e.tagName === 'A' && getComputedStyle(e).display === 'inline'))
          .filter(e => { const r = e.getBoundingClientRect(); return r.width < 24 || r.height < 24; }).map(tag),
        tinyText: q('p,span,li,a,td,label').filter(e => vis(e) && e.innerText?.trim() && parseFloat(getComputedStyle(e).fontSize) < 12).map(tag),
        offscreen: q('body *').filter(e => vis(e) && e.getBoundingClientRect().right > innerWidth + 2).map(tag),
        deadLinks: q('a').filter(a => vis(a) && ['', '#', 'javascript:void(0)', 'javascript:;'].includes((a.getAttribute('href') || '').trim())).map(tag),
        links: [...new Set(q('a[href]').map(a => a.href.split('#')[0]).filter(h => /^https?:/.test(h) && new URL(h).origin === location.origin))],
        ldTypes: ld.filter(Boolean).join(' '), ldBroken: ld.filter(x => x === null).length,
        questions: q('h2,h3,h4,summary').filter(e => /[?؟]\s*$/.test(e.innerText || '')).length,
        lists: q('ol,ul,table').length,
        insecure: location.protocol === 'https:' ? rs.filter(r => r.name.startsWith('http:')).map(r => r.name) : [],
        perf: { ttfb_ms: Math.round(nav?.responseStart || 0), load_ms: Math.round(nav?.loadEventEnd || 0),
          lcp_ms: Math.round(window.__vitals.lcp), cls: +window.__vitals.cls.toFixed(3), requests: rs.length + 1,
          transfer_kb: Math.round(([nav, ...rs].reduce((s, r) => s + (r?.transferSize || 0), 0)) / 1024) },
      };
    });
    const list = a => a.slice(0, 15).join('\n') + (a.length > 15 ? `\n… +${a.length - 15} more` : '');

    // bugs
    if (res.status() >= 400) add('bugs', 'critical', `Page returned HTTP ${res.status()}`, o.url, 'Fix the route or server error.');
    if (consoleErrors.length) add('bugs', 'high', `${consoleErrors.length} JavaScript / console errors`, list(consoleErrors), 'Open DevTools console and fix each error at its source.');
    if (failed.length) add('bugs', 'high', `${failed.length} requests failed`, list(failed), 'Check the URL, CORS and server availability.');
    if (badResponses.length) add('bugs', 'high', `${badResponses.length} responses with 4xx/5xx`, list(badResponses), 'Fix or remove the broken resources.');
    if (d.brokenImages.length) add('bugs', 'high', `${d.brokenImages.length} broken images`, list(d.brokenImages), 'Correct the image src or upload the file.');
    // never auto-visit links that can change state on the tested site
    const unsafe = /log-?out|sign-?out|delete|remove|destroy|unsubscribe|cancel/i;
    const broken = [], queue = d.links.filter(u => !unsafe.test(new URL(u).pathname + new URL(u).search));
    await Promise.all(Array.from({ length: 8 }, async () => {
      for (let u; (u = queue.shift());) {
        try { const r = await ctx.request.get(u, { timeout: 15000 }); if (r.status() >= 400) broken.push(`${r.status()} ${u}`); await r.dispose(); }
        catch (e) { broken.push(`${e.message.split('\n')[0]} ${u}`); }
      }
    }));
    if (broken.length) add('bugs', 'high', `${broken.length} broken internal links`, list(broken), 'Update or remove these links.');
    // UI / UX
    if (!d.viewport) add('uiux', 'high', 'No mobile viewport meta tag', '', '<meta name="viewport" content="width=device-width, initial-scale=1">');
    if (d.scrollWidth > page.viewportSize().width + 1) add('uiux', 'high', 'Horizontal scrolling', `Page is ${d.scrollWidth}px wide on a ${page.viewportSize().width}px screen\n${list(d.offscreen)}`, 'Use max-width:100% and remove fixed widths.');
    if (d.smallTargets.length) add('uiux', 'medium', `${d.smallTargets.length} tap targets under 24px`, list(d.smallTargets), 'Make controls at least 24x24px (44x44 is better on touch).');
    if (d.tinyText.length) add('uiux', 'medium', `${d.tinyText.length} text elements under 12px`, list(d.tinyText), 'Use 14-16px for readable text.');
    // mistakes
    if (/lorem ipsum/i.test(d.text)) add('mistakes', 'high', 'Lorem ipsum placeholder text is live', '', 'Replace with real content.');
    if (/\b(TODO|FIXME)\b/.test(d.text)) add('mistakes', 'medium', 'TODO / FIXME visible to users', '', 'Remove developer notes from the page.');
    if (/\bundefined\b|\[object Object\]|\bNaN\b/.test(d.text)) add('mistakes', 'medium', 'Possible rendering mistake: undefined / NaN / [object Object] in visible text', '', 'Check the data bound to the page.');
    if (d.deadLinks.length) add('mistakes', 'medium', `${d.deadLinks.length} links go nowhere`, list(d.deadLinks), 'Give them a real href or use a <button>.');
    if (d.dupIds.length) add('mistakes', 'low', `${d.dupIds.length} duplicate id values`, list(d.dupIds), 'Make every id unique.');
    // accessibility (axe-core)
    await page.evaluate(await fs.readFile(req_.resolve('axe-core/axe.min.js'), 'utf8'));
    const axe = await page.evaluate(() => window.axe.run(document, { resultTypes: ['violations'] }));
    const map = { critical: 'critical', serious: 'high', moderate: 'medium', minor: 'low' };
    for (const v of axe.violations) add('accessibility', map[v.impact] || 'low', `${v.help} (${v.nodes.length})`, list(v.nodes.map(n => n.html)), v.helpUrl);
    // SEO
    if (!d.title) add('seo', 'high', 'Missing <title>', '', 'Add a unique title of about 50-60 characters.');
    else if (d.title.length > 65) add('seo', 'low', `Title is ${d.title.length} characters`, d.title, 'Shorten it so it is not cut off in results.');
    if (!d.description) add('seo', 'medium', 'Missing meta description', '', 'Add a 120-160 character description.');
    if (d.h1 !== 1) add('seo', 'medium', `Page has ${d.h1} H1 headings`, '', 'Use one H1 that states the page topic.');
    if (!d.canonical) add('seo', 'low', 'Missing canonical link', '', '<link rel="canonical" href="...">');
    if (!d.lang) add('seo', 'low', 'Missing lang on <html>', '', '<html lang="en"> (or ur, hi)');
    if (!d.ogTitle || !d.ogImage) add('seo', 'low', 'Incomplete Open Graph tags', '', 'Add og:title and og:image for link previews.');
    if (/noindex/i.test(d.robotsMeta + (headers['x-robots-tag'] || ''))) add('seo', 'critical', 'Page is set to noindex', '', 'Remove noindex if this page should rank.');
    if (d.ldBroken) add('seo', 'medium', `${d.ldBroken} invalid JSON-LD blocks`, '', 'Fix the JSON syntax.');
    const origin = new URL(page.url()).origin;
    const get = async p => { try { const r = await ctx.request.get(origin + p, { timeout: 15000 }); return r.ok() ? await r.text() : null; } catch { return null; } };
    const [robots, sitemap, llms] = await Promise.all(['/robots.txt', '/sitemap.xml', '/llms.txt'].map(get));
    if (robots === null) add('seo', 'low', 'No robots.txt', '', 'Add /robots.txt and reference your sitemap.');
    if (sitemap === null) add('seo', 'medium', 'No /sitemap.xml', '', 'Publish a sitemap and submit it in Search Console.');
    // GEO: visibility to generative engines
    const blocked = robots ? blockedBots(robots) : [];
    if (blocked.length) add('geo', 'high', `robots.txt blocks: ${blocked.join(', ')}`, '', 'Allow the AI crawlers you want to be visible to.');
    const rawText = raw.replace(/<(script|style)[\s\S]*?<\/\1>/gi, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
    if (d.text.length > 300 && rawText.length < d.text.length * 0.3) add('geo', 'high', 'Most content appears only after JavaScript runs', `${rawText.length} characters in raw HTML vs ${d.text.length} rendered`, 'Use SSR or prerendering: many AI crawlers do not execute JavaScript.');
    if (!d.ldTypes) add('geo', 'medium', 'No structured data', '', 'Add JSON-LD (Organization, SoftwareApplication, Article...).');
    if (llms === null) add('geo', 'low', 'No /llms.txt (optional)', 'Google says it does not use this file; some other tools read it.', 'Add it if you want. Do not expect a ranking effect.');
    // AEO: answer engines
    if (!d.questions) add('aeo', 'medium', 'No question-style headings', '', 'Add the real questions users ask as H2/H3, each followed by a short direct answer.');
    if (!d.lists) add('aeo', 'low', 'No lists or tables', '', 'Steps, lists and comparison tables are easier to extract as answers.');
    if (d.text.split(/\s+/).length < 250) add('aeo', 'medium', 'Thin content (under 250 words)', '', 'Cover the topic properly with original information.');
    // performance
    const p = d.perf;
    if (p.lcp_ms > 2500) add('performance', p.lcp_ms > 4000 ? 'high' : 'medium', `LCP ${p.lcp_ms} ms (good is under 2500)`, '', 'Optimise the largest image or text block and cut render-blocking files.');
    if (p.cls > 0.1) add('performance', p.cls > 0.25 ? 'high' : 'medium', `CLS ${p.cls} (good is under 0.1)`, '', 'Set width/height on images and reserve space for late content.');
    if (p.ttfb_ms > 800) add('performance', 'medium', `TTFB ${p.ttfb_ms} ms`, '', 'Add caching or a CDN, or speed up the backend.');
    if (p.transfer_kb > 3000) add('performance', 'medium', `Page weight ${p.transfer_kb} KB`, '', 'Compress images and split JavaScript.');
    // security basics
    if (new URL(page.url()).protocol !== 'https:') add('security', 'high', 'Page is not served over HTTPS', '', 'Install a TLS certificate.');
    if (d.insecure.length) add('security', 'high', `${d.insecure.length} mixed-content resources`, list(d.insecure), 'Load every resource over https://');
    for (const [h, sev] of [['content-security-policy', 'medium'], ['x-content-type-options', 'low'], ['strict-transport-security', 'low']])
      if (!headers[h]) add('security', sev, `Missing ${h} header`, '', `Set ${h} on the server or CDN.`);

    const scores = Object.fromEntries(CATS.map(c => [c, Math.max(0, 100 - findings.filter(f => f.category === c).reduce((s, f) => s + PENALTY[f.severity], 0))]));
    const overall = Math.round(Object.values(scores).reduce((a, b) => a + b, 0) / CATS.length);
    await fs.mkdir(dir, { recursive: true });
    await page.screenshot({ path: path.join(dir, 'audit.png') });
    return { url: page.url(), status: res.status(), device: o.device, overall, scores, metrics: p, findings, screenshot: `/api/shots/${o.job}/audit.png` };
  } catch (e) {
    if (timedOut) throw new Error(`audit stopped after ${limit / 1000}s: the page never became responsive (possible infinite loop)`);
    throw e;
  } finally { clearTimeout(timer); await browser.close().catch(() => {}); }
}

export function mountAudit(app, pw, devices, shots) {
  app.get('/devices', (_req, res) => res.json(Object.keys(devices)));
  app.post('/audit', async (req, res) => {
    const o = { device: 'iPhone 15', ...req.body };
    if (!/^[a-f0-9]{24}$/.test(o.job)) return res.status(400).json({ error: 'bad job id' });
    if (!devices[o.device]) return res.status(400).json({ error: 'unknown device: ' + o.device });
    try { res.json(await audit(pw, devices, o, path.join(shots, o.job))); }
    catch (e) { res.status(502).json({ error: e.message.split('\n')[0] }); }
  });
}
