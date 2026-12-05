"""Pass-1 sanity check of arm H on the DeepSeek route (Option A0, AUTH-072; design/package-v5/inputs/a0/A0-PROTOCOL.md). Usage: python3 -I design/package-v5/tools/a0_preflight.py pass1
Counts, the hybrid's tool-count rule per task (no tools on the predictor call, then one constant array of 17 to 36 tools with the same tools_sha on every later request), cached-token field present,
model name. Not an audit. Paths can be overridden for tests with MAIN_DIR, MAIN_RUNS, MAIN_TASKS. Exit 0 = ok; 1 = refused (the reason is printed)."""
import glob
import json
import os
import sys

ROOT = "design/package-v5"
RUNS = os.environ.get("MAIN_RUNS", f"{ROOT}/inputs/pilot/local/runs-scads")
TASKS = os.environ.get("MAIN_TASKS", f"{ROOT}/inputs/main/MAIN-TASKS.json")


def fail(msg):
    print("REFUSED: " + msg)
    sys.exit(1)


def check_pass1():
    tasks = json.load(open(TASKS))["tasks"]
    problems, notes, ok, bad = [], [], set(), 0
    for d in sorted(glob.glob(f"{RUNS}/h1-ds-h-c*")):
        if not os.path.exists(f"{d}/stats.json"):
            problems.append(f"{os.path.basename(d)}: no stats.json")
            continue
        st = json.load(open(f"{d}/stats.json"))["tasks"]
        ok |= {t for t, r in st.items() if r.get("exception") in (None, "TaskCap")}
        dropped = {t for t, r in st.items() if r.get("exception") not in (None, "TaskCap")}
        per = {}
        for line in open(f"{d}/trace/calls.jsonl"):
            r = json.loads(line)
            if r.get("status") != "ok" or r.get("task") in dropped:
                continue
            per.setdefault(r["task"], []).append(r)
            if r.get("cached_field") in (None, "absent") or not str(r.get("model", "")).startswith("deepseek-ai/DeepSeek-V4.1"):
                bad += 1
        for t, rows in per.items():
            n = [x.get("n_tools") for x in rows]
            sh = [x.get("tools_sha") for x in rows[1:]]
            if n[0] != 0 or (len(n) > 1 and (len(set(n[1:])) != 1 or not 17 <= n[1] <= 36 or len(set(sh)) != 1)):
                bad += 1
    missing = sorted(set(tasks) - ok)
    if bad:
        problems.append(f"h: {bad} request rows or tasks break a tool-count, cached-field or model-name rule")
    if len(missing) > 3:
        problems.append(f"h: {len(missing)} tasks missing in pass 1")
    elif missing:
        notes.append(f"h: missing {missing}")
    for n in notes:
        print("NOTE: " + n)
    if problems:
        fail("A0 pass 1 sanity check failed: " + "; ".join(problems))
    print("A0 pass 1 sanity check passed")


if len(sys.argv) > 1 and sys.argv[1] == "pass1":
    check_pass1()
    print("ok")
else:
    sys.exit(__doc__)
