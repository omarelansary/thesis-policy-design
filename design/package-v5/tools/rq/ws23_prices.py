#!/usr/bin/env python3
"""Does the final test's saving hold at other prices? Offline, stored runs of WS21 only (AUTH-115), after the result was known: exploratory.
Bill = new input + r x repeated input + w x output, repeated input counted server-free (as ws21_serverfree.one, second way). Intervals: 4,000 resamples of the 92 kinds, seed 20. Writes inputs/rq/ws23/prices.json."""
import collections, glob, json, multiprocessing as mp, random
R = "/home/omar/Documents/thesis-policy-design/design/package-v5/"; L = R + "inputs/pilot/local/"; RS = (0, .025, .05, .08, .1, .2, .3, .5, 1); WS = (1, 4, 8)


def parts(d):
    T = collections.defaultdict(list)
    for l in open(d + "/trace/calls.jsonl"):
        try: r = json.loads(l)
        except ValueError: continue
        if r.get("status") == "ok": T[r["task"]].append((r.get("prompt") or 0, r.get("completion") or 0, r.get("n_tools") or 0))
    out = {}
    for t, q in T.items():
        b = [0, 0, 0]
        for i, (p, o, n) in enumerate(q):
            e = 0 if i == 0 or n == 0 or q[i - 1][2] == 0 else min(p, q[i - 1][0]); b[0] += p - e; b[1] += e; b[2] += o
        out[t] = b
    return out


def model(m):
    B = {}
    for n, a in (("default", "a1"), ("policy", "m5_rabk")): B[n] = {}; [B[n].update(parts(d)) for d in sorted(glob.glob(f"{L}runs-ws21-counted/sc{m}-f1-{a}-p1-*"))]
    T = sorted(B["default"]); assert len(T) == 276 and T == sorted(B["policy"]); ks = sorted({t.split("_")[0] for t in T}); r = random.Random(20)
    tot = lambda n, k: [sum(B[n][f"{q}_{i}"][j] for i in "123") for q in [k] for j in range(3)]; X = {k: (tot("policy", k), tot("default", k)) for k in ks}
    S = []
    for _ in range(4000):
        c = r.choices(ks, k=len(ks)); S.append([[sum(X[k][s][j] for k in c) for j in range(3)] for s in (0, 1)])
    P = [[sum(X[k][s][j] for k in ks) for j in range(3)] for s in (0, 1)]; f = lambda v, a, w: 100 * ((v[0][0] + a * v[0][1] + w * v[0][2]) / (v[1][0] + a * v[1][1] + w * v[1][2]) - 1)
    out = {"per task, thousand tokens (new, repeated, output)": {n: [round(x / 276e3, 1) for x in P[s]] for s, n in ((0, "policy"), (1, "default"))}}
    for w in WS:
        for a in RS: v = sorted(f(s, a, w) for s in S); out[f"repeated {a}, output {w}"] = [round(x, 1) for x in (f(P, a, w), v[100], v[3899])]
    return m, out


if __name__ == "__main__":
    with mp.get_context("fork").Pool(3) as p: D = dict(p.map(model, ("ds", "gl", "gp")))
    json.dump(D, open(R + "inputs/rq/ws23/prices.json", "w"), indent=1)
    for k in D["ds"]: print(k, *[D[m][k] for m in ("ds", "gl", "gp")], sep=" | ")
