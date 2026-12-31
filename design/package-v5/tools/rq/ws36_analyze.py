#!/usr/bin/env python3
"""WS36: version 6 with the comparison of words against its stored runs with the task number (protocol inputs/rq/ws36/PROTOCOL-2026-12-31.md), offline.  ws36_analyze.py count | main"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws32_analyze as C
B, Q = C.B, C.Q; cost = lambda x: (x[0][0][0] + .08 * x[0][0][1] + 4 * x[0][0][2]) / 1e3

if __name__ == "__main__":
    N = B.read((("runs-ws36", ("m7_word",)),)); n = sum(map(len, N.values())); print(n, "of 27 finished:", {k[0]: len(v) for k, v in sorted(N.items())})
    if sys.argv[1] == "count": sys.exit()
    if n != 27: sys.exit("nothing was read")
    O = B.read((("runs-ws31", ("m7_step", "ca_odf")), ("runs-ws33", ("m7_step", "ca_odf")), ("runs-ws24", ("m6_tool",)), ("runs-ws32", ("m6_tool",)))); out = {}
    for m in C.MT:
        W, old = N[m, "m7_word"], O[m, "m7_step"]; T9, T = sorted(W), sorted(old); assert len(T9) == 9 and len(T) == 138 and set(T9) <= set(T); f = lambda D: {t: (int(x[1]), cost(x)) for t, x in D.items()}; a, b = f(W), f(old); full = {**b, **a}; R = {k: f(O[m, k]) for k in ("m6_tool", "ca_odf")}; assert all(sorted(r) == T for r in R.values())
        o = out[m] = {"9 tasks: told, recognised": [round(sum(d[t][1] for t in T9) / 9, 1) for d in (b, a)], "9 tasks solved": [sum(d[t][0] for t in T9) for d in (b, a)], "9 tasks": C.boot(a, b, T9), "138: told, recognised": [round(sum(d[t][1] for t in T) / 138, 1) for d in (b, full)], "138 solved": [sum(d[t][0] for t in T) for d in (b, full)], "138 tasks": C.boot(full, b, T), "138 against v5 + programs": C.boot(full, R["m6_tool"], T), "138 against ODFuse": C.boot(full, R["ca_odf"], T)}
        print("\n#", m); [print("  ", k, v) for k, v in o.items()]
        for t in T9: print("     ", t, "told", b[t][0], round(b[t][1], 1), "req", old[t][3], "| recognised", a[t][0], round(a[t][1], 1), "req", W[t][3], W[t][4])
        o["tasks"] = {t: [b[t][0], round(b[t][1], 1), a[t][0], round(a[t][1], 1)] for t in T9}
    json.dump(out, open(Q + "ws36/summary.json", "w"), indent=1)
