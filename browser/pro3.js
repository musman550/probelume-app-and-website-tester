// Visual regression + no-code flow runner
import fs from 'node:fs/promises';
import path from 'node:path';
import { PNG } from 'pngjs';
import pixelmatch from 'pixelmatch';

async function withBrowser(pw, fn) {
  const browser = await pw.chromium.launch();
  const limit = Number(process.env.AUDIT_TIMEOUT_MS || 180000);
  let timedOut = false;
  const timer = setTimeout(() => { timedOut = true; browser.close().catch(() => {}); }, limit);
  try { return await fn(browser); }
  catch (e) { throw timedOut ? new Error(`stopped after ${limit / 1000}s: the page never became responsive`) : e; }
  finally { clearTimeout(timer); await browser.close().catch(() => {}); }
}

async function visual(browser, dev, o, dir) {
  const shot = async url => {
    const ctx = await browser.newContext({ ...dev, deviceScaleFactor: 1, reducedMotion: 'reduce' });
    const page = await ctx.newPage();
    const res = await page.goto(url, { waitUntil: 'load', timeout: 60000 });
    if (!res || !res.ok()) throw new Error(`${url} returned HTTP ${res?.status() ?? 'no response'}`);
    await page.evaluate(() => document.fonts.ready);
    const png = PNG.sync.read(await page.screenshot({ animations: 'disabled', caret: 'hide', scale: 'css' }));
    await ctx.close();
    return png;
  };
  const a = await shot(o.url_a), b = await shot(o.url_b);
  if (a.width !== b.width || a.height !== b.height) throw new Error(`screenshots differ in size: ${a.width}x${a.height} vs ${b.width}x${b.height}`);
  const diff = new PNG({ width: a.width, height: a.height });
  const changed = pixelmatch(a.data, b.data, diff.data, a.width, a.height, { threshold: 0.1 });
  const images = {};
  for (const [k, img] of Object.entries({ before: a, after: b, diff })) {
    await fs.writeFile(path.join(dir, `${k}.png`), PNG.sync.write(img));
    images[k] = `/api/shots/${o.job}/${k}.png`;
  }
  const percent = +(changed / (a.width * a.height) * 100).toFixed(3);
  return { device: o.device, changed_pixels: changed, percent, passed: percent <= Number(o.max_percent ?? 0.5), images };
}

async function flow(browser, dev, o, dir) {
  const ctx = await browser.newContext(dev);
  const page = await ctx.newPage();
  page.setDefaultTimeout(15000);
  const actions = {
    goto: s => page.goto(new URL(s.value, o.url).href, { timeout: 60000 }).then(r => { if (r && r.status() >= 400) throw new Error(`HTTP ${r.status()}`); }),
    click: s => page.locator(s.target).first().click(),
    fill: s => page.locator(s.target).first().fill(s.value ?? ''),
    press: s => page.keyboard.press(s.value),
    expect_text: s => page.getByText(s.value).first().waitFor(),
    expect_url: s => page.waitForURL(u => u.href.includes(s.value)),
    wait: s => page.waitForTimeout(Number(s.value) || 1000),
  };
  const steps = [];
  for (const s of [{ action: 'goto', value: o.url }, ...o.steps]) {
    const t0 = Date.now();
    try {
      if (!Object.hasOwn(actions, s.action)) throw new Error('unknown action: ' + s.action);
      await actions[s.action](s);
      steps.push({ ...s, ok: true, ms: Date.now() - t0 });
    } catch (e) { steps.push({ ...s, ok: false, ms: Date.now() - t0, error: e.message.split('\n').slice(0, 4).join('\n') }); break; }
  }
  await page.screenshot({ path: path.join(dir, 'flow.png') });
  return { device: o.device, passed: steps.every(s => s.ok), steps, total: o.steps.length + 1, screenshot: `/api/shots/${o.job}/flow.png` };
}

export function mountV3(app, pw, devices, shots) {
  for (const [route, fn] of Object.entries({ visual, flow })) {
    app.post('/' + route, async (req, res) => {
      const o = { device: 'iPhone 15', ...req.body };
      if (!/^[a-f0-9]{24}$/.test(o.job)) return res.status(400).json({ error: 'bad job id' });
      if (!Object.hasOwn(devices, o.device)) return res.status(400).json({ error: 'unknown device: ' + o.device });
      const { defaultBrowserType, ...dev } = devices[o.device];
      const dir = path.join(shots, o.job);
      try {
        await fs.mkdir(dir, { recursive: true });
        res.json(await withBrowser(pw, b => fn(b, dev, o, dir)));
      } catch (e) { res.status(502).json({ error: e.message.split('\n')[0] }); }
    });
  }
}
