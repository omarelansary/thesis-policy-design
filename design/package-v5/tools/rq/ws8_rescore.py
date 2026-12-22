#!/usr/bin/env python3
"""WS8: grade offline the finished tasks of run folders that were stopped before evaluation.json was written (no model request).
Uses ws6_rescore.py (the harness's own grading call, nothing written to the run folder) and re-grades already-graded tasks as a check.
  python3 -I tools/rq/ws8_rescore.py MODEL      only after MODEL's runs are done (a folder still running also has no evaluation.json)"""
import glob, json, os, pathlib, subprocess, sys
PK = pathlib.Path(__file__).resolve().parents[2]; M = {"dsflash": "ds", "gptoss": "gp", "glmflash": "gl"}; mt = sys.argv[1]; OUT = PK / "inputs/rq/ws8/offline/rescore.json"
assert open(PK / f"inputs/rq/ws8/live/run-{mt}.log").read().rstrip().endswith("done"), "the model's runs are not finished"
res = json.load(open(OUT)) if OUT.exists() else {}
def run(f, a, b): 
    p = subprocess.run([os.path.expanduser("~/r3-work/venv/bin/python"), str(PK / "tools/rq/ws6_rescore.py"), f, ",".join(a), "--check", ",".join(b)], capture_output=True, text=True, timeout=600)
    return json.loads([l for l in p.stdout.splitlines() if l.startswith("{")][-1])
D = sorted(glob.glob(str(PK / f"inputs/pilot/local/runs-ws8/sc{M[mt]}-m8*")))
for d in D:
    if os.path.exists(d + "/evaluation.json") or not os.path.exists(d + "/stats.json"): continue
    T = [t for t, r in json.load(open(d + "/stats.json"))["tasks"].items() if r.get("exception") != "Stop"]
    if T: res[os.path.basename(d)] = {t: v for t, v in run(d, T, [])["graded"].items()}; print(os.path.basename(d), res[os.path.basename(d)])
same = n = 0                                       # check: the method must reproduce stored grades, failures included
C = [(d, t, bool(v.get("success"))) for d in D if os.path.exists(d + "/evaluation.json") for t, v in json.load(open(d + "/evaluation.json"))["individual"].items()]
for d, t, s in [c for c in C if not c[2]][:3] + [c for c in C if c[2]][:3]: n += 1; same += run(d, [], [t])["check"][t].get("success") == s
print("check: stored grade reproduced", same, "of", n); json.dump(res, open(OUT, "w"), indent=1)
