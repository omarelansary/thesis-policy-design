"""WS6 bill anatomy: adversarial splits (place_order by route, network switch, task moderators, missing cells). Run: python3 -I moderators.py (writes moderators.json)"""
import collections, math, statistics, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws6/bill-anatomy")
from common import *

tp, calls, feat = load()
SWITCH = "2026-12-18T08:41:00Z"
MAIN = [("deepseek", "pol", "a1"), ("gptoss", "pol", "a1"), ("glm", "pol", "a1"), ("deepseek", "pol_nocon", "a1"), ("deepseek", "pol", "pol_nocon")]


def S(m, A, B, keep=None):
    ts = [t for (mm, aa, t) in tp if mm == m and aa == A and (m, B, t) in tp and (keep is None or keep(tp[(m, A, t)], tp[(m, B, t)]))]
    if len(ts) < 3: return {"n": len(ts)}
    return summ(Contrast(tp, feat, m, A, B, keep=keep))


def summ(c):
    n = len(c.tasks)
    pa, pb = c.point()
    d = {"n": n, "scenarios": len(c.scen), "ratio": c.stat(lambda a, b: bill_vec(a) / bill_vec(b))}
    if n >= 8:
        for k in ["requests", "prompt", "cache", "output", "predictor_overhead"]:
            d["f_" + k] = round(math.exp(mult_parts(pa, pb)[k]), 3)
    sa = [t["success"] for t in c.tA]; sb = [t["success"] for t in c.tB]
    dd = lambda idx: sum(int(sa[j]) - int(sb[j]) for j in idx) / len(idx)
    d["acc_A"] = sum(sa) / n; d["acc_B"] = sum(sb) / n; d["acc_diff"] = c.task_stat(dd)
    d["requests_per_task_A"] = pa[FI["n"]] / n; d["requests_per_task_B"] = pb[FI["n"]] / n
    d["cached_share_A"] = pa[FI["cached"]] / (pa[FI["fresh"]] + pa[FI["cached"]]); d["cached_share_B"] = pb[FI["cached"]] / (pb[FI["fresh"]] + pb[FI["cached"]])
    return d


