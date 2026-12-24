import { useCallback, useEffect, useRef, useState } from 'react';
import { Visual, Flows, Monitors, V3Result } from './V3.jsx';
import { analyzeApk } from './apkLocal.js';
import { AllDevices, BugFinder, Ai, AuditResult, ApkSecurity, AuditDiff } from './Pro.jsx';

const OFFLINE = 'Backend se connect nahi hua (link se fetch ke liye server chahiye; ya APK download karke APK test tab mein drop karo, woh browser mein hi check ho jati hai). App ko server se kholo: project folder mein ./run.sh start chalao, phir http://localhost:8000 kholo. preview.html file se sirf Preview aur All devices chalte hain.';
const api = async (path, opts = {}) => {
  const json = opts.body && !(opts.body instanceof FormData);
  const res = await fetch('/api' + path, { ...opts,
    headers: { 'X-App-Tester': '1', ...(json && { 'Content-Type': 'application/json' }) },
    body: json ? JSON.stringify(opts.body) : opts.body }).catch(() => { throw new Error(OFFLINE); });
  const text = await res.text();
  let data = null;
  try { data = JSON.parse(text); } catch { /* not JSON */ }
  if (data === null) throw new Error(location.protocol === 'file:' || /^\s*</.test(text)
    ? 'Backend se jawab nahi aaya (HTML mila, JSON nahi). App ko server se kholo: project folder mein ./run.sh start chalao, phir http://localhost:8000 kholo. preview.html file se sirf Preview aur All devices chalte hain.'
    : 'Backend ka jawab samajh nahi aaya (HTTP ' + res.status + ').');
  if (!res.ok) throw new Error(data.error || res.statusText);
  return data;
};

export function useBox() {
  const ref = useRef(null); const [box, setBox] = useState({ w: 900, h: 700 });
  useEffect(() => {
    const el = ref.current; if (!el) return;
    const upd = () => setBox({ w: el.clientWidth, h: Math.max(360, window.innerHeight - 300) });
    upd(); const ro = typeof ResizeObserver === 'function' ? new ResizeObserver(upd) : null; ro && ro.observe(el);
    window.addEventListener('resize', upd); return () => { ro && ro.disconnect(); window.removeEventListener('resize', upd); };
  }, []);
  return [ref, box];
}
const PRESETS = [['iPhone SE',375,667],['iPhone 15',393,852],['iPhone 15 Pro Max',430,932],['Pixel 7',412,915],
  ['Galaxy S24',360,780],['Galaxy Z Fold (open)',717,512],['iPad Mini',768,1024],['iPad Pro 11',834,1194],
  ['iPad Pro 13',1024,1366],['Laptop',1366,768],['Desktop FHD',1920,1080],['Desktop 2K',2560,1440]];
const DEVICES = ['iPhone SE','iPhone 15','iPhone 15 Pro Max','Pixel 7','Galaxy S9+','iPad Mini','iPad Pro 11','Galaxy Tab S4','Laptop','Desktop FHD','Desktop 2K'];
const ENGINES = [['chromium','Chrome / Edge / Opera / Brave'],['firefox','Firefox'],['webkit','Safari']];

