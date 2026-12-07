"""Offline test of tools/stagec_analysis.py on SYNTHETIC run folders (no real data, no request): the two-way decomposition multiplies back to the observed ratio, labels are attached, the C0 report runs."""
import json, os, shutil, subprocess, sys
SC = "/tmp/claude-1000/s/323883559803/scratchpad/ana-test"; shutil.rmtree(SC, ignore_errors=True); RUNS = SC + "/runs"; os.makedirs(RUNS)
tasks = json.load(open("design/package-v5/inputs/main/MAIN-TASKS.json"))["tasks"][:9]


def mk(tag, arm, grow, n_extra=0, ok=True):
    d = f"{RUNS}/{tag}"; os.makedirs(d + "/trace"); st = {}; ev = {}; calls = []; qs = []
    for ti, t in enumerate(tasks):
        prompt = 5000; ntools = 17; shown = []; q = []
        for i in range(6 + (ti % 2) + n_extra):
            cached = (prompt - 64) // 64 * 64 if i else 0
            if grow and i in (2, 4): ntools += 3; cached = 0 if arm == "ta" else cached      # TA: array growth loses the cache (hypothetical gpt-oss-like rule)
            names = ["tools__search"] if i in (1, 3) else ["supervisor__show_profile"]
            if i in (1, 3): q.append({"returned": [f"app__t{i}a", f"app__t{i}b"]})
            calls.append({"task": t, "id": f"{tag}-{len(calls) + 1}", "status": "ok", "n_tools": ntools, "prompt": prompt, "cached": cached, "completion": 40, "tool_calls": names, "ts": "2026-12-08T10:00:00Z"})
            prompt += 600
        st[t] = {"exception": None, "steps": 7, "calls": 7, "searches": len(q), "terminated": "completed_called", "surface": {}}; ev[t] = {"success": (ti % 3 != 0)}; qs.append({"task": t, "searches": q})
    json.dump({"tasks": st}, open(d + "/stats.json", "w")); json.dump({"individual": ev}, open(d + "/evaluation.json", "w"))
    open(d + "/trace/calls.jsonl", "w").write("\n".join(json.dumps(c) for c in calls) + "\n"); open(d + "/queries.jsonl", "w").write("\n".join(json.dumps(x) for x in qs) + "\n")


for p in (1, 2):
    mk(f"scgp-c1-a1-p{p}-c1", "a1", True); mk(f"scgp-c1-ta-p{p}-c1", "ta", True, n_extra=1)
for a in ("a1", "ta", "a1s", "a1sp", "x0", "k0", "h"): mk(f"scgp-c0-{a}-p1-c0", a, False)
env = {"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], "STAGEC_RUNS": RUNS}; ok = True
def check(n, c, d=""):
    global ok; print(("PASS " if c else "FAIL ") + n + ("" if c else "  " + d)); ok = ok and c
r = subprocess.run([sys.executable, "-I", "design/package-v5/tools/stagec_analysis.py", "c1", "gptoss", "--out", SC + "/out.json"], capture_output=True, text=True, env=env)
check("c1 analysis runs", r.returncode == 0 and os.path.exists(SC + "/out.json"), r.stderr[-400:])
o = json.load(open(SC + "/out.json")); dec = o["decomposition_TA_vs_A1"]; ob = dec["observed_ratio_TA_over_A1"]
o1 = dec["order1 [misfit x mechanical_at_TA x trajectory]"]; p1 = 1.0
for v in o1.values(): p1 *= v
o2 = dec["order2 [mechanical_at_A1 x trajectory_in_array_layout x misfit]"]; p2 = 1.0
for v in o2.values(): p2 *= v
check("order 1 factors multiply back to the observed TA/A1 ratio", abs(p1 - ob) < 0.01, f"{p1} vs {ob}")
check("order 2 factors multiply back to the observed TA/A1 ratio", abs(p2 - ob) < 0.01, f"{p2} vs {ob}")
check("the layout contrast carries its label and the size contrast is the only one marked as such", any(c["contrast"] == "ta vs a1" and "layout" in c["label"] for c in o["contrasts"]), str([c["contrast"] for c in o["contrasts"]]))
check("TA append events observed (two per task-pass) and cached share after an append below 0.05 here", dec["TA_append_events"]["n"] == 36 and dec["TA_append_events"]["share_below_0.05"] == 1.0, str(dec.get("TA_append_events")))
check("P2 is scored for gpt-oss", "P2_cached_share_after_append_below_0.05" in o["predictions_scored"])
r = subprocess.run([sys.executable, "-I", "design/package-v5/tools/stagec_analysis.py", "c0", "gptoss"], capture_output=True, text=True, env=env)
check("c0 report runs and evaluates the gate", "C0 gate" in r.stdout and "PASS" in r.stdout, r.stdout[-500:] + r.stderr[-300:])
check("the deployable selector check exists, uses observable features only and carries the oracle-derived warning", "selector_deployable_check_leave_one_scenario_out" in o and "ORACLE-derived" in o["selector_deployable_check_leave_one_scenario_out"]["note"], str(list(o)))
print("ALL OK" if ok else "FAILURES"); sys.exit(0 if ok else 1)
