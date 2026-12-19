"""Summary numbers for the report: multiplicity audit of the omnibus tests; cross-model pooled covariate coefficients (inverse-variance, M2: no own-a1 terms). Exploratory. Writes summary_numbers.json"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

sg = json.load(open(os.path.join(HERE, "subgroups.json")))
pr_ = json.load(open(os.path.join(HERE, "predictors.json")))
out = {}
CON = ["deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1", "deepseek:pol/nocon"]
tests = [(sg[cn][d]["p_" + k], sg[cn][d]["q_" + k], cn, d, k) for cn in CON for d in sg[CON[0]] if d != "n" for k in ("ratio", "acc")]
tests.sort()
out["n_omnibus_tests_in_4_contrasts"] = len(tests)
out["n_p_lt_0.05"] = sum(1 for t in tests if t[0] < 0.05); out["expected_p_lt_0.05_under_global_null"] = 0.05 * len(tests)
out["n_q_lt_0.10"] = sum(1 for t in tests if t[1] < 0.10)
out["smallest"] = [(round(t[0], 4), round(t[1], 3)) + t[2:] for t in tests[:10]]
# per outcome and per contrast counts of p<0.05
out["p_lt_0.05_by_contrast_outcome"] = {f"{cn}:{k}": [sum(1 for t in tests if t[2] == cn and t[4] == k and t[0] < 0.05), sum(1 for t in tests if t[2] == cn and t[4] == k)] for cn in CON for k in ("ratio", "acc")}
# pooled coefficient across 3 models (M2), inverse variance fixed-effect
pooled = {}
for yn in ("log_bill_ratio", "success_diff"):
    for nm in ("difficulty", "num_apps", "log_api_calls", "log_code_lines", "instr_words"):
        b = [];
        for cn in CON[:3]:
            v = pr_[cn]["M2:" + yn][nm]; b.append((v[0], v[1]))
        w = [1 / s ** 2 for _, s in b]; est = sum(wi * bi for wi, (bi, _) in zip(w, b)) / sum(w); se = math.sqrt(1 / sum(w))
        Q = sum(wi * (bi - est) ** 2 for wi, (bi, _) in zip(w, b))
        pooled[f"{yn}:{nm}"] = {"est": est, "se": se, "z": est / se, "Q_df2": Q, "per_model": [round(x[0], 3) for x in b]}
out["pooled_M2_across_3_models"] = pooled
json.dump(out, open(os.path.join(HERE, "summary_numbers.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
