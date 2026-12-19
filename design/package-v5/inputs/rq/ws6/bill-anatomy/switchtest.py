"""WS6: is the pol/a1 bill ratio different before and after the 2026-12-18 08:41Z network switch? Scenario-clustered bootstrap of log(R_after) - log(R_before). Run: python3 -I switchtest.py"""
import math, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws6/bill-anatomy")
from common import *
tp, calls, feat = load()
SW = "2026-12-18T08:41:00Z"
res = {}
for (m, A, B) in [("deepseek", "pol", "a1"), ("deepseek", "pol_nocon", "a1"), ("deepseek", "pol", "pol_nocon"), ("gptoss", "pol", "a1")]:
    c = Contrast(tp, feat, m, A, B)
    a, b = c.bills()
    before = {j for j in range(len(c.tasks)) if max(c.tA[j]["last_ts"], c.tB[j]["last_ts"]) < SW}
    after = {j for j in range(len(c.tasks)) if min(c.tA[j]["first_ts"], c.tB[j]["first_ts"]) >= SW}
    def lr(idx, S):
        s = [j for j in idx if j in S]
        return math.log(sum(a[j] for j in s) / sum(b[j] for j in s))
    diff = lambda idx: lr(idx, after) - lr(idx, before)
    e, lo, hi = c.task_stat(diff)
    # share of scenarios whose tasks are split across periods
    res[f"{m}:{A}/{B}"] = {"n_before": len(before), "n_after": len(after), "log_ratio_after_minus_before": [e, lo, hi], "ratio_of_ratios": [math.exp(e), math.exp(lo), math.exp(hi)],
                           "ratio_before": sum(a[j] for j in before) / sum(b[j] for j in before), "ratio_after": sum(a[j] for j in after) / sum(b[j] for j in after) if after else None}
    print(m, A, B, res[f"{m}:{A}/{B}"], flush=True)
dump("switchtest.json", res)
