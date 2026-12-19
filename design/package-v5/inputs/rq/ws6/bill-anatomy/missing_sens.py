"""Sensitivity of the DeepSeek pol/a1 ratio to the cells missing under the driver rule: add the missing pol cells at x times the a1 bill of the same task. Run: python3 -I missing_sens.py"""
import sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws6/bill-anatomy")
from common import *
tp, calls, feat = load()
m = "deepseek"
res = {}
for A, B in (("pol", "a1"), ("pol_nocon", "a1")):
    c = Contrast(tp, feat, m, A, B)
    a, b = c.bills()
    SA, SB = sum(a), sum(b)
    tasksB = {t for (mm, aa, t) in tp if mm == m and aa == B}; tasksA = {t for (mm, aa, t) in tp if mm == m and aa == A}
    missA = sorted(tasksB - tasksA); missB = sorted(tasksA - tasksB)
    bm = sum(bill_vec(feat[(m, B, t)]) for t in missA); am = sum(bill_vec(feat[(m, A, t)]) for t in missB)
    rows = {}
    for x in (0.5, 0.75, 1.0, 1.25, 1.5, 2.0):
        rows[str(x)] = (SA + x * bm + am) / (SB + bm + am / x if False else SB + bm + x * 0 + am * 1.0) if False else (SA + x * bm + am) / (SB + bm + am)
    # missing in B (a1) tasks: unknown a1 bill, assumed y times the pol bill
    rows2 = {str(y): (SA + am) / (SB + y * am) for y in (0.75, 1.0, 1.5, 2.0)}
    res[f"{A}/{B}"] = {"matched_ratio": SA / SB, "missing_in_A": missA, "a1_bill_of_those_tasks_sum": bm, "share_of_matched_B_total": bm / SB, "ratio_if_missing_A_cost_x_times_B(x)": rows, "missing_in_B": missB, "ratio_if_B_missing_cost_y_times_A(y)": rows2}
    print(A, B, res[f"{A}/{B}"])
dump("missing-sensitivity.json", res)
