#!/usr/bin/env python3
"""WS33: ODFuse and version 6 with the step rule against v5 + programs (stored runs of WS32) on 108 practice tasks (protocol inputs/rq/ws33/PROTOCOL-2026-12-30.md), offline.  ws33_analyze.py count | main
Reading and intervals as in WS31 and WS32 (ws31_analyze.read, ws32_analyze.boot). The rules of the protocol are applied by the program."""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws32_analyze as C
B, A, Q = C.B, C.A, C.Q; BASE, V6, OD, OFF = "v5 + programs", "version 6 with step rule", "ODFuse", "v5 + programs without early choice"; ARM = {BASE: "m6_tool", V6: "m7_step", OD: "ca_odf", OFF: "m6_noexp"}; PAIRS = ((V6, BASE), (OD, BASE), (V6, OD))
cost = lambda p, w=4: (p[0] + .08 * p[1] + w * p[2]) / 1e3
VIEWS = {"bill": lambda x: cost(x[0][0]), "server's cache as it was": lambda x: cost(x[0][1]), "output weight 2": lambda x: cost(x[0][0], 2), "output weight 6": lambda x: cost(x[0][0], 6)}

if __name__ == "__main__":
    D = B.read((("runs-ws33", ("ca_odf", "m7_step")),)); n = sum(map(len, D.values()))
    if sys.argv[1] == "count": sys.exit(f"{n} of 648 finished: " + ", ".join(f"{m} {a} {len(v)}" for (m, a), v in sorted(D.items())))
    if n != 648 or any(len(v) != 108 for v in D.values()): sys.exit(f"not all runs are finished ({n} of 648); nothing was read")
    D.update(B.read((("runs-ws32", ("m6_tool", "m6_noexp")),))); out = {}; tot = collections.Counter(); low = collections.defaultdict(list)
    for m in C.MT:
        T = sorted(D[m, "m6_tool"]); assert len(T) == 108 and all(sorted(D[m, a]) == T for a in ARM.values()); mem = json.load(open(Q + f"ws8/plans/mem-{C.MT[m]}-pol_mtool.json"))
        V = {w: {k: {t: (int(x[1]), f(x)) for t, x in D[m, a].items()} for k, a in ARM.items()} for w, f in VIEWS.items()}; o = out[m] = {"agents": {}, "pairs": {}}
        for k, a in ARM.items():
            c = collections.Counter(); [c.update(x[6]) for x in D[m, a].values()]; p = [sum(x[0][0][i] for x in D[m, a].values()) / 108e3 for i in range(3)]; s = sum(x[1] for x in D[m, a].values()); tot[k] += s
            o["agents"][k] = {"solved": s, "bill": round(sum(v[1] for v in V["bill"][k].values()) / 108, 1), "new, repeated, output, thousand": [round(y, 2) for y in p], "requests": round(sum(x[3] for x in D[m, a].values()) / 108, 1), "ended": dict(collections.Counter(str(x[4]) for x in D[m, a].values())), "per task": {x: round(y / 108, 2) for x, y in sorted(c.items())}}
        for a, b in PAIRS:
            r = o["pairs"][f"{a} against {b}"] = {w: C.boot(V[w][a], V[w][b], T) for w in VIEWS}
            for g, U in (("a list from a similar earlier task", [t for t in T if t in mem]), ("no such list", [t for t in T if t not in mem])): r[g] = C.boot(V["bill"][a], V["bill"][b], U)
            if b == BASE: low[a].append(r["bill"]["bill %"][0])
        print("\n#", m); [print("  ", k, v) for k, v in o["agents"].items()]
        for k, v in o["pairs"].items(): print("  ", k); [print("       ", w, x) for w, x in v.items()]
    good = {k: all(x < 0 for x in low[k]) and tot[k] >= tot[BASE] - 10 for k in low}; out["solved of 324"] = dict(tot); out["rule"] = good
    print("\nsolved of 324", dict(tot)); print("rule", good, dict(low)); json.dump(out, open(Q + "ws33/summary.json", "w"), indent=1)
