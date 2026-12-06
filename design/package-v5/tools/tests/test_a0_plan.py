"""Offline tests of design/package-v5/tools/run_scripts/a0_plan.sh, plan_preflight.py and a0_preflight.py (Option A0, AUTH-072) with a stub in place of the harness (no request, no spend).
Run: python3 -I design/package-v5/tools/tests/test_a0_plan.py   (writes only under $CLAUDE_JOB_DIR/tmp or /tmp)"""
import fcntl
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.getcwd()
BASE = os.path.join(os.environ.get("CLAUDE_JOB_DIR", "/tmp"), "tmp") if os.environ.get("CLAUDE_JOB_DIR") else tempfile.gettempdir()
TASKS = json.load(open("design/package-v5/inputs/main/MAIN-TASKS.json"))
STUB = r'''#!/bin/bash
# stub harness: --funds, --credit, or a run (--tag T --arm A --ids ...). Behaviour from env STUB_*.
if [ "$1" = "--funds" ]; then echo "balance 100.0 headroom 100.0"; exit 0; fi
if [ "$1" = "--credit" ]; then echo "ledger stub"; exit 0; fi
python3 -I - "$@" <<'PY'
import json, os, sys
a = sys.argv[1:]; tag = a[a.index("--tag") + 1]; arm = a[a.index("--arm") + 1]
ids = []; i = a.index("--ids") + 1
while i < len(a) and not a[i].startswith("--"): ids.append(a[i]); i += 1
R = os.path.join(os.environ["MAIN_RUNS"], tag); os.makedirs(R + "/trace")
open(os.environ["STUB_LOG"], "a").write(tag + " " + " ".join(ids) + "\n")
n_tools = {"a1": 17, "h": 20}[arm]
tasks, rows, stopped, code = {}, [], None, 0
crash_tag = os.environ.get("STUB_CRASH_TAG", ""); infra_tag = os.environ.get("STUB_INFRA_TAG", ""); r2_fail = os.environ.get("STUB_R2_FAIL") == "1"
many = os.environ.get("STUB_MANY_CRASH_TAG", "")
for k, t in enumerate(ids):
    exc = None
    if tag == crash_tag and k == 0: exc = "AttributeError"
    if tag == crash_tag + "-r2" and r2_fail and k == 0: exc = "AttributeError"
    if tag == os.environ.get("STUB_CRASH2_TAG", "") and k < 2: exc = "AttributeError"
    if tag == many and k < 5: exc = "AttributeError"
    if tag == many + "-r2" and k < 5: exc = "AttributeError"
    if (tag == infra_tag or tag in os.environ.get("STUB_INFRA_TAGS", "-").split(",")) and k == 1:
        rows.append({"task": t, "status": "ok", "n_tools": n_tools, "provider": None, "finish_reason": "error", "cost": 0, "computed_cost": 0.01})
        stopped = "spend anomaly: provider cost unusable (0); ledgered at $0.01"; code = 3; tasks[t] = {"exception": "Stop"}; break
    if tag == os.environ.get("STUB_5XX_TAG", "") and k == 1:
        for _ in range(2):
            rows.append({"task": t, "status": "error", "http": 502, "n_tools": n_tools})
        stopped = "two failed model calls in a row (InternalServerError, HTTP 502)"; code = 3; tasks[t] = {"exception": "Stop"}; break
    if tag == os.environ.get("STUB_EMPTY_TAG", "") and k == 1:
        rows.append({"task": t, "status": "ok", "n_tools": n_tools, "provider": None, "finish_reason": None, "cost": None, "computed_cost": 0.05, "anomaly": "usage missing"})
        stopped = "spend anomaly: usage missing; ledgered at $0.05"; code = 3; tasks[t] = {"exception": "Stop"}; break
    tasks[t] = {"exception": exc, "terminated": "completed_called"}
    if arm == "h":
        rows.append({"task": t, "status": "ok", "n_tools": 0, "provider": None, "cached_field": "cached_tokens", "model": "deepseek-ai/DeepSeek-V4.1-Flash", "finish_reason": "stop", "cost": None, "computed_cost": 0.01, "tools_sha": None})
    rows.append({"task": t, "status": "ok", "n_tools": n_tools, "provider": None, "cached_field": "cached_tokens", "model": "deepseek-ai/DeepSeek-V4.1-Flash", "finish_reason": "tool_calls", "cost": None, "computed_cost": 0.01, "tools_sha": "abc"})
st = {"tasks": tasks}
if stopped: st["stopped"] = stopped
json.dump(st, open(R + "/stats.json", "w")); json.dump({"individual": {}}, open(R + "/evaluation.json", "w"))
open(R + "/trace/calls.jsonl", "w").write("\n".join(json.dumps(r) for r in rows) + "\n")
sys.exit(code)
PY
'''


