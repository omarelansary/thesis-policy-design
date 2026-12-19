"""Cluster-robust (CR1, by scenario) OLS of the per-task paired log bill ratio and success difference on task covariates. Exploratory.
Covariates standardised (z) so coefficients are per 1 SD. Models:
  M1: difficulty, num_apps, log api calls, log solution lines, log a1 bill (own run), a1 capped (own run)    [own-a1 terms are outcome-based: oracle]
  M2: M1 but own-a1 terms replaced by the mean log a1 bill of the OTHER two models (independent noise) and instruction length
  M3: M1 weighted by a1 bill (approximates the ratio of sums)
Writes predictors.json"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

CONTR = ["deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1", "deepseek:pol/nocon"]


def z(v):
    m = sum(v) / len(v); s = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)); return [(x - m) / s for x in v] if s > 0 else [0.0] * len(v)


def other_a1(model, t):
    vals = [math.log(D[(o, "a1", t)]["bill"]) for o in MODELS if o != model and (o, "a1", t) in D and D[(o, "a1", t)]["bill"]]
    return sum(vals) / len(vals) if vals else None


NAMES_M1 = ["difficulty", "num_apps", "log_api_calls", "log_code_lines", "log_a1_bill", "a1_capped"]
NAMES_M2 = ["difficulty", "num_apps", "log_api_calls", "log_code_lines", "other_models_log_a1_bill", "instr_words"]
out = {}
for cn in CONTR:
    P = pr(cn); model = PAIRS[cn][0]
    P = [(t, a, b) for t, a, b in P if other_a1(model, t) is not None]
    cl = [a["scen"] for t, a, b in P]
    ylr = [math.log(a["bill"] / b["bill"]) for t, a, b in P]; yds = [float(int(bool(a["success"])) - int(bool(b["success"]))) for t, a, b in P]
    c = [TASKCOV[t] for t, a, b in P]
    base = [z([x["gt_difficulty"] for x in c]), z([x["gt_num_apps"] for x in c]), z([math.log(x["gt_num_api_calls"]) for x in c]), z([math.log(x["gt_num_solution_code_lines"]) for x in c])]
    own = [z([math.log(b["bill"]) for t, a, b in P]), z([1.0 if b["klass"] == "capped" else 0.0 for t, a, b in P])]
    oth = [z([other_a1(model, t) for t, a, b in P]), z([len(x["instruction"].split()) for x in c])]
    res = {"n": len(P), "scen": len(set(cl))}
    for mname, cols, names in (("M1", base + own, NAMES_M1), ("M2", base + oth, NAMES_M2)):
        X = [[1.0] + [col[i] for col in cols] for i in range(len(P))]
        for yn, y in (("log_bill_ratio", ylr), ("success_diff", yds)):
            beta, se, G = ols_cluster(X, y, cl)
            res[f"{mname}:{yn}"] = {nm: [beta[i + 1], se[i + 1], beta[i + 1] / se[i + 1]] for i, nm in enumerate(names)}
            res[f"{mname}:{yn}"]["_intercept"] = [beta[0], se[0], beta[0] / se[0]]
    # M3 weighted by a1 bill
    wts = [math.sqrt(b["bill"]) for t, a, b in P]; cols = base + own
    X = [[wts[i]] + [wts[i] * col[i] for col in cols] for i in range(len(P))]
    beta, se, G = ols_cluster(X, [wts[i] * ylr[i] for i in range(len(P))], cl)
    res["M3:log_bill_ratio_weighted"] = {nm: [beta[i + 1], se[i + 1], beta[i + 1] / se[i + 1]] for i, nm in enumerate(NAMES_M1)}
    # correlation matrix of covariates (collinearity)
    allc = base + own
    res["corr_cov"] = {NAMES_M1[i] + "~" + NAMES_M1[j]: pearson(allc[i], allc[j]) for i in range(len(allc)) for j in range(i + 1, len(allc))}
    # R2 of M1
    X = [[1.0] + [col[i] for col in base + own] for i in range(len(P))]
    beta, se, G = ols_cluster(X, ylr, cl)
    pred = [sum(X[i][k] * beta[k] for k in range(len(beta))) for i in range(len(P))]; my = sum(ylr) / len(ylr)
    res["R2_M1_logratio"] = 1 - sum((ylr[i] - pred[i]) ** 2 for i in range(len(P))) / sum((v - my) ** 2 for v in ylr)
    X2 = [[1.0] + [col[i] for col in base + oth] for i in range(len(P))]
    beta2, _, _ = ols_cluster(X2, ylr, cl); pred2 = [sum(X2[i][k] * beta2[k] for k in range(len(beta2))) for i in range(len(P))]
    res["R2_M2_logratio"] = 1 - sum((ylr[i] - pred2[i]) ** 2 for i in range(len(P))) / sum((v - my) ** 2 for v in ylr)
    out[cn] = res
    print("==", cn, res["n"], "R2 M1 %.3f M2 %.3f" % (res["R2_M1_logratio"], res["R2_M2_logratio"]))
    for k in ("M1:log_bill_ratio", "M2:log_bill_ratio", "M3:log_bill_ratio_weighted", "M1:success_diff", "M2:success_diff"):
        print(" ", k, "  ".join("%s %+.3f(%.3f)" % (nm[:14], v[0], v[1]) for nm, v in res[k].items() if nm != "_intercept"))
json.dump(out, open(os.path.join(HERE, "predictors.json"), "w"), indent=1)
