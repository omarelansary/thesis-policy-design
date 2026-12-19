"""WS6 bill anatomy part 6: development (train pilot) versus held-out. Recomputes the pilot contrasts with the frozen loader and the same factor decomposition. Run: python3 -I devheld.py"""
import math, sys, json
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws6/bill-anatomy")
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq")
import eval_analyze as ea
from common import *

RUNS = ROOT + "/inputs/pilot/local/runs-rq-train"
tp, calls, feat = load()


def totals(X, keys):
    v = [0.0] * len(FEATS)
    for k in keys:
        for q in X[k]["ok"]:
            pr = q["prompt"]; ca = q["cached"]; co = q["completion"]
            v[FI["n"]] += 1; v[FI["fresh"]] += pr - ca; v[FI["cached"]] += ca; v[FI["comp"]] += co; v[FI["prompt"]] += pr
            if q["n_tools"] == 0:
                v[FI["pn"]] += 1; v[FI["pfresh"]] += pr - ca; v[FI["pcached"]] += ca; v[FI["pcomp"]] += co
        v[FI["succ"]] += int(X[k]["success"])
    return v


def factors(a, b):
    mp = mult_parts(a, b)
    return {k: round(math.exp(v), 3) for k, v in mp.items()}


res = {}
for pfx, model, arms in (("scds-c1", "deepseek", ["pol", "pol_nocon"]), ("scgp-c1", "gptoss", ["pol"]), ("scgl-c1", "glm", ["pol"])):
    a1 = ea.load_arm(RUNS, pfx, "a1")
    for arm in arms:
        X = ea.load_arm(RUNS, pfx, arm)
        keys = sorted(set(X) & set(a1))
        r = ea.ratio_ci(X, a1, lambda x: ea.bill(x, 0.08), keys, 2000, 20261213)
        ac = ea.acc_diff(X, a1, keys, 2000, 20261213)
        ta, tb = totals(X, keys), totals(a1, keys)
        n = len(keys)
        # never-capped stratum (frozen definition)
        rt = {t for (_, t) in keys if any(ea.runaway(Y[(p, t)]) for Y in (X, a1) for p in (1, 2) if (p, t) in Y)}
        nev = [k for k in keys if k[1] not in rt]
        rn = ea.ratio_ci(X, a1, lambda x: ea.bill(x, 0.08), nev, 2000, 20261213) if nev else None
        # held-out for the same contrast
        hk = ("deepseek" if model == "deepseek" else model, arm, "a1")
        res[f"{model}:{arm}/a1"] = {"dev_pilot": {"n_task_passes": n, "scenarios": r["clusters"], "ratio": r["ratio"], "boot95": r["boot95"], "acc_A": ac["acc_A"], "acc_B": ac["acc_B"], "acc_diff": ac["diff"], "acc_boot95": ac["boot95"],
                                                  "factors_A_over_B": factors(ta, tb), "requests_per_task_A": ta[FI["n"]] / n, "requests_per_task_B": tb[FI["n"]] / n,
                                                  "cached_share_A": ta[FI["cached"]] / (ta[FI["fresh"]] + ta[FI["cached"]]), "cached_share_B": tb[FI["cached"]] / (tb[FI["fresh"]] + tb[FI["cached"]]),
                                                  "pred_share_of_bill_A": (ta[FI["pfresh"]] + R_REF * ta[FI["pcached"]] + W_REF * ta[FI["pcomp"]]) / bill_vec(ta),
                                                  "never_capped_tasks": len({k[1] for k in nev}), "never_capped_ratio": rn,
                                                  "cap_rate_A": sum(ea.klass(X[k]) == "capped" for k in keys) / n, "cap_rate_B": sum(ea.klass(a1[k]) == "capped" for k in keys) / n,
                                                  "policy_stop_rate_A": sum(ea.klass(X[k]) == "policy_stop" for k in keys) / n}}
        # held-out matched
        c = Contrast(tp, feat, model, arm, "a1")
        pa, pb = c.point(); nn = len(c.tasks)
        sa = [t["success"] for t in c.tA]; sb = [t["success"] for t in c.tB]
        runaway = lambda t: t["klass"] != "completed"
        nevj = [j for j in range(nn) if not runaway(c.tA[j]) and not runaway(c.tB[j])]
        res[f"{model}:{arm}/a1"]["held_out"] = {"n": nn, "ratio": c.stat(lambda a, b: bill_vec(a) / bill_vec(b)), "factors_A_over_B": factors(pa, pb),
                                                "requests_per_task_A": pa[FI["n"]] / nn, "requests_per_task_B": pb[FI["n"]] / nn,
                                                "cached_share_A": pa[FI["cached"]] / (pa[FI["fresh"]] + pa[FI["cached"]]), "cached_share_B": pb[FI["cached"]] / (pb[FI["fresh"]] + pb[FI["cached"]]),
                                                "pred_share_of_bill_A": (pa[FI["pfresh"]] + R_REF * pa[FI["pcached"]] + W_REF * pa[FI["pcomp"]]) / bill_vec(pa),
                                                "acc_A": sum(sa) / nn, "acc_B": sum(sb) / nn,
                                                "never_capped_n": len(nevj),
                                                "never_capped_ratio": c.task_stat(lambda idx: sum(bill_vec(c.fA[j]) for j in idx) / sum(bill_vec(c.fB[j]) for j in idx), subset=nevj),
                                                "cap_rate_A": sum(t["klass"] == "capped" for t in c.tA) / nn, "cap_rate_B": sum(t["klass"] == "capped" for t in c.tB) / nn,
                                                "policy_stop_rate_A": sum(t["klass"] == "policy_stop" for t in c.tA) / nn}
        # the pilot's gap between pol arm and a1 per-request decomposition differences, and the held-out's FIRST 10 scenarios by id order (a size-matched look)
        print(model, arm, "dev", r["ratio"], "held", res[f"{model}:{arm}/a1"]["held_out"]["ratio"][0], flush=True)
# a size-matched look: how often does a random 10-scenario subset of the held-out give a point ratio at or below the pilot's? (resampling distribution of the point ratio at the pilot's size)
import random
rng = random.Random(20261213)
for model, arm in (("deepseek", "pol"), ("gptoss", "pol"), ("glm", "pol"), ("deepseek", "pol_nocon")):
    c = Contrast(tp, feat, model, arm, "a1", boot=10)
    G = len(c.scen); vals = []
    for _ in range(4000):
        ss = rng.sample(range(G), 10)
        a = [0.0] * len(FEATS); b = [0.0] * len(FEATS)
        for s in ss:
            for i in range(len(FEATS)): a[i] += c.SA[s][i]; b[i] += c.SB[s][i]
        vals.append(bill_vec(a) / bill_vec(b))
    vals.sort()
    res[f"{model}:{arm}/a1"]["held_out_10_scenario_subsets"] = {"q05": vals[200], "q25": vals[1000], "median": vals[2000], "q75": vals[3000], "q95": vals[3800],
                                                                "share_at_or_below_pilot_point": sum(1 for v in vals if v <= res[f"{model}:{arm}/a1"]["dev_pilot"]["ratio"]) / len(vals)}
dump("dev-vs-heldout.json", res)
