#!/usr/bin/env python3
"""Fail a build when a page misses its quality budget. No dependencies.
  python3 ci/check.py https://staging.example.com --min 80
  python3 ci/check.py https://staging.example.com --budget ci/budget.example.json
Budget file (all keys optional), checked on every device listed in "devices":
  {"devices": ["iPhone 15", "Desktop FHD"], "overall": 80, "categories": {"accessibility": 90},
   "max_critical": 0, "max_high": 3, "max_co2_g": 1.0, "max_transfer_kb": 2500, "no_new_high": true}
Env: APPTESTER_URL (default http://localhost:8000), APP_PASSWORD (if set on the server)."""
import argparse, base64, json, os, sys, time, urllib.error, urllib.request


def evaluate(r, budget, diff=None):
    """Return a list of human-readable budget violations for one audit result."""
    bad = []
    if r.get("status", 200) >= 400: bad.append(f"page returned HTTP {r['status']}")
    if "overall" in budget and r["overall"] < budget["overall"]:
        bad.append(f"overall score {r['overall']} is below {budget['overall']}")
    for c, need in budget.get("categories", {}).items():
        have = r["scores"].get(c)
        if have is None: bad.append(f"unknown category '{c}' in budget")
        elif have < need: bad.append(f"{c} score {have} is below {need}")
    sev = lambda s: sum(1 for f in r["findings"] if f["severity"] == s)
    if "max_critical" in budget and sev("critical") > budget["max_critical"]:
        bad.append(f"{sev('critical')} critical findings (allowed {budget['max_critical']})")
    if "max_high" in budget and sev("high") > budget["max_high"]:
        bad.append(f"{sev('high')} high findings (allowed {budget['max_high']})")
    m = r.get("metrics", {})
    if "max_co2_g" in budget and m.get("co2_g") is not None and m["co2_g"] > budget["max_co2_g"]:
        bad.append(f"{m['co2_g']} g CO2 per view (allowed {budget['max_co2_g']})")
    if "max_transfer_kb" in budget and m.get("transfer_kb", 0) > budget["max_transfer_kb"]:
        bad.append(f"{m['transfer_kb']} KB transferred (allowed {budget['max_transfer_kb']})")
    if budget.get("no_new_high") and diff:
        new = [f for f in diff["new"] if f["severity"] in ("critical", "high")]
        if new: bad.append(f"{len(new)} new critical/high findings since the previous run: " + "; ".join(f["title"] for f in new[:3]))
    return bad


def main():
    p = argparse.ArgumentParser()
    p.add_argument("url"); p.add_argument("--min", type=int, default=80)
    p.add_argument("--budget", help="JSON budget file; overrides --min")
    p.add_argument("--device", default="iPhone 15"); p.add_argument("--timeout", type=int, default=600)
    a = p.parse_args()
    budget = {"overall": a.min, "devices": [a.device]}
    if a.budget:
        try:
            with open(a.budget) as fh: budget = {"devices": [a.device], **json.load(fh)}
        except (OSError, ValueError) as e: sys.exit(f"cannot read budget file: {e}")
    base = os.getenv("APPTESTER_URL", "http://localhost:8000").rstrip("/")
    head = {"X-App-Tester": "1", "Content-Type": "application/json"}
    if os.getenv("APP_PASSWORD"):
        head["Authorization"] = "Basic " + base64.b64encode(("ci:" + os.environ["APP_PASSWORD"]).encode()).decode()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def call(path, body=None, allow=()):
        req = urllib.request.Request(base + "/api" + path, json.dumps(body).encode() if body is not None else None, head)
        try:
            with opener.open(req, timeout=30) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in allow: return None
            sys.exit(f"Probelume returned {e.code}: {e.read().decode()[:300]}")
        except urllib.error.URLError as e: sys.exit(f"cannot reach Probelume at {base}: {e.reason}")

    failed = False
    for device in budget["devices"]:
        jid = call("/audit", {"url": a.url, "device": device})["id"]
        end = time.time() + a.timeout
        while True:
            if time.time() > end: sys.exit(f"timed out after {a.timeout}s")
            j = next(x for x in call("/jobs") if x["id"] == jid)
            if j["status"] == "failed": sys.exit(f"audit failed ({device}): " + j["error"])
            if j["status"] == "done": break
            time.sleep(3)
        r = j["result"]
        for f in r["findings"]:
            if f["severity"] in ("critical", "high"): print(f"  {f['severity'].upper():8} {f['category']}: {f['title']}")
        diff = call(f"/jobs/{jid}/diff", allow=(404,)) if budget.get("no_new_high") else None
        bad = evaluate(r, budget, diff)
        print(f"{'FAIL' if bad else 'PASS'}: {device}: score {r['overall']}" + "".join(f"\n    - {b}" for b in bad))
        failed |= bool(bad)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
