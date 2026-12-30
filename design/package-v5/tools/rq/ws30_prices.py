#!/usr/bin/env python3
"""WS30: the bills of the second test at the real prices of the hosts, and our formula against real charges. Offline, stored runs only (AUTH-127); thought of after the results were known: exploratory.
ws30_prices.py offers FOLDER  keeps what is needed of OpenRouter's public offer lists | paid  formula against the charges of November | test  all comparisons at every offer
Bill = in x new + cache x repeated + out x output, counts of ws23_analyze.py (server-free), intervals: 4,000 resamples of the task kinds, seed 20, as there. An offer without a price for repeated text charges it as new."""
import collections, glob, json, multiprocessing as mp, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws23_analyze as A
W = A.R + "inputs/rq/ws30/"; V = "ours with programs"
SETS = {"runs-ws25": {"search": "a1", "ours without programs": "m5_rabk", V: "m6_tool", "code-only": "ca", "all tools": "k0"}, "runs-ws27-test": {"stronger search": "a1_strong"}, "runs-ws28-test": {"Executor": "a1_execsearch"}}
PAIRS = [(V, x) for x in ("search", "stronger search", "Executor", "code-only")] + [("ours without programs", x) for x in ("search", "code-only")]; FILE = {"ds": "deepseek_deepseek-v4.1-flash", "gl": "z-ai_glm-5.3-flash", "gp": "openai_gpt-oss-120b"}


def offers(src):
    o = {}
    for m, f in FILE.items():
        d = json.load(open(f"{src}/{f}.json"))["data"]["endpoints"]; s = {}
        for e in d:
            p = e["pricing"]; i, c, u = (round(float(p[k]) * 1e6, 5) if p.get(k) not in (None, "") else None for k in ("prompt", "input_cache_read", "completion")); s[e["provider_name"], i, c, u] = 1
        o[m] = [dict(zip(("host", "in", "cache", "out"), k)) for k in sorted(s, key=lambda k: (k[1], k[3], k[0]))]
    json.dump({"source": "https://openrouter.ai/api/v1/models/<model>/endpoints, 2026-12-30, dollars per million tokens, identical offers of one host once; cache null = no price for repeated text listed", **o}, open(W + "offers-2026-12-30.json", "w"), indent=0)
    print({m: len(v) for m, v in o.items()})


def paid():
    D = collections.defaultdict(lambda: collections.defaultdict(list)); o = {}
    for f in glob.glob(A.L + "runs/*/trace/calls.jsonl"):
        n = f.split("/")[-3]
        if n.startswith(("mock", "tm", "rev", "review")): continue
        for l in open(f):
            r = json.loads(l)
            if r.get("status") == "ok" and r.get("cost"): D[r["model"], r["arm"]][n, r["task"]].append((r["prompt"], r.get("cached") or 0, r["completion"], r["cost"]))
    PR = {"minimax/minimax-m3": (.24, .048, .96), "z-ai/glm-5.3": (.70, .13, 2.20)}
    for (m, a), T in sorted(D.items()):
        p = PR[m]; z = [0, 0, 0, 0]
        for q in T.values():
            for i, (x, c, u, d) in enumerate(q): e = 0 if i == 0 else min(x, q[i - 1][0]); z = [z[0] + 1, z[1] + d, z[2] + (p[0] * (x - c) + p[1] * c + p[2] * u) / 1e6, z[3] + (p[0] * (x - e) + p[1] * e + p[2] * u) / 1e6]
        o[f"{m} {a}"] = {"tasks": len(T), "requests": z[0], "charged $": round(z[1], 3), "formula with the host's own count of repeated text $": round(z[2], 3), "formula with our count $": round(z[3], 3), "ours to charged %": round(100 * (z[3] / z[1] - 1), 1)}
    for m in PR:
        g = {a: v for (n, a), v in D.items() if n == m}
        for a in g:
            if a != "a1" and "a1" in g: f = lambda k: o[f"{m} {a}"][k] / o[f"{m} {a}"]["tasks"] / (o[f"{m} a1"][k] / o[f"{m} a1"]["tasks"]); o[f"{m} {a}"]["per task against search: charged, ours"] = [round(f("charged $"), 2), round(f("formula with our count $"), 2)]
    json.dump(o, open(W + "paid.json", "w"), indent=1); [print(k, v) for k, v in o.items()]


