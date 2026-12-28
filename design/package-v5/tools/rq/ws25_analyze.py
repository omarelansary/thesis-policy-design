#!/usr/bin/env python3
"""WS25, analysis of the second test with six agents as fixed in inputs/rq/ws25/PROTOCOL-2026-12-28.md, offline.  ws25_analyze.py test | selfcheck
Bill, intervals and comparisons of ws23_analyze.py; here also the bill per solved task. Refuses until all 3,024 runs are finished. selfcheck: the same program on the 360 practice runs of WS24."""
import collections, glob, json, multiprocessing as mp, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws23_analyze as A
V = "version 1"; ST = {"test": ("runs-ws25", {**A.ARMS, V: "m6_tool"}, A.PAIRS + ((V, "policy"), (V, "search"), (V, "code")), 168, 14, A.R + "inputs/rq/ws25/summary.json"),
     "selfcheck": ("runs-ws24", {"policy": "m5_rabk", "code": "ca", V: "m6_tool"}, ((V, "policy"), ("code", "policy")), 30, 99, None)}


def solved(D, T, ks):
    """Whole bill, unsolved tasks included, divided by the number of solved tasks, thousand units; and the difference between two agents in percent."""
    g = random.Random(20); K = range(len(ks)); C = [g.choices(K, k=len(ks)) for _ in range(4000)]; b, s = {}, {}
    def iv(f): v = sorted(x for x in map(f, C) if x is not None); return [round(x, 2) for x in (f(K), v[len(v) // 40], v[len(v) - 1 - len(v) // 40])]
    for a, v in D.items():
        x = {t: v[t][0][0] for t in T}; b[a] = [sum(x[t][0] + .08 * x[t][1] + 4 * x[t][2] for t in T if t.split("_")[0] == k) / 1e3 for k in ks]; s[a] = [sum(v[t][1] for t in T if t.split("_")[0] == k) for k in ks]
    r = lambda a, c: sum(b[a][i] for i in c) / n if (n := sum(s[a][i] for i in c)) else None
    return {**{a: iv(lambda c: r(a, c)) for a in D}, **{f"{x} against {y}, %": iv(lambda c: 100 * (p / q - 1) if (p := r(x, c)) and (q := r(y, c)) else None) for x, y in A.PAIRS}}


if __name__ == "__main__":
    runs, ARMS, A.PAIRS, n, bad, out_f = ST[sys.argv[1]]; ds = sorted(d for d in glob.glob(A.L + runs + "/sc*") if os.path.exists(d + "/evaluation.json") and os.path.exists(d + "/stats.json") and d.split("-g")[-1].split("-")[1] in ARMS.values()); D = collections.defaultdict(dict)
    with mp.get_context("fork").Pool(3) as P:
        for o in P.imap_unordered(A.folder, ds, chunksize=4):
            for m, a, t, *x in o: assert t not in D[m, a], (m, a, t); D[m, a][t] = x
    T = sorted({t for v in D.values() for t in v})
    if len(D) != 3 * len(ARMS) or len(T) != n or any(len(v) != n for v in D.values()): sys.exit(f"not all runs are finished ({sum(map(len, D.values()))} of {3 * n * len(ARMS)}); nothing was read")
    ks = sorted({t.split("_")[0] for t in T}); doubt = {t for t in T if not any(D[k][t][1] for k in D) and max(collections.Counter(q for k in D for q in D[k][t][2]).values(), default=0) >= bad}; G = {m: {x: D[m, a] for x, a in ARMS.items()} for m in ("ds", "gl", "gp")}
    with mp.get_context("fork").Pool(3) as P: O = dict(P.starmap(A.model, [(m, G[m], T, ks, doubt) for m in G])); Q = dict(zip(G, P.starmap(solved, [(G[m], T, ks) for m in G])))
    for m in G: O[m]["bill per solved task"] = Q[m]
    if out_f: json.dump({"tasks": n, "doubtful grading, left out in the second reading": len(doubt), **O}, open(out_f, "w"), indent=1)
    for m in G:
        print("\n==", m)
        for k, v in O[m].items(): print(k, json.dumps({x: y for x, y in v.items() if x != "prices"}) if out_f or k == "bill per solved task" else json.dumps({x: y for x, y in v.items() if x in ("solved", "bill per task, thousand units", "bill % server-free")}))