function Preview() {
  const [url, setUrl] = useState(''), [src, setSrc] = useState('');
  const [i, setI] = useState(1), [rot, setRot] = useState(false), [note, setNote] = useState('');
  const [w, h] = rot ? [PRESETS[i][2], PRESETS[i][1]] : [PRESETS[i][1], PRESETS[i][2]];
  const [zoom, setZoom] = useState('fit'), [boxRef, box] = useBox();
  const fit = Math.min(1, (box.w - 40) / (w + 24), (box.h - 24) / (h + 24));
  const s = Math.max(0.1, zoom === 'fit' ? fit : +zoom);
  const file = e => {
    const f = e.target.files[0]; if (!f) return;
    if (/\.(apk|apks|xapk|apkm)$/i.test(f.name)) { setNote('Ye Android app file hai. APK test tab mein daalo, wahan browser mein hi check ho jati hai.'); return; }
    setNote('');
    if (src.startsWith('blob:')) URL.revokeObjectURL(src);
    setSrc(URL.createObjectURL(new Blob([f], { type: 'text/html' })));
  };
  const go = e => { e.preventDefault(); if (url) setSrc(/^https?:\/\//.test(url) ? url : 'https://' + url); };
  return <div className="card" ref={boxRef}><h2>Instant device preview</h2>
    <form className="row" onSubmit={go}>
      <input type="text" placeholder="https://your-site.com ya http://localhost:5173" value={url} onChange={e => setUrl(e.target.value)} />
      <button className="primary">Open</button>
    </form>
    {note && <div className="msg">{note}</div>}
    <div className="row"><label className="dim">Ya offline HTML file: <input type="file" onChange={file} /></label></div>
    <div className="row">
      <select aria-label="Device preset" value={i} onChange={e => setI(+e.target.value)}>{PRESETS.map((p, n) => <option key={p[0]} value={n}>{p[0]} ({p[1]}×{p[2]})</option>)}</select>
      <button onClick={() => setRot(!rot)}>Rotate</button>
      <select aria-label="Zoom" value={zoom} onChange={e => setZoom(e.target.value)}><option value="fit">Fit screen</option><option value="1">100%</option><option value="0.75">75%</option><option value="0.5">50%</option><option value="0.33">33%</option></select>
      <span className="dim">{w}×{h} @ {Math.round(s * 100)}%</span>
    </div>
    {src ? <div className="stage"><div className="device" style={{ width: w * s + 24, height: h * s + 24 }}>
      <iframe title="preview" src={src} sandbox={src.startsWith('http') && new URL(src, location.href).origin !== location.origin ? 'allow-scripts allow-forms allow-popups allow-same-origin' : 'allow-scripts allow-forms allow-popups'} style={{ width: w, height: h, transform: `scale(${s})`, transformOrigin: '0 0' }} />
    </div></div> : <p className="dim">URL ya HTML file do. Jo sites iframe block karti hain unke liye Web test tab use karo.</p>}
  </div>;
}

function Apk({ done, online }) {
  const [target, setTarget] = useState(''), [source, setSource] = useState('apk-pure');
  const [busy, setBusy] = useState(false), [err, setErr] = useState(''), [over, setOver] = useState(false), [local, setLocal] = useState([]), [step, setStep] = useState('');
  const input = useRef();
  const run = async fn => { setBusy(true); setErr(''); try { if ((await fn()) !== 'local') done(); } catch (e) { setErr(e.message); } setBusy(false); };
  const upload = files => run(async () => {
    if (!files.length) throw new Error('Koi file select nahi hui.');
    const bad = files.filter(f => !/\.(apk|apks|xapk|apkm)$/i.test(f.name));
    if (bad.length) throw new Error('Sirf .apk, .apks, .xapk ya .apkm files chalti hain. Ye nahi chali: ' + bad.map(f => f.name).join(', '));
    if (online !== true) {   // no backend: check right here in the browser
      setLocal([]); const out = [];
      for (const f of files) { try { out.push(await analyzeApk(f, setStep)); } catch (e) { out.push({ file: f.name, error: e.message }); } setLocal([...out]); }
      setStep(''); return 'local';
    }
    for (const f of files) { const b = new FormData(); b.append('file', f); await api('/upload', { method: 'POST', body: b }); }
  });
  return <>
    <div className="card"><h2>Upload APK (offline bhi)</h2>
      <div className={'drop' + (over ? ' over' : '')} role="button" tabIndex={0} aria-label="Upload APK files" onClick={() => input.current.click()} onKeyDown={e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); input.current.click(); } }}
        onDragOver={e => { e.preventDefault(); setOver(true); }} onDragLeave={() => setOver(false)}
        onDrop={e => { e.preventDefault(); setOver(false); upload([...e.dataTransfer.files]); }}>
        {busy ? (step || 'Working…') : 'Files yahan drop karo ya click karo'}
        <div className="dim">.apk · .apks · .xapk · .apkm · multiple files</div>
      </div>
      <input ref={input} type="file" multiple hidden onChange={e => { upload([...e.target.files]); e.target.value = ''; }} />
    </div>
    <div className="card"><h2>Play Store / F-Droid / direct link</h2>
      <form className="row" onSubmit={e => { e.preventDefault(); run(() => api('/fetch', { method: 'POST', body: { target, source } })); }}>
        <input type="text" placeholder="Play Store link, com.example.app, ya https://…/app.apk" value={target} onChange={e => setTarget(e.target.value)} />
        <select aria-label="Store source" value={source} onChange={e => setSource(e.target.value)}><option value="apk-pure">APKPure</option><option value="f-droid">F-Droid</option></select>
        <button className="primary" disabled={busy || !target}>Fetch + analyze</button>
      </form>
    </div>
    {err && <div className="msg">{err}</div>}
    {online !== true && <p className="dim">Backend chal nahi raha, isliye file seedha is browser mein check hoti hai (kuch upload nahi hota). Link se fetch aur emulator test ke liye <code>./run.sh start</code> chalao.</p>}
    {local.map((r, n) => <LocalApk key={n} r={r} />)}
  </>;
}

