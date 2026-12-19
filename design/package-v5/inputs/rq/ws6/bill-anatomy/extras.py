"""WS6 bill anatomy extras: where the saved requests come from (search turns), counterfactual arithmetic (predictor free, no predictor reasoning, warm first request),
gross savings versus gross losses. Run: python3 -I extras.py (writes extras.json). Counterfactuals are arithmetic on observed runs with behaviour held fixed: oracle-style bounds, not outcomes."""
import math, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws6/bill-anatomy")
from common import *

tp, calls, feat = load()
MAIN = [("deepseek", "pol", "a1"), ("gptoss", "pol", "a1"), ("glm", "pol", "a1"), ("deepseek", "pol_nocon", "a1"), ("deepseek", "pol", "pol_nocon")]
out = {}
for (m, A, B) in MAIN:
    c = Contrast(tp, feat, m, A, B)
    n = len(c.tasks)
    key = f"{m}:{A}/{B}"
    o = {}
    # ---- first agent request fresh tokens per task and arm
    def first_fresh(arm):
        r = []
        for t in c.tasks:
            mv = [q for q in calls[(m, arm, t)] if q["n_tools"] > 0]
            r.append(mv[0]["prompt"] - mv[0]["cached"])
        return r
    f1A, f1B = first_fresh(A), first_fresh(B)
    a, b = c.bills()
    pa_bill = [c.fA[j][FI["pfresh"]] + R_REF * c.fA[j][FI["pcached"]] + W_REF * c.fA[j][FI["pcomp"]] for j in range(n)]
    pb_bill = [c.fB[j][FI["pfresh"]] + R_REF * c.fB[j][FI["pcached"]] + W_REF * c.fB[j][FI["pcomp"]] for j in range(n)]
    pa_reas = [W_REF * c.fA[j][FI["preas"]] for j in range(n)]; pb_reas = [W_REF * c.fB[j][FI["preas"]] for j in range(n)]
    ros = lambda x, y: (lambda idx: sum(x[j] for j in idx) / sum(y[j] for j in idx))
    o["headline"] = c.task_stat(ros(a, b))
    o["cf_predictor_removed_from_A"] = c.task_stat(ros([a[j] - pa_bill[j] for j in range(n)], b))
    o["cf_predictor_removed_both"] = c.task_stat(ros([a[j] - pa_bill[j] for j in range(n)], [b[j] - pb_bill[j] for j in range(n)]))
    o["cf_predictor_without_reasoning_tokens_A"] = c.task_stat(ros([a[j] - pa_reas[j] for j in range(n)], b))
    o["cf_first_agent_request_A_fully_cached"] = c.task_stat(ros([a[j] - (1 - R_REF) * f1A[j] for j in range(n)], b))
    o["cf_first_agent_request_both_fully_cached"] = c.task_stat(ros([a[j] - (1 - R_REF) * f1A[j] for j in range(n)], [b[j] - (1 - R_REF) * f1B[j] for j in range(n)]))
    o["cf_all_three_A_side"] = c.task_stat(ros([a[j] - pa_bill[j] - (1 - R_REF) * f1A[j] for j in range(n)], b))
    o["fresh_first_request_tokens_per_task"] = {"A": sum(f1A) / n, "B": sum(f1B) / n}
    # ---- gross savings vs losses
    sv = lambda idx: sum(max(b[j] - a[j], 0) for j in idx) / sum(b[j] for j in idx)
    ls = lambda idx: sum(max(a[j] - b[j], 0) for j in idx) / sum(b[j] for j in idx)
    o["gross_saving_points_of_B"] = c.task_stat(sv); o["gross_loss_points_of_B"] = c.task_stat(ls)
    o["share_tasks_A_cheaper"] = c.task_stat(lambda idx: sum(1 for j in idx if a[j] < b[j]) / len(idx))
    o["share_tasks_A_more_than_10pct_cheaper"] = c.task_stat(lambda idx: sum(1 for j in idx if a[j] < 0.9 * b[j]) / len(idx))
    o["share_tasks_A_more_than_10pct_dearer"] = c.task_stat(lambda idx: sum(1 for j in idx if a[j] > 1.1 * b[j]) / len(idx))
    # ---- mechanism: requests saved vs search turns saved
    nA = [c.fA[j][FI["n"]] for j in range(n)]; nB = [c.fB[j][FI["n"]] for j in range(n)]
    sA = [c.tA[j]["searches"] or 0 for j in range(n)]; sB = [c.tB[j]["searches"] or 0 for j in range(n)]
    pn = [c.fA[j][FI["pn"]] - c.fB[j][FI["pn"]] for j in range(n)]
    o["mean_requests_saved_per_task"] = c.task_stat(lambda idx: sum(nB[j] - nA[j] for j in idx) / len(idx))
    o["mean_searches_saved_per_task"] = c.task_stat(lambda idx: sum(sB[j] - sA[j] for j in idx) / len(idx))
    o["mean_predictor_requests_added_per_task"] = sum(pn) / n

    def slope(idx):
        x = [sB[j] - sA[j] for j in idx]; y = [nB[j] - nA[j] for j in idx]
        mx = sum(x) / len(x); my = sum(y) / len(y)
        return sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / sum((xi - mx) ** 2 for xi in x)
    o["slope_requests_saved_on_searches_saved"] = c.task_stat(slope)
    # share of the request saving in tasks where B was capped / ended in policy stop in A
    tot = sum(nB[j] - nA[j] for j in range(n))
    capB = [j for j in range(n) if c.tB[j]["klass"] == "capped"]
    o["share_of_request_saving_from_tasks_where_B_capped"] = sum(nB[j] - nA[j] for j in capB) / tot if tot else None
    o["n_B_capped"] = len(capB)
    # request-saving among tasks neither arm ended abnormally
    nn = [j for j in range(n) if c.tA[j]["klass"] == "completed" and c.tB[j]["klass"] == "completed"]
    o["completed_both_n"] = len(nn)
    o["completed_both_mean_requests_A_B"] = [sum(nA[j] for j in nn) / len(nn), sum(nB[j] for j in nn) / len(nn)]
    o["completed_both_mean_searches_A_B"] = [sum(sA[j] for j in nn) / len(nn), sum(sB[j] for j in nn) / len(nn)]
    o["completed_both_request_ratio"] = c.task_stat(lambda idx: sum(nA[j] for j in idx) / sum(nB[j] for j in idx), subset=nn)
    out[key] = o
    print(key, flush=True)
dump("extras.json", out)
