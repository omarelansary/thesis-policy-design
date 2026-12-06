"""Offline tests of the ScaDS + H harness copy (design/package-v5/tools/v5_pilot_scads_h.py, AUTH-072): the hybrid arm `h` in --mock mode (no request, no spend),
every injected fault, the unchanged behaviour of arm a1, and the refusal of a cap above AUTH-047's. Run: python3 -I design/package-v5/tools/tests/test_a0_harness.py
Writes only run folders named mock-a0-* under design/package-v5/inputs/pilot/local/runs (git-ignored) and the mock ledger."""
import json
import os
import subprocess
import sys

ROOT = os.getcwd()
RUNNER = "design/package-v5/tools/run_scripts/pilot_run_scads_h.sh"
TASKS = "design/package-v5/inputs/main/MAIN-TASKS.json"
RUNS = "design/package-v5/inputs/pilot/local/runs-scads"
ID = json.load(open(TASKS))["tasks"][0]
BASE = ["--model", "deepseek-ai/DeepSeek-V4.1-Flash", "--price", "0.2,0.02,0.6", "--task-file", TASKS, "--ids", ID]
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


r, rows, st = run(fresh("mock-a0-h"), "h")
nt = [x["n_tools"] for x in rows]
rec = next(iter(st.get("tasks", {}).values()), {})
check("h: the run finishes (exit 0) and the task completes", r.returncode == 0 and rec.get("terminated") == "completed_called", r.stdout[-200:] + r.stderr[-200:])
check("h: the predictor call carries no tools, every later request the same constant array (core + predicted + 2 wrappers)", nt[:1] == [0] and len(set(nt[1:])) == 1 and nt[1] == 15 + 1 + 2, str(nt))
check("h: the predicted non-core tool is declared and recorded (declared 18, seeds = the predicted tool)", rec.get("declared") == 18 and rec.get("seeds") == ["spotify__show_playlist_library"], str(rec.get("seeds")))
check("h: the surface statistics are recorded (searches, routes)", "searches" in rec and "routes" in rec, str(sorted(rec)))

r, rows, st = run(fresh("mock-a0-a1"), "a1")
nt = [x["n_tools"] for x in rows]
check("a1 is unchanged: a constant array of 17 tools from the first request", r.returncode == 0 and set(nt) == {17}, str(nt))

# the OpenRouter faults cost_missing/cost_zero/cost_negative/cost_string/other_provider do not apply on ScaDS (no cost field, no provider pin; as in the pinned ScaDS harness)
for f in ("usage_missing", "http_402", "timeout_always", "http_400", "ntools"):
    r, rows, st = run(fresh(f"mock-a0-f-{f}"), "h", "--mock-fault", f)
    stopped = r.returncode != 0 or any(t.get("exception") for t in st.get("tasks", {}).values()) or bool(st.get("stopped"))
    check(f"fault {f}: the run stops (non-zero exit or a stop recorded)", stopped, f"rc={r.returncode} out={r.stdout[-160:]}")


r = subprocess.run([RUNNER, "--tag", "mock-a0-cap", "--arm", "h", "--global-cap", "150.01", *BASE], capture_output=True, text=True)
check("a global cap above 150 reference units is refused before anything runs", r.returncode != 0 and "150" in (r.stdout + r.stderr) and not os.path.exists(f"{RUNS}/mock-a0-cap"), (r.stdout + r.stderr)[-200:])
r = subprocess.run([RUNNER, "--tag", "mock-a0-reqcap", "--arm", "h", "--max-requests-total", "2401", "--task-file", TASKS, "--ids", ID, "--model", "deepseek-ai/DeepSeek-V4.1-Flash", "--price", "0.2,0.02,0.6"], capture_output=True, text=True, timeout=60)
check("a live run with a request ceiling above 2,400 is refused before any request (AUTH-072)", r.returncode != 0 and "2400" in (r.stdout + r.stderr) and not os.path.exists(f"{RUNS}/mock-a0-reqcap"), (r.stdout + r.stderr)[-200:])

# amendment of 2026-12-06: a refusal (HTTP 400) after the task's prompt had grown to 100,000 tokens ends that task as a failed task; a second one in a row, or a 400 at a small prompt, stops the run
ID2 = json.load(open(TASKS))["tasks"][1]
r, rows, st = run(fresh("mock-a0-big1"), "h", "--mock-fault", "http_400_big")
rec = st.get("tasks", {}).get(ID, {})
check("a 400 after a prompt of 150,000 tokens ends the task as refused_400 (failed, counted, evaluated), the run finishes", r.returncode == 0 and rec.get("terminated") == "refused_400" and rec.get("exception") == "TaskCap" and not st.get("stopped")
      and os.path.exists(f"{RUNS}/mock-a0-big1/evaluation.json"), f"rc={r.returncode} rec={ {k: rec.get(k) for k in ('terminated','exception')} } stopped={st.get('stopped')}")
BASE2 = [x if x != ID else ID for x in BASE]
r2 = subprocess.run([RUNNER, "--tag", fresh("mock-a0-big2"), "--arm", "h", "--mock", "--mock-fault", "http_400_big", *BASE, ID2], capture_output=True, text=True, timeout=300)
st2 = json.load(open(f"{RUNS}/mock-a0-big2/stats.json"))
check("a second refused task in a row stops the run", r2.returncode != 0 and bool(st2.get("stopped")) and st2["tasks"][ID].get("terminated") == "refused_400" and st2["tasks"][ID2].get("exception") == "Stop", f"rc={r2.returncode} stopped={st2.get('stopped')}")

print("ALL PASSED" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
