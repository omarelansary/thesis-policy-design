"""DeepSeek study analysis (AUTH-044; design/package-v5/inputs/deepseek/DEEPSEEK-STUDY-PROTOCOL.md, "Analysis"): a copy of main_analyze.py for the ScaDS route. Bills are in REFERENCE UNITS at 0.2/0.02/0.6 per million tokens (an assumption, not a price); no dollar figure.
Main study text follows (design/package-v5/inputs/main/MAIN-STUDY-PROTOCOL.md, "Analysis plan" and the amendments of 2026-11-16).
Counts and ratios only (task text stays local). Run: python3 -I design/package-v5/tools/deepseek_analyze.py  ->  design/package-v5/inputs/deepseek/deepseek-results.json
(a second view: DS_LIST_PRICE=0.18,0.0036,0.72 python3 -I ... -> deepseek-results-listprice.json, AUTH-045)
Per model (never pooled across models): arms A1, PS, CA (two passes) and K0 (pass 1 only). Tasks cut by a harness stop or crash (exception not None/TaskCap) are dropped with their rows (their reruns replace them).
Primary: bill ratio of totals PS/A1 and CA/A1, bootstrap over scenarios (19 clusters), for the two CO-PRIMARY estimates: all 57 tasks and the 42 tasks outside the pilot.
Additions fixed in the plan before pass-2 data existed (CANONICAL-PLAN.md section 4): (a) metric B, (b) pilot 15 versus other 42, (c) by number of tools needed and by app, (d) cost per passed task,
(e) repricing sweep and cold-first-request bound pooled over passes per model, (f) reliability flag and coverage note, (g) missing tasks and evaluation errors per cell.
Definitions of the protocol: S = |pass-2 total bill / pass-1 total bill - 1| per arm and model; F = tasks whose pass/fail differs between the passes; a bill ratio R is distinguishable only if |R - 1| > max(S_X, S_A1) and its
scenario-bootstrap interval excludes 1; a success difference in one pass is distinguishable only if it exceeds max(F_X, F_A1)."""
import collections
import glob
import json
import math
import os
import statistics
import sys
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "bill_analysis"))
import accounting as A  # noqa: E402
import estimators as E  # noqa: E402

PILOT = "design/package-v5/inputs/pilot"
MAIN = "design/package-v5/inputs/main"
RUNS = f"{PILOT}/local/runs-scads"
OUT = "design/package-v5/inputs/deepseek"
_LP = os.environ.get("DS_LIST_PRICE")        # AUTH-045: "fresh,cached,output" per million tokens, a market list price of the same model (OpenRouter, GMICloud), NOT what ScaDS charges; the output file then gets the suffix -listprice
if _LP:
    _f, _c, _o = (float(x) for x in _LP.split(","))
    PRICES = {"ds": A.PriceTable("DeepSeek-V4.1-Flash at a list price (dollars; a market reference, not ScaDS's charge)", _f, _c, _o)}
else:
    PRICES = {"ds": A.PriceTable("DeepSeek-V4.1-Flash (reference units, not a price)", 0.2, 0.02, 0.6)}
ALL = json.load(open(f"{MAIN}/MAIN-TASKS.json"))["tasks"]
PILOT15 = set(json.load(open(f"{PILOT}/PILOT-TASKS.json"))["tasks"])
OTHER42 = [t for t in ALL if t not in PILOT15]
ARMS = ("a1", "ps", "ca")


def collect(model, arm, pas):
    rows, per, success, evalerr, unscored = [], {}, {}, [], []
    for d in sorted(glob.glob(f"{RUNS}/d{pas}-ds-{arm}-c*")):
        if not (os.path.exists(f"{d}/stats.json") and os.path.exists(f"{d}/evaluation.json")):
            continue
        st = json.load(open(f"{d}/stats.json"))["tasks"]
        drop = {t for t, r in st.items() if r.get("exception") not in (None, "TaskCap")}
        rows += [dict(r, run=os.path.basename(d)) for r in map(json.loads, open(f"{d}/trace/calls.jsonl")) if r.get("task") not in drop]
        evj = json.load(open(f"{d}/evaluation.json"))
        evalerr += [f"{os.path.basename(d)}:{t}" for t in evj.get("per_task_errors", {}) if t in st and t not in drop]   # an evaluator error on a task that is counted (none expected)
        unscored += [f"{os.path.basename(d)}:{t}" for t in st if t not in drop and t not in evj["individual"]]
        for t, rec in st.items():
            if t not in drop:
                per[t] = rec
                success[t] = bool(evj["individual"].get(t, {}).get("success"))
    return rows, per, success, evalerr + ["UNSCORED " + u for u in unscored]