const fmtSize = n => n > 1048576 ? (n / 1048576).toFixed(1) + ' MB' : Math.round(n / 1024) + ' KB';
function LocalApk({ r }) {
  if (r.error) return <div className="card"><h2>{r.file}</h2><div className="msg">{r.error}</div></div>;
  const sev = ['critical', 'high', 'medium', 'low'];
  const F = [...r.findings].sort((x, y) => sev.indexOf(x.severity) - sev.indexOf(y.severity));
  return <div className="card"><h2>{r.package} <span className="dim">{r.versionName} ({r.versionCode})</span></h2>
    <p className="dim">{r.file} · {fmtSize(r.size)} · checked in your browser, nothing uploaded{r.bundle ? ' · bundle with ' + r.bundle.parts.length + ' parts, base APK checked' : ''}</p>
    <div className="checks">
      <div><b>{r.minSdk ?? '?'} → {r.targetSdk ?? '?'}</b><span>Min and target SDK</span></div>
      <div><b>{r.permissions.length}</b><span>Permissions, {r.dangerous.length} sensitive</span></div>
      <div><b>{r.components}</b><span>Components, {r.exported} exported</span></div>
      <div><b>{r.abis.length ? r.abis.join(', ') : 'none'}</b><span>Native code (ABIs), {r.dex} dex</span></div>
    </div>
    {r.sha256 && <p className="dim">SHA-256 <code>{r.sha256}</code></p>}
    <h3>Findings <span className="dim">({F.length}, {r.filesScanned} files scanned for keys)</span></h3>
    {F.length ? F.map((f, n) => <div key={n} className={'finding ' + f.severity}><b>{f.severity}</b> {f.title}<div className="dim">Fix: {f.fix}</div></div>) : <p className="ok">Koi issue nahi mila.</p>}
    {r.trackers?.length > 0 && <><h3>Ad / analytics SDKs found</h3><div className="chips">{r.trackers.map(t => <span key={t} className="shot">{t}</span>)}</div><p className="dim">Matched by class name against a short list, so other SDKs may exist.</p></>}
    {r.deepLinks?.length > 0 && <details><summary>{r.deepLinks.length} deep links</summary><pre>{r.deepLinks.map(l => l.url + (l.autoVerify ? '  (verified)' : '')).join('\n')}</pre></details>}
    {r.dangerous.length > 0 && <><h3>Sensitive permissions</h3><div className="chips">{r.dangerous.map(p => <span key={p} className="shot">{p.replace('android.permission.', '')}</span>)}</div></>}
    <details><summary>All {r.permissions.length} permissions</summary><pre>{r.permissions.join('\n')}</pre></details>
  </div>;
}

