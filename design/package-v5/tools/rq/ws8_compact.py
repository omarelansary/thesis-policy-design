#!/usr/bin/env python3
"""WS8 amendment 4, analysis of the compact run (labels m8c*). Offline.  python3 -I tools/rq/ws8_compact.py [B]"""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; B0 = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
src = open(HERE / "ws8_analyze.py").read().replace("__file__", repr(str(HERE / "ws8_analyze.py"))).split("\nres = {}")[0]; sys.argv = ["x", str(B0)]; exec(src)
OUT = {}; f = lambda z, k=3, s="": f"{z[0]:{s}.{k}f} [{z[1]:{s}.{k}f}, {z[2]:{s}.{k}f}]"
for m, mt, name in (("ds", "dsflash", "DeepSeek"), ("gl", "glmflash", "GLM")):
    D = {a: load(m, a, "c") for a in ("pol_nocon", "pol_full", "pol_mwrong", "pol_mwchk")}; meta = json.load(open(W8 / f"plans/compact-{mt}.json")); print(f"\n== {name}")
    for a, v in D.items():
        ev = [json.loads(l) for d in glob.glob(str(RUNS / f"sc{m}-m8c?-{a}-p1-c*/trace/policy.jsonl")) for l in open(d) if '"kind": "check"' in l]; al = {k: len({e["task"] for e in ev if e["alarm"] == k}) for k in ("wasted", "early search")}
        if v: print(f"  {a:11s} n {len(v):2d} solved {sum(x['ok'] for x in v.values()):2d} bill {sum(x['bill'] for x in v.values())/len(v):9.0f} requests {sum(x['req'] for x in v.values())/len(v):5.1f} searches {sum(x['search'] for x in v.values())/len(v):4.2f} cache {sum(x['cached'] for x in v.values())/max(1,sum(x['prompt'] for x in v.values())):.3f} tasks with an alarm {al}")
    ret = set(meta["returning"])
    for a, b, keep, lab in (("pol_mwchk", "pol_mwrong", None, ""), ("pol_mwrong", "pol_nocon", None, ""), ("pol_mwchk", "pol_nocon", None, ""), ("pol_full", "pol_nocon", None, ""), ("pol_full", "pol_nocon", True, " returning"), ("pol_full", "pol_nocon", False, " new")):
        T = sorted(t for t in set(D[a]) & set(D[b]) if keep is None or (t in ret) == keep)
        if len(T) < 6: continue
        X, Y = D[a], D[b]; c = sum(Y[t]["cached"] for t in T) / sum(Y[t]["prompt"] for t in T); eq = lambda Z: sum(Z[t]["prompt"] * (1 - .92 * c) + 4 * Z[t]["out"] for t in T)
        d = sorted(T, key=lambda t: -abs(X[t]["bill"] - Y[t]["bill"]))[3:]
        r = OUT[f"{name}: {a} / {b}{lab}"] = {"n": len(T), "bill": boot(X, Y, T, ratio("bill"))[:3], "bill_equal_cache": eq(X) / eq(Y), "success_pp": boot(X, Y, T, diff)[:3], "solved": [sum(X[t]["ok"] for t in T), sum(Y[t]["ok"] for t in T)], "bill_without_3_largest": ratio("bill")([(X[t], Y[t]) for t in d])}
        print(f"  {a} / {b}{lab}: n {len(T)} bill {f(r['bill'])} equal cache {r['bill_equal_cache']:.3f} w/o 3 largest {r['bill_without_3_largest']:.3f} success {f(r['success_pp'],1,'+')} pp solved {r['solved']}")
json.dump(OUT, open(W8 / "compact-results.json", "w"), indent=1)
