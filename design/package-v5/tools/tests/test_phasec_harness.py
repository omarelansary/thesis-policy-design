"""Offline test of the Phase C harness copy (design/package-v5/tools/v5_phasec.py, AUTH-075): the new arm `ta` (definitions appended to the tools array) and the unchanged arm a1, in --mock mode
(no request, no key, no spend). The runner script of the earlier phases is NOT used (it sources the environment file); the harness is started directly with a dummy key.
Run from the repository root: python3 -I design/package-v5/tools/tests/test_phasec_harness.py"""
import json, os, shutil, subprocess, sys
HOME = os.path.expanduser("~"); PY = HOME + "/r3-work/venv/bin/python"
TASKS = "design/package-v5/inputs/main/MAIN-TASKS.json"; RUNS = "design/package-v5/inputs/pilot/local/runs-scads"; ID = json.load(open(TASKS))["tasks"][0]; ok = True


def check(name, cond, detail=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + detail)); ok = ok and cond


def run(tag, arm):
    shutil.rmtree(f"{RUNS}/{tag}", ignore_errors=True)
    r = subprocess.run(["env", "-i", "PATH=" + os.environ["PATH"], "HOME=" + HOME, "SCADS_API_KEY=dummy", "SCADS_BASE_URL=http://mock.invalid", PY, "design/package-v5/tools/v5_phasec.py", "--tag", tag, "--arm", arm, "--mock",
                        "--model", "deepseek-ai/DeepSeek-V4.1-Flash", "--price", "0.2,0.02,0.6", "--task-file", TASKS, "--ids", ID], capture_output=True, text=True, timeout=300)
    d = f"{RUNS}/{tag}"; rows = [json.loads(l) for l in open(f"{d}/trace/calls.jsonl")] if os.path.exists(f"{d}/trace/calls.jsonl") else []
    st = json.load(open(f"{d}/stats.json")) if os.path.exists(f"{d}/stats.json") else {}
    ev = [json.loads(l) for l in open(f"{d}/events.jsonl")] if os.path.exists(f"{d}/events.jsonl") else []
    return r, rows, st, ev


r, rows, st, ev = run("mock-c-ta", "ta"); nt = [x["n_tools"] for x in rows]; rec = next(iter(st.get("tasks", {}).values()), {})
check("ta: the run finishes and the task completes", r.returncode == 0 and rec.get("terminated") == "completed_called", r.stdout[-200:] + r.stderr[-200:])
check("ta: the tools array starts as A1's 17 tools and grows by the definitions a search returned (17, then 20)", nt[:1] == [17] and nt[1:] == [20] * (len(nt) - 1) and len(nt) >= 3, str(nt))
check("ta: three definitions appended, and a native call of an appended tool is routed as native", rec.get("appended_n") == 3 and rec.get("native_calls") == 1 and "native_appended" in [e.get("route") for e in ev if e.get("type") == "call"], str(rec.get("appended")))
check("ta: the array changed exactly once, after the search (two distinct tools hashes), as intended", len({x["tools_sha"] for x in rows}) == 2, str([x["tools_sha"] for x in rows]))
r, rows, st, ev = run("mock-c-a1", "a1"); nt = [x["n_tools"] for x in rows]
check("a1 in the copy is unchanged: a constant array of 17 tools", r.returncode == 0 and set(nt) == {17}, str(nt))
print("ALL OK" if ok else "FAILURES"); sys.exit(0 if ok else 1)
