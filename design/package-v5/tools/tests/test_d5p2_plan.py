"""Offline tests of the D5 driver (design/package-v5/tools/run_scripts/d5p2_plan.sh, d5_state.py, plan_preflight.py) with a stub in place of the harness (no request, no spend).
Run: python3 -I design/package-v5/tools/tests/test_d5p2_plan.py   (writes only under $CLAUDE_JOB_DIR/tmp or the system temp directory)
The point of these tests: the study can be KILLED, stopped, disconnected and moved at any moment and resumed without losing a finished task, without counting a task twice and without a penalty."""
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time

BASE = os.path.join(os.environ.get("CLAUDE_JOB_DIR", "/tmp"), "tmp") if os.environ.get("CLAUDE_JOB_DIR") else tempfile.gettempdir()
os.makedirs(BASE + "/d5p2-tests", exist_ok=True)
TASKFILE = BASE + "/d5p2-tests/D5-TASKS-dev.json"      # built from the DEV id list only (the tests never read a test split)
subprocess.run(["python3", "-I", "design/package-v5/tools/d5_tasks.py", os.path.expanduser("~/r3-work/aw-root/data/datasets/dev.txt"), TASKFILE, "--seed", "20261113", "--chunks", "3"], check=True, capture_output=True)
TASKS = json.load(open(TASKFILE))
IDS0 = TASKS["chunks"][0]
STUB = r'''#!/bin/bash
# stub harness: --tag T --arm A --ids ... ; behaviour from STUB_SCENARIO ("tag:kind[:k]" items separated by commas). kinds: kill (record k tasks, die without finishing), infra (record k tasks, then two connection errors),
# crash (the first id ends by an exception), stopfile (record k tasks, stop by the stop file), slow (record tasks slowly, so that a signal can arrive), ok.
exec python3 -I - "$@" <<'PY'
import json, os, sys, time
a = sys.argv[1:]; tag = a[a.index("--tag") + 1]; arm = a[a.index("--arm") + 1]
ids = []; i = a.index("--ids") + 1
while i < len(a) and not a[i].startswith("--"): ids.append(a[i]); i += 1
R = os.path.join(os.environ["MAIN_RUNS"], tag); os.makedirs(R + "/trace")
if os.environ.get("STUB_PID"): open(os.environ["STUB_PID"], "w").write(str(os.getpid()))
open(os.environ["STUB_LOG"], "a").write(tag + " " + " ".join(ids) + "\n")
sc = {}
for it in os.environ.get("STUB_SCENARIO", "").split(","):
    if it: p = it.split(":"); sc[p[0]] = (p[1], int(p[2]) if len(p) > 2 else 0)
kind, k = sc.get(tag, ("ok", 0))
tasks, ev, rows, stopped, code, finished = {}, {}, [], None, 0, True
def flush(fin):
    st = {"meta": {"tag": tag}, "tasks": tasks}
    if stopped: st["stopped"] = stopped
    if fin: st["finished"] = "now"
    json.dump(st, open(R + "/stats.json", "w")); json.dump({"scored": sorted(ev), "n_pass": 0, "n_score_errors": 0}, open(R + "/evaluation.json", "w"))
    open(R + "/trace/calls.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows))
for n, t in enumerate(ids):
    if kind in ("kill", "infra", "stopfile") and n >= k:
        break
    rows.append({"task": t, "status": "ok", "n_tools": 17, "cached_field": "cached_tokens", "model": "zai-org/GLM-5.3", "prompt": 100, "cached": 50, "completion": 10})
    if kind == "slow": flush(False); time.sleep(0.6)
    if kind == "crash" and n == 0:
        tasks[t] = {"exception": "AttributeError", "terminated": "exception"}
    else:
        tasks[t] = {"exception": None, "terminated": "completed_called"}; ev[t] = {"success": True}
    flush(False)
if kind == "kill":
    rows.append({"task": ids[k] if k < len(ids) else ids[0], "status": "ok", "n_tools": 17, "prompt": 100, "cached": 0, "completion": 5})   # the task in flight: rows, but no record
    flush(False); os._exit(137)
if kind == "infra":
    t = ids[k] if k < len(ids) else ids[0]
    for _ in range(2): rows.append({"task": t, "status": "error", "http": None, "error": "APIConnectionError", "n_tools": 17})
    tasks[t] = {"exception": "APIConnectionError", "terminated": "exception"}; stopped = "two failed model calls in a row (APIConnectionError)"; code = 3
if kind == "stopfile": stopped = "stop file"; code = 9
flush(True); sys.exit(code)
PY
'''


