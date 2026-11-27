"""Offline tests of the D6 pilot script (design/package-v5/tools/d6_atr_pilot.py, AUTH-067), mock mode only: no request, no key. Run: python3 -I design/package-v5/tools/tests/test_d6_pilot.py (writes under $CLAUDE_JOB_DIR/tmp or the system temp folder)."""
import json, os, shutil, subprocess, sys, tempfile
BASE = os.path.join(os.environ.get("CLAUDE_JOB_DIR", tempfile.gettempdir()), "tmp") if os.environ.get("CLAUDE_JOB_DIR") else tempfile.gettempdir()
PY = os.path.expanduser("~/r3-work/venv/bin/python"); S = "design/package-v5/tools/d6_atr_pilot.py"
ok = True
def check(name, cond, detail=""):
    global ok; print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + detail)); ok = ok and cond
def run(out, *a, env=None):
    return subprocess.run([PY, S, "--out", out, "--mock", *a], capture_output=True, text=True, env={**os.environ, **(env or {})})
def rows(out): return [json.loads(l) for l in open(out + "/results.jsonl")] if os.path.exists(out + "/results.jsonl") else []
T = os.path.join(BASE, "d6-tests"); shutil.rmtree(T, ignore_errors=True)
o = T + "/a"; r = run(o)
R = rows(o); keys = [(x["sid"], x["cond"]) for x in R]
check("the full mock run writes 284 sessions x 4 conditions = 1,136 rows, none twice", r.returncode == 0 and len(R) == 1136 and len(set(keys)) == 1136, r.stderr[-200:])
check("the 20 personas and 284 sessions are all there; all four conditions per session", len({x["pid"] for x in R}) == 20 and len({x["sid"] for x in R}) == 284)
o = T + "/b"; run(o, "--limit", "3"); n1 = len(rows(o)); r = run(o); R = rows(o); keys = [(x["sid"], x["cond"]) for x in R]
check("a partial run (3 sessions) then a resume: completes to 1,136 rows with no duplicate", n1 == 12 and len(R) == 1136 and len(set(keys)) == 1136, f"{n1} {len(R)}")
n2 = len(rows(o)); run(o); check("a run on a finished results file adds nothing", len(rows(o)) == n2)
o = T + "/c"; stop = T + "/STOP"; open(stop, "w").close(); r = run(o, env={"D6_STOP_FILE": stop})
check("the stop file ends the run cleanly before any request (exit 9, no rows)", r.returncode == 9 and not rows(o), str(r.returncode))
o = T + "/d"; r = run(o, "--max-requests", "5")
check("the request cap stops the run (exit 3) after exactly 5 rows", r.returncode == 3 and len(rows(o)) == 5, f"{r.returncode} {len(rows(o))}")
r = subprocess.run([PY, S, "--out", T + "/e", "--min-interval", "5"], capture_output=True, text=True, env={k: v for k, v in os.environ.items()})
check("a live run with less than 12 s between requests is refused", r.returncode != 0 and "nothing was run" in (r.stdout + r.stderr))
r = subprocess.run([PY, S, "--out", T + "/e"], capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k not in ("SCADS_API_KEY", "SCADS_BASE_URL")})
check("a live run without the key is refused before any request", r.returncode != 0 and "nothing was run" in (r.stdout + r.stderr) and not rows(T + "/e"))
a = subprocess.run(["python3", "-I", "design/package-v5/tools/d6_atr_pilot_analyze.py", T + "/a/results.jsonl", T + "/a/res.json"], capture_output=True, text=True)
res = json.load(open(T + "/a/res.json")) if os.path.exists(T + "/a/res.json") else {}
check("the analysis runs on the mock output and reports 284 complete sessions with the three contrasts", a.returncode == 0 and res.get("sessions_complete") == 284 and len(res["all"]["contrasts"]) == 3, a.stderr[-200:])
check("the analysis separates signal and zero-signal sessions (205 and 79)", res.get("signal", {}).get("sessions") == 205 and res.get("zero_signal", {}).get("sessions") == 79, str({k: res.get(k, {}).get("sessions") for k in ("signal", "zero_signal")}))
print("ALL PASSED" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