def bills(rows, P):
    b = {}
    for run in {r["run"] for r in rows}:
        for t, v in A.bill_by_task([r for r in rows if r["run"] == run], P).items():
            b[t] = b.get(t, 0.0) + v
    return b


def cold_bills(rows, P):
    out = {}
    for run in {r["run"] for r in rows}:
        for t, v in A.bill_by_task(A.cold_first_request([r for r in rows if r["run"] == run]), P).items():
            out[t] = out.get(t, 0.0) + v
    return out


def ratio(num, den, tasks):
    if not tasks:
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = E.ratio_of_totals(num, den, tasks)
        n_clusters = len({t.split("_")[0] for t in tasks})
        if n_clusters < 2:                                       # an interval needs at least 2 scenarios: point estimate only, said so
            return dict(point=round(r, 4), low=None, high=None, clusters=n_clusters, tasks=len(tasks), reliable=False, note="fewer than 2 scenarios: no interval")
        ci = E.bill_ratio_ci(num, den, tasks=tasks, B=2000, seed=0, min_B=1000)
    return dict(point=round(r, 4), low=round(ci.low, 4), high=round(ci.high, 4), clusters=ci.n_clusters, tasks=len(tasks), reliable=bool(ci.reliable))


def metric_b(num, den, tasks):
    rs = [num[t] / den[t] for t in tasks if den.get(t, 0) > 0 and num.get(t, 0) > 0]
    if not rs:
        return None
    return dict(mean=round(statistics.mean(rs), 4), median=round(statistics.median(rs), 4), geomean=round(math.exp(statistics.mean(math.log(x) for x in rs)), 4), tasks=len(rs))


def per_success(bill, succ, tasks):
    s = sum(succ[t] for t in tasks)
    return None if s == 0 else round(sum(bill[t] for t in tasks) / s, 4)


