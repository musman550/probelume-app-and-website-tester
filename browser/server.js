import express from 'express';
import fs from 'node:fs/promises';
import path from 'node:path';
import * as pw from 'playwright';
import { mountAudit } from './audit.js';
import { mountV3 } from './pro3.js';

const SHOTS = path.join(process.env.DATA_DIR || '../api/data', 'shots');
const ENGINES = ['chromium', 'firefox', 'webkit'];
const DEVICES = {
  'iPhone SE': pw.devices['iPhone SE'], 'iPhone 15': pw.devices['iPhone 15'],
  'iPhone 15 Pro Max': pw.devices['iPhone 15 Pro Max'], 'Pixel 7': pw.devices['Pixel 7'],
  'Galaxy S9+': pw.devices['Galaxy S9+'], 'iPad Mini': pw.devices['iPad Mini'],
  'iPad Pro 11': pw.devices['iPad Pro 11'], 'Galaxy Tab S4': pw.devices['Galaxy Tab S4'],
  'Laptop': { viewport: { width: 1366, height: 768 } },
  'Desktop FHD': { viewport: { width: 1920, height: 1080 } },
  'Desktop 2K': { viewport: { width: 2560, height: 1440 } },
};

async function one(browser, engine, name, o, dir, job) {
  const { defaultBrowserType, ...opts } = DEVICES[name];
  if (engine === 'firefox') delete opts.isMobile; // unsupported by Firefox
  const ctx = await browser.newContext({ ...opts, locale: o.locale || 'en-US',
    colorScheme: o.dark ? 'dark' : 'light' });
  const page = await ctx.newPage();
  const console_errors = [], failed_requests = [];
  page.on('console', m => { if (m.type() === 'error') console_errors.push(m.text()); });
  page.on('pageerror', e => console_errors.push(String(e)));
  page.on('requestfailed', q => failed_requests.push(`${q.failure()?.errorText} ${q.url()}`));
  const out = { browser: engine, device: name, console_errors, failed_requests };
  const t0 = Date.now();
  const timer = setTimeout(() => ctx.close().catch(() => {}), Number(process.env.DEVICE_TIMEOUT_MS || 150000));
  try {
    const res = await page.goto(o.url, { waitUntil: 'load', timeout: 90000 });
    out.load_ms = Date.now() - t0;
    out.status = res?.status();
    out.title = await page.title();
    out.overflow = (await page.evaluate(() => document.documentElement.scrollWidth)) > page.viewportSize().width + 1;
    const file = `${engine}-${name.replace(/[^a-z0-9]+/gi, '_')}.png`;
    await page.screenshot({ path: path.join(dir, file) });
    out.screenshot = `/api/shots/${job}/${file}`;
  } catch (e) { out.error = e.message.split('\n')[0]; }
  clearTimeout(timer);
  await ctx.close().catch(() => {});
  return out;
}

const app = express();
app.use(express.json());
app.post('/run', async (req, res) => {
  const o = req.body;
  if (!/^[a-f0-9]{24}$/.test(o.job)) return res.status(400).json({ error: 'bad job id' });
  const bad = [...o.browsers.filter(b => !ENGINES.includes(b)), ...o.devices.filter(d => !DEVICES[d])];
  if (bad.length) return res.status(400).json({ error: 'unknown: ' + bad.join(', ') });
  const dir = path.join(SHOTS, o.job);
  await fs.mkdir(dir, { recursive: true });
  const results = [];
  for (const engine of o.browsers) {
    let browser;
    try { browser = await pw[engine].launch(); }
    catch (e) { results.push({ browser: engine, device: '-', error: e.message }); continue; }
    try {
      for (const d of o.devices) results.push(await one(browser, engine, d, o, dir, o.job));
    } finally { await browser.close(); }
  }
  res.json({ results });
});
for (const [k, v] of Object.entries(pw.devices)) DEVICES[k] ??= v; // every device Playwright knows
mountAudit(app, pw, DEVICES, SHOTS);
mountV3(app, pw, DEVICES, SHOTS);
const srv = app.listen(3000, () => console.log('browser service on :3000'));
srv.requestTimeout = 0;