def model(m, D, ks, off):
    g = random.Random(20); K = range(len(ks)); C = [g.choices(K, k=len(ks)) for _ in range(4000)]; X = {a: [[sum(v[t][0][0][j] for t in v if t.split("_")[0] == k) for j in range(3)] for k in ks] for a, v in D.items()}
    S = {a: [[sum(x[i][j] for i in c) for j in range(3)] for c in [K] + C] for a, x in X.items()}
    def pct(a, b, p): f = lambda s: p[0] * s[0] + p[1] * s[1] + p[2] * s[2]; v = [100 * (f(x) / f(y) - 1) for x, y in zip(S[a], S[b])]; r = sorted(v[1:]); return [round(z, 1) for z in (v[0], r[100], r[3899])]
    n = len(next(iter(D.values()))); rows = [{**o, "pairs": {f"{a} against {b}": pct(a, b, (o["in"], o["in"] if o["cache"] is None else o["cache"], o["out"])) for a, b in PAIRS}, "dollars per 1,000 tasks": {a: round((o["in"] * s[0][0] + (o["in"] if o["cache"] is None else o["cache"]) * s[0][1] + o["out"] * s[0][2]) / n / 1e3, 2) for a, s in S.items()}} for o in off]
    return m, {"solved": {a: sum(x[1] for x in v.values()) for a, v in D.items()}, "at the thesis's weights (1, 0.08, 4)": {f"{a} against {b}": pct(a, b, (1, .08, 4)) for a, b in PAIRS}, "offers": rows}


def test():
    N = {(r, a): x for r, v in SETS.items() for x, a in v.items()}; D = collections.defaultdict(dict); ds = [(r, d) for r in SETS for d in sorted(glob.glob(A.L + r + "/sc*")) if os.path.exists(d + "/evaluation.json") and os.path.exists(d + "/stats.json") and (r, d.split("-g")[-1].split("-")[1]) in N]
    with mp.get_context("fork").Pool(3) as P:
        for (r, d), o in zip(ds, P.imap(A.folder, [d for r, d in ds], chunksize=4)):
            for m, a, t, *x in o: assert t not in D[m, N[r, a]]; D[m, N[r, a]][t] = x
    T = sorted({t for v in D.values() for t in v}); assert len(T) == 168 and len(D) == 21 and all(len(v) == 168 for v in D.values()); ks = sorted({t.split("_")[0] for t in T}); O = json.load(open(W + "offers-2026-12-30.json"))
    with mp.get_context("fork").Pool(3) as P: R = dict(P.starmap(model, [(m, {a: v for (q, a), v in D.items() if q == m}, ks, O[m]) for m in FILE]))
    json.dump(R, open(W + "test-at-real-prices.json", "w"), indent=0)
    for m, r in R.items():
        print("\n==", m, len(r["offers"]), "offers", r["at the thesis's weights (1, 0.08, 4)"])
        for p in r["offers"][0]["pairs"]:
            v = [o["pairs"][p] for o in r["offers"]]; mid = sorted(x[0] for x in v); print(f"{p}: clearly cheaper at {sum(x[2] < 0 for x in v)}, unclear {sum(x[1] <= 0 <= x[2] for x in v)}, clearly dearer {sum(x[1] > 0 for x in v)}; middle {mid[len(mid) // 2]}, from {mid[0]} to {mid[-1]}")


if __name__ == "__main__": {"offers": lambda: offers(sys.argv[2]), "paid": paid, "test": test}[sys.argv[1]]()
