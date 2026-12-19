import { useCallback, useEffect, useState } from 'react';
import catalog from './devices.json';

const Device = ({ value, set }) => <select value={value} onChange={e => set(e.target.value)} aria-label="device">{catalog.map(d => <option key={d[0]}>{d[0]}</option>)}</select>;
const fix = u => (!u || /^https?:\/\//.test(u) ? u : 'https://' + u);
const ACTIONS = [['click', 'Click', 'text=Login ya #submit', ''], ['fill', 'Type', '#email', 'test@example.com'], ['press', 'Key press', '', 'Enter'], ['expect_text', 'Text nazar aye', '', 'Welcome'], ['expect_url', 'URL me ho', '', '/dashboard'], ['goto', 'Page kholo', '', '/pricing'], ['wait', 'Wait (ms)', '', '1000']];

function Steps({ steps, set }) {
  const edit = (i, k, v) => set(steps.map((s, n) => n === i ? { ...s, [k]: v } : s));
  return <>{steps.map((s, i) => { const a = ACTIONS.find(x => x[0] === s.action);
    return <div className="row step" key={i}><span className="dim">{i + 1}.</span>
      <select value={s.action} onChange={e => edit(i, 'action', e.target.value)} aria-label="action">{ACTIONS.map(x => <option key={x[0]} value={x[0]}>{x[1]}</option>)}</select>
      {a[2] && <input type="text" placeholder={a[2]} value={s.target || ''} onChange={e => edit(i, 'target', e.target.value)} aria-label="target" />}
      {a[3] && <input type="text" placeholder={a[3]} value={s.value || ''} onChange={e => edit(i, 'value', e.target.value)} aria-label="value" />}
      <button onClick={() => set(steps.filter((_, n) => n !== i))} aria-label="remove step">✕</button></div>; })}
    <div className="row"><button onClick={() => set([...steps, { action: 'click' }])}>+ Step add karo</button></div></>;
}

export function Visual({ api, done }) {
  const [a, setA] = useState(''), [b, setB] = useState(''), [device, setDevice] = useState('Desktop Chrome'), [max, setMax] = useState(0.5), [err, setErr] = useState('');
  const go = async e => { e.preventDefault(); setErr('');
    try { await api('/visual', { method: 'POST', body: { url_a: fix(a), url_b: fix(b), device, max_percent: max } }); done(); } catch (x) { setErr(x.message); } };
  return <div className="card"><h2>Visual regression</h2><p className="dim">Do pages compare karo (live vs staging). Jo pixel badla wo diff image me red hoga.</p>
    <form onSubmit={go}>
      <div className="row"><input type="text" placeholder="Before: https://your-site.com" value={a} onChange={e => setA(e.target.value)} /></div>
      <div className="row"><input type="text" placeholder="After: https://staging.your-site.com" value={b} onChange={e => setB(e.target.value)} /></div>
      <div className="row"><Device value={device} set={setDevice} /><label className="dim">Allowed difference % <input type="number" step="0.1" min="0" value={max} onChange={e => setMax(e.target.value)} /></label>
        <button className="primary" disabled={!a || !b}>Compare</button></div>
    </form>{err && <div className="msg">{err}</div>}</div>;
}

export function Flows({ api, done }) {
  const [url, setUrl] = useState(''), [device, setDevice] = useState('Desktop Chrome'), [steps, setSteps] = useState([{ action: 'expect_text' }]), [err, setErr] = useState('');
  const go = async () => { setErr(''); try { await api('/flow', { method: 'POST', body: { url: fix(url), device, steps } }); done(); } catch (x) { setErr(x.message); } };
  return <div className="card"><h2>No-code test flow</h2><p className="dim">Login, signup, checkout: steps banao, Probelume browser me chala ke batayega kahan toota. Sirf test accounts use karo: steps history me save hote hain.</p>
    <div className="row"><input type="text" placeholder="Start URL: https://your-site.com/login" value={url} onChange={e => setUrl(e.target.value)} /><Device value={device} set={setDevice} /></div>
    <Steps steps={steps} set={setSteps} />
    <div className="row"><button className="primary" disabled={!url || !steps.length} onClick={go}>Run flow</button></div>
    {err && <div className="msg">{err}</div>}</div>;
}

export function Monitors({ api }) {
  const [list, setList] = useState([]), [err, setErr] = useState('');
  const [f, setF] = useState({ name: '', kind: 'audit', url: '', every_min: 60, min_score: 70 });
  const [steps, setSteps] = useState([{ action: 'expect_text' }]);
  const load = useCallback(() => api('/monitors').then(setList).catch(e => setErr(e.message)), [api]);
  useEffect(() => { load(); const t = setInterval(load, 5000); return () => clearInterval(t); }, [load]);
  const up = k => e => setF({ ...f, [k]: e.target.value });
  const add = async e => { e.preventDefault(); setErr('');
    try { await api('/monitors', { method: 'POST', body: { ...f, url: fix(f.url), ...(f.kind === 'flow' && { steps }) } }); load(); } catch (x) { setErr(x.message); } };
  const del = async id => { if (!confirm('Delete this monitor?')) return; try { await api('/monitors/' + id, { method: 'DELETE' }); load(); } catch (x) { setErr(x.message); } };
  return <><div className="card"><h2>Scheduled monitor</h2><p className="dim">Test khud baar baar chalega. ALERT_WEBHOOK_URL set ho to fail aur recover hone par Slack / Discord pe message aayega.</p>
    <form onSubmit={add}>
      <div className="row"><input type="text" placeholder="Name: Homepage" value={f.name} onChange={up('name')} />
        <select value={f.kind} onChange={up('kind')} aria-label="type"><option value="audit">Bug audit</option><option value="flow">Flow</option></select></div>
      <div className="row"><input type="text" placeholder="https://your-site.com" value={f.url} onChange={up('url')} /></div>
      {f.kind === 'flow' && <Steps steps={steps} set={setSteps} />}
      <div className="row"><label className="dim">Har <input type="number" min="1" value={f.every_min} onChange={up('every_min')} /> minute</label>
        {f.kind === 'audit' && <label className="dim">Minimum score <input type="number" min="0" max="100" value={f.min_score} onChange={up('min_score')} /></label>}
        <button type="submit" className="primary" disabled={!f.url}>Add monitor</button></div>
    </form>{err && <div className="msg">{err}</div>}</div>
    {list.map(m => <div className="card" key={m.id}><div className="row"><b style={{ flex: 1, overflowWrap: 'anywhere' }}>{m.name}</b>
      <span className={m.ok === true ? 'ok' : m.ok === false ? 'bad' : 'dim'}>{m.ok === true ? 'Healthy' : m.ok === false ? 'Failing' : 'Pending'}</span>
      <span className="dim">every {m.every_min} min</span><button type="button" onClick={() => del(m.id)}>Delete</button></div>
      {m.detail && <div className="dim">{m.detail}</div>}{m.alert_error && <div className="bad">{m.alert_error}</div>}</div>)}</>;
}

export function V3Result({ j }) {
  const r = j.result;
  if (j.kind === 'flow') return <div className="audit"><p className={r.passed ? 'ok' : 'bad'}>{r.passed ? `Passed: ${r.total} steps` : `Failed at step ${r.steps.length} of ${r.total}`}</p>
    {r.steps.map((s, n) => <details key={n} className={'finding ' + (s.ok ? '' : 'high')}><summary><span>{s.ok ? 'pass' : 'fail'}</span>{s.action} {s.target || s.value} · {s.ms} ms</summary>{s.error && <pre>{s.error}</pre>}</details>)}
    <p><a href={r.screenshot} target="_blank" rel="noreferrer">Screenshot dekho</a></p></div>;
  return <><p className={r.passed ? 'ok' : 'bad'}>{r.passed ? 'Passed' : 'Changed'}: {r.percent}% pixels different</p>
    <div className="shots">{['before', 'after', 'diff'].map(k => <a className="shot" key={k} href={r.images[k]} target="_blank" rel="noreferrer"><img src={r.images[k]} alt={k} /><b>{k}</b></a>)}</div></>;
}