res = {"model_note": "per model; never pooled across models; K0 has one pass (pass 1)"}
for model in ("ds",):
    P = PRICES[model]
    D = {}                                                       # (arm, pass) -> (rows, per, success, bills, evalerr)
    for arm in ARMS + ("k0",):
        for pas in ((1, 2) if arm != "k0" else (1,)):
            rows, per, succ, ee = collect(model, arm, pas)
            if per:
                D[(arm, pas)] = (rows, per, succ, bills(rows, P), ee)
    attr = {}                                                    # task attributes from the records: tools needed, apps
    for (arm, pas), (_, per, _, _, _) in D.items():
        for t, p in per.items():
            attr.setdefault(t, p)
    need_n = {t: p.get("needed", 0) for t, p in attr.items()}
    apps = {t: sorted({n.split("__")[0] for n in p.get("needed_names", [])}) for t, p in attr.items()}
    out = {"cells": {}, "spread": {}, "comparisons": {}, "k0": {}}
    for (arm, pas), (rows, per, succ, b, ee) in sorted(D.items()):
        ok = [r for r in rows if r.get("status") == "ok"]
        pr, ca = sum(r["prompt"] for r in ok), sum(r["cached"] for r in ok)
        reqs = collections.Counter(r["task"] for r in rows)
        out["cells"][f"{arm}_pass{pas}"] = dict(
            tasks=len(per), coverage=f"{len(per)} of {len(ALL)}", missing_tasks=sorted(set(ALL) - set(per)), evaluation_errors=ee, passed=sum(succ.values()), spend=round(sum(b.values()), 3),
            requests_per_task=round(sum(reqs.values()) / max(len(reqs), 1), 2),
            output_tokens=sum(r["completion"] for r in ok), output_share_of_bill=round(sum(r["completion"] for r in ok) * P.output / 1e6 / max(sum(b.values()), 1e-12), 4), cached_share=round(ca / pr, 3) if pr else None,
            capped=sorted(t for t, p in per.items() if p.get("terminated") in ("task_cap", "step_cap")),
            capped_bill_share=round(sum(b[t] for t, p in per.items() if p.get("terminated") in ("task_cap", "step_cap") and t in b) / max(sum(b.values()), 1e-12), 3),
            capped_long_reply_tasks=sorted(t for t, p in per.items() if p.get("terminated") in ("task_cap", "step_cap") and sum(1 for r in rows if r.get("task") == t and r.get("completion") == 16384) >= 3), terminated=dict(collections.Counter(p.get("terminated") for p in per.values())),
            http_errors=sum(1 for r in rows if r.get("status") == "error"), cost_per_passed_task=per_success(b, succ, list(per)),
            passed_pilot15=sum(succ[t] for t in per if t in PILOT15), passed_other42=sum(succ[t] for t in per if t not in PILOT15))
    for arm in ARMS:                                              # spread S and flips F
        if (arm, 1) in D and (arm, 2) in D:
            both = sorted(set(D[(arm, 1)][2]) & set(D[(arm, 2)][2]))
            S = abs(sum(D[(arm, 2)][3][t] for t in both) / sum(D[(arm, 1)][3][t] for t in both) - 1)
            F = sum(D[(arm, 1)][2][t] != D[(arm, 2)][2][t] for t in both)
            out["spread"][arm] = dict(tasks=len(both), S=round(S, 4), F=F, bill_ratio_pass2_over_pass1=round(S + 1 if sum(D[(arm, 2)][3][t] for t in both) >= sum(D[(arm, 1)][3][t] for t in both) else 1 - S, 3))
    for arm in ("ps", "ca"):
        blk = {}
        for label, passes in (("pass1", (1,)), ("pass2", (2,)), ("pooled", (1, 2))):
            if not all((arm, p) in D and ("a1", p) in D for p in passes):
                continue
            tasks = sorted(set.intersection(*[set(D[(arm, p)][1]) & set(D[("a1", p)][1]) for p in passes]))
            num = {t: sum(D[(arm, p)][3].get(t, 0.0) for p in passes) for t in tasks}
            den = {t: sum(D[("a1", p)][3].get(t, 0.0) for p in passes) for t in tasks}
            sa = {t: sum(D[(arm, p)][2][t] for p in passes) for t in tasks}
            sb = {t: sum(D[("a1", p)][2][t] for p in passes) for t in tasks}
            capped = {t for p in passes for X in (arm, "a1") for t, rec in D[(X, p)][1].items() if rec.get("terminated") in ("task_cap", "step_cap")}
            t42 = [t for t in tasks if t not in PILOT15]
            t15 = [t for t in tasks if t in PILOT15]
            r57, r42, r15 = ratio(num, den, tasks), ratio(num, den, t42), ratio(num, den, t15)
            cell = dict(coverage=f"{len(tasks)} of {len(ALL)}", runs=len(passes), ratio_to_a1_all57=r57, ratio_to_a1_other42=r42, ratio_to_a1_pilot15_exploratory=r15,
                        metric_B_all57=metric_b(num, den, tasks), metric_B_other42=metric_b(num, den, t42),
                        successes=dict(arm=sum(sa.values()), a1=sum(sb.values()), of=len(tasks) * len(passes), arm_pilot15=sum(sa[t] for t in t15), a1_pilot15=sum(sb[t] for t in t15),
                                       arm_other42=sum(sa[t] for t in t42), a1_other42=sum(sb[t] for t in t42)),
                        cost_per_passed_task=dict(arm=per_success(num, sa, tasks), a1=per_success(den, sb, tasks)),
                        arm_better_tasks=sum(sa[t] > sb[t] for t in tasks), a1_better_tasks=sum(sb[t] > sa[t] for t in tasks),
                        ratio_excluding_capped=dict(excluded=sorted(capped & set(tasks)), **(ratio(num, den, [t for t in tasks if t not in capped]) or {})) if capped & set(tasks) else None)
            by_need = {}
            for lab, lo, hi in (("2_to_3_tools", 2, 3), ("4_to_6_tools", 4, 6)):
                sel = [t for t in tasks if lo <= need_n.get(t, 0) <= hi]
                by_need[lab] = ratio(num, den, sel)
            cell["by_tools_needed"] = by_need
            by_app = {}
            for app in sorted({a for t in tasks for a in apps.get(t, [])} - {"supervisor"}):
                sel = [t for t in tasks if app in apps.get(t, [])]
                if len(sel) >= 3:
                    by_app[app] = ratio(num, den, sel)
            cell["by_app"] = by_app
            rows_a = [x for p in passes for x in D[(arm, p)][0] if x["task"] in set(tasks)]
            rows_b = [x for p in passes for x in D[("a1", p)][0] if x["task"] in set(tasks)]
            sw = A.reprice_sweep({"arm": rows_a, "a1": rows_b}, P)
            cell["repricing_sweep_ratio_to_a1"] = {str(r_): round(sw["arm"][r_] / sw["a1"][r_], 4) for r_ in sw["arm"]}
            cell["cold_first_request_ratio_to_a1"] = round(sum(cold_bills(rows_a, P).values()) / sum(cold_bills(rows_b, P).values()), 4)
            if label == "pooled" and out["spread"].get(arm) and out["spread"].get("a1"):
                Sx, Sa, Fx, Fa = out["spread"][arm]["S"], out["spread"]["a1"]["S"], out["spread"][arm]["F"], out["spread"]["a1"]["F"]
                excl1 = lambda r_: r_ is not None and not (r_["low"] <= 1 <= r_["high"])
                dist57 = abs(r57["point"] - 1) > max(Sx, Sa) and excl1(r57)
                same_side = (r57["point"] - 1) * (r42["point"] - 1) > 0 if r42 else None
                per_pass_diff = [abs(sum(D[(arm, p)][2].values()) - sum(D[("a1", p)][2].values())) for p in (1, 2)]
                cell["rule_of_the_protocol"] = dict(S_arm=Sx, S_a1=Sa, F_arm=Fx, F_a1=Fa, bill_ratio_distinguishable_57=bool(dist57), both_estimates_same_side_of_1=bool(same_side),
                                                    stated_as_different=bool(dist57 and same_side), success_difference_per_pass=per_pass_diff, success_difference_distinguishable=[d > max(Fx, Fa) for d in per_pass_diff])
            blk[label] = cell
        out["comparisons"][f"{arm}_vs_a1"] = blk
    if ("k0", 1) in D:                                             # K0 (pass 1 only) against each arm's pass 1 on the same tasks
        for arm in ARMS:
            if (arm, 1) not in D:
                continue
            tasks = sorted(set(D[(arm, 1)][1]) & set(D[("k0", 1)][1]))
            num = {t: D[(arm, 1)][3].get(t, 0.0) for t in tasks}
            den = {t: D[("k0", 1)][3].get(t, 0.0) for t in tasks}
            t42 = [t for t in tasks if t not in PILOT15]
            rows_x = [x for x in D[(arm, 1)][0] if x["task"] in set(tasks)]
            rows_k = [x for x in D[("k0", 1)][0] if x["task"] in set(tasks)]
            swk = A.reprice_sweep({"arm": rows_x, "k0": rows_k}, P)
            sweep_k0 = {str(r_): round(swk["arm"][r_] / swk["k0"][r_], 4) for r_ in swk["arm"]}
            cold_k0 = round(sum(cold_bills(rows_x, P).values()) / sum(cold_bills(rows_k, P).values()), 4)
            out["k0"][f"{arm}_over_k0_pass1"] = dict(repricing_sweep_ratio_to_k0=sweep_k0, cold_first_request_ratio_to_k0=cold_k0, coverage=f"{len(tasks)} of {len(ALL)}", all57=ratio(num, den, tasks), other42=ratio(num, den, t42), metric_B_all57=metric_b(num, den, tasks),
                                                     successes=dict(arm=sum(D[(arm, 1)][2][t] for t in tasks), k0=sum(D[("k0", 1)][2][t] for t in tasks), of=len(tasks)))
    res[model] = out
