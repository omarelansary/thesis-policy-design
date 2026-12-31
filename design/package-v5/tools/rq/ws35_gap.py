#!/usr/bin/env python3
"""WS35: how gpt-oss runs of the 168 used test tasks end and fail, by agent. Totals only: no task, text or single check is printed."""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws35_table as T
R = [r for r in T.read(T.TE) if r["model"] == "gp"]; G = collections.defaultdict(dict)
for r in R: G[r["agent"]][r["task"]] = r
def cls(r):
    f = r["failed checks"]; a = [x for x in f if "answers match" in x]
    return "only the answer" if a and len(a) == len(f) else "answer and changes" if a else "only the changes"
for a, D in sorted(G.items()):
    n = [r for r in D.values() if not r["solved"]]; k = collections.Counter(t.split("_")[0] for t, r in D.items() if r["solved"])
    print(f"{a:26} solved {168-len(n):3} | fails by", dict(collections.Counter(cls(r) for r in n)), "| how unsolved runs ended", dict(collections.Counter(str(r["ended"]) for r in n)), "| kinds with 0/1/2/3 solved", [sum(k.get(x, 0) == i for x in {t.split('_')[0] for t in D}) for i in range(4)], "| requests, unsolved", round(sum(r["requests"] for r in n) / len(n), 1), "solved", round(sum(r["requests"] for r in D.values() if r["solved"]) / (168 - len(n)), 1))
V, E, C, O = G["version 6"], G["Executor"], G["code-only"], G["ODFuse"]
print("version 6 only / Executor only:", sum(V[t]["solved"] > E[t]["solved"] for t in V), sum(V[t]["solved"] < E[t]["solved"] for t in V)); d = collections.Counter(V[t]["solved"] - E[t]["solved"] for t in V)
kd = collections.Counter(); [kd.update({t.split("_")[0]: V[t]["solved"] - E[t]["solved"]}) for t in V]; print("by kind, difference in solved (of 3):", dict(sorted(collections.Counter(kd.values()).items())))
W = [t for t in V if V[t]["solved"] and not E[t]["solved"]]; print("of the tasks only version 6 solves, also unsolved by code-only / ODFuse / strong search / normal search:", *[sum(not G[a][t]["solved"] for t in W) for a in ("code-only", "ODFuse", "strong search", "normal search")], "of", len(W)); print("Executor's failures there:", dict(collections.Counter(cls(E[t]) for t in W)))
