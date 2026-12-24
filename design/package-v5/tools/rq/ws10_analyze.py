#!/usr/bin/env python3
"""WS10 bill test: grading and the main tables, following the reading rules of inputs/rq/ws10/PROTOCOL-2026-12-24.md (written before any bill or solved count of the test was looked at).
  ws10_analyze.py grade MODEL     after MODEL's runs are done: check the stored grades, grade what is missing
  ws10_analyze.py table           main tables, both models; writes inputs/rq/ws10/results.json
  ws10_analyze.py selftest        the same tables on the small test (WS9), to check this script; nothing is written"""
import collections, glob, json, math, os, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import ws9_analyze as A
PK = A.PK; J = A.J; W = PK / "inputs/rq/ws10"; RUNS = PK / "inputs/pilot/local/runs-ws10"; NAME = {"ds": "DeepSeek", "gl": "GLM"}; FULL = {"ds": "dsflash", "gl": "glmflash"}
ARMS = ["pol_nocon", "m2_a", "m2_b", "m2_abc", "m2_rabc"]; LAB = {"pol_nocon": "v0", "m2_a": "v0+A", "m2_b": "v0+B", "m2_abc": "v0+A+B+C", "m2_rabc": "v1+A+B+C"}
CON = [("m2_a", "pol_nocon"), ("m2_b", "pol_nocon"), ("m2_abc", "pol_nocon"), ("m2_abc", "m2_a"), ("m2_abc", "m2_b"), ("m2_rabc", "m2_abc"), ("m2_rabc", "pol_nocon")]
RULE = {"A login names": CON[0], "B Gather": CON[1], "Recall with Check": CON[5]}; scen = lambda t: t.split("_")[0]; DRAWS = 5000


def load(runs, out):
    res = J(out); T = collections.defaultdict(dict); twice = []
    for d in sorted(glob.glob(str(runs / "sc*"))):
        b = os.path.basename(d); m, arm = b[2:4], b.split("-")[2]; ev = {**J(d + "/evaluation.json").get("individual", {}), **res.get(b, {})}; tk = collections.defaultdict(collections.Counter)
        if not os.path.exists(d + "/trace/calls.jsonl"): continue
        for r in map(json.loads, open(d + "/trace/calls.jsonl")):
            if r["status"] == "ok": c = r["cached"] or 0; tk[r["task"]].update(new=r["prompt"] - c, cached=c, out=r["completion"], turns=1)
        for t, s in J(d + "/stats.json").get("tasks", {}).items():
            if s.get("exception") == "Stop": continue      # interrupted by the server's limit; the task was run again in a later folder
            k = tk[t]; twice += [(b, t)] if arm in T[m, t] else []
            T[m, t][arm] = {"ok": bool(ev[t].get("success")) if t in ev else None, "bill": k["new"] + .08 * k["cached"] + 4 * k["out"], "end": s.get("terminated"), "mod": s.get("modules") or {}, "tag": b, **{x: k[x] for x in ("new", "cached", "out", "turns")}}
    return T, twice


def stat(F, x, y, seed=20261224):
    """Total bill of x over total bill of y, typical task (geometric mean), difference in solved tasks; intervals from resampling whole scenarios."""
    G = collections.defaultdict(list)
    for t, a in F.items(): G[scen(t)].append((a[x]["bill"], a[y]["bill"], math.log(a[x]["bill"] / a[y]["bill"]), a[x]["ok"] - a[y]["ok"], 1))
    S = [[sum(c) for c in zip(*v)] for _, v in sorted(G.items())]; f = lambda R: (lambda z: (z[0] / z[1], math.exp(z[2] / z[4]), z[3] / z[4]))([sum(c) for c in zip(*R)]); rng = random.Random(seed); B = sorted
    D = [f(rng.choices(S, k=len(S))) for _ in range(DRAWS)]; e = f(S); q = lambda i: (lambda v: [v[int(.025 * DRAWS)], v[int(.975 * DRAWS) - 1]])(B(d[i] for d in D))
    return {"tasks": len(F), "scenarios": len(S), "bill": [round(z, 3) for z in (e[0], *q(0))], "typical": [round(z, 3) for z in (e[1], *q(1))], "solved_diff": [round(z, 3) for z in (e[2], *q(2))], "won_lost": [sum(a[x]["ok"] > a[y]["ok"] for a in F.values()), sum(a[x]["ok"] < a[y]["ok"] for a in F.values())]}