function Web({ done }) {
  const [url, setUrl] = useState(''), [b, setB] = useState(['chromium']), [d, setD] = useState(['iPhone 15', 'Pixel 7', 'Desktop FHD']);
  const [dark, setDark] = useState(false), [locale, setLocale] = useState('en-US'), [err, setErr] = useState('');
  const flip = (set, v) => set(a => a.includes(v) ? a.filter(x => x !== v) : [...a, v]);
  const go = async () => { setErr(''); try { await api('/web', { method: 'POST', body: { url, browsers: b, devices: d, dark, locale } }); done(); } catch (e) { setErr(e.message); } };
  return <div className="card"><h2>Cross-browser website test</h2>
    <div className="row"><input type="text" placeholder="https://your-site.com" value={url} onChange={e => setUrl(e.target.value)} /></div>
    <p className="dim">Browsers</p>
    <div className="row">{ENGINES.map(([k, n]) => <button key={k} className={b.includes(k) ? 'on' : ''} onClick={() => flip(setB, k)}>{n}</button>)}</div>
    <p className="dim">Devices</p>
    <div className="row">{DEVICES.map(k => <button key={k} className={d.includes(k) ? 'on' : ''} onClick={() => flip(setD, k)}>{k}</button>)}
      <button onClick={() => setD(d.length === DEVICES.length ? [] : DEVICES)}>All / none</button></div>
    <div className="row"><label><input type="checkbox" checked={dark} onChange={e => setDark(e.target.checked)} /> Dark mode</label>
      <select aria-label="Language" value={locale} onChange={e => setLocale(e.target.value)}>{['en-US','ur-PK','hi-IN','ar-SA','de-DE'].map(l => <option key={l}>{l}</option>)}</select>
      <button className="primary" disabled={!url || !b.length || !d.length} onClick={go}>Run {b.length * d.length} tests</button></div>
    {err && <div className="msg">{err}</div>}
  </div>;
}

function Result({ j }) {
  const r = j.result;
  if (j.status === 'failed') return <div className="msg">{j.error}</div>;
  if (!r) return null;
  if (j.kind === 'visual' || j.kind === 'flow') return <V3Result j={j} />;
  if (j.kind === 'audit') return <><AuditResult r={r} /><Ai api={api} id={j.id} /></>;
  if (j.kind === 'web') return <div className="shots">{r.results.map((t, n) => <div className="shot" key={n}>
    {t.screenshot && <a href={t.screenshot} target="_blank" rel="noreferrer"><img src={t.screenshot} alt="" /></a>}
    <div><b>{t.device}</b> · {t.browser}</div>
    {t.error ? <div className="bad">{t.error}</div> : <>
      <div className={t.status < 400 ? 'ok' : 'bad'}>HTTP {t.status} · {t.load_ms} ms</div>
      <div className={t.overflow ? 'bad' : 'ok'}>{t.overflow ? 'Horizontal overflow' : 'No overflow'}</div>
      <details><summary>{t.console_errors.length} console errors · {t.failed_requests.length} failed requests</summary>
        <pre>{[...t.console_errors, ...t.failed_requests].join('\n') || 'Clean'}</pre></details></>}
  </div>)}</div>;
  return <><ApkSecurity items={r.security} trackers={r.trackers} links={r.deep_links} abis={r.native_abis} /><Ai api={api} id={j.id} /><details><summary>{r.app_name} · {r.package} · v{r.version} · {r.size_mb} MB · SDK {r.min_sdk}→{r.target_sdk} · {r.dangerous.length} dangerous permissions</summary>
    <pre>{JSON.stringify(r, null, 2)}</pre></details></>;
}

