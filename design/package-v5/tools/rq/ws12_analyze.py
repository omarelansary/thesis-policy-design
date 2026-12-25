#!/usr/bin/env python3
"""WS12 tables, following the reading rule of inputs/rq/ws12/PROTOCOL-2026-12-25.md. Written before any graded result was looked at.
Bill: every request after the hold point, the conversation before it counted as cached (first request: 600 new tokens). Difference K - N, so N's own continuation is taken off."""
import collections, json, pathlib, random
PK = pathlib.Path(__file__).resolve().parents[2]; W = PK / "inputs/rq/ws12"; LOCAL = PK / "inputs/pilot/local"; NAME = {"ds": "DeepSeek", "gl": "GLM", "gp": "gpt-oss"}
def bill(U):
    t, last = 0, None
    for u in U: new = 600 if last is None else max(0, u["prompt"] - last); t += new + .08 * (u["prompt"] - new) + 4 * u["out"]; last = u["prompt"]
    return t
def v0(runs):
    D = {(r["runs"], r["tag"], r["t"]) for r in runs}; b = collections.Counter()
    for q in {(a, c) for a, c, _ in D}:
        for x in map(json.loads, open(LOCAL / q[0] / q[1] / "trace/calls.jsonl")):
            if x["status"] == "ok" and (*q, x["task"]) in D: c = x["cached"] or 0; b[(*q, x["task"])] += x["prompt"] - .92 * c + 4 * x["completion"]
    return b
SEL = json.load(open(W / "selection.json"))
for m in NAME:
    f = W / f"result-{m}.json"
    if not f.exists(): continue
    R = json.load(open(f)); S = SEL[m]; P = {}; drop = sum("ok" not in v for v in R.values())
    for r in S["runs"]:
        n, k = R.get(r["t"] + "/N"), R.get(r["t"] + "/K")
        if n and k and "ok" in n and "ok" in k: P[r["t"]] = (r, n, k)
    B = v0([r for r, _, _ in P.values()]); print(f"\n== {NAME[m]}: pairs {len(P)} of {len(S['runs'])}, arms left out for a changed earlier output {drop}")
    def net(X):
        F = [x for x in X if x[0]["was"] == "failed"]; O = [x for x in X if x[0]["was"] == "solved"]; g = lambda Y, i: sum(y[i]["ok"] for y in Y) / len(Y) if Y else 0
        return 100 * (S["share_silent"] * (g(F, 2) - g(F, 1)) + S["share_solved"] * (g(O, 2) - g(O, 1)))
    for h in ("D", "C", "all"):
        X = [x for x in P.values() if h in ("all", x[0]["half"])]
        for w in ("failed", "solved"):
            Y = [x for x in X if x[0]["was"] == w]
            if Y: print(f"  {h:3} was {w}: {len(Y):2d} | solved now: N {sum(n['ok'] for _, n, _ in Y)}, K {sum(k['ok'] for _, _, k in Y)} | only K {sum(k['ok'] > n['ok'] for _, n, k in Y)}, only N {sum(k['ok'] < n['ok'] for _, n, k in Y)} | doubt confirmed in {sum(k.get('confirmed', 0) > 0 for _, _, k in Y)}")
        G = collections.defaultdict(list); [G[x[0]["t"].split("_")[0]].append(x) for x in X]; rng = random.Random(1); V = sorted(net([x for g in rng.choices(list(G.values()), k=len(G)) for x in g]) for _ in range(2000)); print(f"  {h:3} net change per 100 tasks {net(X):+.1f} [{V[50]:+.1f}, {V[1949]:+.1f}]")
    X = list(P.values()); O = [x for x in X if x[0]["was"] == "solved"]; a = [bill(k["use"]) - bill(n["use"]) for _, n, k in O]; c = [bill([u for u in k["use"] if u["phase"] == "check"]) for _, _, k in O]; b = [B[r["runs"], r["tag"], r["t"]] for r, _, _ in O]
    print(f"  bill on solved runs: v0 mean {sum(b)/len(b):.0f} | added by the check, whole continuation {sum(a)/sum(b):+.0%}, the check's requests alone {sum(c)/sum(b):+.0%} | look-up rounds {sum(len([u for u in k['use'] if u['phase']=='check']) for _,_,k in O)/len(O):.1f}")
    g = net(X) / 100; print(f"  break-even cost of a failure: {sum(a) / sum(b) / g:.0f} average task bills" if g > 0 else "  break-even: none, no net gain")   # amendment 1
    print("  broken by K:", [x[0]["t"] for x in O if x[2]["ok"] < x[1]["ok"]], "| repaired:", [x[0]["t"] for x in X if x[0]["was"] == "failed" and x[2]["ok"] > x[1]["ok"]])
