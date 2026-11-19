"""Preflight checks for the main-study driver (design/package-v5/inputs/main/CANONICAL-PLAN.md, P2.01 and the start rule G0).
Usage: python3 -I design/package-v5/tools/plan_preflight.py g0 | pins | pins-update | ledger EST CAP | all EST CAP | pass1 | pass1gb (group B, H pass 1; MAIN_HARNESS=v5_pilot_gb.py) | pass1ds (DeepSeek study; set MAIN_DIR, MAIN_RUNS, MAIN_LEDGER, MAIN_HARNESS=v5_pilot_scads.py, MAIN_TASKS)
Exit 0 = ok; 1 = refused (the reason is printed). Read-only except `pins-update`, which only the lead runs after a recorded change.
 g0      the human's go-ahead is recorded: `inputs/main/G0.json` names an intake file that exists, and the intake's id appears in ops/AUTHORIZATIONS.md
 pins    the harness, the task file and the resume helper have the sha256 recorded in `inputs/main/PINS.json` (a change mid-study stops the driver)
 ledger  the ledger total plus the run's estimate plus the reserve fits under the cap
 pass1   automatic sanity check of pass 1 (counts, tool-count rules, provider, billing); not an audit, it only refuses to start pass 2 on a broken pass 1
Paths can be overridden for tests with MAIN_DIR, MAIN_RUNS, MAIN_LEDGER, MAIN_AUTHZ."""
import glob
import hashlib
import json
import os
import re
import sys

ROOT = "design/package-v5"
MAIN = os.environ.get("MAIN_DIR", f"{ROOT}/inputs/main")
RUNS = os.environ.get("MAIN_RUNS", f"{ROOT}/inputs/pilot/local/runs")
LEDGER = os.environ.get("MAIN_LEDGER", f"{ROOT}/inputs/pilot/local/ledger.jsonl")
AUTHZ = os.environ.get("MAIN_AUTHZ", "ops/AUTHORIZATIONS.md")
HARNESS = os.environ.get("MAIN_HARNESS", "v5_pilot.py")      # the DeepSeek study pins v5_pilot_scads.py instead (AUTH-044)
TASKS = os.environ.get("MAIN_TASKS", f"{MAIN}/MAIN-TASKS.json")
PIN_FILES = {HARNESS: f"{ROOT}/tools/{HARNESS}", "MAIN-TASKS.json": TASKS, "ext_resume.py": f"{ROOT}/tools/ext_resume.py"}
for _x in filter(None, os.environ.get("MAIN_PIN_EXTRA", "").split(",")):      # AUTH-047 (AU5): more pinned files for group B, as name=path
    _n, _p = _x.split("=", 1)
    PIN_FILES[_n] = _p


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def fail(msg):
    print("REFUSED: " + msg)
    sys.exit(1)


def check_g0():
    p = f"{MAIN}/G0.json"
    if not os.path.exists(p):
        fail("gate G0 is not recorded (no inputs/main/G0.json): the human's message that the cap is increased must be recorded first")
    g = json.load(open(p))
    intake = g.get("intake", "")
    if not intake or not os.path.exists(intake):
        fail(f"G0.json names an intake file that does not exist: {intake!r}")
    m = re.search(r'^id: "(INT-T-\d+)"', open(intake).read(), re.M)
    if not m or m.group(1) not in open(AUTHZ).read():
        fail("the intake id of G0 does not appear in the authorization register")


def check_pins():
    p = f"{MAIN}/PINS.json"
    if not os.path.exists(p):
        fail("no inputs/main/PINS.json (run `pins-update` once, as the lead, and record it)")
    pins = json.load(open(p))
    for name, path in PIN_FILES.items():
        if pins.get(name) != sha(path):
            fail(f"{name} changed since it was pinned; a change in the middle of the study needs a written amendment and `pins-update`")


def ledger_total():
    tot = 0.0
    for line in open(LEDGER):
        r = json.loads(line)
        if r.get("kind") == "done":
            tot += r.get("spend", 0.0)
    return tot


def check_ledger(est, cap):
    t = ledger_total()
    if t + est + 0.10 > cap:
        fail(f"ledger ${t:.2f} plus this run's estimate ${est:.2f} plus the reserve would pass the cap ${cap:.2f}")


def check_pass1():
    tasks = json.load(open(TASKS))["tasks"]
    problems, notes = [], []
    for model in ("mm", "glm"):
        for arm in ("a1", "ps", "ca", "k0"):
            ok, bad_rows = set(), 0
            for d in sorted(glob.glob(f"{RUNS}/m1-{model}-{arm}-c*")):
                if not os.path.exists(f"{d}/stats.json"):
                    problems.append(f"{os.path.basename(d)}: no stats.json")
                    continue
                st = json.load(open(f"{d}/stats.json"))["tasks"]
                ok |= {t for t, r in st.items() if r.get("exception") in (None, "TaskCap")}
                dropped = {t for t, r in st.items() if r.get("exception") not in (None, "TaskCap")}   # tasks cut by a stop or a crash are rerun and excluded from the analysis: their rows are ignored here too
                for line in open(f"{d}/trace/calls.jsonl"):
                    r = json.loads(line)
                    if r.get("status") != "ok" or r.get("task") in dropped:
                        continue
                    n = r.get("n_tools")
                    rule = {"a1": n == 17, "ps": n is not None and 0 <= n <= 20, "ca": n == 0, "k0": n == 469}[arm]
                    prov = r.get("provider") == "GMICloud"
                    cost, comp = r.get("cost"), r.get("computed_cost")
                    bill = cost is None or comp is None or abs(cost - comp) <= 1e-3 * max(abs(comp), 1e-9) + 1e-8
                    if not (rule and prov and bill):
                        bad_rows += 1
            missing = sorted(set(tasks) - ok)
            if bad_rows:
                problems.append(f"{model} {arm}: {bad_rows} request rows break a tool-count, provider or billing rule")
            if len(missing) > 3:
                problems.append(f"{model} {arm}: {len(missing)} tasks missing in pass 1")
            elif missing:
                notes.append(f"{model} {arm}: missing {missing}")
    for n in notes:
        print("NOTE: " + n)
    if problems:
        fail("pass 1 sanity check failed: " + "; ".join(problems))
    print("pass 1 sanity check passed")


