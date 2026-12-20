#!/usr/bin/env python3
"""WS7: do tasks where the predictor missed a needed tool fail or cost more? Offline, existing logs, no model request.
Run from design/package-v5:  python3 -I -B tools/rq/ws7_miss.py
A miss = a tool in the task's majority gold (used by most successful runs of that task, any arm) that the policy run did not declare. The gold does not depend on
the run's own path, so a run that fails early is not made to look like it had fewer needs (gold is built from successful runs of the same models: some circularity).
Per task-pass of the policy arm (pol; pol_nocon as a check): success, bill (with the predictor call), the same task's A1 success and bill.
Compare tasks with no miss against tasks with at least one miss, overall and inside strata of gold size (the confound: harder tasks need more tools and have more chances to miss).
Intervals: scenario-clustered percentile bootstrap, B = 2000, seed 20261213."""
import json, os, sys, pathlib, random, collections
PK = pathlib.Path(__file__).resolve().parents[2]
os.chdir(PK)
sys.path.insert(0, str(PK / "tools/rq")); sys.path.insert(0, str(PK / "inputs/rq/ws6/policy-internals"))
import gold
R, W = 0.08, 4.0
bill = lambda q: (q["prompt"] - q["cached"]) + R * q["cached"] + W * q["out"]
OUT = PK / "inputs/rq/ws7/deep"
rows, tp, tr, cat, U, A, G, tasks = gold.build()
MAJ = G["maj"]


def tbill(k):
    return sum(bill(q) for q in tr[k]["reqs"]) + (tp[k]["pred_bill"] or 0)


def boot(items, f, B=2000, seed=20261213):
    sc = collections.defaultdict(list)
    for it in items:
        sc[it["scen"]].append(it)
    keys = sorted(sc); rnd = random.Random(seed); pt = f(items); out = []
    for _ in range(B):
        s = []
        for _ in keys:
            s += sc[rnd.choice(keys)]
        try:
            out.append(f(s))
        except ZeroDivisionError:
            pass
    out.sort()
    return [round(pt, 3), round(out[int(.025 * len(out))], 3), round(out[int(.975 * len(out)) - 1], 3)]


def run(model, arm):
    items = []
    for k in tp:
        if k[0] != model or k[1] != arm:
            continue
        t = k[2]; g = MAJ.get(t); ka = (model, "a1", t)
        if not g or ka not in tp:
            continue
        seeds = set(tp[k]["seeds"] or [])
        miss = len([x for x in g if x not in seeds])
        items.append({"scen": tp[k]["scen"], "t": t, "gsize": len(g), "miss": miss, "recall": 1 - miss / len(g),
                      "s": 1.0 if tp[k]["success"] else 0.0, "sa": 1.0 if tp[ka]["success"] else 0.0, "b": tbill(k), "ba": tbill(ka)})
    mean = lambda xs: sum(xs) / len(xs)
    res = {"n": len(items), "share_with_a_miss": round(mean([1.0 if i["miss"] else 0.0 for i in items]), 3)}
    for name, sel in (("no_miss", lambda i: i["miss"] == 0), ("miss", lambda i: i["miss"] > 0), ("miss_ge2", lambda i: i["miss"] >= 2)):
        sub = [i for i in items if sel(i)]
        if len(sub) < 8:
            continue
        res[name] = {"n": len(sub), "success": boot(sub, lambda s: mean([i["s"] for i in s])), "a1_success_same_tasks": boot(sub, lambda s: mean([i["sa"] for i in s])),
                     "bill_per_task_k": round(mean([i["b"] for i in sub]) / 1000, 1), "pol_over_a1_bill": boot(sub, lambda s: sum(i["b"] for i in s) / sum(i["ba"] for i in s)),
                     "mean_gold_size": round(mean([i["gsize"] for i in sub]), 2)}
    strata = {}
    for lo, hi in ((1, 3), (4, 6), (7, 9), (10, 99)):
        a = [i for i in items if lo <= i["gsize"] <= hi]
        d = {}
        for name, sel in (("no_miss", lambda i: i["miss"] == 0), ("miss", lambda i: i["miss"] > 0)):
            sub = [i for i in a if sel(i)]
            if len(sub) >= 5:
                d[name] = {"n": len(sub), "success": round(mean([i["s"] for i in sub]), 3), "bill_k": round(mean([i["b"] for i in sub]) / 1000, 1), "pol_over_a1": round(sum(i["b"] for i in sub) / sum(i["ba"] for i in sub), 3)}
        strata[f"gold {lo}-{hi}" if hi < 99 else f"gold {lo}+"] = d
    res["strata"] = strata
    # success difference, miss minus no miss, adjusted by direct standardisation over gold-size strata (weights = all tasks)
    def adj(s):
        num = 0.0; w = 0.0
        for lo, hi in ((1, 3), (4, 6), (7, 9), (10, 99)):
            a = [i for i in s if lo <= i["gsize"] <= hi]; m = [i for i in a if i["miss"] > 0]; n0 = [i for i in a if i["miss"] == 0]
            if len(m) >= 1 and len(n0) >= 1:
                num += len(a) * (mean([i["s"] for i in m]) - mean([i["s"] for i in n0])); w += len(a)
        return num / w
    res["success_miss_minus_nomiss_adjusted_for_gold_size"] = boot(items, adj)

    def did(s):  # (policy minus A1 success) in no-miss tasks minus the same in miss tasks, direct standardisation over gold-size strata
        num = 0.0; w = 0.0
        for lo, hi in ((1, 3), (4, 6), (7, 9), (10, 99)):
            a = [i for i in s if lo <= i["gsize"] <= hi]; m = [i for i in a if i["miss"] > 0]; n0 = [i for i in a if i["miss"] == 0]
            if len(m) >= 1 and len(n0) >= 1:
                num += len(a) * (mean([i["s"] - i["sa"] for i in n0]) - mean([i["s"] - i["sa"] for i in m])); w += len(a)
        return num / w
    res["policy_advantage_over_a1_in_success_nomiss_minus_miss_adjusted"] = boot(items, did)
    res["raw_policy_minus_a1_success"] = {"no_miss": round(mean([i["s"] - i["sa"] for i in items if i["miss"] == 0]), 3), "miss": round(mean([i["s"] - i["sa"] for i in items if i["miss"] > 0]), 3)}
    return res


out = {}
for m in ("deepseek", "gptoss", "glm"):
    for arm in ("pol",):
        out[f"{m}/{arm}"] = run(m, arm); print(m, arm, json.dumps(out[f"{m}/{arm}"]))
json.dump(out, open(OUT / "F-miss-vs-outcome.json", "w"), indent=1)
