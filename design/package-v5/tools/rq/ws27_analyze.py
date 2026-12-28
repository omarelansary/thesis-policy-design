#!/usr/bin/env python3
"""WS27, strong search on the second test, as fixed in inputs/rq/ws27/PROTOCOL-TEST-2026-12-28.md, offline.  ws27_analyze.py test | selfcheck
Bill, intervals and tables of ws23_analyze.py and ws25_analyze.py, unchanged. Refuses until all 504 runs and the 3,024 of the second test are finished. selfcheck: the same program on the 9 practice tasks (strong search of WS27, search and policy of WS23)."""
import collections, glob, json, multiprocessing as mp, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws23_analyze as A, ws25_analyze as B
S = "strong search"; T_ = {"test": ({"runs-ws25": {"search": "a1", "policy": "m5_rabk", "version 1": "m6_tool"}, "runs-ws27-test": {S: "a1_strong"}}, (("policy", S), ("version 1", S), (S, "search")), 168, A.R + "inputs/rq/ws27/summary-test.json"),
     "selfcheck": ({"runs-ws23-trial": {"search": "a1", "policy": "m5_rabk"}, "runs-ws27-trial": {S: "a1_strong"}}, (("policy", S), (S, "search")), 9, None)}


def searches(run):
    c = collections.Counter()
    for f in glob.glob(A.L + run + "/sc*/events.jsonl"):
        for l in open(f):
            r = json.loads(l)
            if r.get("type") == "search_rank": m = re.search(r"/sc(\w\w)-", f)[1]; c[m, r["how"]] += 1; c[m, "tokens"] += r.get("tokens") or 0
    return {" ".join(k): v for k, v in sorted(c.items())}


if __name__ == "__main__":
    sets, A.PAIRS, n, out_f = T_[sys.argv[1]]; NAME = {(r, a): x for r, v in sets.items() for x, a in v.items()}; D = collections.defaultdict(dict)
    ds = [(r, d) for r in sets for d in sorted(glob.glob(A.L + r + "/sc*")) if os.path.exists(d + "/evaluation.json") and os.path.exists(d + "/stats.json") and (r, d.split("-g")[-1].split("-")[1]) in NAME]
    with mp.get_context("fork").Pool(3) as P:
        for (r, d), o in zip(ds, P.imap(A.folder, [d for r, d in ds], chunksize=4)):
            for m, a, t, *x in o: k = m, NAME[r, a]; assert t not in D[k], (k, t); D[k][t] = x
    T = sorted({t for v in D.values() for t in v})
    if len(D) != 3 * len(NAME) or len(T) != n or any(len(v) != n for v in D.values()): sys.exit(f"not all runs are finished ({sum(map(len, D.values()))} of {3 * n * len(NAME)}); nothing was read")
    ks = sorted({t.split("_")[0] for t in T}); G = {m: {x: D[m, x] for x in NAME.values()} for m in ("ds", "gl", "gp")}
    with mp.get_context("fork").Pool(3) as P: O = dict(P.starmap(A.model, [(m, G[m], T, ks, set()) for m in G])); Q = dict(zip(G, P.starmap(B.solved, [(G[m], T, ks) for m in G])))
    for m in G: O[m]["bill per solved task"] = Q[m]
    W = searches("runs-ws27-test" if out_f else "runs-ws27-trial"); O["searches"] = W
    if out_f: json.dump({"tasks": n, **O}, open(out_f, "w"), indent=1)
    print("searches", W)
    for m in G:
        print("\n==", m)
        for k, v in O[m].items(): print(k, json.dumps({x: y for x, y in v.items() if x != "prices"}) if out_f or k == "bill per solved task" else json.dumps({x: y for x, y in v.items() if x in ("solved", "bill per task, thousand units", "bill % server-free")}))