def setup(name, g0=True):
    T = os.path.join(BASE, "a0-tests", name)
    shutil.rmtree(T, ignore_errors=True)
    for d in ("runs", "done", "main"):
        os.makedirs(os.path.join(T, d))
    shutil.copy("design/package-v5/inputs/main/MAIN-TASKS.json", T + "/main/MAIN-TASKS.json")
    open(T + "/stub.sh", "w").write(STUB); os.chmod(T + "/stub.sh", 0o755)
    open(T + "/ledger.jsonl", "w").write(json.dumps({"kind": "done", "spend": 17.4}) + "\n")
    open(T + "/intake.md", "w").write('---\nid: "INT-T-999"\n---\n')
    open(T + "/authz.md", "w").write("... INT-T-999 ...\n")
    if g0:
        json.dump({"intake": T + "/intake.md"}, open(T + "/main/G0.json", "w"))
    env = dict(os.environ, MAIN_DIR=T + "/main", MAIN_RUNS=T + "/runs", MAIN_DONE=T + "/done", MAIN_LEDGER=T + "/ledger.jsonl", MAIN_AUTHZ=T + "/authz.md",
               MAIN_RUNNER=T + "/stub.sh", MAIN_LOCK=T + "/lock", MAIN_CAP="150", MAIN_PIN_EXTRA="", MAIN_HARNESS="v5_pilot_scads_h.py", MAIN_TASKS=T + "/main/MAIN-TASKS.json", STUB_LOG=T + "/calls.log", MAIN_POLL_SECONDS="0", MAIN_RETRY_WAIT="0", MAIN_FUNDS_WAIT_POLLS="1")
    subprocess.run(["python3", "-I", "design/package-v5/tools/plan_preflight.py", "pins-update"], env=env, check=True, capture_output=True)
    return T, env


def drive(T, env, limit=None, **extra):
    e = dict(env, **extra)
    if limit:
        e["MAIN_CELLS_LIMIT"] = str(limit)
    r = subprocess.run(["design/package-v5/tools/run_scripts/a0_plan.sh", T + "/progress"], env=e, capture_output=True, text=True)
    log = open(T + "/calls.log").read().splitlines() if os.path.exists(T + "/calls.log") else []
    prog = open(T + "/progress").read() if os.path.exists(T + "/progress") else ""
    return r.returncode, log, prog


ok = True


def check(name, cond, detail=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + detail))
    ok = ok and cond


T, env = setup("t1", g0=False)
rc, log, prog = drive(T, env, 1)
check("no G0: refused, nothing run", rc == 5 and not log, f"rc={rc} log={log}")

T, env = setup("t2")
rc, log, prog = drive(T, env, 1)
check("normal cell: runs once, marked done", rc == 0 and len(log) == 1 and os.path.exists(T + "/done/h1-ds-h-c0"), f"rc={rc} log={log}")

T, env = setup("t3")
rc, log, prog = drive(T, env, 1, STUB_CRASH_TAG="h1-ds-h-c0")
ids0 = TASKS["chunks"][0]
check("crashed task: rerun once as -r2 with only that task, then done", rc == 0 and len(log) == 2 and log[1] == f"h1-ds-h-c0-r2 {ids0[0]}" and os.path.exists(T + "/done/h1-ds-h-c0") and not os.path.exists(T + "/done/h1-ds-h-c0.missing"), f"rc={rc} log={log}")

