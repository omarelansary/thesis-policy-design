#!/usr/bin/env python3
"""WS21, pause and resume of the final test. Shows counts and file states only, never results.
  ws21_pause.py save      fingerprint of every finished run (after all programs have ended)
  ws21_pause.py verify    are all saved runs still there and unchanged, are all counters readable?"""
import glob, hashlib, json, os, sys
R = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/"; L = R + "pilot/local/runs-ws21/"; F = R + "rq/ws21/PAUSE-STATE.json"


def state():
    S, n = {}, 0
    for d in sorted(glob.glob(L + "sc*")):
        for f in ("stats.json", "trace/calls.jsonl"):
            if not os.path.exists(f"{d}/{f}"): continue      # a run that has just started or was cut off by a crash: it is run again
            b = open(f"{d}/{f}", "rb").read(); S[f"{os.path.basename(d)}/{f}"] = hashlib.sha256(b).hexdigest()[:20]
            if f == "stats.json": n += sum(x.get("exception") != "Stop" for x in json.loads(b)["tasks"].values())
    for f in glob.glob(R + "rq/ws21/live/phase-*/ledger-*.jsonl"):
        for x in open(f).read().split("\n")[:-1]:      # the last piece may still be in writing
            try: json.loads(x)
            except ValueError: sys.exit(f"unreadable line in {f}. Nothing was started.")
    return S, n


if sys.argv[1:] == ["save"]:
    S, n = state(); json.dump({"note": "Fingerprint of all runs saved when the final test was paused; ws21_pause.py verify compares.", "finished_runs": n, "files": S}, open(F, "w"), indent=0); os.sync(); print(n, "finished runs,", len(S), "files fingerprinted; everything written to disk")
elif sys.argv[1:] == ["verify"]:
    O = json.load(open(F)); S, n = state(); bad = [k for k, h in O["files"].items() if S.get(k) != h]
    if bad or n < O["finished_runs"]: sys.exit(f"{len(bad)} saved files are missing or changed (first: {bad[:3]}); finished runs {n}, before {O['finished_runs']}. Nothing was started.")
    print(f"all {O['finished_runs']} runs saved at the pause are there and unchanged; finished now: {n} of 2484")
else: sys.exit(__doc__)