function History({ jobs, reload }) {
  const del = async id => { if (!confirm('Delete this test?')) return; try { await api('/jobs/' + id, { method: 'DELETE' }); reload(); } catch (e) { alert(e.message); } };
  const save = j => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(j, null, 2)], { type: 'application/json' })); a.download = `report-${j.id}.json`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href)); };
  const [diffs, setDiffs] = useState({});
  const showDiff = async id => { try { const r = await api(`/jobs/${id}/diff`); setDiffs(x => ({ ...x, [id]: { r } })); } catch (e) { setDiffs(x => ({ ...x, [id]: { err: e.message } })); } };
  if (!jobs.length) return <div className="card dim">Abhi koi test nahi chala.</div>;
  return jobs.map(j => <div className="card" key={j.id}>
    <div className="row"><b style={{ flex: 1, overflowWrap: 'anywhere' }}>{j.label}</b>
      <span className={j.status === 'done' ? 'ok' : j.status === 'failed' ? 'bad' : 'dim'}>{j.status}</span>
      <button onClick={() => save(j)}>Report</button>{j.kind === 'audit' && j.status === 'done' && <button onClick={() => showDiff(j.id)}>Compare with previous</button>}{j.status === 'done' && <a className="btnlink" href={`/api/jobs/${j.id}/report`} target="_blank" rel="noreferrer">Client report</a>}<button onClick={() => del(j.id)}>Delete</button></div>
    {diffs[j.id]?.err && <div className="msg">{diffs[j.id].err}</div>}{diffs[j.id]?.r && <AuditDiff d={diffs[j.id].r} />}
    <Result j={j} /></div>);
}

function Devices({ jobs }) {
  const [list, setList] = useState([]), [serial, setSerial] = useState(''), [job, setJob] = useState('');
  const [out, setOut] = useState(''), [addr, setAddr] = useState(''), [text, setText] = useState(''), [frame, setFrame] = useState(0);
  const start = useRef();
  const load = useCallback(async () => {
    try { const l = await api('/devices'); setList(l); setSerial(s => l.some(x => x.serial === s) ? s : (l.find(x => x.state === 'device')?.serial || '')); }
    catch (e) { setOut(e.message); }
  }, []);
  useEffect(() => { load(); }, [load]);
  const act = async (action, extra = {}) => {
    setOut(action + '…');
    try { const r = await api(`/devices/${encodeURIComponent(serial)}/action`, { method: 'POST', body: { action, job, ...extra } }); setOut(r.output || 'OK'); setFrame(f => f + 1); }
    catch (e) { setOut(e.message); }
  };
  const connect = async () => { try { setOut((await api('/devices/connect', { method: 'POST', body: { address: addr } })).output); load(); } catch (e) { setOut(e.message); } };
  const pt = e => { const im = e.currentTarget, b = im.getBoundingClientRect();
    return { x: Math.round((e.clientX - b.left - im.clientLeft) * im.naturalWidth / im.clientWidth), y: Math.round((e.clientY - b.top - im.clientTop) * im.naturalHeight / im.clientHeight) }; };
  const up = e => { const a = start.current, z = pt(e); if (!a) return; start.current = null;
    Math.hypot(a.x - z.x, a.y - z.y) < 15 ? act('tap', z) : act('swipe', { ...a, x2: z.x, y2: z.y }); };
  const apps = jobs.filter(j => j.installable && j.status === 'done');
  return <div className="split">
    <div>{serial
      ? <img className="phone" alt="device screen" draggable="false" src={`/api/devices/${encodeURIComponent(serial)}/screen?f=${frame}`}
          onLoad={() => setTimeout(() => setFrame(f => f + 1), 700)} onError={() => setTimeout(() => setFrame(f => f + 1), 3000)}
          onPointerDown={e => { e.currentTarget.setPointerCapture(e.pointerId); start.current = pt(e); }} onPointerUp={up} />
      : <div className="card dim">Koi device online nahi. Emulator: ./run.sh android. Phone: Wireless debugging on karke IP:port connect karo.</div>}</div>
    <div>
      <div className="card"><h2>Device</h2>
        <div className="row"><select aria-label="Connected device" value={serial} onChange={e => setSerial(e.target.value)}><option value="">Select device</option>{list.map(d => <option key={d.serial} value={d.serial}>{d.serial} ({d.state})</option>)}</select><button onClick={load}>Refresh</button></div>
        <div className="row"><input type="text" placeholder="192.168.1.5:5555" value={addr} onChange={e => setAddr(e.target.value)} /><button onClick={connect} disabled={!addr}>Connect WiFi</button></div>
        <div className="row">{['BACK','HOME','APP_SWITCH','ENTER','DEL','POWER','VOLUME_UP','VOLUME_DOWN'].map(k => <button key={k} disabled={!serial} onClick={() => act('key', { key: k })}>{k.replace('_', ' ')}</button>)}</div>
        <div className="row"><input type="text" placeholder="Device pe text type karo" value={text} onChange={e => setText(e.target.value)} /><button disabled={!serial || !text} onClick={() => act('text', { text })}>Send</button></div>
      </div>
      <div className="card"><h2>App</h2>
        <div className="row"><select aria-label="Analyzed APK" value={job} onChange={e => setJob(e.target.value)}><option value="">Select analyzed APK</option>{apps.map(j => <option key={j.id} value={j.id}>{j.result.package} ({j.label})</option>)}</select></div>
        <div className="row">{[['install','Install'],['launch','Launch'],['stress','Monkey stress test'],['uninstall','Uninstall']].map(([k, n]) => <button key={k} disabled={!serial || !job} onClick={() => act(k)}>{n}</button>)}
          <button disabled={!serial} onClick={() => act('logcat')}>Logcat</button><button disabled={!serial} onClick={() => act('crashes')}>Crashes</button></div>
        {out && <pre>{out}</pre>}
      </div>
    </div>
  </div>;
}

