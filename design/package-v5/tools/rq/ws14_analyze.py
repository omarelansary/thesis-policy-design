#!/usr/bin/env python3
"""WS14: tables for the reading rules of inputs/rq/ws14/PROTOCOL-2026-12-25.md. Written before any request of the test. Offline.
  ws14_analyze.py grade MODEL     after MODEL's runs are done: check the stored grades, grade what is missing
  ws14_analyze.py table [partial] main tables; writes inputs/rq/ws14/results.json (partial: prints only, says how much is there)"""
import collections, json, sys
import ws10_analyze as Z, ws9_analyze as A, net_benefit as NB
W = Z.PK / "inputs/rq/ws14"; RUNS = Z.PK / "inputs/pilot/local/runs-ws14"; NAME = {"ds": "DeepSeek", "gl": "GLM", "gp": "gpt-oss"}; FULL = {"ds": "dsflash", "gl": "glmflash", "gp": "gptoss"}
ARMS = ["a1", "pol_nocon", "m2_rabc", "m3_rabk"]; LAB = {"a1": "default", "pol_nocon": "v0", "m2_rabc": "v2", "m3_rabk": "v3"}
CON = [("pol_nocon", "a1"), ("m2_rabc", "a1"), ("m3_rabk", "a1"), ("m2_rabc", "pol_nocon"), ("m3_rabk", "pol_nocon"), ("m3_rabk", "m2_rabc")]; iv = lambda v: f"{v[0]:.3f} [{v[1]:.3f}, {v[2]:.3f}]"


def table(T):
    out = {}; sp = json.load(open(Z.PK / "inputs/rq/ws10/plans/split.json"))
    for m in NAME:
        X = {t: a for (mm, t), a in T.items() if mm == m}; F = {t: a for t, a in X.items() if set(ARMS) <= set(a) and all(a[z]["ok"] is not None for z in ARMS)}; mem = set(json.load(open(Z.PK / f"inputs/rq/ws8/plans/mem-{FULL[m]}-pol_mtool.json")))
        print(f"\n== {NAME[m]}: tasks finished and graded in all four versions {len(F)} of 138")
        if not F: continue
        o = out[m] = {}; built = {t for s in ("train", "dev") for k, v in sp.get(f"{FULL[m]}/{s}", {}).items() if k != "main" for t in v}
        G = {"new": {t for t in F if t.endswith("_1")}, "repeated": {t for t in F if not t.endswith("_1")}, "repeated, with memory": {t for t in F if t in mem}, "all": set(F), "all, without tasks used to build A, B, C": set(F) - built if built else set()}
        for nm, S in G.items():
            S = {t: F[t] for t in S}
            if len({Z.scen(t) for t in S}) < 3: continue
            g = o[nm] = {"n": len(S), "arms": {}, "contrasts": {}}; print(f" [{nm}: {len(S)} tasks of {len({Z.scen(t) for t in S})} kinds]")
            for a in ARMS:
                r = [x[a] for x in S.values()]; mean = lambda k, w=1: w * sum(z[k] for z in r) / len(r); v = g["arms"][a] = {"solved": sum(z["ok"] for z in r), "bill": round(mean("bill")), "new": round(mean("new")), "cached": round(mean("cached", .08)), "out": round(mean("out", 4)), "requests": round(mean("turns"), 1), "not_completed": sum(z["end"] != "completed_called" for z in r)}
                print(f"   {LAB[a]:8s} solved {v['solved']:3d} | bill {v['bill']:6d} = {v['new']:6d} new + {v['cached']:5d} cached + {v['out']:5d} output | requests {v['requests']:4.1f} | not completed {v['not_completed']}")
            for x, y in CON:
                c = g["contrasts"][f"{x}/{y}"] = Z.stat(S, x, y); print(f"   {LAB[x]:3s} against {LAB[y]:8s} bill {iv(c['bill'])} | typical {iv(c['typical'])} | solved {iv(c['solved_diff'])} won {c['won_lost'][0]} lost {c['won_lost'][1]}")
        o["net_benefit"] = {}; print("   NET BENEFIT (metric, amendment 1): share of the bill saved - L x extra failures; L = cost of a failure in average task bills of the second version")
        for nm in ("new", "repeated", "all"):
            S = {t: F[t] for t in G[nm]}
            if len({Z.scen(t) for t in S}) < 3: continue
            for x, y in CON[:5]:
                c = o["net_benefit"][f"{nm}: {x}/{y}"] = NB.curve(S, x, y); print(f"    {nm:8s} {LAB[x]} against {LAB[y]:7s} failed {c['failed']} silent {c['silent']} worth it {c['worth_it']} L {c['break_even']:.1f} | " + "  ".join(f"L{L}: {v:+.2f} [{lo:+.2f}, {hi:+.2f}]" for L, v, lo, hi, _ in c["curve"]))
        for a in ARMS[1:]: q = o.setdefault("sorted", {})[a] = {"both": 0, "neither": 0, "only policy": 0, "only default": 0}; [q.__setitem__(w, q[w] + 1) for x in F.values() for w in [("both" if x["a1"]["ok"] else "only policy") if x[a]["ok"] else ("only default" if x["a1"]["ok"] else "neither")]]; print(f"   {LAB[a]} and default agent:", q)
        k = collections.Counter(); [k.update({f"{LAB[a]}:{q}": w for q, w in x[a]["mod"].items() if isinstance(w, (int, float)) and not isinstance(w, bool)}) for x in F.values() for a in ARMS]; o["counters"] = dict(k); print("   module counters", dict(k))
        R = sorted(t for t in F if F[t]["m3_rabk"]["mod"].get("K_refused")); o["refused"] = R; print("   v3 refused something in", len(R), "tasks:", [(t, F[t]["m3_rabk"]["mod"]["K_refused"], "solved" if F[t]["m3_rabk"]["ok"] else "failed", "v2 solved" if F[t]["m2_rabc"]["ok"] else "v2 failed") for t in R])
        same = {t: a for t, a in F.items() if t not in R}; c = o["noise"] = Z.stat(same, "m3_rabk", "m2_rabc"); print(f"   same program run twice (v3 against v2 where nothing was refused, {len(same)} tasks): bill {iv(c['bill'])} | won {c['won_lost'][0]} lost {c['won_lost'][1]}")
        for a in ARMS[1:]: print(f"   solved by the default agent, not by {LAB[a]}:", sorted(t for t in F if F[t]["a1"]["ok"] and not F[t][a]["ok"]))
        N = o["never"] = sorted(t for t in F if not any(F[t][a]["ok"] for a in ARMS)); print("   solved by no version:", N)
    return out


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    if c == "grade": A.W, A.RUNS, A.OUT = W, RUNS, W / "rescore.json"; A.grade(sys.argv[2])
    elif c == "table":
        part = "partial" in sys.argv
        for m in FULL.values(): assert part or (W / f"live/run-{m}.log").read_text().rstrip().endswith("done"), f"{m} is not finished"
        T, tw = Z.load(RUNS, W / "rescore.json"); print("task runs finished twice:", tw); r = table(T)
        if not part: json.dump(r, open(W / "results.json", "w"), indent=1)
    else: sys.exit(__doc__)
