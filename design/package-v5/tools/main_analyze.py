"""Main study analysis (AUTH-040; design/package-v5/inputs/main/MAIN-STUDY-PROTOCOL.md, "Analysis plan"). Counts and ratios only (task text stays local).
Run: python3 -I design/package-v5/tools/main_analyze.py   -> design/package-v5/inputs/main/main-results.json
Per model (never pooled across models): arms A1, PS, CA; passes 1 and 2 and pooled. Primary: bill ratio of totals PS/A1 and CA/A1 with a bootstrap over scenarios.
Secondary: success counts, paired outcomes against A1, flips between passes, cost per passed task, requests per task, repricing sweep, cold-first-request bound.
Sensitivities: excluding capped tasks (task_cap, step_cap), the 42 tasks outside the pilot, each pass alone. Tasks cut by a harness stop or crash (exception not None/TaskCap) are dropped with their rows.
"""
import collections
import glob
import json
import os
import sys
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "bill_analysis"))
import accounting as A  # noqa: E402
import estimators as E  # noqa: E402

PILOT = "design/package-v5/inputs/pilot"
MAIN = "design/package-v5/inputs/main"
RUNS = f"{PILOT}/local/runs"
PRICES = {"mm": A.PriceTable("MiniMax-M3", 0.24, 0.048, 0.96), "glm": A.PriceTable("GLM-5.3", 0.70, 0.13, 2.20)}
ALL = json.load(open(f"{MAIN}/MAIN-TASKS.json"))["tasks"]
PILOT_TASKS = set(json.load(open(f"{PILOT}/PILOT-TASKS.json"))["tasks"])
ARMS = ("a1", "ps", "ca")
R_SWEEP = (0.025, 0.05, 0.1, 0.2, 0.5, 1.0)


def collect(model, arm, pas):
    rows, per, success = [], {}, {}
    for d in sorted(glob.glob(f"{RUNS}/m{pas}-{model}-{arm}-c*")):
        if not (os.path.exists(f"{d}/stats.json") and os.path.exists(f"{d}/evaluation.json")):
            continue
        st = json.load(open(f"{d}/stats.json"))["tasks"]
        drop = {t for t, r in st.items() if r.get("exception") not in (None, "TaskCap")}
        rows += [dict(r, run=os.path.basename(d)) for r in map(json.loads, open(f"{d}/trace/calls.jsonl")) if r.get("task") not in drop]
        ev = json.load(open(f"{d}/evaluation.json"))["individual"]
        for t, rec in st.items():
            if t not in drop:
                per[t] = rec
                success[t] = bool(ev.get(t, {}).get("success"))
    return rows, per, success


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


def scen(t):
    return t.split("_")[0]


def ratio(num, den, tasks):
    if not tasks:
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = E.ratio_of_totals(num, den, tasks)
        ci = E.bill_ratio_ci(num, den, tasks=tasks, B=2000, seed=0, min_B=1000)
    return dict(point=round(r, 3), low=round(ci.low, 3), high=round(ci.high, 3), clusters=ci.n_clusters, tasks=len(tasks))


def per_success(bill, succ, tasks):
    s = sum(succ[t] for t in tasks)
    return None if s == 0 else round(sum(bill[t] for t in tasks) / s, 4)