T, env = setup("t3b")
rc, log, prog = drive(T, env, 1, STUB_CRASH2_TAG="h1-ds-h-c0")
check("two crashed tasks: rerun together, nothing falsely reported missing", rc == 0 and len(log) == 2 and log[1].split()[1:] == ids0[:2] and not os.path.exists(T + "/done/h1-ds-h-c0.missing") and "MISSING" not in prog, f"rc={rc} log={[l[:60] for l in log]} prog={prog[-150:]}")

T, env = setup("t4")
rc, log, prog = drive(T, env, 1, STUB_INFRA_TAG="h1-ds-h-c0")
check("provider error: rerun of the unfinished tasks once, then done", rc == 0 and len(log) == 2 and log[1].startswith("h1-ds-h-c0-r2 ") and len(log[1].split()) == 1 + len(ids0) - 1 and os.path.exists(T + "/done/h1-ds-h-c0"), f"rc={rc} log={[l[:40] for l in log]}")

T, env = setup("t4b")
rc, log, prog = drive(T, env, 1, STUB_EMPTY_TAG="h1-ds-h-c0")
check("empty provider answer (no usage, no finish reason): rerun of the unfinished tasks once, then done", rc == 0 and len(log) == 2 and log[1].startswith("h1-ds-h-c0-r2 ") and os.path.exists(T + "/done/h1-ds-h-c0"), f"rc={rc} log={[l[:40] for l in log]}")

T, env = setup("t4c")
rc, log, prog = drive(T, env, 1, STUB_5XX_TAG="h1-ds-h-c0")
check("two server errors (HTTP 502) in a row: rerun of the unfinished tasks once, then done", rc == 0 and len(log) == 2 and log[1].startswith("h1-ds-h-c0-r2 ") and os.path.exists(T + "/done/h1-ds-h-c0"), f"rc={rc} log={[l[:40] for l in log]}")

T, env = setup("t4d")
rc, log, prog = drive(T, env, 1, STUB_INFRA_TAGS="h1-ds-h-c0,h1-ds-h-c0-r2")
check("provider fails again during the rerun: a third attempt after a wait finishes the cell", rc == 0 and len(log) == 3 and log[2].startswith("h1-ds-h-c0-r3 ") and os.path.exists(T + "/done/h1-ds-h-c0") and "waiting" in prog, f"rc={rc} log={[l[:40] for l in log]}")

T, env = setup("t4e")
rc, log, prog = drive(T, env, 1, STUB_INFRA_TAGS="h1-ds-h-c0,h1-ds-h-c0-r2,h1-ds-h-c0-r3")
check("provider fails in all three attempts: the plan stops", rc == 3 and len(log) == 3 and not os.path.exists(T + "/done/h1-ds-h-c0") and "STOP PLAN" in prog, f"rc={rc} log={[l[:40] for l in log]}")

T, env = setup("t5")
rc, log, prog = drive(T, env, 1, STUB_CRASH_TAG="h1-ds-h-c0", STUB_R2_FAIL="1")
check("task crashing twice: listed as missing, never rerun a third time, cell done", rc == 0 and len(log) == 2 and os.path.exists(T + "/done/h1-ds-h-c0.missing") and ids0[0] in open(T + "/done/h1-ds-h-c0.missing").read() and "MISSING" in prog, f"rc={rc} log={log}")

T, env = setup("t6")
fd = open(T + "/lock", "w"); fcntl.flock(fd, fcntl.LOCK_EX)
rc, log, prog = drive(T, env, 1)
check("a second copy is refused while the lock is held", rc == 6 and not log, f"rc={rc}")
fd.close()

T, env = setup("t7")
pins = json.load(open(T + "/main/PINS.json")); pins["v5_pilot_scads_h.py"] = "0" * 64; json.dump(pins, open(T + "/main/PINS.json", "w"))
rc, log, prog = drive(T, env, 1)
check("a changed pinned file stops the driver before any run", rc == 5 and not log and "changed" in prog, f"rc={rc}")

T, env = setup("t8")
open(T + "/ledger.jsonl", "w").write(json.dumps({"kind": "done", "spend": 149.9}) + "\n")
rc, log, prog = drive(T, env, 1)
check("ledger near the cap: the cell is not started", rc == 5 and not log and "preflight failed" in prog, f"rc={rc}")

