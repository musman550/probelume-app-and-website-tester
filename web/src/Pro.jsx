import { useState } from 'react';
const SIZES = { Small: [170, 340], Medium: [250, 500], Large: [360, 720] };
import catalog from './devices.json';

const group = n => /iPhone/.test(n) ? 'iPhone' : /iPad|Tab|Kindle|Nexus (7|10)|PlayBook/.test(n) ? 'Tablet' : /Desktop/.test(n) ? 'Desktop' : /Galaxy/.test(n) ? 'Samsung' : /Pixel|Nexus/.test(n) ? 'Google' : 'Other';
const GROUPS = ['All', ...new Set(catalog.map(d => group(d[0])))];
const fix = u => (/^https?:\/\//.test(u) ? u : 'https://' + u);
// a framed page from another origin may keep its own storage; our own origin must not
const sandbox = u => { try { return new URL(u).origin === location.origin ? 'allow-scripts allow-forms allow-popups' : 'allow-scripts allow-forms allow-popups allow-same-origin'; } catch { return ''; } };

export function AllDevices() {
  const [url, setUrl] = useState(''), [src, setSrc] = useState('');
  const [q, setQ] = useState(''), [g, setG] = useState('All');
  const [picked, setPicked] = useState(['iPhone 15', 'Pixel 7', 'iPad Mini']);
  const [size, setSize] = useState('Small');
  const [w, setW] = useState(390), [h, setH] = useState(844), [custom, setCustom] = useState([]);
  const all = [...custom, ...catalog];
  const shown = all.filter(d => (g === 'All' || group(d[0]) === g) && d[0].toLowerCase().includes(q.toLowerCase()));
  const flip = n => setPicked(p => p.includes(n) ? p.filter(x => x !== n) : [...p, n]);
  const add = () => { if (w < 100 || h < 100) return; const n = `Custom ${w}×${h}`; if (!custom.some(d => d[0] === n)) setCustom([[n, +w, +h], ...custom]); setPicked(p => p.includes(n) ? p : [n, ...p]); };
  return <>
    <div className="card"><h2>Har device ka preview <span className="dim">({catalog.length} devices + custom size)</span></h2>
      <form className="row" onSubmit={e => { e.preventDefault(); if (url) setSrc(fix(url)); }}>
        <input type="text" placeholder="https://your-site.com" value={url} onChange={e => setUrl(e.target.value)} />
        <button className="primary">Open on {picked.length} devices</button>
      </form>
      <div className="row"><input type="text" placeholder="Search device: iPhone 14, Galaxy, Pixel…" value={q} onChange={e => setQ(e.target.value)} />
        {GROUPS.map(x => <button key={x} className={x === g ? 'on' : ''} onClick={() => setG(x)}>{x}</button>)}</div>
      <div className="chips">{shown.map(d => <button key={d[0]} className={picked.includes(d[0]) ? 'on' : ''} onClick={() => flip(d[0])}>{d[0]} <small>{d[1]}×{d[2]}</small></button>)}</div>
      <div className="row"><span className="dim">Custom</span>
        <input type="number" value={w} onChange={e => setW(e.target.value)} aria-label="width" /> ×
        <input type="number" value={h} onChange={e => setH(e.target.value)} aria-label="height" />
        <button onClick={add}>Add size</button>
        <select aria-label="Preview size" value={size} onChange={e => setSize(e.target.value)}>{Object.keys(SIZES).map(k => <option key={k}>{k}</option>)}</select>
        <button onClick={() => setPicked(shown.map(d => d[0]))}>Select shown</button><button onClick={() => setPicked([])}>Clear</button></div>
      <p className="dim">Ye screen sizes ka preview hai. Jo site iframe block karti hai wo yahan blank aayegi: uske liye Bug finder ya Web test use karo.</p>
    </div>
    {src && <div className="grid">{all.filter(d => picked.includes(d[0])).map(([n, dw, dh]) => {
      const s = Math.min(SIZES[size][0] / dw, SIZES[size][1] / dh, 1);
      return <figure key={n}><div className="device" style={{ width: dw * s + 24, height: dh * s + 24 }}>
        <iframe title={n} loading="lazy" src={src} sandbox={sandbox(src)} style={{ width: dw, height: dh, transform: `scale(${s})`, transformOrigin: '0 0' }} />
      </div><figcaption>{n} <span className="dim">{dw}×{dh}</span></figcaption></figure>;
    })}</div>}
  </>;
}

export function BugFinder({ api, done }) {
  const [url, setUrl] = useState(''), [device, setDevice] = useState('iPhone 15'), [err, setErr] = useState('');
  const go = async e => { e.preventDefault(); setErr('');
    try { await api('/audit', { method: 'POST', body: { url: fix(url), device } }); done(); } catch (x) { setErr(x.message); } };
  return <div className="card"><h2>Bug finder + UI/UX + SEO / GEO / AEO audit</h2>
    <form className="row" onSubmit={go}>
      <input type="text" placeholder="https://your-site.com" value={url} onChange={e => setUrl(e.target.value)} />
      <select aria-label="Device" value={device} onChange={e => setDevice(e.target.value)}>{catalog.map(d => <option key={d[0]}>{d[0]}</option>)}</select>
      <button className="primary" disabled={!url}>Find bugs</button>
    </form>
    <div className="checks">{[['Bugs', 'JS errors, failed requests, broken images, broken links'], ['UI/UX', 'Overflow, small tap targets, tiny text, viewport'], ['Mistakes', 'Lorem ipsum, TODO, dead links, undefined / NaN, duplicate IDs'], ['Accessibility', 'axe-core: contrast, labels, ARIA, alt text'], ['SEO', 'Title, description, H1, canonical, sitemap, noindex'], ['GEO', 'AI crawler access, JS-only content, structured data'], ['AEO', 'Question headings, lists, thin content'], ['Performance', 'LCP, CLS, TTFB, page weight'], ['Security', 'HTTPS, mixed content, security headers']].map(([t, x]) => <div key={t}><b>{t}</b><span>{x}</span></div>)}</div>
    {err && <div className="msg">{err}</div>}
  </div>;
}

export function Ai({ api, id }) {
  const [t, setT] = useState(''), [busy, setBusy] = useState(false);
  const go = async () => { setBusy(true); setT('');
    try { setT((await api(`/jobs/${id}/ai`, { method: 'POST', body: { language: 'Roman Urdu' } })).text); } catch (e) { setT(e.message); }
    setBusy(false); };
  return <div style={{ marginTop: 12 }}><button disabled={busy} onClick={go}>{busy ? 'AI soch raha hai…' : 'AI se samjho + fix lo'}</button>{t && <pre>{t}</pre>}</div>;
}

const ORDER = { critical: 0, high: 1, medium: 2, low: 3 };
export function AuditResult({ r }) {
  const [cat, setCat] = useState('');
  const list = r.findings.filter(f => !cat || f.category === cat).sort((a, b) => ORDER[a.severity] - ORDER[b.severity]);
  return <div className="audit">
    <p className="dim">{r.device} · LCP {r.metrics.lcp_ms} ms · CLS {r.metrics.cls} · {r.metrics.requests} requests · {r.metrics.transfer_kb} KB{r.metrics.co2_g !== undefined && <> · ~{r.metrics.co2_g} g CO2/view (estimate)</>}</p>
    <div className="scores"><button className={!cat ? 'on' : ''} onClick={() => setCat('')}><b>{r.overall}</b>overall</button>
      {Object.entries(r.scores).map(([k, v]) => <button key={k} className={k === cat ? 'on' : ''} onClick={() => setCat(k)}><b className={v >= 80 ? 'ok' : v >= 50 ? 'warn' : 'bad'}>{v}</b>{k}</button>)}</div>
    <Extras x={r.extras} m={r.metrics} />
    {list.map((f, n) => <details key={n} className={'finding ' + f.severity}><summary><span>{f.severity}</span>{f.title}</summary>
      {f.detail && <pre>{f.detail}</pre>}<p>Fix: {f.fix}</p></details>)}
    {!list.length && <p className="ok">Is category me koi issue nahi mila.</p>}
    <p><a href={r.screenshot} target="_blank" rel="noreferrer">Screenshot dekho</a></p>
  </div>;
}

export function ApkSecurity({ items, trackers, links, abis }) {
  if (!items) return null;
  return <div className="audit"><h3>Security scan: {items.length} findings</h3>
    {items.map((f, n) => <details key={n} className={'finding ' + f.severity}><summary><span>{f.severity}</span>{f.title}</summary><p>Fix: {f.fix}</p></details>)}
    {abis && <p className="dim">Native code: {abis.length ? abis.join(', ') : 'none'}</p>}
    {trackers?.length > 0 && <><h3>Ad / analytics SDKs found</h3><div className="chips">{trackers.map(t => <span key={t} className="shot">{t}</span>)}</div><p className="dim">Matched by class name against a short list, so other SDKs may exist.</p></>}
    {links?.length > 0 && <details><summary>{links.length} deep links</summary><pre>{links.map(l => l.url + (l.auto_verify ? '  (verified)' : '')).join('\n')}</pre></details>}</div>;
}

// v3.2 panels: what AI crawlers see, privacy before consent, reflow and reduced motion
function Extras({ x, m }) {
  if (!x) return null;
  const v = x.ai_view, p = x.privacy;
  return <div className="extras">
    {v && <details><summary>What AI crawlers see: {v.bots.filter(b => !b.allowed).length} of {v.bots.length} bots blocked{v.js_dependent ? ', content needs JavaScript' : ''}</summary>
      <p className="dim">{v.robots_txt ? 'Verdicts come from robots.txt.' : 'No robots.txt found, so nothing is blocked.'} Raw HTML has {v.raw_chars} text characters; the rendered page has {v.rendered_chars}.</p>
      <div className="chips">{v.bots.map(b => <span key={b.bot} className={'shot ' + (b.allowed ? 'ok' : 'bad')}>{b.bot}: {b.allowed ? 'allowed' : 'blocked'}</span>)}</div></details>}
    {p && <details><summary>Privacy before consent: {p.tracking_cookies.length} tracking cookies, {p.tracker_hosts.length} tracker hosts</summary>
      <pre>{[...p.tracking_cookies, ...p.tracker_hosts].join('\n') || 'None found on first load.'}</pre></details>}
    {x.reflow && !x.reflow.error && <p className="dim">320 px reflow: {x.reflow.ok ? 'fits' : 'scrolls sideways (' + x.reflow.scroll_width + ' px)'} · reduced motion: {x.reduced_motion.running_infinite_animations} endless animations, {x.reduced_motion.autoplay_videos} autoplay videos</p>}
  </div>;
}

export function AuditDiff({ d }) {
  const row = (title, list, cls) => list.length > 0 && <details open={cls === 'bad'}><summary className={cls}>{title} ({list.length})</summary><pre>{list.map(f => `${f.severity}  ${f.category}: ${f.title}`).join('\n')}</pre></details>;
  return <div className="audit"><p className="sect"><b>Change since the previous run: {d.score_delta > 0 ? '+' : ''}{d.score_delta} points ({d.before.overall} to {d.after.overall})</b></p>
    <p className="dim">Compared with run {d.against}. Numbers inside titles are ignored, so "5 broken images" and "3 broken images" count as the same finding.</p>
    {row('New findings', d.new, 'bad')}{row('Fixed', d.fixed, 'ok')}{row('Still there', d.unchanged, '')}
    {!d.new.length && !d.fixed.length && <p className="ok">No change in findings.</p>}</div>;
}