res = {"model_note": "per model; never pooled across models"}
for model in ("mm", "glm"):
    P = PRICES[model]
    D = {}                                                  # (arm, pass) -> (rows, per, success, bills)
    for arm in ARMS:
        for pas in (1, 2):
            rows, per, succ = collect(model, arm, pas)
            if per:
                D[(arm, pas)] = (rows, per, succ, bills(rows, P))
    out = {"cells": {}, "comparisons": {}}
    for (arm, pas), (rows, per, succ, b) in sorted(D.items()):
        ok = [r for r in rows if r.get("status") == "ok"]
        pr, ca = sum(r["prompt"] for r in ok), sum(r["cached"] for r in ok)
        reqs = collections.Counter(r["task"] for r in rows)
        out["cells"][f"{arm}_pass{pas}"] = dict(tasks=len(per), passed=sum(succ.values()), spend=round(sum(b.values()), 3), requests_per_task=round(sum(reqs.values()) / max(len(reqs), 1), 2),
                                                 cached_share=round(ca / pr, 3) if pr else None, capped=sorted(t for t, p in per.items() if p.get("terminated") in ("task_cap", "step_cap")),
                                                 terminated=dict(collections.Counter(p.get("terminated") for p in per.values())), http_errors=sum(1 for r in rows if r.get("status") == "error"),
                                                 cost_per_passed_task=per_success(b, succ, list(per)))
    for arm in ("ps", "ca"):
        blk = {}
        for label, passes in (("pass1", (1,)), ("pass2", (2,)), ("pooled", (1, 2))):
            if not all((arm, p) in D and ("a1", p) in D for p in passes):
                continue
            tasks = sorted(set.intersection(*[set(D[(arm, p)][1]) & set(D[("a1", p)][1]) for p in passes]))
            num = {t: sum(D[(arm, p)][3].get(t, 0.0) for p in passes) for t in tasks}
            den = {t: sum(D[("a1", p)][3].get(t, 0.0) for p in passes) for t in tasks}
            sa = {t: sum(D[(arm, p)][2][t] for p in passes) for t in tasks}          # successes over the passes
            sb = {t: sum(D[("a1", p)][2][t] for p in passes) for t in tasks}
            capped = {t for p in passes for X in (arm, "a1") for t, rec in D[(X, p)][1].items() if rec.get("terminated") in ("task_cap", "step_cap")}
            fresh = [t for t in tasks if t not in PILOT_TASKS]
            ex = [t for t in tasks if t not in capped]
            cell = dict(tasks=len(tasks), ratio_to_a1=ratio(num, den, tasks), successes_arm=sum(sa.values()), successes_a1=sum(sb.values()), runs=len(passes),
                        both_always_pass=sum(sa[t] == len(passes) and sb[t] == len(passes) for t in tasks), arm_better=sum(sa[t] > sb[t] for t in tasks), a1_better=sum(sb[t] > sa[t] for t in tasks),
                        cost_per_passed_task=dict(arm=per_success(num, sa, tasks), a1=per_success(den, sb, tasks)),
                        ratio_excluding_capped=dict(excluded=sorted(capped & set(tasks)), **(ratio(num, den, ex) or {})) if capped & set(tasks) else None,
                        ratio_fresh_tasks_only=ratio(num, den, fresh))
            rows_a = [x for p in passes for x in D[(arm, p)][0] if x["task"] in set(tasks)]
            rows_b = [x for p in passes for x in D[("a1", p)][0] if x["task"] in set(tasks)]
            sw = A.reprice_sweep({"arm": rows_a, "a1": rows_b}, P)
            cell["repricing_sweep_ratio_to_a1"] = {str(r_): round(sw["arm"][r_] / sw["a1"][r_], 3) for r_ in sw["arm"]}
            cell["cold_first_request_ratio_to_a1"] = round(sum(cold_bills(rows_a, P).values()) / sum(cold_bills(rows_b, P).values()), 3)
            blk[label] = cell
        if blk:
            out["comparisons"][f"{arm}_vs_a1"] = blk
    for arm in ARMS:
        if (arm, 1) in D and (arm, 2) in D:
            both = sorted(set(D[(arm, 1)][2]) & set(D[(arm, 2)][2]))
            out["comparisons"][f"{arm}_pass_to_pass"] = dict(tasks=len(both), success_flips=sum(D[(arm, 1)][2][t] != D[(arm, 2)][2][t] for t in both),
                                                             bill_ratio_pass2_over_pass1=round(sum(D[(arm, 2)][3][t] for t in both) / sum(D[(arm, 1)][3][t] for t in both), 3) if both else None)
    res[model] = out
json.dump(res, open(f"{MAIN}/main-results.json", "w"), indent=1)
print(json.dumps(res, indent=1))
