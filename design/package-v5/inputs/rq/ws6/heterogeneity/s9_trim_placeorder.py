"""Symmetric tail trimming and the place_order interaction (bootstrap CI of the difference in log ratio). Exploratory. Writes trim_placeorder.json"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

out = {}
rnd = random.Random(SEED)
for cn in ("deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1"):
    P = pr(cn); R = {}
    srt = sorted(P, key=lambda x: x[2]["bill"] - x[1]["bill"], reverse=True)
    for k in (5, 10, 20):
        drop = {x[0] for x in srt[:k]} | {x[0] for x in srt[-k:]}
        S = scen_stats(P, lambda t, a, b: t not in drop); r = boot_ci(S, ratio_stat); a = boot_ci(S, acc_stat)
        R["trim_%d_each_tail(by absolute difference)" % k] = {"n": sum(v[3] for v in S.values()), "ratio": r[:3], "acc": a[:3]}
    # trimming by ratio rank (log ratio quantiles)
    lr = sorted(P, key=lambda x: x[1]["bill"] / x[2]["bill"])
    for q in (0.05, 0.10):
        k = int(q * len(lr)); drop = {x[0] for x in lr[:k]} | {x[0] for x in lr[-k:]}
        S = scen_stats(P, lambda t, a, b: t not in drop); r = boot_ci(S, ratio_stat)
        R["trim_%d%%_each_tail(by ratio)" % int(q * 100)] = {"n": sum(v[3] for v in S.values()), "ratio": r[:3]}
    # place_order interaction
    S1 = scen_stats(P, lambda t, a, b: a["place_order"] or b["place_order"]); S2 = scen_stats(P, lambda t, a, b: not (a["place_order"] or b["place_order"]))
    scs = sorted(set(S1) | set(S2))
    def lrr(S, ks):
        u0 = sum(S[k][0] for k in ks if k in S); u1 = sum(S[k][1] for k in ks if k in S); return math.log(u0 / u1) if u0 and u1 else None
    def accd(S, ks):
        n = sum(S[k][3] for k in ks if k in S); return sum(S[k][2] for k in ks if k in S) / n if n else None
    est = lrr(S1, scs) - lrr(S2, scs); ea = accd(S1, scs) - accd(S2, scs); bs = []; ba = []
    for _ in range(2000):
        d = [scs[rnd.randrange(len(scs))] for _ in scs]; x = lrr(S1, d); y = lrr(S2, d); xa = accd(S1, d); ya = accd(S2, d)
        if None not in (x, y, xa, ya): bs.append(x - y); ba.append(xa - ya)
    bs.sort(); ba.sort()
    R["place_order_minus_other_logratio"] = [est, bs[int(.025 * len(bs))], bs[int(.975 * len(bs))]]
    R["place_order_minus_other_accdiff"] = [ea, ba[int(.025 * len(ba))], ba[int(.975 * len(ba))]]
    # place_order attempted only by the policy arm (behaviour induced by the module)
    S3 = scen_stats(P, lambda t, a, b: a["place_order"] and not b["place_order"]); r = boot_ci(S3, ratio_stat)
    R["place_order_only_in_policy_arm"] = {"n": sum(v[3] for v in S3.values()), "ratio": r[:3]}
    out[cn] = R
    print(cn)
    for k, v in R.items(): print("  ", k, json.dumps(v if not isinstance(v, dict) else {a: ([round(x, 3) for x in b] if isinstance(b, list) else b) for a, b in v.items()}))
json.dump(out, open(os.path.join(HERE, "trim_placeorder.json"), "w"), indent=1)
