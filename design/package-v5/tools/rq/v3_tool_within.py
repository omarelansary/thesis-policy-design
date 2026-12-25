#!/usr/bin/env python3
"""Same model, same task: does failing go with a needed tool that was never called? Runs with a deliberately wrong list are left out. Offline (INT-T-194)."""
import collections, glob, json, pathlib, sys
import v3_tool_stages as V
R = [r for r in V.rows() if "wrong" not in r["arm"] and "wl" not in r["arm"]]; print("runs", len(R), sorted({r["arm"] for r in R}))
Q = {}
for f in V.glob.glob(str(V.LOCAL / "runs*/sc*/queries.jsonl")):
    for x in map(json.loads, open(f)): Q[pathlib.Path(f).parent.parent.name, pathlib.Path(f).parent.name, x["task"]] = x.get("searches") or []
ex = [v for v in Q.values() if v][:1]; print("search record", str(ex)[:300])
for half in ("DISCOVERY", "CHECK"):
    for m in ("ds", "gl", "gp"):
        S = [r for r in R if r["m"] == m and (V.sc(r["t"]) in V.DISC) == (half == "DISCOVERY")]; G = collections.defaultdict(list)
        for r in S: r["lost"] = bool(r["need"] - r["called"]); r["ns"] = len(Q.get((r["runs"], r["tag"], r["t"]), [])); G[r["t"]].append(r)
        F = [r for r in S if not r["ok"]]; O = [r for r in S if r["ok"]]; a = lambda X, k: sum(bool(r[k]) for r in X) / max(1, len(X))
        silent = [r for r in F if r["end"] == "completed_called"]; mix = {t: v for t, v in G.items() if len({r["ok"] for r in v}) == 2}
        d = [sum(r["lost"] for r in v if not r["ok"]) / sum(not r["ok"] for r in v) - sum(r["lost"] for r in v if r["ok"]) / sum(r["ok"] for r in v) for v in mix.values()]
        L = [(r, x) for r in silent for x in r["need"] - r["called"]]
        print(f"{half:9} {m}: failed {len(F)} of {len(S)} ({len({r['t'] for r in F})} tasks), silent {len(silent)} | tool never called: failed {a(F,'lost'):.2f} (silent {a(silent,'lost'):.2f}), solved {a(O,'lost'):.2f} | same-task difference {sum(d)/max(1,len(d)):+.2f} over {len(d)} tasks (up {sum(x>0 for x in d)}, down {sum(x<0 for x in d)}) | no search made: silent+lost {sum(r['ns']==0 for r in silent if r['lost'])} of {sum(r['lost'] for r in silent)} | lost tools declared {sum(x in r['dec'] for r,x in L)}, not declared {sum(x not in r['dec'] for r,x in L)}")
        if half == "DISCOVERY": print("      most often lost in silent failures:", collections.Counter((r["t"], x) for r, x in L).most_common(9))