_rows = [json.loads(l) for d in glob.glob(f"{RUNS}/d[12]-ds-*") for l in open(f"{d}/trace/calls.jsonl")]       # every request row of the study, incl. rerun attempts
_pilot = sum(1 for d in glob.glob(f"{RUNS}/dsp-*") for _ in open(f"{d}/trace/calls.jsonl"))
_led = sum(1 for l in open(f"{PILOT}/local/ledger-scads.jsonl") if json.loads(l).get("kind") == "done")
res["ds"]["totals"] = dict(study_request_rows=len(_rows), study_ok=sum(r["status"] == "ok" for r in _rows), study_failed_calls=sum(r["status"] == "error" for r in _rows), pilot_rows=_pilot, ledger_done_lines=_led, ledger_equals_study_plus_pilot=(_led == len(_rows) + _pilot))
n_int = n_rel = 0
def _walk(o):
    global n_int, n_rel
    if isinstance(o, dict):
        if "reliable" in o:
            n_int += 1; n_rel += bool(o["reliable"])
        for v in o.values():
            _walk(v)
_walk(res["ds"])
res["ds"]["totals"].update(intervals=n_int, intervals_flagged_reliable=n_rel)
_name = "deepseek-results-listprice.json" if _LP else "deepseek-results.json"
json.dump(res, open(f"{OUT}/{_name}", "w"), indent=1)
print("written", f"{OUT}/{_name}")
