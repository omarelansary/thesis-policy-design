#!/usr/bin/env python3
"""WS27, practice: v5 + programs with the smarter search (m6_join, runs-ws27) against v5 + programs (m6_tool, runs-ws24), 30 tasks, as fixed in inputs/rq/ws27/PROTOCOL-PRACTICE-2026-12-28.md. Offline. Functions of ws23_analyze.py and ws25_analyze.py, unchanged."""
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws23_analyze as A, ws25_analyze as B
X, Y = "with smarter search", "without"; A.PAIRS = ((X, Y),); D = collections.defaultdict(dict); S = collections.Counter()
for r, a, n in (("runs-ws27", "m6_join", X), ("runs-ws24", "m6_tool", Y)):
    for d in sorted(glob.glob(f"{A.L}{r}/sc*-{a}-p1*")):
        if not (os.path.exists(d + "/evaluation.json") and os.path.exists(d + "/stats.json")): continue
        for m, _, t, *x in A.folder(d): assert t not in D[m, n], (m, n, t); D[m, n][t] = x
        if n == X:
            for l in open(d + "/events.jsonl"):
                y = json.loads(l)
                if y.get("type") == "search_rank": m = re.search(r"/sc(\w\w)-", d)[1]; S[m + " " + y["how"]] += 1; S[m + " tokens"] += y.get("tokens") or 0
T = sorted({t for v in D.values() for t in v}); assert len(D) == 6 and len(T) == 30 and all(len(v) == 30 for v in D.values()), "not all runs are finished"
ks = sorted({t.split("_")[0] for t in T}); O = {"tasks": 30, "searches": dict(S)}
for m in ("ds", "gl", "gp"):
    G = {n: D[m, n] for n in (X, Y)}; O[m] = A.model(m, G, T, ks, set())[1]; O[m]["bill per solved task"] = B.solved(G, T, ks); p = O[m][f"{X} against {Y}"]
    print(m, "solved", O[m][X]["solved"], O[m][Y]["solved"], "| bill", O[m][X]["bill per task, thousand units"], O[m][Y]["bill per task, thousand units"], "|", p["bill % server-free"], "without most different", p["bill % without the task that differs most"], "| solved", p["solved"], "only one", p["only one of the two solved"], "| per solved %", O[m]["bill per solved task"][f"{X} against {Y}, %"], "| ended", O[m][X]["ended"])
print("searches", O["searches"]); json.dump(O, open(A.R + "inputs/rq/ws27/summary-practice.json", "w"), indent=1)
