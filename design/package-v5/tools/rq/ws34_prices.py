#!/usr/bin/env python3
"""WS34, version 6 and ODFuse at the 91 real offers of 30 December (inputs/rq/ws30/offers-2026-12-30.json). Offline, stored runs only (AUTH-133); done after the results were known: exploratory. Bill and intervals of ws30_prices.model, reading of ws34_analyze.py."""
import json, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws30_prices as Y, ws34_analyze as Z
V6, OD = Z.V6, Z.OD; Y.PAIRS = [(V6, x) for x in (Z.VP, OD, Z.CO, Z.EX, Z.S, Z.SS)] + [(OD, Z.VP)]

if __name__ == "__main__":
    sets = {**Z.NEW, **Z.OLD}; N = {a: k for v in sets.values() for k, a in v.items()}; R = Z.read(sets); D = {(m, N[a]): v for (m, a), v in R.items()}; T = sorted(D["ds", V6]); assert len(T) == 168 and all(sorted(v) == T for v in D.values())
    ks = sorted({t.split("_")[0] for t in T}); O = json.load(open(Y.W + "offers-2026-12-30.json")); S = json.load(open(Y.A.R + "inputs/rq/ws34/summary.json"))
    with mp.get_context("fork").Pool(3) as P: Q = dict(P.starmap(Y.model, [(m, {a: v for (q, a), v in D.items() if q == m}, ks, O[m]) for m in Z.MS]))
    out = {}
    for m, r in Q.items():
        w = r["at the thesis's weights (1, 0.08, 4)"]; assert all(abs(w[f"{V6} against {x}"][0] - S[m][f"{V6} against {x}"]["bill % server-free"][0]) < .06 for x in (Z.VP, OD, Z.CO)); print("\n==", m, len(r["offers"]), "offers"); out[m] = {"offers": len(r["offers"])}
        for p in r["offers"][0]["pairs"]:
            v = [o["pairs"][p] for o in r["offers"]]; mid = sorted(x[0] for x in v); out[m][p] = {"clearly cheaper": sum(x[2] < 0 for x in v), "unclear": sum(x[1] <= 0 <= x[2] for x in v), "clearly dearer": sum(x[1] > 0 for x in v), "middle %": mid[len(mid) // 2], "from, to %": [mid[0], mid[-1]]}; print(p, out[m][p])
    json.dump(out, open(Y.A.R + "inputs/rq/ws34/real-prices.json", "w"), indent=1)
