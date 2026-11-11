"""Pilot analysis (AUTH-038): K0 against fixed-surface A1 on the pilot's 15 dev tasks, two models. Counts and ratios only (task text stays local).
Reads the git-excluded run folders under design/package-v5/inputs/pilot/local/runs (stage 1 `s1-*` and stage 2 `s2-*`; the failed routing attempt
`s1-mm-a1` has no model call and is ignored) and writes design/package-v5/inputs/pilot/pilot-results.json.
Run: python3 -I design/package-v5/tools/pilot_analyze.py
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
RUNS = f"{PILOT}/local/runs"
PRICES = {"mm": A.PriceTable("MiniMax-M3", 0.24, 0.048, 0.96), "glm": A.PriceTable("GLM-5.3", 0.70, 0.13, 2.20)}
TASKS = json.load(open(f"{PILOT}/PILOT-TASKS.json"))["tasks"]


def runs_of(model, arm):
    out = []
    for d in sorted(glob.glob(f"{RUNS}/s[123]-{model}-{arm}*")):
        if os.path.basename(d) == "s1-mm-a1":
            continue
        if os.path.exists(f"{d}/stats.json") and os.path.exists(f"{d}/evaluation.json"):
            out.append(d)
    return out


def collect(model, arm):
    rows, per, success, steps, term = [], {}, {}, {}, {}
    for d in runs_of(model, arm):
        tr = [json.loads(l) for l in open(f"{d}/trace/calls.jsonl")]
        st = json.load(open(f"{d}/stats.json"))["tasks"]
        aborted = {t for t, rec in st.items() if rec.get("exception") == "Stop"}     # a task cut by a harness stop is rerun (amendment 3): excluded here
        rows += [dict(r, run=os.path.basename(d)) for r in tr if r.get("task") not in aborted]
        ev = json.load(open(f"{d}/evaluation.json"))["individual"]
        for t, rec in st.items():
            if t in aborted:
                continue
            per[t] = rec
            success[t] = bool(ev.get(t, {}).get("success")) if t in ev else False
            steps[t] = rec.get("steps")
            term[t] = rec.get("terminated")
    return rows, per, success, steps, term


res = {"tasks_expected": len(TASKS), "models": {}}
for model in ("mm", "glm"):
    P = PRICES[model]
    data = {arm: collect(model, arm) for arm in ("k0", "a1")}
    m = {}
    bills = {}
    for arm, (rows, per, success, steps, term) in data.items():
        ok = [r for r in rows if r.get("status") == "ok"]
        b = {}
        for run in {r["run"] for r in rows}:
            for t, v in A.bill_by_task([r for r in rows if r["run"] == run], P).items():
                b[t] = b.get(t, 0.0) + v
        bills[arm] = b
        by_run_first = {}
        for r in ok:
            by_run_first.setdefault((r["run"], r["task"]), r)
        first_ids = {id(v) for v in by_run_first.values()}
        pr, ca = sum(r["prompt"] for r in ok), sum(r["cached"] for r in ok)
        pr1 = sum(r["prompt"] for r in ok if id(r) not in first_ids)
        ca1 = sum(r["cached"] for r in ok if id(r) not in first_ids)
        reqs = collections.Counter(r["task"] for r in rows)
        m[arm] = dict(
            tasks=len(per), passed=sum(success.values()), spend=round(sum(b.values()), 4), spend_billed=round(sum((r.get("cost") or 0) for r in ok), 4),
            requests=sum(reqs.values()), requests_per_task=round(sum(reqs.values()) / max(len(reqs), 1), 2),
            steps_median=sorted(v for v in steps.values() if v is not None)[len([v for v in steps.values() if v is not None]) // 2] if steps else None,
            cached_share=round(ca / pr, 3) if pr else None, cached_share_excl_first_request=round(ca1 / pr1, 3) if pr1 else None,
            reasoning_tokens_per_request=round(sum((r.get("reasoning_tokens") or 0) for r in ok) / max(len(ok), 1), 1),
            completion_tokens_per_request=round(sum(r["completion"] for r in ok) / max(len(ok), 1), 1),
            finish_reasons=dict(collections.Counter(r.get("finish_reason") for r in ok)), terminated=dict(collections.Counter(term.values())),
            capped_tasks=sorted(t for t, v in term.items() if v in ("task_cap", "step_cap")), n_tools=sorted({r.get("n_tools") for r in ok}),
            providers=sorted({r.get("provider") for r in ok}), http_errors=sum(1 for r in rows if r.get("status") == "error"))
        if arm == "a1":
            fr = [p for p in per.values() if p.get("surface")]
            calls = sum(p["all_calls"] for p in fr)
            m[arm]["surface"] = dict(
                searches=sum(p["searches"] for p in fr), tool_calls=calls,
                friction_calls=sum(p["friction_calls"] for p in fr), friction_share=round(sum(p["friction_calls"] for p in fr) / max(calls, 1), 3),
                tasks_with_friction=sum(1 for p in fr if p["friction_calls"] > 0),
                direct_attempts=sum(p["surface"]["direct_attempts"] for p in fr), unknown_calls=sum(p["surface"]["unknown_calls"] for p in fr),
                bad_args=sum(p["surface"]["bad_args"] for p in fr), executor_errors=sum(p["surface"]["executor_errors"] for p in fr),
                undiscovered_calls=sum(p["surface"]["undiscovered_calls"] for p in fr),
                needed=sum(p["recall"]["needed"] for p in fr), needed_shown=sum(p["recall"]["shown"] for p in fr),
                needed_called=sum(p["recall"]["called"] for p in fr), no_matches=sum(p["no_matches"] for p in fr))
        else:
            m[arm]["needed_called"] = sum(p.get("needed_called", 0) for p in per.values())
            m[arm]["needed"] = sum(p["needed"] for p in per.values())
        m[arm]["_success"] = success
    both = sorted(set(m["k0"]["_success"]) & set(m["a1"]["_success"]))
    sk, sa = m["k0"].pop("_success"), m["a1"].pop("_success")
    m["paired"] = dict(tasks=len(both), both_pass=sum(sk[t] and sa[t] for t in both), both_fail=sum((not sk[t]) and (not sa[t]) for t in both),
                       k0_only=sum(sk[t] and not sa[t] for t in both), a1_only=sum(sa[t] and not sk[t] for t in both))
    if both:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            ratio = E.ratio_of_totals(bills["a1"], bills["k0"], both)
            ci = E.bill_ratio_ci(bills["a1"], bills["k0"], tasks=both, B=2000, seed=0, min_B=1000)
            m["bill_ratio_a1_over_k0"] = dict(point=round(ratio, 3), low=round(ci.low, 3), high=round(ci.high, 3), clusters=ci.n_clusters, reliable=ci.reliable,
                                              geomean=round(E.geomean_ratio(bills["a1"], bills["k0"], both), 3))
        cold = {}
        for arm in ("k0", "a1"):
            rows = data[arm][0]
            cold[arm] = {}
            for run in {r["run"] for r in rows}:
                rr = A.cold_first_request([r for r in rows if r["run"] == run])
                for t, v in A.bill_by_task(rr, P).items():
                    cold[arm][t] = cold[arm].get(t, 0.0) + v
        m["bill_ratio_cold_first_request"] = round(E.ratio_of_totals(cold["a1"], cold["k0"], both), 3)
        sweep = A.reprice_sweep({arm: [r for r in data[arm][0] if r["task"] in set(both)] for arm in ("k0", "a1")}, P)   # paired tasks only
        m["bill_ratio_by_cache_read_ratio"] = {str(r): round(sweep["a1"][r] / sweep["k0"][r], 3) for r in sweep["a1"]}
    res["models"][model] = m
json.dump(res, open(f"{PILOT}/pilot-results.json", "w"), indent=1)
print(json.dumps(res, indent=1))
