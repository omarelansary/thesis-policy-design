#!/usr/bin/env python3
"""WS28, the real Executor on the second test, as fixed in inputs/rq/ws28/PROTOCOL-TEST-2026-12-30.md, offline.  ws28_test_analyze.py test | selfcheck
Bill, intervals and tables of ws23_analyze.py and ws25_analyze.py, unchanged. Refuses until all runs are finished and if the model was never asked in one. selfcheck: the same program on the 30 practice tasks must give summary-practice.json."""
import collections, glob, json, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws23_analyze as A, ws25_analyze as B
E, V = "executor", "version 1"; T_ = {"test": ({"runs-ws25": {"search": "a1", "policy": "m5_rabk", V: "m6_tool", "code": "ca"}, "runs-ws27-test": {"strong search": "a1_strong"}, "runs-ws28-test": {E: "a1_execsearch"}}, ((V, E), ("policy", E), (E, "strong search"), (E, "search"), (E, "code")), 168),
     "selfcheck": ({"runs-ws24": {"policy": "m5_rabk", V: "m6_tool", "code": "ca"}, "runs-ws28": {E: "a1_execsearch"}}, ((V, E), (E, "policy"), (E, "code")), 30)}


def programs(run):
    """Counts only, no task: how Executor was used."""
    c = collections.Counter()
    for f in glob.glob(A.L + run + "/sc*/events.jsonl"):
        m = f.split("/")[-2][2:4]
        for l in open(f):
            r = json.loads(l)
            if r.get("type") == "executor": c[m, r["tool"]] += 1; c[m, "ended with an error"] += bool(r["error"]); c[m, "paused"] += bool(r["paused"]); c[m, "calls to AppWorld"] += len(r["calls"]); c[m, "seconds of Executor"] += r["seconds"]
    return {" ".join(k): round(v, 1) for k, v in sorted(c.items())}


if __name__ == "__main__":
    st = sys.argv[1]; sets, A.PAIRS, n = T_[st]; NAME = {(r, a): x for r, v in sets.items() for x, a in v.items()}; D = collections.defaultdict(dict)
    ds = [(r, d) for r in sets for d in sorted(glob.glob(A.L + r + "/sc*")) if os.path.exists(d + "/evaluation.json") and os.path.exists(d + "/stats.json") and (r, d.split("-g")[-1].split("-")[1]) in NAME]
    with mp.get_context("fork").Pool(3) as P:
        for (r, d), o in zip(ds, P.imap(A.folder, [d for r, d in ds], chunksize=4)):
            for m, a, t, *x in o: k = m, NAME[r, a]; assert t not in D[k], k; D[k][t] = x
    T = sorted({t for v in D.values() for t in v})
    if len(D) != 3 * len(NAME) or len(T) != n or any(len(v) != n for v in D.values()): sys.exit(f"not all runs are finished ({sum(map(len, D.values()))} of {3 * n * len(NAME)}); nothing was read")
    dead = collections.Counter(k for k, v in D.items() for x in v.values() if x[3] == 0 and k[1] == E)
    if dead: sys.exit(f"runs in which the model was never asked: {dict(dead)}; nothing was read")
    ks = sorted({t.split("_")[0] for t in T}); G = {m: {x: D[m, x] for x in NAME.values()} for m in ("ds", "gl", "gp")}
    with mp.get_context("fork").Pool(3) as P: O = dict(P.starmap(A.model, [(m, G[m], T, ks, set()) for m in G])); Q = dict(zip(G, P.starmap(B.solved, [(G[m], T, ks) for m in G])))
    for m in G: O[m]["bill per solved task"] = Q[m]
    if st == "selfcheck":
        S = json.load(open(A.R + "inputs/rq/ws28/summary-practice.json")); K = {E: E, "policy": "policy", "code": "code", V: "v1 program tool"}
        bad = [(m, x) for m in G for x, y in K.items() if any(O[m][x][q] != S[m][y][q] for q in ("solved", "bill per task, thousand units"))] + [(m, p) for m in G for p in (f"{E} against policy", f"{E} against code") if O[m][p]["bill % server-free"] != S[m][p]["bill % server-free"]]
        print("differences to summary-practice.json:", bad or "none"); sys.exit(bool(bad))
    O["programs"] = programs("runs-ws28-test"); json.dump({"tasks": n, **O}, open(A.R + "inputs/rq/ws28/summary-test.json", "w"), indent=1); print(O["programs"])
    for m in G: print("\n==", m); [print(k, json.dumps({x: y for x, y in v.items() if x != "prices"})) for k, v in O[m].items()]