def check_pass1ds():
    """Sanity check of pass 1 of the DeepSeek study (AUTH-044): counts, tool-count rules, cached-token field, model name. Not an audit."""
    tasks = json.load(open(TASKS))["tasks"]
    problems, notes = [], []
    for arm in ("a1", "ps", "ca", "k0"):
        ok, bad_rows = set(), 0
        for d in sorted(glob.glob(f"{RUNS}/d1-ds-{arm}-c*")):
            if not os.path.exists(f"{d}/stats.json"):
                problems.append(f"{os.path.basename(d)}: no stats.json")
                continue
            st = json.load(open(f"{d}/stats.json"))["tasks"]
            ok |= {t for t, r in st.items() if r.get("exception") in (None, "TaskCap")}
            dropped = {t for t, r in st.items() if r.get("exception") not in (None, "TaskCap")}
            for line in open(f"{d}/trace/calls.jsonl"):
                r = json.loads(line)
                if r.get("status") != "ok" or r.get("task") in dropped:
                    continue
                n = r.get("n_tools")
                rule = {"a1": n == 17, "ps": n is not None and 0 <= n <= 20, "ca": n == 0, "k0": n == 469}[arm]
                if not (rule and r.get("cached_field") not in (None, "absent") and str(r.get("model", "")).startswith("deepseek-ai/DeepSeek-V4.1")):
                    bad_rows += 1
        missing = sorted(set(tasks) - ok)
        if bad_rows:
            problems.append(f"{arm}: {bad_rows} request rows break a tool-count, cached-field or model-name rule")
        if len(missing) > 3:
            problems.append(f"{arm}: {len(missing)} tasks missing in pass 1")
        elif missing:
            notes.append(f"{arm}: missing {missing}")
    for n in notes:
        print("NOTE: " + n)
    if problems:
        fail("DeepSeek pass 1 sanity check failed: " + "; ".join(problems))
    print("DeepSeek pass 1 sanity check passed")


def check_pass1gb():
    """Sanity check of H pass 1 (group B, AUTH-047): counts per model, the hybrid's tool-count rule per task (no tools on the predictor call, then one constant array of 17 to 36 tools, the same tools_sha on every later request), provider, billing. Not an audit."""
    tasks = json.load(open(TASKS))["tasks"]
    problems, notes = [], []
    for model in ("mm", "glm"):
        ok, bad_rows = set(), 0
        for d in sorted(glob.glob(f"{RUNS}/g1-{model}-h-c*")):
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
                cost, comp = r.get("cost"), r.get("computed_cost")
                bill = cost is None or comp is None or abs(cost - comp) <= 1e-3 * max(abs(comp), 1e-9) + 1e-8
                if r.get("provider") != "GMICloud" or not bill:
                    bad_rows += 1
            for t, rows in per.items():
                n = [x.get("n_tools") for x in rows]
                sh = [x.get("tools_sha") for x in rows[1:]]
                if n[0] != 0 or (len(n) > 1 and (len(set(n[1:])) != 1 or not 17 <= n[1] <= 36 or len(set(sh)) != 1)):
                    bad_rows += 1
        missing = sorted(set(tasks) - ok)
        if bad_rows:
            problems.append(f"{model} h: {bad_rows} request rows or tasks break a tool-count, provider or billing rule")
        if len(missing) > 3:
            problems.append(f"{model} h: {len(missing)} tasks missing in pass 1")
        elif missing:
            notes.append(f"{model} h: missing {missing}")
    for n in notes:
        print("NOTE: " + n)
    if problems:
        fail("H pass 1 sanity check failed: " + "; ".join(problems))
    print("H pass 1 sanity check passed")


cmd = sys.argv[1] if len(sys.argv) > 1 else ""
if cmd == "g0":
    check_g0()
elif cmd == "pins":
    check_pins()
elif cmd == "pins-update":
    json.dump({n: sha(p) for n, p in PIN_FILES.items()}, open(f"{MAIN}/PINS.json", "w"), indent=1)
    print("pins written")
elif cmd == "ledger":
    check_ledger(float(sys.argv[2]), float(sys.argv[3]))
elif cmd == "all":
    check_g0()
    check_pins()
    check_ledger(float(sys.argv[2]), float(sys.argv[3]))
elif cmd == "pass1":
    check_pass1()
elif cmd == "pass1ds":
    check_pass1ds()
elif cmd == "pass1gb":
    check_pass1gb()
else:
    sys.exit(__doc__)
print("ok")