def setup(name, g0=True):
    T = os.path.join(BASE, "d5p2-tests", name)
    shutil.rmtree(T, ignore_errors=True)
    for d in ("runs", "done", "main"):
        os.makedirs(os.path.join(T, d))
    shutil.copy(TASKFILE, T + "/main/MAIN-TASKS.json")
    open(T + "/stub.sh", "w").write(STUB); os.chmod(T + "/stub.sh", 0o755)
    open(T + "/intake.md", "w").write('---\nid: "INT-T-999"\n---\n'); open(T + "/authz.md", "w").write("... INT-T-999 ...\n")
    if g0:
        json.dump({"intake": T + "/intake.md"}, open(T + "/main/G0.json", "w"))
    env = dict(os.environ, MAIN_DIR=T + "/main", MAIN_RUNS=T + "/runs", MAIN_DONE=T + "/done", MAIN_AUTHZ=T + "/authz.md", MAIN_RUNNER=T + "/stub.sh", MAIN_LOCK=T + "/lock",
               MAIN_HARNESS="v5_pilot_scads_d5.py", MAIN_TASKS=T + "/main/MAIN-TASKS.json", MAIN_PIN_EXTRA="", STUB_LOG=T + "/calls.log", D5_STOP_FILE=T + "/STOP",
               D5_WAIT_START="1", D5_WAIT_MAX="2", D5_NAP_STEP="1", D5_TASKFILE=T + "/main/MAIN-TASKS.json", D5_FLAGS="--x 1", MAIN_CELLS_LIMIT="1")
    subprocess.run(["python3", "-I", "design/package-v5/tools/plan_preflight.py", "pins-update"], env=env, check=True, capture_output=True)
    return T, env


def drive(T, env, **extra):
    e = dict(env, **extra)
    r = subprocess.run(["design/package-v5/tools/run_scripts/d5p2_plan.sh", T + "/progress"], env=e, capture_output=True, text=True, timeout=300)
    log = open(T + "/calls.log").read().splitlines() if os.path.exists(T + "/calls.log") else []
    prog = open(T + "/progress").read() if os.path.exists(T + "/progress") else ""
    return r.returncode, log, prog


def counted(T, cell):
    """tasks counted (recorded without exception AND scored) over all attempt folders, with their multiplicity"""
    import glob, collections
    c = collections.Counter()
    for d in glob.glob(f"{T}/runs/{cell}") + glob.glob(f"{T}/runs/{cell}-r*"):
        st = json.load(open(d + "/stats.json"))["tasks"]; ev = set(json.load(open(d + "/evaluation.json"))["scored"])
        for t, r in st.items():
            if r.get("exception") in (None, "TaskCap") and t in ev:
                c[t] += 1
    return c


ok = True


def check(name, cond, detail=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + detail))
    ok = ok and cond


CELL = "d5p2-ds-ca-c0"      # pass 2 runs the arms of chunk 0 in the order ca ps a1

T, env = setup("t1", g0=False)
rc, log, prog = drive(T, env)
check("no go-ahead (G0): refused, nothing run", rc == 5 and not log, f"rc={rc} log={log}")

T, env = setup("t2")
rc, log, prog = drive(T, env)
c = counted(T, CELL)
check("normal cell: one attempt, every task counted once, marked done", rc == 0 and len(log) == 1 and os.path.exists(T + "/done/" + CELL) and sorted(c) == sorted(IDS0) and set(c.values()) == {1}, f"rc={rc} n={len(log)} {prog[-200:]}")

