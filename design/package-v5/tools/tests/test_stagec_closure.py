"""Offline test of tools/stagec_closure.py on SYNTHETIC run folders (no real data, no request): it runs end to end, the arm-symmetric
task stratification removes a capped task from every arm, the two-part bill counts the cap, and the whole-bill ratio equals a hand computation.
Run from the workspace root: python3 -I design/package-v5/tools/tests/test_stagec_closure.py"""
import json, os, shutil, subprocess, sys
SC = "/tmp/claude-1000/s/323883559803/scratchpad/closure-test"; shutil.rmtree(SC, ignore_errors=True); RUNS = SC + "/runs"; os.makedirs(RUNS)
tasks = json.load(open("design/package-v5/inputs/main/MAIN-TASKS.json"))["tasks"][:9]
CAPPED = tasks[0]
ARM_COST = {"a1": 1.0, "ta": 1.2, "a1s": 0.8, "a1sp": 0.85, "x0": 0.75, "k0": 2.0, "h": 0.9}


def mk(tag, arm, p):
    d = f"{RUNS}/{tag}"; os.makedirs(d + "/trace"); st = {}; ev = {}; calls = []; qs = []
    for ti, t in enumerate(tasks):
        cap = (arm == "a1" and t == CAPPED and p == 1); n = 50 if cap else 6 + (ti % 3)
        decl = {"a1": 17, "ta": 17, "a1s": 20, "a1sp": 26, "x0": 20, "k0": 469, "h": 22}[arm]
        for i in range(n):
            nt = 0 if (arm == "h" and i == 0) else decl
            prompt = int(5000 * ARM_COST[arm]) + 300 * i
            calls.append({"task": t, "id": f"{tag}-{len(calls) + 1}", "status": "ok", "n_tools": nt, "prompt": prompt, "cached": prompt // 2 if i else 0, "completion": 50, "tool_calls": ["supervisor__show_profile"], "ts": f"2026-12-08T10:{p:02d}:00Z", "finish_reason": "tool_calls"})
        srch = 0 if arm in ("x0", "k0") else (3 if arm in ("a1", "ta") else 1)
        st[t] = {"exception": None, "steps": n, "calls": n, "searches": srch, "declared": decl, "needed": 3, "seeds_needed": 3, "seeds": ["a", "b", "c", "d"],
                 "terminated": "step_cap" if cap else "completed_called", "surface": {}}
        ev[t] = {"success": (not cap) and (ti % 4 != 1)}; qs.append({"task": t, "searches": []})
    json.dump({"tasks": st}, open(d + "/stats.json", "w")); json.dump({"individual": ev}, open(d + "/evaluation.json", "w"))
    json.dump({"harness_sha256": "test"}, open(d + "/run-meta.json", "w"))
    open(d + "/trace/calls.jsonl", "w").write("\n".join(json.dumps(c) for c in calls) + "\n"); open(d + "/queries.jsonl", "w").write("\n".join(json.dumps(x) for x in qs) + "\n")


for a in ARM_COST:
    for p in ((1,) if a == "k0" else (1, 2)): mk(f"scgp-c1-{a}-p{p}-c1", a, p)
env = {"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], "STAGEC_RUNS": RUNS}; ok = True
def check(n, c, d=""):
    global ok; print(("PASS " if c else "FAIL ") + n + ("" if c else "  " + str(d)[-400:])); ok = ok and c
r = subprocess.run([sys.executable, "-I", "design/package-v5/tools/stagec_closure.py", "gptoss", "--out", SC + "/out.json"], capture_output=True, text=True, env=env)
check("closure runs", r.returncode == 0 and os.path.exists(SC + "/out.json"), r.stderr)
if ok:
    o = json.load(open(SC + "/out.json"))
    check("capped task is the only cap-prone task", o["cap_prone_tasks"]["tasks"] == [CAPPED], o["cap_prone_tasks"])
    tp = o["two_part_bill"]["a1"]; check("two-part: one cap in 18 A1 task-passes", abs(tp["cap_rate (step cap or context refusal)"] - round(1 / 18, 3)) < 1e-9, tp)
    e = next(x for x in o["audit_followups_by_contrast"] if x["contrast"] == "ta vs a1")
    check("never-capped stratum excludes the capped task in both passes", e["never_capped_tasks"]["n"] == 16 and e["cap_prone_tasks"]["n"] == 2, e)
    check("VC1 clean on synthetic data", all(v["violations"] == 0 for v in o["VC1_declared_tool_count"].values()), o["VC1_declared_tool_count"])
    check("H predictor recall 1.0", o["H_predictor"]["recall"] == 1.0, o["H_predictor"])
print("ALL OK" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
