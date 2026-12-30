#!/usr/bin/env python3
"""WS32: v5 + programs with the early choice on and off, and a switch that is on only where a similar earlier task left a tool list (protocol inputs/rq/ws32/PROTOCOL-2026-12-30.md), offline.  ws32_analyze.py trial | main"""
import collections, glob, json, multiprocessing as mp, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws31_analyze as B
A = B.A; Q = A.R + "inputs/rq/"; MT = {"ds": "dsflash", "gl": "glmflash", "gp": "gptoss"}; ON, OFF, SW = "on", "off", "switch"; ARM = {ON: "m6_tool", OFF: "m6_noexp"}


def boot(X, Y, T):
    """bill % and solved difference of X against Y, 95% by resampling kinds (4,000, seed 20)"""
    K = collections.defaultdict(list); [K[t[:-2]].append(t) for t in T]; ks = sorted(K); r = random.Random(20)
    S = {k: [sum(X[t][1] for t in K[k]), sum(Y[t][1] for t in K[k]), sum(X[t][0] - Y[t][0] for t in K[k])] for k in ks}
    def f(c): a, b, s = (sum(S[k][i] for k in c) for i in range(3)); return 100 * (a / b - 1), s
    p = f(ks); V = [f(r.choices(ks, k=len(ks))) for _ in range(4000)]; ci = lambda i: [round(sorted(v[i] for v in V)[j], 1) for j in (100, 3899)]
    d = max(T, key=lambda t: abs(X[t][1] - Y[t][1])); U = [t for t in T if t != d]
    return {"tasks": len(T), "bill %": [round(p[0], 1), *ci(0)], "without the most different task": round(100 * (sum(X[t][1] for t in U) / sum(Y[t][1] for t in U) - 1), 1), "solved": [p[1], *ci(1)]}


if __name__ == "__main__":
    st = sys.argv[1]; D = B.read((("runs-ws32" + ("-trial" if st == "trial" else ""), tuple(ARM.values())),))
    if st == "trial":
        for (m, a), v in sorted(D.items()):
            for t, x in sorted(v.items()): print(m, a, t, "solved" if x[1] else "NOT", round(B.bill(x[0][0]), 1), "requests", x[3], x[4], x[5], x[6])
        sys.exit()
    n = sum(map(len, D.values()))
    if n != 648: sys.exit(f"not all runs are finished ({n} of 648); nothing was read")
    out = {}; tot = collections.Counter(); low = collections.defaultdict(list)
    for m in MT:
        mem = json.load(open(Q + f"ws8/plans/mem-{MT[m]}-pol_mtool.json")); V = {k: {t: (int(x[1]), B.bill(x[0][0])) for t, x in D[m, a].items()} for k, a in ARM.items()}; T = sorted(V[ON]); assert T == sorted(V[OFF]) and len(T) == 108
        V[SW] = {t: V[ON if t in mem else OFF][t] for t in T}; G = {"all 108": T, "a list from a similar earlier task exists": [t for t in T if t in mem], "no such list": [t for t in T if t not in mem]}
        o = out[m] = {"agents": {k: {"solved": sum(x[0] for x in V[k].values()), "bill": round(sum(x[1] for x in V[k].values()) / 108, 1)} for k in V}, "groups": {g: {f"{a} against {b}": boot(V[a], V[b], U) for a, b in ((OFF, ON), (SW, ON), (SW, OFF))} for g, U in G.items()}}
        for k, a in ARM.items():
            c = collections.Counter(); [c.update(x[6]) for x in D[m, a].values()]; o["agents"][k].update({x: round(y / 108, 2) for x, y in sorted(c.items())}, requests=round(sum(x[3] for x in D[m, a].values()) / 108, 1), ended=dict(collections.Counter(x[4] for x in D[m, a].values())))
        o["better in hindsight, cheaper of the runs that solved"] = round(sum(min((V[k][t] for k in (ON, OFF)), key=lambda x: (-x[0], x[1]))[1] for t in T) / 108, 1)
        for k in V: tot[k] += o["agents"][k]["solved"]
        for k in (OFF, SW): low[k].append(o["groups"]["all 108"][f"{k} against on"]["bill %"][0])
        print("\n#", m); [print("  ", k, v) for k, v in o["agents"].items()]; [print("  ", g, "|", k, v) for g, x in o["groups"].items() for k, v in x.items() if not (k.startswith(SW) and g != "all 108")]; print("   best in hindsight", o["better in hindsight, cheaper of the runs that solved"])
    good = {k: all(x < 0 for x in low[k]) and tot[k] >= tot[ON] - 10 for k in low}; out["rule"] = good; print("\nsolved of 324", dict(tot)); print("rule", good, dict(low)); json.dump(out, open(Q + "ws32/summary.json", "w"), indent=1)
