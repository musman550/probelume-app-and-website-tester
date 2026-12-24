"""v3: visual regression, no-code flows, scheduled monitors + alerts, client reports, password."""
import base64, hmac, html, os, re, threading, time
from urllib.parse import urlparse
import requests
from bson import ObjectId
from flask import Blueprint, Response, abort, jsonify, request
from config import BROWSER_URL, QUEUE, SHOTS, db, r

ACTIONS = {"goto", "click", "fill", "press", "expect_text", "expect_url", "wait"}

def check_url(u):
    if not isinstance(u, str) or urlparse(u).scheme not in ("http", "https"):
        abort(400, "URL must start with http:// or https://")
    return u

def clean(kind, b):
    """Validate user input for a job kind; return (input, label)."""
    device = b.get("device") or "iPhone 15"
    if kind == "audit":
        u = check_url(b.get("url")); return {"url": u, "device": device}, "Audit: " + u
    if kind == "visual":
        a, z = check_url(b.get("url_a")), check_url(b.get("url_b"))
        try: mx = float(b.get("max_percent", 0.5))
        except (TypeError, ValueError): abort(400, "allowed difference must be a number")
        return {"url_a": a, "url_b": z, "device": device, "max_percent": mx}, f"Visual: {a} vs {z}"
    if kind == "flow":
        u, steps = check_url(b.get("url")), b.get("steps")
        if not isinstance(steps, list) or not steps: abort(400, "add at least one step")
        for s in steps:
            if not isinstance(s, dict) or s.get("action") not in ACTIONS: abort(400, "invalid step action")
        return {"url": u, "device": device, "steps": steps}, "Flow: " + u
    abort(400, "kind must be audit, visual or flow")

def submit(kind, inp, label, **extra):
    _id = db.jobs.insert_one({"kind": kind, "input": inp, "label": label, "status": "queued",
                              "created": time.time(), **extra}).inserted_id
    r.lpush(QUEUE, str(_id))
    return str(_id)

# ---------- worker side ----------
def run_browser_job(job):
    res = requests.post(f"{BROWSER_URL}/{job['kind']}", json={**job["input"], "job": str(job["_id"])}, timeout=None)
    if not res.ok:
        raise RuntimeError(res.json().get("error", res.text))
    return res.json(), None

def verdict(job, upd, mon):
    if upd["status"] != "done": return False, upd.get("error", "test failed")
    res = upd["result"]
    if job["kind"] == "audit":
        if res.get("status", 200) >= 400:
            return False, f"page returned HTTP {res['status']}"
        return res["overall"] >= mon["min_score"], f"score {res['overall']} (minimum {mon['min_score']})"
    if res.get("passed"): return True, "passed"
    if job["kind"] == "flow":
        bad = next(s for s in res["steps"] if not s["ok"])
        return False, f"step '{bad['action']}' failed: {bad.get('error', '')}"
    return False, f"{res['percent']}% of pixels changed"

def on_finish(job, upd):
    if not job.get("monitor"): return
    mon = db.monitors.find_one({"_id": job["monitor"]})
    if not mon: return
    ok, why = verdict(job, upd, mon)
    before = mon.get("ok")
    change = {"ok": ok, "detail": why[:500], "checked": time.time()}
    hook = os.getenv("ALERT_WEBHOOK_URL")
    if hook and ((not ok and before is not False) or (ok and before is False)):
        msg = f"{'RECOVERED' if ok else 'FAILING'}: {mon['name']} - {why[:500]}"
        try:
            requests.post(hook, json={"text": msg, "content": msg}, timeout=15).raise_for_status()
            change["alert_error"] = ""
        except requests.RequestException as e:
            change["alert_error"] = f"alert not delivered: {type(e).__name__}"   # no URL: it is a secret
            change["ok"] = before   # keep old state so the alert is retried on the next run
    db.monitors.update_one({"_id": mon["_id"]}, {"$set": change})

def tick(now=None):
    now = now or time.time()
    for m in list(db.monitors.find({"next_run": {"$lte": now}})):
        if db.jobs.find_one({"monitor": m["_id"], "status": {"$in": ["queued", "running"]}}): continue
        submit(m["kind"], m["input"], f"[{m['name']}]", monitor=m["_id"])
        db.monitors.update_one({"_id": m["_id"]}, {"$set": {"next_run": now + m["every_min"] * 60}})

