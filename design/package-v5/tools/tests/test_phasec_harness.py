"""Offline test of the Phase C harness copy (design/package-v5/tools/v5_phasec.py, AUTH-075): the new arm `ta` (definitions appended to the tools array) and the unchanged arm a1, in --mock mode
(no request, no key, no spend). The runner script of the earlier phases is NOT used (it sources the environment file); the harness is started directly with a dummy key.
Run from the repository root: python3 -I design/package-v5/tools/tests/test_phasec_harness.py"""
import json, os, shutil, subprocess, sys
HOME = os.path.expanduser("~"); PY = HOME + "/r3-work/venv/bin/python"
TASKS = "design/package-v5/inputs/main/MAIN-TASKS.json"; RUNS = "design/package-v5/inputs/pilot/local/runs-scads"; ID = json.load(open(TASKS))["tasks"][0]; ok = True


def check(name, cond, detail=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + detail)); ok = ok and cond


def run(tag, arm, *extra):
    shutil.rmtree(f"{RUNS}/{tag}", ignore_errors=True); LD = f"/tmp/claude-1000/s/323883559803/scratchpad/mockled-{tag}"; shutil.rmtree(LD, ignore_errors=True); LED = LD + "/ledger.jsonl"
    r = subprocess.run(["env", "-i", "PATH=" + os.environ["PATH"], "HOME=" + HOME, "SCADS_API_KEY=dummy", "SCADS_BASE_URL=http://mock.invalid", PY, "design/package-v5/tools/v5_phasec.py", "--tag", tag, "--arm", arm, "--mock",
                        "--model", "deepseek-ai/DeepSeek-V4.1-Flash", "--price", "0.2,0.02,0.6", "--task-file", TASKS, "--ids", ID, "--ledger", LED, *extra], capture_output=True, text=True, timeout=300)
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

r, rows, st, ev = run("mock-c-a1s", "a1s"); nt = [x["n_tools"] for x in rows]; rec = next(iter(st.get("tasks", {}).values()), {})
check("a1s: A1's surface plus exactly the needed non-core tools declared (seeds all needed), constant array", r.returncode == 0 and len(set(nt)) == 1 and nt[0] == 17 + len(rec.get("seeds", [])) and rec.get("seeds_needed") == len(rec.get("seeds", [])) > 0, f"{nt} {rec.get('seeds')} {r.stderr[-200:]}")
json.dump({ID: 9}, open("/tmp/claude-1000/s/323883559803/scratchpad/pad-test.json", "w"))
r, rows, st, ev = run("mock-c-a1sp", "a1sp", "--pad-file", "/tmp/claude-1000/s/323883559803/scratchpad/pad-test.json"); nt = [x["n_tools"] for x in rows]; rec = next(iter(st.get("tasks", {}).values()), {})
check("a1sp: padded to 9 non-core tools declared (needed first, then distractors), constant array", r.returncode == 0 and len(set(nt)) == 1 and nt[0] == 17 + 9 and len(rec.get("seeds", [])) == 9 and rec.get("seeds_needed", 0) >= 1, f"{nt} {len(rec.get('seeds', []))} {r.stderr[-200:]}")
r, rows, st, ev = run("mock-c-x0", "ks", "--size", "20"); nt = [x["n_tools"] for x in rows]
check("x0 = ks size 20: 20 tools declared on every request, no search tool", r.returncode == 0 and set(nt) == {20}, f"{nt} {r.stderr[-200:]}")
r, rows, st, ev = run("mock-c-k0", "k0"); nt = [x["n_tools"] for x in rows]
check("k0 in the copy: 469 tools declared on every request", r.returncode == 0 and set(nt) == {469}, f"{nt} {r.stderr[-200:]}")
shutil.rmtree(f"{RUNS}/mock-c-ctx", ignore_errors=True)
r, rows, st, ev = run("mock-c-ctx", "a1", "--mock-fault", "http_400_ctx", "--ids", *json.load(open(TASKS))["tasks"][:3])
tk = st.get("tasks", {})
check("a context-length 400 on three consecutive tasks is counted as three refused tasks, not a stop of the run", r.returncode == 0 and len(tk) == 3 and all(x.get("terminated") == "refused_400" for x in tk.values()) and not st.get("stopped"), f"rc {r.returncode} {list(tk.values())[:1]} {r.stdout[-200:]}")
print("ALL OK" if ok else "FAILURES"); sys.exit(0 if ok else 1)