out = {}
for (m, A, B) in MAIN:
    key = f"{m}:{A}/{B}"
    out[key] = {}
    full = Contrast(tp, feat, m, A, B)
    out[key]["all"] = summ(full)
    # ---- place_order by route
    def po_any(ta, tb): return ta["place_order_calls"] > 0 or tb["place_order_calls"] > 0
    def po_flag(ta, tb): return ta["place_order"] or tb["place_order"]
    parts = {"attempted_by_either_arm_any_route": po_any, "not_attempted_by_either_arm": lambda ta, tb: not po_any(ta, tb),
             "frozen_E7_flag_direct_call_either_arm": po_flag, "frozen_E7_complement": lambda ta, tb: not po_flag(ta, tb),
             "attempted_by_both": lambda ta, tb: ta["place_order_calls"] > 0 and tb["place_order_calls"] > 0,
             "attempted_by_A_only": lambda ta, tb: ta["place_order_calls"] > 0 and tb["place_order_calls"] == 0,
             "attempted_by_B_only": lambda ta, tb: tb["place_order_calls"] > 0 and ta["place_order_calls"] == 0}
    out[key]["place_order"] = {k: S(m, A, B, keep=f) for k, f in parts.items()}
    # ---- network switch: pair is 'before' if both arms ended before the switch, 'after' if both started after, else straddle
    sw = {"before": lambda ta, tb: max(ta["last_ts"], tb["last_ts"]) < SWITCH, "after": lambda ta, tb: min(ta["first_ts"], tb["first_ts"]) >= SWITCH,
          "straddle": lambda ta, tb: not (max(ta["last_ts"], tb["last_ts"]) < SWITCH) and not (min(ta["first_ts"], tb["first_ts"]) >= SWITCH)}
    out[key]["switch"] = {k: S(m, A, B, keep=f) for k, f in sw.items()}
    # ---- moderators of the task
    mods = {}
    for nm, fn in (("gt_difficulty", lambda ta: ta["gt_difficulty"]), ("gt_num_apps", lambda ta: ta["gt_num_apps"]), ("variant", lambda ta: ta["variant"])):
        vals = sorted({fn(t) for t in c.tA} if False else {fn(tp[(m, A, t)]) for t in full.tasks}, key=lambda x: (x is None, x))
        mods[nm] = {str(v): S(m, A, B, keep=lambda ta, tb, fn=fn, v=v: fn(ta) == v) for v in vals}
    ncalls = sorted(tp[(m, A, t)]["gt_num_api_calls"] or 0 for t in full.tasks)
    q1, q2 = ncalls[len(ncalls) // 3], ncalls[2 * len(ncalls) // 3]
    mods["gt_num_api_calls_tertile"] = {f"<={q1}": S(m, A, B, keep=lambda ta, tb: (ta["gt_num_api_calls"] or 0) <= q1),
                                        f"{q1+1}-{q2}": S(m, A, B, keep=lambda ta, tb: q1 < (ta["gt_num_api_calls"] or 0) <= q2),
                                        f">{q2}": S(m, A, B, keep=lambda ta, tb: (ta["gt_num_api_calls"] or 0) > q2)}
    out[key]["moderators"] = mods
    # ---- stratify on the comparator's own request count (outcome of B; regression to the mean applies): terciles of B requests
    nb = sorted(tb["n_ok"] for tb in full.tB)
    t1, t2 = nb[len(nb) // 3], nb[2 * len(nb) // 3]
    out[key]["by_B_requests_tertile"] = {f"<={t1}": S(m, A, B, keep=lambda ta, tb: tb["n_ok"] <= t1),
                                         f"{t1+1}-{t2}": S(m, A, B, keep=lambda ta, tb: t1 < tb["n_ok"] <= t2),
                                         f">{t2}": S(m, A, B, keep=lambda ta, tb: tb["n_ok"] > t2)}
    # ---- stratify on the SHARED difficulty proxy: gt_num_solution_code_lines (independent of arms)
    sl = sorted(tp[(m, A, t)]["gt_num_solution_code_lines"] or 0 for t in full.tasks)
    s1, s2 = sl[len(sl) // 3], sl[2 * len(sl) // 3]
    out[key]["by_solution_lines_tertile"] = {f"<={s1}": S(m, A, B, keep=lambda ta, tb: (ta["gt_num_solution_code_lines"] or 0) <= s1),
                                             f"{s1+1}-{s2}": S(m, A, B, keep=lambda ta, tb: s1 < (ta["gt_num_solution_code_lines"] or 0) <= s2),
                                             f">{s2}": S(m, A, B, keep=lambda ta, tb: (ta["gt_num_solution_code_lines"] or 0) > s2)}
    print(key, flush=True)

# ---- place_order route table: attempts by arm under both definitions
tab = {}
for m in ("deepseek", "gptoss", "glm"):
    for a in ("a1", "pol", "pol_nocon", "pol_noexp", "pol_forcectl"):
        ts = [t for (mm, aa, _), t in tp.items() if mm == m and aa == a]
        if ts:
            tab[f"{m}:{a}"] = {"n": len(ts), "flag_direct_name": sum(t["place_order"] for t in ts), "calls_any_route": sum(t["place_order_calls"] > 0 for t in ts),
                               "calls_via_tools__call_only": sum(t["place_order_calls"] > 0 and not t["place_order"] for t in ts),
                               "mean_place_order_calls": sum(t["place_order_calls"] for t in ts) / len(ts), "mean_place_order_errors": sum(t["place_order_errors"] for t in ts) / len(ts)}
out["place_order_route_table"] = tab

# ---- missing cells: are the tasks that are missing from one arm unusually costly in the other?
miss = {}
for m in ("deepseek",):
    for A in ("pol", "pol_nocon", "a1"):
        have = {t for (mm, aa, t) in tp if mm == m and aa == A}
        for B in ("a1", "pol", "pol_nocon"):
            if A == B: continue
            allt = {t for (mm, aa, t) in tp if mm == m and aa in ("a1", "pol", "pol_nocon")}
            ms = sorted(t for t in allt if t not in have and (m, B, t) in tp)
            if ms:
                mb = [bill_vec(feat[(m, B, t)]) for t in ms]
                allb = [bill_vec(feat[(m, B, t)]) for (mm, aa, t) in tp if mm == m and aa == B]
                miss[f"{A}_missing_{B}_bill"] = {"tasks": ms, "bill_in_other_arm": mb, "other_arm_mean_bill_all": sum(allb) / len(allb), "other_arm_median_bill_all": statistics.median(allb)}
out["missing_cells"] = miss
dump("moderators.json", out)
print("done")
