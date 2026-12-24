"""Unit tests for ci/check.py budget evaluation. Run: python3 tests/test_budget.py"""
import importlib.util, os, sys
spec = importlib.util.spec_from_file_location("check", os.path.join(os.path.dirname(__file__), "..", "ci", "check.py"))
c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
R = {"status": 200, "overall": 85, "scores": {"accessibility": 80, "security": 90},
     "findings": [{"severity": "high", "category": "bugs", "title": "x"}, {"severity": "critical", "category": "security", "title": "y"}],
     "metrics": {"co2_g": 1.5, "transfer_kb": 3000}}
ok = fail = 0
def check(n, cond):
    global ok, fail; print(("PASS " if cond else "FAIL ") + n); ok += cond; fail += not cond
check("empty budget passes", c.evaluate(R, {}) == [])
check("overall below budget", len(c.evaluate(R, {"overall": 90})) == 1)
check("overall equal passes", c.evaluate(R, {"overall": 85}) == [])
check("category budget", c.evaluate(R, {"categories": {"accessibility": 90}})[0].startswith("accessibility score 80"))
check("unknown category reported", "unknown category" in c.evaluate(R, {"categories": {"nope": 1}})[0])
check("max_critical", len(c.evaluate(R, {"max_critical": 0})) == 1 and c.evaluate(R, {"max_critical": 1}) == [])
check("max_high", len(c.evaluate(R, {"max_high": 0})) == 1)
check("co2 and transfer", len(c.evaluate(R, {"max_co2_g": 1.0, "max_transfer_kb": 2500})) == 2)
check("old server without co2_g does not fail", c.evaluate({**R, "metrics": {"transfer_kb": 1}}, {"max_co2_g": 0.1}) == [])
check("http error fails", "HTTP 500" in c.evaluate({**R, "status": 500}, {})[0])
d = {"new": [{"severity": "high", "title": "new bug"}, {"severity": "low", "title": "meh"}]}
check("no_new_high uses diff", len(c.evaluate(R, {"no_new_high": True}, d)) == 1)
check("no_new_high without diff passes", c.evaluate(R, {"no_new_high": True}, None) == [])
print(f"{ok} passed, {fail} failed"); sys.exit(1 if fail else 0)
