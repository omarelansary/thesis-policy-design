"""Scenario-level effects: consistency across variants (ICC), cross-model correlation of scenario effects, heaviness as predictor.
Exploratory, post hoc. Standard library only. Writes scenario.json"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

B = 2000
rnd = random.Random(SEED)


def icc1(groups):
    """one-way random-effects ICC(1) for unbalanced groups (list of lists). returns icc, var_between, var_within"""
    groups = [g for g in groups if len(g) >= 1]
    k = len(groups); N = sum(len(g) for g in groups)
    gm = sum(sum(g) for g in groups) / N
    ssb = sum(len(g) * (sum(g) / len(g) - gm) ** 2 for g in groups)
    ssw = sum(sum((x - sum(g) / len(g)) ** 2 for x in g) for g in groups)
    msb = ssb / (k - 1); msw = ssw / (N - k)
    n0 = (N - sum(len(g) ** 2 for g in groups) / N) / (k - 1)
    vb = max((msb - msw) / n0, 0.0)
    return vb / (vb + msw) if vb + msw > 0 else float("nan"), vb, msw


def icc_boot(groups):
    est = icc1(groups)
    n = len(groups); bs = []
    for _ in range(B):
        g = [groups[rnd.randrange(n)] for _ in range(n)]
        try: bs.append(icc1(g)[0])
        except Exception: pass
    bs.sort()
    return est, bs[int(.025 * len(bs))], bs[int(.975 * len(bs)) - 1]


def pair_vals(name):
    P = pr(name); by = collections.defaultdict(list)
    for t, a, b in P: by[a["scen"]].append((t, a, b))
    return by


out = {}
# ---- 1. ICC across the 3 variants: per-task log ratio, per-task success difference, log bill by arm
icc = {}
for name in PAIRS:
    by = pair_vals(name)
    lr = [[math.log(a["bill"] / b["bill"]) for t, a, b in v] for v in by.values()]
    ds = [[float(int(bool(a["success"])) - int(bool(b["success"]))) for t, a, b in v] for v in by.values()]
    la = [[math.log(a["bill"]) for t, a, b in v] for v in by.values()]
    lb = [[math.log(b["bill"]) for t, a, b in v] for v in by.values()]
    icc[name] = {"log_ratio": icc_boot(lr)[0:3] + (icc1(lr)[1], icc1(lr)[2]), "succ_diff": icc_boot(ds)[0:3], "log_bill_A": icc_boot(la)[0:3], "log_bill_B": icc_boot(lb)[0:3], "n_scen": len(by)}
out["icc"] = icc

# ---- 2. scenario-level effects and cross-model correlation
def scen_effects(name):
    by = pair_vals(name); r = {}
    for s, v in by.items():
        r[s] = {"logratio": math.log(sum(a["bill"] for t, a, b in v) / sum(b["bill"] for t, a, b in v)), "dacc": sum(int(bool(a["success"])) - int(bool(b["success"])) for t, a, b in v) / len(v),
                "log_b": math.log(sum(b["bill"] for t, a, b in v) / len(v)), "n": len(v)}
    return r


EF = {m: scen_effects(m + ":pol/a1") for m in MODELS}
common = sorted(set(EF["deepseek"]) & set(EF["gptoss"]) & set(EF["glm"]))
print("common scenarios", len(common))


def corr_ci(x, y, f=pearson):
    est = f(x, y); n = len(x); bs = []
    for _ in range(B):
        ix = [rnd.randrange(n) for _ in range(n)]
        v = f([x[i] for i in ix], [y[i] for i in ix])
        if v == v: bs.append(v)
    bs.sort()
    return est, bs[int(.025 * len(bs))], bs[int(.975 * len(bs)) - 1]


cm = {}
for key in ("logratio", "dacc"):
    for i, m1 in enumerate(MODELS):
        for m2 in MODELS[i + 1:]:
            x = [EF[m1][s][key] for s in common]; y = [EF[m2][s][key] for s in common]
            cm[f"{key}:{m1}~{m2}"] = {"pearson": corr_ci(x, y), "spearman": corr_ci(x, y, spearman)}
out["cross_model_scenario"] = cm
# log-ratio cross-model correlation after removing a1-heaviness (partial): residualise on mean of other models' a1 heaviness is not needed; report raw plus task level
tl = {}
for i, m1 in enumerate(MODELS):
    for m2 in MODELS[i + 1:]:
        P1 = {t: math.log(a["bill"] / b["bill"]) for t, a, b in pr(m1 + ":pol/a1")}; P2 = {t: math.log(a["bill"] / b["bill"]) for t, a, b in pr(m2 + ":pol/a1")}
        ts = sorted(set(P1) & set(P2)); x = [P1[t] for t in ts]; y = [P2[t] for t in ts]
        tl[f"{m1}~{m2}"] = {"n": len(ts), "pearson": pearson(x, y), "spearman": spearman(x, y)}
out["cross_model_task"] = tl
# scenario sign agreement
sg = {}
for i, m1 in enumerate(MODELS):
    for m2 in MODELS[i + 1:]:
        agree = sum(1 for s in common if (EF[m1][s]["logratio"] < 0) == (EF[m2][s]["logratio"] < 0)); sg[f"{m1}~{m2}"] = [agree, len(common)]
out["sign_agreement_cheaper"] = sg
out["share_scenarios_cheaper"] = {m: [sum(1 for s in common if EF[m][s]["logratio"] < 0), len(common)] for m in MODELS}
out["scenarios_cheaper_on_all3"] = sum(1 for s in common if all(EF[m][s]["logratio"] < 0 for m in MODELS))
out["scenarios_dearer_on_all3"] = sum(1 for s in common if all(EF[m][s]["logratio"] > 0 for m in MODELS))

# ---- 3. heaviness as predictor of saving: own a1 bill (mechanically coupled) and other models' a1 bill (independent noise)
hv = {}
for m in MODELS:
    others = [o for o in MODELS if o != m]
    x_own = [EF[m][s]["log_b"] for s in common]; y = [EF[m][s]["logratio"] for s in common]
    x_oth = [sum(EF[o][s]["log_b"] for o in others) / len(others) for s in common]
    hv[m] = {"own_a1_logbill~logratio": {"pearson": corr_ci(x_own, y), "spearman": corr_ci(x_own, y, spearman)},
             "others_a1_logbill~logratio": {"pearson": corr_ci(x_oth, y), "spearman": corr_ci(x_oth, y, spearman)},
             "own_a1_logbill~dacc": {"spearman": corr_ci(x_own, [EF[m][s]["dacc"] for s in common], spearman)},
             "others_a1_logbill~dacc": {"spearman": corr_ci(x_oth, [EF[m][s]["dacc"] for s in common], spearman)}}
# equivalent task-level heaviness from ground truth (independent of every run): number of api calls
for m in MODELS:
    x = [TASKCOV[s + "_1"]["gt_num_api_calls"] for s in common]; y = [EF[m][s]["logratio"] for s in common]
    hv[m]["gt_num_api_calls_v1~logratio"] = {"spearman": corr_ci(x, y, spearman)}
out["heaviness"] = hv
# a1 heaviness agreement across models (how stable is "heavy" as a task property)
out["a1_heaviness_cross_model"] = {f"{m1}~{m2}": corr_ci([EF[m1][s]["log_b"] for s in common], [EF[m2][s]["log_b"] for s in common], spearman) for i, m1 in enumerate(MODELS) for m2 in MODELS[i + 1:]}

# ---- 4. noise benchmark on DeepSeek: pol vs pol_nocon (same exposure; control seldom fires) -> run-to-run noise scale of a per-task log ratio
Pn = pr("deepseek:pol/nocon"); lr = [math.log(a["bill"] / b["bill"]) for t, a, b in Pn]
mu = sum(lr) / len(lr); sd = math.sqrt(sum((x - mu) ** 2 for x in lr) / (len(lr) - 1))
Pa = pr("deepseek:pol/a1"); la = [math.log(a["bill"] / b["bill"]) for t, a, b in Pa]
mua = sum(la) / len(la); sda = math.sqrt(sum((x - mua) ** 2 for x in la) / (len(la) - 1))
# restrict nocon pairs to tasks where control did not fire
def fired(a):
    pi = a.get("policy_stop"); return bool(pi)
Pn0 = [(t, a, b) for t, a, b in Pn if not a["policy_stop"] and not b["policy_stop"]]
lr0 = [math.log(a["bill"] / b["bill"]) for t, a, b in Pn0]; sd0 = math.sqrt(sum((x - sum(lr0) / len(lr0)) ** 2 for x in lr0) / (len(lr0) - 1))
out["noise_benchmark"] = {"sd_logratio_pol_vs_nocon_all": sd, "n_all": len(lr), "sd_logratio_pol_vs_nocon_nocontrolstop": sd0, "n_nostop": len(lr0), "sd_logratio_pol_vs_a1": sda,
                          "mean_abs_logratio_pol_vs_nocon_nostop": sum(abs(x) for x in lr0) / len(lr0), "mean_abs_logratio_pol_vs_a1": sum(abs(x) for x in la) / len(la),
                          "share_ratio_gt_1.5_pol_nocon_nostop": sum(1 for x in lr0 if x > math.log(1.5)) / len(lr0), "share_ratio_lt_1/1.5_pol_nocon_nostop": sum(1 for x in lr0 if x < -math.log(1.5)) / len(lr0),
                          "share_ratio_gt_1.5_pol_a1": sum(1 for x in la if x > math.log(1.5)) / len(la), "share_ratio_lt_1/1.5_pol_a1": sum(1 for x in la if x < -math.log(1.5)) / len(la)}
# correlation between task-level pol/a1 and nocon/a1 log ratios (shared a1 noise inflates; reported with that caveat)
Pm = {t: math.log(a["bill"] / b["bill"]) for t, a, b in pr("deepseek:nocon/a1")}; Pp = {t: math.log(a["bill"] / b["bill"]) for t, a, b in Pa}
ts = sorted(set(Pm) & set(Pp)); out["pol_vs_nocon_effect_corr"] = {"n": len(ts), "pearson": pearson([Pp[t] for t in ts], [Pm[t] for t in ts]), "spearman": spearman([Pp[t] for t in ts], [Pm[t] for t in ts])}
json.dump(out, open(os.path.join(HERE, "scenario.json"), "w"), indent=1)
print(json.dumps(out, indent=1)[:6000])