const TABS = ['Preview', 'All devices', 'Bug finder', 'APK test', 'Web test', 'Visual diff', 'Flows', 'Monitors', 'Devices', 'History'];
const GROUPS = [['Explore', ['Preview', 'All devices']], ['Test', ['Bug finder', 'APK test', 'Web test', 'Visual diff', 'Flows']], ['Operate', ['Monitors', 'Devices', 'History']]];
const ICONS = { 'Preview': 'M3 5h18v11H3zM8 20h8M12 16v4', 'All devices': 'M7 3h10v18H7zM11 18h2', 'Bug finder': 'M9 9h6v8a3 3 0 0 1-6 0zM9 12H5M15 12h4M9 15H5M15 15h4M10 6l-2-2M14 6l2-2',
  'APK test': 'M5 8h14v11H5zM8 8a4 4 0 0 1 8 0M9 13h.01M15 13h.01', 'Web test': 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18',
  'Visual diff': 'M4 4h8v16H4zM12 4h8v16h-8z', 'Flows': 'M5 5h5v5H5zM14 14h5v5h-5zM10 7.5h4a2 2 0 0 1 2 2V14', 'Monitors': 'M3 12h4l3-8 4 16 3-8h4',
  'Devices': 'M8 2h8v20H8zM12 18h.01', 'History': 'M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5M12 8v5l3 2' };
const SUB = { 'Preview': 'See any page at real phone, tablet and desktop sizes. Paste a link or open a local HTML file.',
  'All devices': 'Preview one page on every device profile at once, drawn to scale.', 'Bug finder': 'One audit across bugs, UI and UX, accessibility, SEO, GEO, AEO, performance and security.',
  'APK test': 'Upload an Android app or fetch one from a store link, then run a security scan.', 'Web test': 'Run a page across browsers and devices and compare the results.',
  'Visual diff': 'Compare two versions of a page and see exactly what changed.', 'Flows': 'Build a login or checkout test with no code and see where it breaks.',
  'Monitors': 'Re-check a page on a schedule and get an alert when the score drops.', 'Devices': 'Control a connected Android emulator or phone from the browser.', 'History': 'Every test you have run, with reports you can share.' };