def report(T, main, arms, n_all):
    out = {}; con = [c for c in CON if set(c) <= set(arms)]; iv = lambda v: f"{v[0]:.3f} [{v[1]:.3f}, {v[2]:.3f}]"
    for m in NAME:
        X = {t: a for (mm, t), a in T.items() if mm == m}; F = {t: a for t, a in X.items() if set(arms) <= set(a) and all(a[z]["ok"] is not None for z in arms)}
        if not F: continue
        print(f"\n== {NAME[m]}: tasks finished and graded in all versions {len(F)} of {n_all}"); M = {t: a for t, a in F.items() if t in main[m]}; o = out[m] = {"arms": {}, "contrasts": {}}
        for nm, S in (("main", M), ("all", F)):
            if not S: continue
            print(f" [{nm}: {len(S)} tasks]  version | solved | mean bill = new + cached x 0.08 + output x 4 | requests | hit the step limit or stopped otherwise")
            for a in arms:
                r = [x[a] for x in S.values()]; mean = lambda k, w=1: w * sum(z[k] for z in r) / len(r); v = o["arms"][f"{nm}/{a}"] = {"n": len(r), "solved": sum(z["ok"] for z in r), "bill": round(mean("bill")), "new": round(mean("new")), "cached": round(mean("cached", .08)), "out": round(mean("out", 4)), "requests": round(mean("turns"), 1), "not_completed": sum(z["end"] != "completed_called" for z in r)}
                print(f"   {LAB[a]:9s} | {v['solved']:2d} | {v['bill']:6d} = {v['new']:6d} + {v['cached']:5d} + {v['out']:5d} | {v['requests']:4.1f} | {v['not_completed']}")
        for x, y in con:
            big = sorted(M, key=lambda t: -abs(M[t][x]["bill"] - M[t][y]["bill"]))[:5]; c = o["contrasts"][f"{x}/{y}"] = {"main": stat(M, x, y), "all": stat(F, x, y), "main_without_5_largest": stat({t: a for t, a in M.items() if t not in big}, x, y), "five_largest": big}; z = c["main"]
            print(f"   {LAB[x]} against {LAB[y]}: bill {iv(z['bill'])} | typical {iv(z['typical'])} | solved {iv(z['solved_diff'])} won {z['won_lost'][0]} lost {z['won_lost'][1]} || all {iv(c['all']['bill'])} | without 5 largest {iv(c['main_without_5_largest']['bill'])}")
        k = collections.Counter(); [k.update({f"{LAB[a]}:{q}": w for q, w in x[a]["mod"].items() if isinstance(w, (int, float)) and not isinstance(w, bool)}) for x in F.values() for a in arms]; o["counters"] = dict(k); print("   module counters", dict(k))
    if len(out) == 2:
        print("\n== Rule 3 (fixed before the test)"); out["rule3"] = {}
        for nm, (x, y) in RULE.items():
            if (x, y) not in con: continue
            z = [out[m]["contrasts"][f"{x}/{y}"]["main"] for m in NAME]; keep = all(c["bill"][0] < 1 and c["bill"][1] <= 1 and c["solved_diff"][2] >= 0 for c in z); claim = [NAME[m] for m, c in zip(NAME, z) if c["bill"][2] < 1]
            out["rule3"][nm] = {"keep": keep, "saving_claimed_on": claim}; print(f"   {nm}: {'KEEP' if keep else 'DROP'} | saving may be claimed on: {', '.join(claim) or 'neither model'}")
    return out


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    if c == "grade": A.W, A.RUNS, A.OUT = W, RUNS, W / "rescore.json"; A.grade(sys.argv[2])
    elif c == "table":
        for m in FULL: assert (W / f"live/run-{FULL[m]}.log").read_text().rstrip().endswith("done"), f"{FULL[m]} is not finished"
        sp = J(W / "plans/split.json"); T, tw = load(RUNS, W / "rescore.json"); print("task runs finished twice:", tw); json.dump(report(T, {m: {t for s in ("train", "dev") for t in sp[f"{FULL[m]}/{s}"]["main"]} for m in FULL}, ARMS, 92), open(W / "results.json", "w"), indent=1)
    elif c == "selftest":
        T, tw = load(A.RUNS, A.OUT); r = report(T, {m: {t for mm, t in T if mm == m} for m in FULL}, ARMS[:4], 12); old = J(A.W / "results.json")
        for m in FULL:
            for a in ARMS[1:4]: x = old[f"{m}/all"][a]; assert abs(r[m]["contrasts"][f"{a}/pol_nocon"]["main"]["bill"][0] - x["bill_ratio"]) < .002 and r[m]["arms"][f"main/{a}"]["solved"] == x["solved"], (m, a)
        print("\nselftest ok: same bills and solved counts as the WS9 table; finished twice:", tw)
    else: sys.exit(__doc__)
