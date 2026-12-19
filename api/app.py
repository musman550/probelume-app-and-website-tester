"""Flask API + static React UI."""
import os, re, shutil, time, uuid
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from bson import ObjectId
from bson.errors import InvalidId
from flask import Flask, Response, abort, jsonify, request, send_from_directory
import android
from config import QUEUE, SHOTS, UPLOADS, db, r

STATIC = Path(os.getenv("STATIC_DIR", Path(__file__).parent / "static")).resolve()
app = Flask(__name__, static_folder=None)
HOSTS = set(os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(","))

@app.before_request
def guard():
    # blocks DNS-rebinding and cross-site requests against a local tool that controls adb
    if request.host.rsplit(":", 1)[0] not in HOSTS:
        abort(403, "host not allowed (set ALLOWED_HOSTS)")
    if request.path.startswith("/api/") and request.method not in ("GET", "HEAD") \
            and request.headers.get("X-App-Tester") != "1":
        abort(403, "missing X-App-Tester header")

@app.errorhandler(Exception)
def errors(e):
    code = getattr(e, "code", None) or (400 if isinstance(e, (ValueError, InvalidId)) else 500)
    return jsonify(error=getattr(e, "description", None) or f"{type(e).__name__}: {e}"), code

def public(j):
    j.pop("monitor", None)
    j["id"] = str(j.pop("_id")); j["installable"] = bool(j.pop("file", None))
    j.get("input", {}).pop("path", None)
    return j

def enqueue(kind, inp, label):
    _id = db.jobs.insert_one({"kind": kind, "input": inp, "label": label, "status": "queued",
                              "created": time.time()}).inserted_id
    r.lpush(QUEUE, str(_id))
    return jsonify(id=str(_id)), 202

def get_job(jid):
    j = db.jobs.find_one({"_id": ObjectId(jid)})
    if not j: abort(404, "job not found")
    return j

@app.get("/api/health")
def health():
    out = {"api": True}
    for k, fn in {"redis": r.ping, "mongo": lambda: db.command("ping")}.items():
        try: fn(); out[k] = True
        except Exception: out[k] = False
    return out

@app.post("/api/upload")
def upload():
    f = request.files.get("file")
    if not f or not f.filename: abort(400, "no file")
    ext = Path(f.filename).suffix.lower()
    if ext not in {".apk", ".apks", ".xapk", ".apkm"}: abort(400, "use .apk .apks .xapk .apkm")
    path = UPLOADS / f"{uuid.uuid4().hex}{ext}"
    f.save(path)
    return enqueue("apk", {"path": str(path)}, f.filename)

@app.post("/api/fetch")
def fetch():
    b = request.get_json()
    s, src = b.get("target", "").strip(), b.get("source", "apk-pure")
    u = urlparse(s)
    if u.scheme in ("http", "https"):
        if u.hostname == "play.google.com":
            s = parse_qs(u.query).get("id", [""])[0]
        elif u.hostname == "f-droid.org" and "/packages/" in u.path:
            s, src = u.path.rstrip("/").split("/packages/")[-1], "f-droid"
        else:
            return enqueue("url", {"url": s}, s)
    if not android.PKG_RE.match(s): abort(400, "enter a Play Store link, F-Droid link, package name or APK URL")
    if src not in ("apk-pure", "f-droid"): abort(400, "bad source")
    return enqueue(src, {"package": s}, s)

@app.post("/api/web")
def web():
    b = request.get_json()
    url = b.get("url", "").strip()
    if urlparse(url).scheme not in ("http", "https"): abort(400, "URL must start with http:// or https://")
    if not b.get("browsers") or not b.get("devices"): abort(400, "select at least one browser and device")
    inp = {k: b.get(k) for k in ("url", "browsers", "devices", "dark", "locale")}
    inp["url"] = url
    return enqueue("web", inp, url)

@app.get("/api/jobs")
def jobs():
    return jsonify([public(j) for j in db.jobs.find().sort("created", -1)])

@app.delete("/api/jobs/<jid>")
def delete(jid):
    j = get_job(jid)
    if j["status"] == "running": abort(409, "job is running")
    f = j.get("file") or j.get("input", {}).get("path")
    if f:
        p = Path(f).resolve()
        if p.is_relative_to(UPLOADS):
            if p.parent == UPLOADS: p.unlink(missing_ok=True)
            else: shutil.rmtree(UPLOADS / p.relative_to(UPLOADS).parts[0], ignore_errors=True)
    shutil.rmtree(SHOTS / jid, ignore_errors=True)
    db.jobs.delete_one({"_id": j["_id"]})
    return {"ok": True}

@app.get("/api/shots/<path:name>")
def shots(name):
    return send_from_directory(SHOTS, name)

@app.get("/api/devices")
def devices():
    return jsonify(android.devices())

@app.post("/api/devices/connect")
def connect():
    addr = request.get_json().get("address", "")
    if not re.match(r"^[\w.\-]+:\d+$", addr): abort(400, "format: 192.168.1.5:5555")
    return {"output": android.adb("connect", addr, timeout=15).strip()}

@app.get("/api/devices/<serial>/screen")
def screen(serial):
    png = android.adb("exec-out", "screencap", "-p", serial=serial, timeout=20, binary=True)
    return Response(png, mimetype="image/png", headers={"Cache-Control": "no-store"})

@app.post("/api/devices/<serial>/action")
def action(serial):
    b = request.get_json(); a = b.get("action")
    sh = lambda *x, t=120: android.adb("shell", *map(str, x), serial=serial, timeout=t)
    def pkg():
        p = get_job(b["job"])["result"]["package"]
        if not android.PKG_RE.match(p): abort(400, "unsafe package name")
        return p
    if a == "tap": out = sh("input", "tap", int(b["x"]), int(b["y"]))
    elif a == "swipe": out = sh("input", "swipe", *(int(b[k]) for k in ("x", "y", "x2", "y2")), 300)
    elif a == "key":
        k = b["key"]
        if k not in {"BACK", "HOME", "APP_SWITCH", "ENTER", "DEL", "POWER", "VOLUME_UP", "VOLUME_DOWN"}: abort(400, "bad key")
        out = sh("input", "keyevent", "KEYCODE_" + k)
    elif a == "text":
        t = str(b["text"])
        if not t.isascii() or not t.isprintable(): abort(400, "adb input supports printable ASCII only")
        out = sh("input", "text", "'" + t.replace("'", "'\\''").replace(" ", "%s") + "'")
    elif a == "install":
        j = get_job(b["job"])
        if not j.get("file"): abort(400, "this job has no APK")
        out = android.install(Path(j["file"]), serial)
    elif a == "launch": out = sh("monkey", "-p", pkg(), "-c", "android.intent.category.LAUNCHER", 1)
    elif a == "stress": out = sh("monkey", "-p", pkg(), "--throttle", 150, "-v", 1000, t=600)
    elif a == "uninstall": out = android.adb("uninstall", pkg(), serial=serial)
    elif a == "logcat": out = android.adb("logcat", "-d", "-t", "800", serial=serial)
    elif a == "crashes": out = android.adb("logcat", "-d", "-b", "crash", serial=serial) or "No crashes in the crash buffer."
    else: abort(400, "unknown action")
    return {"output": out}

import pro
pro.register(app, enqueue, get_job)
import v3
v3.register(app, get_job)

@app.get("/", defaults={"path": "index.html"})
@app.get("/<path:path>")
def ui(path):
    if path.startswith("api/"): abort(404)
    return send_from_directory(STATIC, path if (STATIC / path).is_file() else "index.html")

if __name__ == "__main__":
    app.run(port=8000, threaded=True)