def start_scheduler():
    def loop():
        while True:
            try: tick()
            except Exception as e: print(f"scheduler: {type(e).__name__}: {e}", flush=True)
            time.sleep(15)
    threading.Thread(target=loop, daemon=True).start()

# ---------- client report ----------
def render_report(j, brand):
    e = lambda x: html.escape(str(x), quote=True)
    res, rows, imgs = j.get("result") or {}, "", []
    if j["kind"] == "audit":
        rows = "<h2>Scores</h2><table>" + "".join(f"<tr><td>{e(k)}</td><td><b>{e(v)}</b>/100</td></tr>" for k, v in {"overall": res["overall"], **res["scores"]}.items()) + "</table><h2>Findings</h2>"
        rows += "".join(f"<div class='f {e(f['severity'])}'><small>{e(f['severity']).upper()} · {e(f['category'])}</small><h3>{e(f['title'])}</h3><pre>{e(f['detail'])}</pre><p><b>Fix:</b> {e(f['fix'])}</p></div>" for f in res["findings"])
        imgs = ["audit.png"]
    elif j["kind"] == "flow":
        rows = "<h2>Steps</h2><table>" + "".join(f"<tr><td>{'PASS' if s['ok'] else 'FAIL'}</td><td>{e(s['action'])}</td><td>{e(s.get('target', ''))}</td><td>{e(s['ms'])} ms</td><td>{e(s.get('error', ''))}</td></tr>" for s in res["steps"]) + "</table>"
        imgs = ["flow.png"]
    elif j["kind"] == "visual":
        rows = f"<h2>Result: {'PASS' if res['passed'] else 'CHANGED'}</h2><p>{e(res['percent'])}% of pixels differ.</p>"
        imgs = ["before.png", "after.png", "diff.png"]
    elif j["kind"] == "web":
        rows = "<h2>Runs</h2><table>" + "".join(f"<tr><td>{e(t['device'])}</td><td>{e(t['browser'])}</td><td>{e(t.get('error') or t.get('status'))}</td></tr>" for t in res["results"]) + "</table>"
    else:
        rows = "<h2>App</h2><table>" + "".join(f"<tr><td>{e(k)}</td><td>{e(res.get(k))}</td></tr>" for k in ("app_name", "package", "version", "min_sdk", "target_sdk", "size_mb", "sha256")) + "</table><h2>Security findings</h2>"
        rows += "".join(f"<div class='f {e(f['severity'])}'><small>{e(f['severity']).upper()}</small><h3>{e(f['title'])}</h3><p><b>Fix:</b> {e(f['fix'])}</p></div>" for f in res.get("security", []))
    pics = ""
    for name in imgs:
        p = SHOTS / str(j["_id"]) / name
        if p.is_file():
            pics += f"<figure><img src='data:image/png;base64,{base64.b64encode(p.read_bytes()).decode()}'><figcaption>{e(name[:-4])}</figcaption></figure>"
    when = time.strftime("%d %b %Y", time.localtime(j.get("finished") or j["created"]))
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>{e(brand)} test report</title><style>
body{{font:15px/1.55 system-ui;color:#17203a;max-width:860px;margin:32px auto;padding:0 18px}}
header{{border-bottom:3px solid #12a870;padding-bottom:12px}}header small{{color:#5b6785}}
table{{border-collapse:collapse;width:100%}}td{{border-bottom:1px solid #e3e7f0;padding:7px;vertical-align:top}}
.f{{border:1px solid #e3e7f0;border-left:4px solid #9aa5c0;border-radius:6px;padding:8px 14px;margin:10px 0;break-inside:avoid}}
.f h3{{margin:2px 0 6px;font-size:15px}}.critical,.high{{border-left-color:#d64545}}.medium{{border-left-color:#e2a100}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}}figure{{margin:18px 0}}img{{max-width:100%;max-height:760px;border:1px solid #e3e7f0}}
@media print{{body{{margin:0}}}}</style>
<header><h1>{e(brand)}: test report</h1><small>{e(j['label'])} · {e(when)} · report {e(j['_id'])}</small></header>
{rows}{pics}</html>"""

# ---------- audit diff ----------
def finding_key(f):
    """Same finding across runs: category plus title with every number masked ("5 broken images" == "3 broken images")."""
    return f["category"], re.sub(r"\d+(\.\d+)?", "#", f["title"])

def diff_audits(after, before):
    a = {finding_key(f): f for f in after["findings"]}
    b = {finding_key(f): f for f in before["findings"]}
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    pick = lambda keys, src: sorted((src[k] for k in keys), key=lambda f: order.get(f["severity"], 9))
    brief = lambda f: {"category": f["category"], "severity": f["severity"], "title": f["title"]}
    return {"score_delta": after["overall"] - before["overall"],
            "before": {"overall": before["overall"], "scores": before["scores"]},
            "after": {"overall": after["overall"], "scores": after["scores"]},
            "category_delta": {c: after["scores"][c] - before["scores"].get(c, after["scores"][c]) for c in after["scores"]},
            "new": [brief(f) for f in pick(a.keys() - b.keys(), a)],
            "fixed": [brief(f) for f in pick(b.keys() - a.keys(), b)],
            "unchanged": [brief(f) for f in pick(a.keys() & b.keys(), a)]}

# ---------- api side ----------
def public_monitor(m):
    m["id"] = str(m.pop("_id")); return m

def register(app, get_job):
    @app.before_request
    def password():
        pw = os.getenv("APP_PASSWORD")
        if not pw or request.path.startswith("/site/"): return
        a = request.authorization
        if a and a.password is not None and hmac.compare_digest(a.password.encode(), pw.encode()): return
        return Response("Password required", 401, {"WWW-Authenticate": 'Basic realm="Probelume"'})

    bp = Blueprint("v3", __name__)

    @bp.post("/api/visual")
    def visual():
        return jsonify(id=submit("visual", *clean("visual", request.get_json()))), 202

    @bp.post("/api/flow")
    def flow():
        return jsonify(id=submit("flow", *clean("flow", request.get_json()))), 202

    @bp.get("/api/monitors")
    def monitors():
        return jsonify([public_monitor(m) for m in db.monitors.find().sort("created", -1)])

    @bp.post("/api/monitors")
    def add_monitor():
        b = request.get_json()
        kind = b.get("kind")
        inp, label = clean(kind, b)
        try: every, score = int(b.get("every_min", 60)), int(b.get("min_score", 70))
        except (TypeError, ValueError): abort(400, "interval and minimum score must be numbers")
        if every < 1 or not 0 <= score <= 100: abort(400, "interval: 1+ minutes, score: 0-100")
        _id = db.monitors.insert_one({"name": (b.get("name") or label)[:200], "kind": kind, "input": inp, "every_min": every,
              "min_score": score, "created": time.time(), "next_run": time.time(), "ok": None, "detail": ""}).inserted_id
        return jsonify(id=str(_id)), 201

    @bp.delete("/api/monitors/<mid>")
    def del_monitor(mid):
        if not db.monitors.delete_one({"_id": ObjectId(mid)}).deleted_count: abort(404, "monitor not found")
        db.jobs.update_many({"monitor": ObjectId(mid)}, {"$unset": {"monitor": ""}})
        return {"ok": True}

    @bp.get("/api/jobs/<jid>/diff")
    def diff(jid):
        """Compare an audit with another run (?against=<job id>) or, by default, the latest earlier run of the same page and device."""
        j = get_job(jid)
        if j["kind"] != "audit" or j["status"] != "done": abort(409, "only a finished audit can be compared")
        other = request.args.get("against")
        if other:
            if not ObjectId.is_valid(other): abort(400, "against must be a job id")
            o = get_job(other)
            if o["kind"] != "audit" or o["status"] != "done": abort(409, "the other job must be a finished audit")
        else:
            o = db.jobs.find_one({"kind": "audit", "status": "done", "input.url": j["input"]["url"],
                                  "input.device": j["input"].get("device"), "created": {"$lt": j["created"]}}, sort=[("created", -1)])
            if not o: abort(404, "no earlier run of this page on this device to compare with")
        return jsonify(against=str(o["_id"]), **diff_audits(j["result"], o["result"]))

    @bp.get("/api/jobs/<jid>/report")
    def report(jid):
        j = get_job(jid)
        if j["status"] != "done": abort(409, "wait until the test is done")
        return Response(render_report(j, request.args.get("brand") or "Probelume"), mimetype="text/html",
                        headers={"Content-Security-Policy": "default-src 'none'; img-src data:; style-src 'unsafe-inline'"})

    app.register_blueprint(bp)
