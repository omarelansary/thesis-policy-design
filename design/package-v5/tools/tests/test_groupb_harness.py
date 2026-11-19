"""Offline tests of the group B harness copy (design/package-v5/tools/v5_pilot_gb.py, AUTH-047): the hybrid arm `h` in --mock mode (no request, no spend),
every injected fault, the unchanged behaviour of arm a1, and the refusal of a cap above AUTH-047's. Run: python3 -I design/package-v5/tools/tests/test_groupb_harness.py
Writes only run folders named mock-gb-* under design/package-v5/inputs/pilot/local/runs (git-ignored) and the mock ledger."""
import json
import os
import subprocess
import sys

ROOT = os.getcwd()
RUNNER = "design/package-v5/tools/run_scripts/pilot_run_gb.sh"
TASKS = "design/package-v5/inputs/main/MAIN-TASKS.json"
RUNS = "design/package-v5/inputs/pilot/local/runs"
ID = json.load(open(TASKS))["tasks"][0]
BASE = ["--model", "minimax/minimax-m3", "--reasoning-enabled", "--price", "0.24,0.048,0.96", "--task-file", TASKS, "--ids", ID]
ok = True


def check(name, cond, detail=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + detail))
    ok = ok and cond


def run(tag, arm, *extra, mock=True):
    r = subprocess.run([RUNNER, "--tag", tag, "--arm", arm, *(["--mock"] if mock else []), *BASE, *extra], capture_output=True, text=True, timeout=300)
    d = f"{RUNS}/{tag}"
    rows = [json.loads(l) for l in open(f"{d}/trace/calls.jsonl")] if os.path.exists(f"{d}/trace/calls.jsonl") else []
    st = json.load(open(f"{d}/stats.json")) if os.path.exists(f"{d}/stats.json") else {}
    return r, rows, st


def fresh(tag):
    import shutil
    shutil.rmtree(f"{RUNS}/{tag}", ignore_errors=True)
    return tag


r, rows, st = run(fresh("mock-gb-h"), "h")
nt = [x["n_tools"] for x in rows]
rec = next(iter(st.get("tasks", {}).values()), {})
check("h: the run finishes (exit 0) and the task completes", r.returncode == 0 and rec.get("terminated") == "completed_called", r.stdout[-200:] + r.stderr[-200:])
check("h: the predictor call carries no tools, every later request the same constant array (core + predicted + 2 wrappers)", nt[:1] == [0] and len(set(nt[1:])) == 1 and nt[1] == 15 + 1 + 2, str(nt))
check("h: the predicted non-core tool is declared and recorded (declared 18, seeds = the predicted tool)", rec.get("declared") == 18 and rec.get("seeds") == ["spotify__show_playlist_library"], str(rec.get("seeds")))
check("h: the surface statistics are recorded (searches, routes)", "searches" in rec and "routes" in rec, str(sorted(rec)))

r, rows, st = run(fresh("mock-gb-a1"), "a1")
nt = [x["n_tools"] for x in rows]
check("a1 is unchanged: a constant array of 17 tools from the first request", r.returncode == 0 and set(nt) == {17}, str(nt))

for f in ("cost_missing", "cost_zero", "cost_negative", "cost_string", "usage_missing", "http_402", "timeout_always", "other_provider", "ntools"):
    r, rows, st = run(fresh(f"mock-gb-f-{f}"), "h", "--mock-fault", f)
    stopped = r.returncode != 0 or any(t.get("exception") for t in st.get("tasks", {}).values()) or bool(st.get("stopped"))
    check(f"fault {f}: the run stops (non-zero exit or a stop recorded)", stopped, f"rc={r.returncode} out={r.stdout[-160:]}")

r, rows, st = run(fresh("mock-gb-f-no_provider"), "h", "--mock-fault", "no_provider")
check("fault no_provider: a MISSING provider field is tolerated, as in the pinned harness (only a different provider stops a run)", r.returncode == 0, f"rc={r.returncode}")

r = subprocess.run([RUNNER, "--tag", "mock-gb-cap", "--arm", "h", "--global-cap", "74.21", *BASE], capture_output=True, text=True)
check("a global cap above 74.20 is refused before anything runs", r.returncode != 0 and "74.20" in (r.stdout + r.stderr) and not os.path.exists(f"{RUNS}/mock-gb-cap"), (r.stdout + r.stderr)[-200:])

print("ALL PASSED" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
