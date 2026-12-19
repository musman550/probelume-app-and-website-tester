"""Redis queue consumer: fetch / analyze / web-test jobs."""
import subprocess, time, traceback, uuid
from pathlib import Path
from urllib.parse import urlparse
import requests
from bson import ObjectId
import android, v3
from config import BROWSER_URL, QUEUE, SHOTS, UPLOADS, db, r

def fetch_package(pkg, source):
    d = UPLOADS / uuid.uuid4().hex; d.mkdir()
    p = subprocess.run(["apkeep", "-a", pkg, "-d", source, str(d)], capture_output=True, text=True, timeout=1800)
    files = [f for f in d.rglob("*") if f.suffix.lower() in {".apk", ".xapk", ".apks", ".apkm"}]
    if p.returncode or not files:
        raise RuntimeError(f"apkeep could not download {pkg} from {source}: {(p.stderr or p.stdout)[-800:]}")
    return max(files, key=lambda f: f.stat().st_size)

def fetch_url(url):
    if urlparse(url).scheme not in ("http", "https"):
        raise ValueError("only http/https URLs")
    out = UPLOADS / f"{uuid.uuid4().hex}.apk"
    with requests.get(url, stream=True, timeout=(15, 120)) as res:
        res.raise_for_status()
        with open(out, "wb") as f:
            for c in res.iter_content(1 << 20): f.write(c)
    return out

def run(job):
    kind, i = job["kind"], job["input"]
    if kind == "web":
        res = requests.post(f"{BROWSER_URL}/run", json={**i, "job": str(job["_id"])}, timeout=None)
        if not res.ok:
            raise RuntimeError(res.json().get("error", res.text))
        return {"results": res.json()["results"]}, None
    if kind in ("visual", "flow"):
        return v3.run_browser_job(job)
    if kind == "audit":
        res = requests.post(f"{BROWSER_URL}/audit", json={**i, "job": str(job["_id"])}, timeout=None)
        if not res.ok:
            raise RuntimeError(res.json().get("error", res.text))
        return res.json(), None
    if kind == "apk": path = Path(i["path"])
    elif kind == "url": path = fetch_url(i["url"])
    elif kind in ("apk-pure", "f-droid"): path = fetch_package(i["package"], kind)
    else: raise ValueError(f"unknown job kind {kind}")
    return android.analyze(path), str(path)

def main():
    db.jobs.update_many({"status": "running"}, {"$set": {"status": "failed",
                        "error": "worker restarted while this test was running; run it again", "finished": time.time()}})
    v3.start_scheduler()
    print("worker ready", flush=True)
    while True:
        item = r.brpop(QUEUE, timeout=5)
        if not item: continue
        q = {"_id": ObjectId(item[1])}
        job = db.jobs.find_one(q)
        if not job: continue
        db.jobs.update_one(q, {"$set": {"status": "running", "started": time.time()}})
        try:
            result, path = run(job)
            upd = {"status": "done", "result": result}
            if path: upd["file"] = path
        except Exception as e:
            traceback.print_exc()
            upd = {"status": "failed", "error": f"{type(e).__name__}: {e}"}
        db.jobs.update_one(q, {"$set": {**upd, "finished": time.time()}})
        try: v3.on_finish(job, upd)
        except Exception: traceback.print_exc()

if __name__ == "__main__":
    main()
