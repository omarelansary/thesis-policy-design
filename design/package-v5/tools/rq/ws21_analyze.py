#!/usr/bin/env python3
"""WS21, analysis of the final test exactly as fixed in inputs/rq/ws21/PROTOCOL-2026-12-27.md, offline. Needs ws21_counted.py. Writes inputs/rq/ws21/summary.json.
Bills: server-free (main), measured, no cache at all, server-free with the start text cached (ws21_serverfree.one). Intervals: 4,000 resamples of whole kinds, seed 20."""
import collections, glob, json, multiprocessing as mp, random, statistics as st, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws21_serverfree as Q
R = Q.R; L = Q.L; W = R + "inputs/rq/ws21/"; K = json.load(open(W + "counted.json"))["counted"]; ARMS = {"default": "a1", "v3": "m3_rabk", "v5": "m5_rabk"}; NAME = ("measured", "server-free", "no cache at all", "server-free, start text cached")


def look(a):
    """From the stored messages: steps, steps with several calls, and whether version 5's list or stop took part."""
    f, t = a; r = None; n = multi = lst = 0
    for l in open(f):
        x = json.loads(l)
        if not (x.get("output") and x["input"].get("tools")): continue
        r = x; c = x["output"]["choices"][0]["message"].get("tool_calls") or []; n += 1; multi += len(c) > 1; lst += any('"for_each"' in y["function"]["arguments"] for y in c)
    stop = sum(str(q.get("content")).startswith("Not run yet;") for q in r["input"]["messages"] if q.get("role") == "tool") if r else 0
    return t, n, multi, lst, stop


def model(m):
    B, S, F, X, term = {}, {}, {}, {}, {}
    for n, a in ARMS.items():
        B[n] = {}; [B[n].update(Q.one(d)) for d in sorted(glob.glob(f"{L}runs-ws21-counted/sc{m}-f1-{a}-p1-*"))]; S[n], F[n], X[n], term[n] = {}, {}, {}, {}; E, Z = {}, {}
        for t in B[n]:
            b = K[f"{m} {a} {t}"]; d = f"{L}runs-ws21/{b}"
            if b not in E: E[b] = json.load(open(d + "/evaluation.json"))["individual"]; Z[b] = json.load(open(d + "/stats.json"))["tasks"]
            S[n][t] = bool(E[b][t]["success"]); F[n][t] = sorted({x["requirement"] for x in E[b][t]["failures"]}); term[n][t] = Z[b][t]["terminated"]; X[n][t] = look((glob.glob(f"{d}/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl")[0], t))
    return m, B, S, F, X, term


if __name__ == "__main__":
    with mp.get_context("fork").Pool(3) as P: G = {r[0]: r[1:] for r in P.imap_unordered(model, ("ds", "gl", "gp"))}
    T = sorted(G["ds"][0]["default"]); assert len(T) == 276 and all(sorted(G[m][i][n]) == T for m in G for i in range(5) for n in ARMS)
    doubt = []
    for t in T:
        f = collections.Counter(q for m in G for n in ARMS for q in G[m][2][n][t])
        if not any(G[m][1][n][t] for m in G for n in ARMS) and f and max(f.values()) >= 7: doubt.append(t)
    ks = sorted({t.split("_")[0] for t in T}); r = random.Random(20); draws = [[f"{k}_{i}" for k in r.choices(ks, k=len(ks)) for i in "123"] for _ in range(4000)]
    def ci(f, D): v = sorted(x for x in map(f, D) if x is not None); return [round(x, 2) for x in (f(None), v[len(v) // 40], v[len(v) - 1 - len(v) // 40])]
    out = {"doubtful grading, left out in the second reading": doubt}
    for m, (B, S, F, X, term) in G.items():
        o = out[m] = {n: {"solved": sum(S[n].values()), "bill per task, thousand units (server-free)": round(st.mean(B[n][t][1] for t in T) / 1e3, 1), "steps per task": round(st.mean(X[n][t][1] for t in T), 1), "ended at the step limit": sum(x == "step_cap" for x in term[n].values()), "steps with several calls %": round(100 * sum(x[2] for x in X[n].values()) / sum(x[1] for x in X[n].values()), 1)} for n in ARMS}
        for a, b in (("v5", "default"), ("v5", "v3"), ("v3", "default")):
            def pct(j, keep): return lambda ts: (lambda u: 100 * (sum(B[a][t][j] for t in u) / sum(B[b][t][j] for t in u) - 1) if u else None)([t for t in (T if ts is None else ts) if t in keep])
            def dif(keep): return lambda ts: sum(S[a][t] - S[b][t] for t in (T if ts is None else ts) if t in keep)
            al = set(T); cl = al - set(doubt); dear = max(T, key=lambda t: abs(B[a][t][1] - B[b][t][1])); med = st.median(B["default"][t][1] for t in T); used = {t for t in T if X["v5"][t][3] or X["v5"][t][4]}
            c = o[f"{a} against {b}"] = {"solved": ci(dif(al), draws), **{"bill % " + w: ci(pct(j, al), draws) for j, w in enumerate(NAME)}, "without doubtful grading": {"tasks": len(cl), "solved": ci(dif(cl), draws), "bill %": ci(pct(1, cl), draws)}, "bill % without the task that differs most": round(pct(1, al - {dear})(None), 1), "only one of the two solved": [sum(S[a][t] > S[b][t] for t in T), sum(S[a][t] < S[b][t] for t in T)],
                "cuts": {w: {"tasks": len(k), "solved": dif(k)(None), "bill %": ci(pct(1, k), draws)} for w, k in (("list or stop used by v5", used), ("neither used", al - used), ("short by the default's bill", {t for t in T if B["default"][t][1] <= med}), ("long", {t for t in T if B["default"][t][1] > med}))}}
            d = c["solved"][0]; e = sum(B[a][t][1] - B[b][t][1] for t in T)
            if d * e > 0: c["break-even cost of a failed task, thousand units"] = round(e / d / 1e3, 1)
    json.dump(out, open(W + "summary.json", "w"), indent=1); print(len(doubt), "tasks of doubtful grading:", " ".join(doubt))
    for m in ("ds", "gl", "gp"): print("\n==", m); [print(k, json.dumps(v)) for k, v in out[m].items()]