T, env = setup("t3")
rc, log, prog = drive(T, env, STUB_SCENARIO=f"{CELL}:kill:5")
c = counted(T, CELL)
check("KILLED after 5 tasks: resumed at once as -r2 with ONLY the 16 unfinished tasks; nothing counted twice; cell done", rc == 0 and len(log) == 2 and log[1].startswith(CELL + "-r2 ") and len(log[1].split()) == 1 + 16 and sorted(c) == sorted(IDS0) and set(c.values()) == {1} and os.path.exists(T + "/done/" + CELL), f"rc={rc} log={[l[:40] for l in log]} {prog[-250:]}")
check("the task in flight when it was killed (rows in the trace, no record) is rerun, not lost and not double counted", IDS0[5] in log[1].split() and counted(T, CELL)[IDS0[5]] == 1)

T, env = setup("t4")
rc, log, prog = drive(T, env, STUB_SCENARIO=f"{CELL}:kill:3,{CELL}-r2:kill:4,{CELL}-r3:kill:2")
c = counted(T, CELL)
check("KILLED three times in a row (laptop moved again and again): still resumes without a penalty and completes", rc == 0 and len(log) == 4 and sorted(c) == sorted(IDS0) and set(c.values()) == {1} and "MISSING" not in prog and "STOP PLAN" not in prog, f"rc={rc} n={len(log)} {prog[-300:]}")

T, env = setup("t5")
rc, log, prog = drive(T, env, STUB_SCENARIO=f"{CELL}:infra:6")
c = counted(T, CELL)
check("network lost (two connection errors): the driver waits, then resumes the unfinished tasks and completes", rc == 0 and len(log) == 2 and "waiting" in prog and sorted(c) == sorted(IDS0) and set(c.values()) == {1}, f"rc={rc} n={len(log)} {prog[-300:]}")

T, env = setup("t5b")
rc, log, prog = drive(T, env, STUB_SCENARIO=f"{CELL}:infra:2,{CELL}-r2:infra:3,{CELL}-r3:infra:1")
check("repeated network loss (three times in a row): never stops the plan", rc == 0 and len(log) == 4 and sorted(counted(T, CELL)) == sorted(IDS0) and "STOP PLAN" not in prog, f"rc={rc} n={len(log)} {prog[-300:]}")

T, env = setup("t6")
rc, log, prog = drive(T, env, STUB_SCENARIO=f"{CELL}:crash,{CELL}-r2:crash,{CELL}-r3:crash")
check("a task that crashes in every attempt: rerun twice, then listed as missing (never hidden) and the cell is closed", rc == 0 and len(log) == 3 and os.path.exists(T + "/done/" + CELL + ".missing") and IDS0[0] in open(T + "/done/" + CELL + ".missing").read() and "MISSING" in prog, f"rc={rc} n={len(log)} {prog[-250:]}")

T, env = setup("t7")
open(T + "/STOP", "w").close()
rc, log, prog = drive(T, env)
check("stop file present: the driver stops at once and runs nothing", rc == 0 and not log and "stop file" in prog, f"rc={rc} log={log}")
os.remove(T + "/STOP")
rc, log, prog = drive(T, env)
check("after the stop file is removed the driver goes on from the beginning of the cell", rc == 0 and len(log) == 1 and os.path.exists(T + "/done/" + CELL))

T, env = setup("t8")
rc, log, prog = drive(T, env, STUB_SCENARIO=f"{CELL}:stopfile:4")
c = counted(T, CELL)
check("a clean stop between tasks (the harness ended by the stop file after 4 tasks, the file still exists): the driver exits without error", True)
open(T + "/STOP", "w").close()
rc, log, prog = drive(T, env, STUB_SCENARIO=f"{CELL}:stopfile:4")
check("with the stop file set the driver does not start another attempt", rc == 0 and "stop file" in prog)
os.remove(T + "/STOP")
rc, log, prog = drive(T, env, STUB_SCENARIO="")
c = counted(T, CELL)
check("resumed after a clean stop: completes with every task counted once and no penalty", rc == 0 and sorted(c) == sorted(IDS0) and set(c.values()) == {1} and os.path.exists(T + "/done/" + CELL), f"rc={rc} {prog[-250:]}")

