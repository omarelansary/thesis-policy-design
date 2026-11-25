"""Offline tests of the D5 harness copy (design/package-v5/tools/v5_pilot_scads_d5.py, AUTH-061; DRAFT): mock model on ONE DEV task, no request, no key, no spend; nothing from any test split is read or referenced.
Run: python3 -I design/package-v5/tools/tests/test_d5_harness.py     Writes only run folders named mock-d5-* under design/package-v5/inputs/pilot/local/runs-d5 (git-ignored) and the mock ledger; never touches D4's folders or ledger."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.getcwd()
PY = os.path.expanduser("~/r3-work/venv/bin/python")
H = "design/package-v5/tools/v5_pilot_scads_d5.py"
RUNS = "design/package-v5/inputs/pilot/local/runs-d5"
TASKS = "design/package-v5/inputs/main/MAIN-TASKS.json"
ID = json.load(open(TASKS))["tasks"][0]
BASE = ["--model", "deepseek-ai/DeepSeek-V4.1-Flash", "--price", "0.2,0.02,0.6", "--task-file", TASKS, "--ids", ID]
ok = True


def check(name, cond, detail=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + detail))
    ok = ok and cond


def run(tag, arm, *extra, env_extra=None, wrapper=None):
    shutil.rmtree(f"{RUNS}/{tag}", ignore_errors=True)
    env = {"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], **(env_extra or {})}
    cmd = [PY, *(wrapper or []), H, "--tag", tag, "--arm", arm, "--mock", *BASE, *extra]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600, env=env)
    d = f"{RUNS}/{tag}"
    j = lambda f: json.load(open(f"{d}/{f}")) if os.path.exists(f"{d}/{f}") else None
    return r, d, j("stats.json"), j("evaluation.json")


def audited(tag, arm, *extra):
    """Run under an audit hook that records every open() of a required_apis.json (the ground-truth list) and every open() under datasets/ (which split lists are read)."""
    tmp = tempfile.mkdtemp()
    log = os.path.join(tmp, "opens.txt")
    wrapper = os.path.join(tmp, "wrap.py")
    open(wrapper, "w").write(f"""import sys, runpy
L = open({log!r}, "a")
def hook(ev, args):
    if ev == "open" and isinstance(args[0], str) and ("required_apis.json" in args[0] or "/datasets/" in args[0]):
        L.write(args[0] + "\\n"); L.flush()