T, env = setup("t9")
rc, log, prog = drive(T, env, 5)
check("pass-2 start requires a passing pass-1 check (H pass 1 and the control are fine)", rc == 0 and "A0 pass 1 sanity check passed" in prog and len(log) == 5 and log[2].startswith("hc-ds-a1-ctl "), f"rc={rc} n={len(log)} prog={prog[-200:]}")

T, env = setup("t9b")
rc, log, prog = drive(T, env, 5, STUB_INFRA_TAG="h1-ds-h-c0")
check("pass-1 check ignores rows of a stopped task that was rerun and excluded", rc == 0 and "A0 pass 1 sanity check passed" in prog, f"rc={rc} prog={prog[-250:]}")

T, env = setup("t10")
rc, log, prog = drive(T, env, 5, STUB_MANY_CRASH_TAG="h1-ds-h-c0")
check("pass 1 with more than 3 tasks missing: pass 2 is not started", rc == 7 and "pass 1 sanity check failed" in prog, f"rc={rc} prog={prog[-250:]}")

T, env = setup("t11")
r = subprocess.run(["design/package-v5/tools/run_scripts/a0_plan.sh", T + "/progress", "print"], env=env, capture_output=True, text=True)
lines = r.stdout.strip().splitlines()
check("the cell list has 7 cells: H pass 1 (3), the A1 control of 10 tasks (1), H pass 2 (3), control between chunks 1 and 2", len(lines) == 7 and sum(" arm=h " in l for l in lines) == 6 and lines[2].startswith("hc-ds-a1-ctl arm=a1 tasks=10"), r.stdout)

T, env = setup("t12")
rc, log, prog = drive(T, env, 4)
p = T + "/runs/h1-ds-h-c0/trace/calls.jsonl"; rows = [json.loads(l) for l in open(p)]; rows[0]["cached_field"] = "absent"
open(p, "w").write("\n".join(json.dumps(x) for x in rows) + "\n")
r = subprocess.run(["python3", "-I", "design/package-v5/tools/a0_preflight.py", "pass1"], env=env, capture_output=True, text=True)
check("pass-1 check refuses a request row whose cached-token field is absent", r.returncode == 1 and "cached-field" in r.stdout, r.stdout[-200:])

T, env = setup("t13")
rc, log, prog = drive(T, env, 4)
p = T + "/runs/h1-ds-h-c1/trace/calls.jsonl"; rows = [json.loads(l) for l in open(p)]
rows[1]["n_tools"] = 40
open(p, "w").write("\n".join(json.dumps(x) for x in rows) + "\n")
r = subprocess.run(["python3", "-I", "design/package-v5/tools/a0_preflight.py", "pass1"], env=env, capture_output=True, text=True)
check("pass-1 check refuses an H array of more than 36 tools", r.returncode == 1 and "tool-count" in r.stdout, r.stdout[-200:])

# amendment of 2026-12-06: the resume helper counts a refusal (HTTP 400) after a prompt of at least 100,000 tokens as a rerunnable stop; a 400 at a small prompt stays "other"
def helper(prompt):
    T = os.path.join(BASE, "a0-tests", "res"); shutil.rmtree(T, ignore_errors=True); os.makedirs(T + "/runs/x/trace")
    rows = [{"task": "a_1", "status": "ok", "prompt": prompt}, {"task": "a_1", "status": "error", "http": 400}]
    open(T + "/runs/x/trace/calls.jsonl", "w").write("\n".join(json.dumps(r) for r in rows) + "\n")
    json.dump({"stopped": "endpoint refused with HTTP 400", "tasks": {"a_1": {"exception": "Stop"}}}, open(T + "/runs/x/stats.json", "w"))
    r = subprocess.run(["python3", "-I", "design/package-v5/tools/a0_resume.py", "x", "a_1", "b_1"], env=dict(os.environ, MAIN_RUNS=T + "/runs"), capture_output=True, text=True)
    return r.stdout.strip()
check("resume helper: a 400 after a 150,000-token prompt is rerunnable (infra) with both tasks unfinished", helper(150000) == "infra a_1 b_1", helper(150000))
check("resume helper: a 400 at a small prompt stays a hard stop (other)", helper(8000).startswith("other"), helper(8000))

print("ALL PASSED" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
