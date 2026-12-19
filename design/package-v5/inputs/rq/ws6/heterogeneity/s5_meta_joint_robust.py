"""(5) DerSimonian-Laird cross-model summary; (6) joint bill x success outcome per task; robustness (few-task drivers, place_order, network switch, strata); decomposition of the saving. Exploratory.
Writes meta_joint_robust.json"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

out = {}


def sd(v):
    m = sum(v) / len(v); return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def dl(ests, ses):
    k = len(ests); w = [1 / s ** 2 for s in ses]; fe = sum(wi * e for wi, e in zip(w, ests)) / sum(w)
    Q = sum(wi * (e - fe) ** 2 for wi, e in zip(w, ests)); c = sum(w) - sum(wi ** 2 for wi in w) / sum(w)
    tau2 = max(0.0, (Q - (k - 1)) / c) if k > 1 else 0.0
    ws = [1 / (s ** 2 + tau2) for s in ses]; re = sum(wi * e for wi, e in zip(ws, ests)) / sum(ws); se = math.sqrt(1 / sum(ws))
    I2 = max(0.0, (Q - (k - 1)) / Q) if Q > 0 else 0.0
    return {"k": k, "fixed": fe, "fixed_se": math.sqrt(1 / sum(w)), "random": re, "random_se": se, "random_ci_normal": [re - 1.96 * se, re + 1.96 * se], "tau2": tau2, "tau": math.sqrt(tau2), "Q": Q, "I2": I2}


# ---- meta-analysis
est = {}
for m in MODELS:
    S = scen_stats(pr(m + ":pol/a1"))
    r = boot_ci(S, logratio_stat); a = boot_ci(S, acc_stat)
    est[m] = {"logR": r[0], "se_logR": sd(r[3]), "ci_logR": r[1:3], "dacc": a[0], "se_dacc": sd(a[3]), "ci_dacc": a[1:3]}
out["estimates"] = est
meta = {}
for name, ms in (("all3", MODELS), ("design_models(deepseek,gptoss)", ["deepseek", "gptoss"])):
    mr = dl([est[m]["logR"] for m in ms], [est[m]["se_logR"] for m in ms]); ma = dl([est[m]["dacc"] for m in ms], [est[m]["se_dacc"] for m in ms])
    mr["ratio_random"] = math.exp(mr["random"]); mr["ratio_ci"] = [math.exp(x) for x in mr["random_ci_normal"]]; mr["ratio_fixed"] = math.exp(mr["fixed"])
    meta[name] = {"log_bill_ratio": mr, "acc_diff": ma}
out["meta"] = meta
# prediction-interval flavour for k=3: t_{k-2}
t1 = 12.706
for name, ms in (("all3", MODELS),):
    mr = meta[name]["log_bill_ratio"]
    out["meta"][name]["log_bill_ratio"]["prediction_interval_ratio_t1"] = [math.exp(mr["random"] - t1 * math.sqrt(mr["tau2"] + mr["random_se"] ** 2)), math.exp(mr["random"] + t1 * math.sqrt(mr["tau2"] + mr["random_se"] ** 2))]

# ---- joint outcome per task
def joint(P, tol=0.0):
    """rows: bill band (cheaper < 1-tol, same, dearer > 1+tol) x accuracy (worse, same, better); per scenario sums for bootstrap"""
    cells = {}
    for t, a, b in P:
        ra = a["bill"] / b["bill"]; bb = "cheaper" if ra < 1 - tol else ("dearer" if ra > 1 + tol else "similar"); d = int(bool(a["success"])) - int(bool(b["success"]))
        ac = "worse" if d < 0 else ("better" if d > 0 else "same"); cells[(t, bb, ac)] = 1
    return cells


def joint_table(P, tol):
    keys = [(bb, ac) for bb in (("cheaper", "similar", "dearer") if tol > 0 else ("cheaper", "dearer")) for ac in ("worse", "same", "better")]
    by = collections.defaultdict(lambda: [0] * (len(keys) + 1)); idx = {k: i for i, k in enumerate(keys)}
    for t, a, b in P:
        ra = a["bill"] / b["bill"]; bb = "cheaper" if ra < 1 - tol else ("dearer" if ra > 1 + tol else "similar"); d = int(bool(a["success"])) - int(bool(b["success"]))
        ac = "worse" if d < 0 else ("better" if d > 0 else "same")
        if tol == 0 and bb == "similar": bb = "dearer"
        by[a["scen"]][idx[(bb, ac)]] += 1; by[a["scen"]][-1] += 1
    res = {}
    def shares(v): return [x / v[-1] for x in v[:-1]]
    tot = [sum(v[i] for v in by.values()) for i in range(len(keys) + 1)]
    S = dict(by)
    for i, k in enumerate(keys):
        c = boot_ci(S, lambda v, i=i: v[i] / v[-1]); res["%s & %s" % k] = [c[0], c[1], c[2], tot[i]]
    # composite events
    def comp(sel):
        ii = [idx[k] for k in keys if sel(*k)]; c = boot_ci(S, lambda v: sum(v[i] for i in ii) / v[-1]); return [c[0], c[1], c[2], sum(tot[i] for i in ii)]
    res["cheaper & not worse"] = comp(lambda bb, ac: bb == "cheaper" and ac != "worse")
    res["cheaper & better"] = comp(lambda bb, ac: bb == "cheaper" and ac == "better")
    res["dearer & better"] = comp(lambda bb, ac: bb == "dearer" and ac == "better")
    res["dearer & worse"] = comp(lambda bb, ac: bb == "dearer" and ac == "worse")
    res["cheaper (any acc)"] = comp(lambda bb, ac: bb == "cheaper")
    res["not worse (any bill)"] = comp(lambda bb, ac: ac != "worse")
    res["_n"] = sum(v[-1] for v in by.values())
    return res


jt = {}
for cn in ("deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1", "deepseek:pol/nocon", "deepseek:nocon/a1"):
    jt[cn] = {"tol0": joint_table(pr(cn), 0.0), "tol0.10": joint_table(pr(cn), 0.10)}
out["joint"] = jt
# bill-weighted: share of B bill in tasks where A is cheaper and not worse
bw = {}
for cn in ("deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1"):
    P = pr(cn); tb = sum(b["bill"] for t, a, b in P)
    g = lambda f: sum(b["bill"] for t, a, b in P if f(a, b)) / tb
    bw[cn] = {"B_bill_share_in_tasks_A_cheaper": g(lambda a, b: a["bill"] < b["bill"]), "B_bill_share_in_tasks_A_cheaper_not_worse": g(lambda a, b: a["bill"] < b["bill"] and a["success"] >= b["success"]),
              "net_saving_from_tasks_A_cheaper_share_of_B": sum(b["bill"] - a["bill"] for t, a, b in P if a["bill"] < b["bill"]) / tb, "net_extra_from_tasks_A_dearer_share_of_B": sum(a["bill"] - b["bill"] for t, a, b in P if a["bill"] > b["bill"]) / tb}
out["bill_weighted"] = bw

# ---- robustness
def ci2(P, sel=None):
    S = scen_stats(P, sel); r = boot_ci(S, ratio_stat); a = boot_ci(S, acc_stat)
    return {"n": sum(v[3] for v in S.values()), "scen": len(S), "ratio": r[:3], "acc": a[:3]}


rob = {}
for cn in ("deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1"):
    P = pr(cn); R = {"all": ci2(P)}
    R["excl_place_order(any arm)"] = ci2(P, lambda t, a, b: not (a["place_order"] or b["place_order"]))
    R["only_place_order(any arm)"] = ci2(P, lambda t, a, b: a["place_order"] or b["place_order"])
    if cn.split(":")[0] != "glm":
        R["before_switch(both runs)"] = ci2(P, lambda t, a, b: not after_switch(a) and not after_switch(b))
        R["after_switch(either run)"] = ci2(P, lambda t, a, b: after_switch(a) or after_switch(b))
        # interaction before/after: bootstrap difference in log ratio
        S1 = scen_stats(P, lambda t, a, b: not after_switch(a) and not after_switch(b)); S2 = scen_stats(P, lambda t, a, b: after_switch(a) or after_switch(b))
        rnd = random.Random(SEED); k1 = list(S1); k2 = list(S2)
        def lr(S, ks):
            u = [0.0, 0.0]
            for k in ks: u[0] += S[k][0]; u[1] += S[k][1]
            return math.log(u[0] / u[1])
        diffs = []
        scs = sorted(set(S1) | set(S2))
        for _ in range(2000):
            draw = [scs[rnd.randrange(len(scs))] for _ in scs]
            a1 = [k for k in draw if k in S1]; a2 = [k for k in draw if k in S2]
            if a1 and a2: diffs.append(lr(S1, a1) - lr(S2, a2))
        diffs.sort(); R["switch_interaction_logratio_diff(before-after)"] = [lr(S1, k1) - lr(S2, k2), diffs[int(.025 * len(diffs))], diffs[int(.975 * len(diffs))]]
    # few-task drivers: drop the k largest savers (by absolute saving) or the k largest losers
    srt = sorted(P, key=lambda x: x[2]["bill"] - x[1]["bill"], reverse=True)
    for k in (5, 10, 20):
        drop = {x[0] for x in srt[:k]}; R["drop_%d_largest_savers" % k] = ci2(P, lambda t, a, b: t not in drop)
        drop = {x[0] for x in srt[-k:]}; R["drop_%d_largest_losers" % k] = ci2(P, lambda t, a, b: t not in drop)
    # robust location of the per-task ratio
    lrs = sorted(math.log(a["bill"] / b["bill"]) for t, a, b in P); R["median_task_ratio"] = math.exp(lrs[len(lrs) // 2])
    R["share_tasks_cheaper"] = sum(1 for v in lrs if v < 0) / len(lrs)
    # strata of A1 outcome
    R["B_capped"] = ci2(P, lambda t, a, b: b["klass"] == "capped"); R["B_not_capped"] = ci2(P, lambda t, a, b: b["klass"] != "capped")
    R["A_policy_stop"] = ci2(P, lambda t, a, b: a["klass"] == "policy_stop") if cn.startswith("deepseek") else None
    rob[cn] = R
out["robust"] = rob

# ---- decomposition of net saving by component and by class
dec = {}
for cn in ("deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1", "deepseek:pol/nocon"):
    P = pr(cn); tb = sum(b["bill"] for t, a, b in P)
    dd = {"n": len(P), "net_saving_share_of_B": sum(b["bill"] - a["bill"] for t, a, b in P) / tb}
    for nm, f in (("fresh", lambda x: x["fresh"] or 0), ("cached_x0.08", lambda x: 0.08 * (x["cached"] or 0)), ("output_x4", lambda x: 4 * (x["completion"] or 0)), ("predictor_call_bill", lambda x: x["pred_bill"] or 0)):
        dd["delta_" + nm + "_share_of_B"] = sum(f(b) - f(a) for t, a, b in P) / tb
    dd["bill_identity_check_max_abs"] = max(abs(x["bill"] - ((x["fresh"] or 0) + 0.08 * (x["cached"] or 0) + 4 * (x["completion"] or 0))) for x in [a for t, a, b in P])
    cls = collections.defaultdict(lambda: [0, 0.0, 0.0])
    for t, a, b in P:
        k = "B:%s -> A:%s" % (b["klass"], a["klass"]); c = cls[k]; c[0] += 1; c[1] += (b["bill"] - a["bill"]) / tb; c[2] += int(bool(a["success"])) - int(bool(b["success"]))
    dd["by_class"] = {k: {"n": v[0], "saving_share_of_B": v[1], "dsucc_sum": v[2]} for k, v in sorted(cls.items())}
    steps = lambda x: x["steps"] or 0
    dd["mean_steps_A_B"] = [sum(steps(a) for t, a, b in P) / len(P), sum(steps(b) for t, a, b in P) / len(P)]
    dd["mean_requests_A_B"] = [sum(a["n_ok"] for t, a, b in P) / len(P), sum(b["n_ok"] for t, a, b in P) / len(P)]
    dec[cn] = dd
out["decomposition"] = dec
json.dump(out, open(os.path.join(HERE, "meta_joint_robust.json"), "w"), indent=1)
print(json.dumps(out["meta"], indent=1)); print(json.dumps(out["estimates"], indent=1))
for cn, v in jt.items():
    print(cn); [print("   ", k, [round(x, 3) if isinstance(x, float) else x for x in c] if isinstance(c, list) else c) for k, c in v["tol0"].items()]
print(json.dumps(bw, indent=1))
for cn, R in rob.items():
    print(cn)
    for k, v in R.items():
        if isinstance(v, dict): print("   %-34s n=%d R=%.3f [%.3f,%.3f] acc=%+.3f [%+.3f,%+.3f]" % (k, v["n"], *v["ratio"], *v["acc"]))
        else: print("   ", k, v)
print(json.dumps(dec, indent=1))