const SOCIALS = [['YouTube', 'https://www.youtube.com/@AutomateWithMusfiraai'], ['LinkedIn', 'https://www.linkedin.com/in/musfira-ai-b3218b39b'], ['Instagram', 'https://instagram.com/musma_n55'], ['GitHub', 'https://github.com/musman550'], ['musfiraai.com', 'https://musfiraai.com']];
const Icon = ({ d }) => <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d={d} /></svg>;
const Mark = () => <svg viewBox="0 0 32 32" aria-hidden="true" focusable="false"><circle cx="16" cy="16" r="13" fill="none" stroke="#c6a667" strokeWidth="1.6" strokeDasharray="1.2 2.4" /><path d="M10 16.5l4 4 8-9" fill="none" stroke="#c6a667" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" /></svg>;
const store = { get: () => { try { return localStorage.getItem('apptester-theme'); } catch { return null; } }, set: v => { try { localStorage.setItem('apptester-theme', v); } catch { /* ignore */ } } };
export default function App() {
  // a file dropped outside a drop zone must never make the browser open or download it and leave the app
  useEffect(() => { const stop = e => { if (e.dataTransfer && [...(e.dataTransfer.types || [])].includes('Files')) e.preventDefault(); };
    window.addEventListener('dragover', stop); window.addEventListener('drop', stop);
    return () => { window.removeEventListener('dragover', stop); window.removeEventListener('drop', stop); }; }, []);
  const [tab, setTab] = useState('Preview'), [jobs, setJobs] = useState([]), [online, setOnline] = useState(null), [open, setOpen] = useState(false);
  const [theme, setTheme] = useState(() => store.get() || document.documentElement.dataset.theme || 'dark');
  useEffect(() => { document.documentElement.dataset.theme = theme; store.set(theme); }, [theme]);
  const reload = useCallback(async () => {
    try { setJobs(await api('/jobs')); setOnline(true); } catch { setOnline(false); }
  }, []);
  useEffect(() => { reload(); const t = setInterval(reload, 3000); return () => clearInterval(t); }, [reload]);
  const done = () => { reload(); setTab('History'); };
  const pick = t => { setTab(t); setOpen(false); window.scrollTo(0, 0); };
  const toggle = <button className="theme" onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')} aria-label={theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'}>
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d={theme === 'dark' ? 'M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8z' : 'M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z'} /></svg>{theme === 'dark' ? 'Light theme' : 'Dark theme'}</button>;
  return <>
    <a className="skip" href="#main">Skip to content</a>
    <div className="shell">
      <aside className={open ? 'open' : ''} aria-label="Sidebar">
        <div className="brand"><Mark />Probelume</div>
        <nav aria-label="Tools">{GROUPS.map(([g, ts]) => <div key={g}><div className="group">{g}</div>
          {ts.map(t => <button key={t} className={t === tab ? 'on' : ''} aria-current={t === tab ? 'page' : undefined} onClick={() => pick(t)}><Icon d={ICONS[t]} />{t}</button>)}</div>)}</nav>
        <div className="side-foot">
          <div className={'status ' + (online === null ? '' : online ? 'up' : 'down')} role="status"><i />{online === null ? 'Connecting' : online ? 'Backend connected' : 'Backend offline'}</div>
          {toggle}<div className="follow" aria-label="Follow the author">{SOCIALS.map(([n, u]) => <a key={n} href={u} target="_blank" rel="noopener noreferrer">{n}</a>)}</div><a className="sitelink" href={location.pathname.endsWith('demo.html') ? './' : '/site/'}>Website</a>
        </div>
      </aside>
      {open && <div className="scrim" onClick={() => setOpen(false)} />}
      <div className="content">
        <header className="top"><div className="brand"><Mark />Probelume</div>
          <button onClick={() => setOpen(true)} aria-label="Open menu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" /></svg></button></header>
        <main id="main">
          <h1 className="pagetitle">{tab}</h1><p className="pagesub">{SUB[tab]}</p>
          {online === false && tab !== 'Preview' && tab !== 'All devices' && <div className="notice">Backend connected nahi. Project folder me chalao: <code>./run.sh start</code> phir http://localhost:8000 kholo.</div>}
          {tab === 'Preview' && <Preview />}
          {tab === 'All devices' && <AllDevices />}
          {tab === 'Bug finder' && <BugFinder api={api} done={done} />}
          {tab === 'APK test' && <Apk done={done} online={online} />}
          {tab === 'Web test' && <Web done={done} />}
          {tab === 'Visual diff' && <Visual api={api} done={done} />}
          {tab === 'Flows' && <Flows api={api} done={done} />}
          {tab === 'Monitors' && <Monitors api={api} />}
          {tab === 'Devices' && <Devices jobs={jobs} />}
          {tab === 'History' && <History jobs={jobs} reload={reload} />}
        </main>
      </div>
    </div>
  </>;
}