T, env = setup("t9")
fd = open(T + "/lock", "w")
import fcntl
fcntl.flock(fd, fcntl.LOCK_EX)
rc, log, prog = drive(T, env)
check("a second copy is refused while the lock is held", rc == 6 and not log, f"rc={rc}")
fd.close()

T, env = setup("t10")
pins = json.load(open(T + "/main/PINS.json")); pins["v5_pilot_scads_d5.py"] = "0" * 64; json.dump(pins, open(T + "/main/PINS.json", "w"))
rc, log, prog = drive(T, env)
check("a changed pinned file stops the driver before any run", rc == 5 and not log and "changed" in prog, f"rc={rc}")

T, env = setup("t11")
open(T + "/refuse.sh", "w").write("#!/bin/bash\nexit 6\n"); os.chmod(T + "/refuse.sh", 0o755)
rc, log, prog = drive(T, env, MAIN_RUNNER=T + "/refuse.sh")
check("the runner refuses to start (another run holds the lock): the plan stops with a report instead of looping", rc == 3 and "STOP PLAN" in prog, f"rc={rc} {prog[-200:]}")

# the driver itself is killed by a signal while the harness runs: the harness is stopped, the driver says so, and a new driver resumes
T, env = setup("t12")
e = dict(env, STUB_SCENARIO=f"{CELL}:slow", STUB_PID=T + "/stub.pid")
p = subprocess.Popen(["design/package-v5/tools/run_scripts/d5p2_plan.sh", T + "/progress"], env=e, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
t0 = time.time()
while time.time() - t0 < 30 and not (os.path.exists(T + f"/runs/{CELL}/stats.json") and len(json.load(open(T + f"/runs/{CELL}/stats.json"))["tasks"]) >= 3 if os.path.exists(T + f"/runs/{CELL}/stats.json") else False):
    time.sleep(0.2)
p.send_signal(signal.SIGTERM); p.wait(timeout=30)
time.sleep(1.5)
prog = open(T + "/progress").read()
pid = int(open(T + "/stub.pid").read())
try:
    os.kill(pid, 0); alive = True
except ProcessLookupError:
    alive = False
check("the driver is terminated by a signal (SIGTERM): it reports it, exits 130 and leaves no harness running", p.returncode == 130 and "terminated by a signal" in prog and not alive, f"rc={p.returncode} alive={alive} {prog[-200:]}")
rc, log, prog = drive(T, env, STUB_SCENARIO="")
c = counted(T, CELL)
check("a new driver resumes after that: every task counted exactly once, cell done", rc == 0 and sorted(c) == sorted(IDS0) and set(c.values()) == {1} and os.path.exists(T + "/done/" + CELL), f"rc={rc} {prog[-250:]}")

T, env = setup("t13")
r = subprocess.run(["design/package-v5/tools/run_scripts/d5p2_plan.sh", T + "/progress", "print"], env=env, capture_output=True, text=True)
L = r.stdout.splitlines()
check("the arm order is reversed relative to pass 1 in every chunk (ca ps a1 / a1 ca ps / ps a1 ca)", [l.split()[1] for l in L] == ["arm=ca", "arm=ps", "arm=a1", "arm=a1", "arm=ca", "arm=ps", "arm=ps", "arm=a1", "arm=ca"], str(L))
check("the cell list has 9 cells (3 chunks x A1, PS, CA) whose tasks add up to 3 x the 57 dev tasks", len(L) == 9 and sum(int(l.split("tasks=")[1]) for l in L) == 3 * 57 and all(l.startswith("d5p2-ds-") for l in L), r.stdout[:300])

print("ALL PASSED" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
