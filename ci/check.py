#!/usr/bin/env python3
"""Fail a build when a page scores below a threshold. No dependencies.
  python3 ci/check.py https://staging.example.com --min 80
Env: APPTESTER_URL (default http://localhost:8000), APP_PASSWORD (if set on the server)."""
import argparse, base64, json, os, sys, time, urllib.error, urllib.request
p = argparse.ArgumentParser()
p.add_argument("url"); p.add_argument("--min", type=int, default=80)
p.add_argument("--device", default="iPhone 15"); p.add_argument("--timeout", type=int, default=600)
a = p.parse_args()
base = os.getenv("APPTESTER_URL", "http://localhost:8000").rstrip("/")
head = {"X-App-Tester": "1", "Content-Type": "application/json"}
if os.getenv("APP_PASSWORD"):
    head["Authorization"] = "Basic " + base64.b64encode(("ci:" + os.environ["APP_PASSWORD"]).encode()).decode()
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
def call(path, body=None):
    req = urllib.request.Request(base + "/api" + path, json.dumps(body).encode() if body is not None else None, head)
    try:
        with opener.open(req, timeout=30) as r: return json.load(r)
    except urllib.error.HTTPError as e: sys.exit(f"Probelume returned {e.code}: {e.read().decode()[:300]}")
    except urllib.error.URLError as e: sys.exit(f"cannot reach Probelume at {base}: {e.reason}")
jid = call("/audit", {"url": a.url, "device": a.device})["id"]
end = time.time() + a.timeout
while time.time() < end:
    j = next(x for x in call("/jobs") if x["id"] == jid)
    if j["status"] == "failed": sys.exit("audit failed: " + j["error"])
    if j["status"] == "done":
        r = j["result"]
        for f in r["findings"]:
            if f["severity"] in ("critical", "high"): print(f"  {f['severity'].upper():8} {f['category']}: {f['title']}")
        if r.get("status", 200) >= 400:
            sys.exit(f"FAIL: page returned HTTP {r['status']}")
        ok = r["overall"] >= a.min
        print(f"{'PASS' if ok else 'FAIL'}: score {r['overall']} (minimum {a.min})")
        sys.exit(0 if ok else 1)
    time.sleep(3)
sys.exit(f"timed out after {a.timeout}s")