sys.addaudithook(hook)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
""")
    r, d, st, ev = run(tag, arm, *extra, wrapper=[wrapper])
    opens = open(log).read().split("\n") if os.path.exists(log) else []
    shutil.rmtree(tmp, ignore_errors=True)
    return r, st, ev, [o for o in opens if o]


# 1. a1 with ground truth on a dev task: runs, scores, stores no per-task outcome and no task-derived text
r, d, st, ev = run("mock-d5-a1", "a1", "--split", "dev")
rec = next(iter((st or {}).get("tasks", {}).values()), {})
check("a1 (dev, ground truth): exit 0 and the task completes", r.returncode == 0 and rec.get("terminated") == "completed_called", r.stdout[-300:] + r.stderr[-300:])
check("evaluation.json holds only the running aggregate (scored ids, number passed, errors), no per-task outcome", ev is not None and sorted(ev) == ["n_pass", "n_score_errors", "scored"] and ev["scored"] == [ID] and ev["n_pass"] in (0, 1) and ev["n_score_errors"] == 0, str(ev))
check("no task-derived text is stored: no console log, no query log, no report folder", not os.path.exists(f"{d}/console.log") and not os.path.exists(f"{d}/queries.jsonl"), str(os.listdir(d)))
check("the per-task record holds no name list", not [k for k in rec if k.endswith("_names")], str(sorted(rec)))
check("AppWorld wrote no task-wise report for the run", not any(f == "report.md" or f.endswith("report.md") for _, _, fs in os.walk(d) for f in fs), "report.md found")
check("with ground truth the counts are present", isinstance(rec.get("needed"), int) and rec.get("recall") is not None, str({k: rec.get(k) for k in ("needed", "recall")}))

# 2. the ground-truth list is optional: --no-ground-truth never opens it; the null statistics are recorded as null
r1, st1, ev1, o1 = audited("mock-d5-gt", "a1", "--split", "dev")
r2, st2, ev2, o2 = audited("mock-d5-nogt", "a1", "--split", "dev", "--no-ground-truth")
rec2 = next(iter((st2 or {}).get("tasks", {}).values()), {})
g1 = [o for o in o1 if "required_apis.json" in o]
g2 = [o for o in o2 if "required_apis.json" in o]
check("--no-ground-truth: exit 0 and the task completes", r2.returncode == 0 and rec2.get("terminated") == "completed_called", r2.stdout[-300:] + r2.stderr[-300:])
check("--no-ground-truth: the harness opens fewer ground-truth files than with it (the NEED list is not read)", len(g2) < len(g1), f"with {len(g1)}, without {len(g2)}")
check("--no-ground-truth: needed, recall are null (not 0)", rec2.get("needed") is None and rec2.get("recall") is None, str({k: rec2.get(k) for k in ("needed", "recall")}))
check("only the named split's id list is opened, never another split's", all(o.endswith("/datasets/dev.txt") for o in o2 if "/datasets/" in o) and any(o.endswith("/datasets/dev.txt") for o in o2), str([o for o in o2 if "/datasets/" in o]))
print(f"  (ground-truth opens: with {len(g1)}, without {len(g2)}; the rest are AppWorld's own reads on a dev task)")

# 3. the other arms run without ground truth (the arms of D5)
for arm in ("ps", "ca", "k0"):
    r, d, st, ev = run(f"mock-d5-{arm}", arm, "--split", "dev", "--no-ground-truth")
    rec = next(iter((st or {}).get("tasks", {}).values()), {})
    check(f"{arm} without ground truth: exit 0, a task record, no name lists, aggregate evaluation only",
          r.returncode == 0 and rec.get("exception") is None and not [k for k in rec if k.endswith("_names")] and ev is not None and sorted(ev) == ["n_pass", "n_score_errors", "scored"], r.stdout[-300:] + r.stderr[-300:] + str(sorted(rec)))

# 4. refusals
r, *_ = run("mock-d5-ks1", "ks", "--split", "dev", "--no-ground-truth", "--size", "30")
check("ks is refused without ground truth", r.returncode != 0 and "nothing was run" in (r.stdout + r.stderr), r.stdout[-200:] + r.stderr[-200:])
r, *_ = run("mock-d5-ks2", "ks", "--split", "test_normal", "--size", "30")
check("ks is refused on test_normal", r.returncode != 0 and "nothing was run" in (r.stdout + r.stderr), r.stdout[-200:] + r.stderr[-200:])
r, d, st, ev = run("mock-d5-split", "a1", "--split", "test_normal")
check("a dev task is refused as a test_normal task (the split file is not in the dev data root; nothing is run)", r.returncode != 0 and not os.path.exists(f"{d}/stats.json"), r.stdout[-200:] + r.stderr[-200:])
r, *_ = run("mock-d5-cap", "a1", "--split", "dev", "--global-cap", "151")
check("a global cap above 150 reference units is refused", r.returncode != 0 and "nothing was run" in (r.stdout + r.stderr), r.stdout[-200:])

# 5. the stop file ends the run before the first task, cleanly
stop = tempfile.mktemp()
open(stop, "w").close()
r, d, st, ev = run("mock-d5-stop", "a1", "--split", "dev", env_extra={"D5_STOP_FILE": stop})
os.remove(stop)
check("the stop file stops the run before any task (exit 9, no task recorded)", r.returncode == 9 and (st or {}).get("stopped") == "stop file" and not (st or {}).get("tasks"), r.stdout[-200:] + str(st))

# 5b. amendment 1: a run that stops early (here: the per-run call cap) scores no task that never ran, and the state helper treats that stop as resumable
r, d, st, ev = run("mock-d5-ds-cap-c0", "a1", "--split", "dev", "--max-calls", "2")
check("a run stopped by --max-calls scores nothing that never ran (no phantom scoring errors)", ev is not None and ev["scored"] == [] and ev["n_score_errors"] == 0 and (st or {}).get("stopped", "").startswith("calls reached"), str(ev) + str((st or {}).get("stopped")))
k = subprocess.run(["python3", "-I", "design/package-v5/tools/d5_state.py", "mock-d5-ds-cap-c0", ID], capture_output=True, text=True, env={**os.environ, "MAIN_RUNS": RUNS}).stdout.split()
check("d5_state: a stop at --max-calls is resumable (kind stopfile, the task is still to do)", k[:3] == ["stopfile", "1", ID], str(k))
shutil.rmtree(f"{RUNS}/mock-d5-ds-cap-c0", ignore_errors=True)

# 6. the helpers: the state helper reads only the scored ids; the analysis prints no task id and no per-task value
shutil.rmtree(f"{RUNS}/mock-d5-ds-a1-c0", ignore_errors=True)
shutil.copytree(f"{RUNS}/mock-d5-a1", f"{RUNS}/mock-d5-ds-a1-c0")
st_out = subprocess.run(["python3", "-I", "design/package-v5/tools/d5_state.py", "mock-d5-ds-a1-c0", ID, "zzzz_9"], capture_output=True, text=True, env={**os.environ, "MAIN_RUNS": RUNS}).stdout.split()
check("d5_state: the scored dev task is done, the unknown one remains", st_out[:2] == ["none", "1"] and st_out[2:] == ["zzzz_9"], str(st_out))
outd = tempfile.mkdtemp()
a = subprocess.run(["python3", "-I", "design/package-v5/tools/d5_analyze.py"], capture_output=True, text=True, env={**os.environ, "D5_RUNS": RUNS, "D5_PREFIX": "mock-d5-ds", "D5_OUT": outd, "D5_ARMS": "a1"})
res = open(f"{outd}/d5-results.json").read() if os.path.exists(f"{outd}/d5-results.json") else ""
check("d5_analyze runs on the mock cell and its output holds the aggregate only (no task id, no per-task list)", a.returncode == 0 and ID not in res and ID.split("_")[0] not in res and '"coverage_and_aggregate_success"' in res, a.stdout[-200:] + a.stderr[-300:])
shutil.rmtree(outd, ignore_errors=True)
for t in ("mock-d5-ds-a1-c0",):
    shutil.rmtree(f"{RUNS}/{t}", ignore_errors=True)
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
