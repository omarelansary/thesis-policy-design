"""Option A0 analysis (AUTH-072; design/package-v5/inputs/a0/A0-PROTOCOL.md, "Analysis"). Counts and ratios only (task text stays local).
Run: python3 -I design/package-v5/tools/a0_analyze.py             -> design/package-v5/inputs/a0/a0-results.json   (DS_LIST_PRICE=0.18,0.0036,0.72 gives the list-price view, suffix -listprice)
     python3 -I design/package-v5/tools/a0_analyze.py --selftest  -> reproduces the DeepSeek study's PS and CA against A1 with this script's setup and checks them against deepseek-results.json (no A0 data needed)
Reuses the audited generic comparison of `groupb_analyze.py` (ratio of totals over the tasks both designs have, scenario bootstrap, the two co-primary sets, metric B, price sweep, cold bound,
the protocol's rule S and F) with the route changed to ScaDS: designs A1, PS, CA (d<pass>-ds-<arm>-c*, two passes), K0 (d1-ds-k0-c*, one pass), H (h<pass>-ds-h-c*, two passes, the new arm), the A1 drift control
(hc-ds-a1-ctl, one pass, 10 tasks). Bills are in REFERENCE UNITS at 0.2/0.02/0.6 per million tokens (an assumption, not a price).
Added here (all fixed in the protocol before any request): (1) the paired success difference Delta (H minus the baseline) per task over the passes each design has, scenario-clustered bootstrap interval (2,000 resamples, seed 0),
read against the declared margin grid; (2) the bill status; (3) the 3 x 3 reading grid per margin; (4) the log ratio of requests per task; (5) model-visible information: prompt tokens per request and cached share;
(6) the analysis with and without capped tasks; (7) the drift control: A1 (this period) against the stored A1 on the same 10 tasks."""
import json
import math
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "bill_analysis"))
import accounting as A  # noqa: E402
import groupb_analyze as G  # noqa: E402

PILOT = "design/package-v5/inputs/pilot"
G.RUNS = f"{PILOT}/local/runs-scads"
G.OUT = "design/package-v5/inputs/a0"
G.PAT = {"a1": "d{p}-ds-a1-c*", "ps": "d{p}-ds-ps-c*", "ca": "d{p}-ds-ca-c*", "k0": "d{p}-ds-k0-c*", "h": "h{p}-ds-h-c*", "ctl": "hc-ds-a1-ctl*"}
G.PASSES = {"a1": (1, 2), "ps": (1, 2), "ca": (1, 2), "k0": (1,), "h": (1, 2), "ctl": (1,)}
G.LABEL = {"a1": "A1", "ps": "PS", "ca": "CA", "k0": "K0", "h": "H (staged stand-in S)", "ctl": "A1 control (this period)"}
_LP = os.environ.get("DS_LIST_PRICE")
if _LP:
    _f, _c, _o = (float(x) for x in _LP.split(","))
    G.PRICES = {"ds": A.PriceTable("DeepSeek-V4.1-Flash at a list price (dollars; a market reference, not ScaDS's charge)", _f, _c, _o)}
else:
    G.PRICES = {"ds": A.PriceTable("DeepSeek-V4.1-Flash (reference units, not a price)", 0.2, 0.02, 0.6)}
SUFFIX = "-listprice" if _LP else ""
MARGINS = (0.05, 0.075, 0.10, 0.15, 0.20)          # the declared grid (examples that size the options; no margin is chosen)
CTL = json.load(open("design/package-v5/inputs/a0/A0-CONTROL-TASKS.json"))["tasks"] if os.path.exists("design/package-v5/inputs/a0/A0-CONTROL-TASKS.json") else []


def scen(t):
    return t.split("_")[0]


def clustered_ci(values, B=2000, seed=0):
    """values: {task: x}. Mean and a scenario-clustered percentile bootstrap interval (2,000 resamples, seed 0)."""
    cl = {}
    for t, v in values.items():
        cl.setdefault(scen(t), []).append(v)
    keys = sorted(cl)
    if len(keys) < 2:
        return dict(point=round(statistics.mean(values.values()), 4), low=None, high=None, clusters=len(keys), tasks=len(values))
    rng = random.Random(seed)
    means = []
    for _ in range(B):
        s = [x for k in (rng.choice(keys) for _ in keys) for x in cl[k]]
        means.append(sum(s) / len(s))
    means.sort()
    lo, hi = means[int(0.025 * B)], means[int(0.975 * B) - 1]
    return dict(point=round(statistics.mean(values.values()), 4), low=round(lo, 4), high=round(hi, 4), clusters=len(keys), tasks=len(values))


def paired_delta(D, X, Y, px=None, py=None, drop=()):
    """Paired success difference X minus Y per task (mean over the passes each design has), over the tasks both have."""
    px = tuple(p for p in (px or G.PASSES[X]) if (X, p) in D)
    py = tuple(p for p in (py or G.PASSES[Y]) if (Y, p) in D)
    if not px or not py:
        return None
    tasks = sorted(set.intersection(*[set(D[(X, p)][1]) for p in px], *[set(D[(Y, p)][1]) for p in py]) - set(drop))
    if not tasks:
        return None
    m = lambda arm, ps, t: sum(D[(arm, p)][2].get(t, False) for p in ps) / len(ps)
    d = {t: m(X, px, t) - m(Y, py, t) for t in tasks}
    out = clustered_ci(d)
    out["discordant_tasks"] = sum(1 for v in d.values() if v != 0)
    return out


def reading(delta, ratio):
    """The 3 x 3 grid per margin: accuracy M (lower bound above -m), H (upper bound below -m), U; bill B- (upper bound below 1), B+ (lower bound above 1), Bu."""
    if not delta or delta.get("low") is None or not ratio or ratio.get("low") is None:
        return None
    bill = "B-" if ratio["high"] < 1 else "B+" if ratio["low"] > 1 else "Bu"
    return {str(m): dict(accuracy="M" if delta["low"] > -m else "H" if delta["high"] < -m else "U", bill=bill) for m in MARGINS}


def request_ratio(D, X, Y, px=None, py=None, only=None):
    """Mean over tasks of ln(requests per task X / requests per task Y), per-task means over the passes; scenario-clustered interval; also the ratio of totals."""
    px = tuple(p for p in (px or G.PASSES[X]) if (X, p) in D)
    py = tuple(p for p in (py or G.PASSES[Y]) if (Y, p) in D)
    if not px or not py:
        return None
    tasks = sorted(set.intersection(*[set(D[(X, p)][1]) for p in px], *[set(D[(Y, p)][1]) for p in py], *([set(only)] if only else [])))
    cnt = lambda arm, ps, t: sum(1 for p in ps for r in D[(arm, p)][0] if r["task"] == t and r.get("status") == "ok") / len(ps)      # bug fix of 2026-12-06: HTTP 429 retry rows (status error, unbilled) are not requests of the model
    lr = {t: math.log(cnt(X, px, t) / cnt(Y, py, t)) for t in tasks if cnt(X, px, t) > 0 and cnt(Y, py, t) > 0}
    tot = sum(cnt(X, px, t) for t in tasks) / max(sum(cnt(Y, py, t) for t in tasks), 1e-9)
    out = clustered_ci(lr) if lr else None
    if out:
        out = dict(out, geomean_ratio=round(math.exp(out["point"]), 4), ratio_of_totals=round(tot, 4))
        if out["low"] is not None:
            out["geomean_low"], out["geomean_high"] = round(math.exp(out["low"]), 4), round(math.exp(out["high"]), 4)
    return out


def info(D, arm, passes, tasks):
    """E5: model-visible information per request: prompt tokens (fresh + cached), cached share, requests with tools declared, mean tools declared (0 on a predictor call)."""
    rows = [r for p in passes if (arm, p) in D for r in D[(arm, p)][0] if r["task"] in tasks and r.get("status") == "ok"]
    if not rows:
        return None
    pr, ca = sum(r["prompt"] for r in rows), sum(r["cached"] for r in rows)
    return dict(requests=len(rows), prompt_tokens_per_request=round(pr / len(rows), 1), cached_share=round(ca / pr, 4) if pr else None, completion_tokens_per_request=round(sum(r.get("completion", 0) or 0 for r in rows) / len(rows), 1),
                mean_tools_declared_per_request=round(sum(r.get("n_tools") or 0 for r in rows) / len(rows), 2))


def ctl_bill_ratio(D, ctl, B=2000, seed=0):
    """Bug fix of 2026-12-06 (protocol amendment): the 10 control tasks come from 10 different scenarios, so the scenario bootstrap of the generic comparison refuses them (every task its own cluster).
    The tasks are independent scenarios: ratio of totals (control over the stored A1, mean of its two passes, same tasks) with a percentile bootstrap over TASKS (2,000 resamples, seed 0); success counts and requests are reported elsewhere."""
    num = {t: D[("ctl", 1)][3].get(t, 0.0) for t in ctl}
    den = {t: sum(D[("a1", p)][3].get(t, 0.0) for p in (1, 2)) / 2 for t in ctl}
    tot = lambda ts: sum(num[t] for t in ts) / sum(den[t] for t in ts)
    rng = random.Random(seed)
    xs = sorted(tot([rng.choice(ctl) for _ in ctl]) for _ in range(B))
    return dict(tasks=len(ctl), point=round(tot(ctl), 4), low=round(xs[int(0.025 * B)], 4), high=round(xs[int(0.975 * B) - 1], 4), bootstrap="over tasks (independent scenarios)")


def block(D, P, sp, X, Y, px=None, py=None):
    cmp = G.compare(D, P, X, Y, px, py)
    if not cmp:
        return None
    tasks_set = None
    out = dict(compare=cmp, rule=G.rule(cmp, sp, X, Y))
    tl = set(cmp["coverage"] and sorted(set.intersection(*[set(D[(X, q)][1]) for q in (px or G.PASSES[X]) if (X, q) in D], *[set(D[(Y, q)][1]) for q in (py or G.PASSES[Y]) if (Y, q) in D])))
    nx = len([q for q in (px or G.PASSES[X]) if (X, q) in D]); ny = len([q for q in (py or G.PASSES[Y]) if (Y, q) in D])
    okcount = lambda arm, ps_, n_: round(sum(1 for q in ps_ if (arm, q) in D for r in D[(arm, q)][0] if r["task"] in tl and r.get("status") == "ok") / (n_ * len(tl)), 2)
    cmp["requests_per_task_on_these_tasks_ok_only"] = dict(x=okcount(X, px or G.PASSES[X], nx), y=okcount(Y, py or G.PASSES[Y], ny), note="successful requests only; HTTP 429 retry rows excluded (the generic `requests_per_task_on_these_tasks` counts them)")
    out["delta_success_all"] = paired_delta(D, X, Y, px, py)
    capped = set(cmp["ratio_excluding_capped"]["excluded"]) if cmp.get("ratio_excluding_capped") else set()
    out["delta_success_excluding_capped"] = paired_delta(D, X, Y, px, py, drop=capped) if capped else "no capped task in the compared set"
    out["reading_grid_all"] = reading(out["delta_success_all"], cmp["ratio_all"])
    out["reading_grid_other42"] = reading(paired_delta(D, X, Y, px, py, drop=G.PILOT15), cmp["ratio_other42"])
    out["requests_log_ratio"] = request_ratio(D, X, Y, px, py)
    return out


def refused_as_capped(D):
    """Amendment of 2026-12-06: a task ended by the route's refusal (terminated `refused_400`) is a failed task with its spend; it joins the capped set (the analysis without capped tasks drops it too)
    and is listed. Returns the list; the records are relabelled in memory only (the label is kept in `terminated_original`)."""
    out = []
    for (arm, pas), (rows, per, succ, b, ee) in D.items():
        for t, rec in per.items():
            if rec.get("terminated") == "refused_400":
                rec["terminated_original"], rec["terminated"] = "refused_400", "step_cap"
                out.append(f"{arm}_pass{pas}:{t}")
    return sorted(out)


def first_attempt_sensitivity(P, D):
    """Protocol amendment of 2026-12-06: the first attempt of a task cut by the route's refusal (the run stopped with HTTP 400 after a prompt of at least 100,000 tokens) is excluded with all its rows and the task rerun
    (the DeepSeek protocol's rule). Sensitivity: count that first attempt as the task's result (a failed task with its own bill) in its pass and recompute H against A1 on all tasks."""
    import glob
    found = []
    for d in sorted(glob.glob(f"{G.RUNS}/h[12]-ds-h-c[0-9]")):
        stp = json.load(open(f"{d}/stats.json")).get("stopped") or ""
        if "HTTP 400" not in stp:
            continue
        pas = int(os.path.basename(d)[1])
        rows = [dict(r, run=os.path.basename(d)) for r in map(json.loads, open(f"{d}/trace/calls.jsonl"))]
        for t in {r["task"] for r in rows if r.get("status") == "error" and r.get("http") == 400}:
            rr = [r for r in rows if r["task"] == t]
            ok = [r for r in rr if r.get("status") == "ok"]
            found.append((pas, t, rr, G.bills(rr, P).get(t, 0.0), len(ok), max((r.get("prompt") or 0) for r in ok) if ok else 0))
    if not found:
        return None
    D2 = {k: (list(v[0]), dict(v[1]), dict(v[2]), dict(v[3]), v[4]) for k, v in D.items()}
    for pas, t, rr, bill, nreq, maxp in found:
        if ("h", pas) in D2:
            rows, per, succ, b, ee = D2[("h", pas)]
            per[t] = dict(per.get(t, {}), terminated="step_cap", searches=per.get(t, {}).get("searches", 0))
            succ[t], b[t] = False, bill
            rows += [r for r in rr if r.get("status") == "ok"]
    c = G.compare(D2, P, "h", "a1")
    return dict(first_attempts=[dict(pass_=p_, task=t, requests=n, max_prompt_tokens=mp, bill=round(bl, 4)) for p_, t, rr, bl, n, mp in found],
                h_vs_a1_all=c["ratio_all"] if c else None, delta_success_all=paired_delta(D2, "h", "a1"), note="sensitivity: the first attempt counted as the task's result (failed) instead of the rerun")


def main():
    P, D = G.load("ds")
    sens = first_attempt_sensitivity(P, D)
    refused = refused_as_capped(D)
    sp = G.spreads(D)
    res = {"note": "DeepSeek-V4.1-Flash on ScaDS, one model, never pooled with other models. Exploratory (train/dev). H is a stand-in for the staged policy, not the thesis policy. Estimation only: the margin grid is reported, none is chosen.",
           "price": G.PRICES["ds"].__dict__ if hasattr(G.PRICES["ds"], "__dict__") else str(G.PRICES["ds"]), "margin_grid": list(MARGINS), "cells": G.cells(D, P), "spread": sp, "comparisons": {}, "refused_400_tasks_counted_as_capped": refused, "sensitivity_first_attempt_of_refused_tasks": sens}
    for X, Y in (("h", "a1"), ("h", "k0"), ("h", "ps"), ("h", "ca"), ("k0", "a1")):
        blk = {"pooled": block(D, P, sp, X, Y)}
        if X == "h" and Y in ("a1", "ps", "ca"):
            blk["pass1"], blk["pass2"] = block(D, P, sp, X, Y, (1,), (1,)), block(D, P, sp, X, Y, (2,), (2,))
        if X == "h" and Y == "k0":
            blk["pass1"] = block(D, P, sp, X, Y, (1,), (1,))
        if blk["pooled"]:
            res["comparisons"][f"{X}_vs_{Y}"] = blk
    if ("ctl", 1) in D and ("a1", 1) in D:
        ctl = sorted(set(D[("ctl", 1)][1]))
        res["drift_control"] = dict(tasks=len(ctl), note="A1 re-run in this period on the 10 control tasks against the stored A1 (mean of its two passes) on the same tasks: a gross-drift alarm, not a precise estimate",
                                    bill_ratio_ctl_over_stored_a1=ctl_bill_ratio(D, ctl),
                                    request_ratio=request_ratio(D, "ctl", "a1", None, None, only=ctl),
                                    successes=dict(control=sum(D[("ctl", 1)][2].get(t, False) for t in ctl), stored_a1_pass1=sum(D[("a1", 1)][2].get(t, False) for t in ctl), stored_a1_pass2=sum(D[("a1", 2)][2].get(t, False) for t in ctl), of=len(ctl)),
                                    information=dict(control=info(D, "ctl", (1,), set(ctl)), stored_a1=info(D, "a1", (1, 2), set(ctl))))
    allt = set(G.ALL)
    res["information_per_request"] = {arm: info(D, arm, G.PASSES[arm], allt) for arm in ("h", "a1", "ps", "ca", "k0") if any((arm, p) in D for p in G.PASSES[arm])}
    json.dump(res, open(f"{G.OUT}/a0-results{SUFFIX}.json", "w"), indent=1)
    print("written", f"{G.OUT}/a0-results{SUFFIX}.json")


def selftest():
    ref = json.load(open("design/package-v5/inputs/deepseek/deepseek-results.json"))["ds"]
    P, D = G.load("ds")
    ok = True
    for X in ("ps", "ca"):
        c = G.compare(D, P, X, "a1")
        r = ref["comparisons"][f"{X}_vs_a1"]["pooled"]
        for k_new, k_ref in (("ratio_all", "ratio_to_a1_all57"), ("ratio_other42", "ratio_to_a1_other42"), ("ratio_pilot15_exploratory", "ratio_to_a1_pilot15_exploratory")):
            same = abs(c[k_new]["point"] - r[k_ref]["point"]) < 1.5e-3 and abs(c[k_new]["low"] - r[k_ref]["low"]) < 1.5e-3 and abs(c[k_new]["high"] - r[k_ref]["high"]) < 1.5e-3
            ok &= same
            print(("PASS " if same else "FAIL ") + f"{X}/a1 {k_new}: {c[k_new]['point']} ({c[k_new]['low']} to {c[k_new]['high']}) vs stored {r[k_ref]['point']} ({r[k_ref]['low']} to {r[k_ref]['high']})")
        b = abs(c["metric_B_all"]["geomean"] - r["metric_B_all57"]["geomean"]) < 1.5e-3
        sw = all(abs(c["repricing_sweep_ratio"][q] - v) < 1.5e-3 for q, v in r["repricing_sweep_ratio_to_a1"].items())
        cold = abs(c["cold_first_request_ratio"] - r["cold_first_request_ratio_to_a1"]) < 1.5e-3
        ok &= b and sw and cold
        print(("PASS " if b and sw and cold else "FAIL ") + f"{X}/a1 metric B geomean, price sweep and cold bound reproduce the DeepSeek study")
    d = paired_delta(D, "ps", "a1")
    exp = ref["comparisons"]["ps_vs_a1"]["pooled"]["successes"]
    print("INFO PS minus A1 paired success difference with this script:", d, "| stored successes:", exp)
    # the clustered interval on a constant vector is degenerate and the point is the mean
    z = clustered_ci({"a_1": 0.5, "b_1": 0.5, "c_1": 0.5})
    t_ok = z["point"] == 0.5 and z["low"] == 0.5 and z["high"] == 0.5
    ok &= t_ok
    print(("PASS " if t_ok else "FAIL ") + "clustered_ci on a constant vector is degenerate at the constant")
    g = reading(dict(low=-0.04, high=0.1), dict(low=0.9, high=1.2))
    r_ok = g["0.05"]["accuracy"] == "M" and g["0.05"]["bill"] == "Bu" and reading(dict(low=-0.3, high=-0.2), dict(low=0.5, high=0.8))["0.15"] == dict(accuracy="H", bill="B-") and reading(dict(low=-0.2, high=0.1), dict(low=1.1, high=1.3))["0.2"] == dict(accuracy="U", bill="B+")
    ok &= r_ok
    print(("PASS " if r_ok else "FAIL ") + "the reading grid assigns M/H/U and B-/Bu/B+ as declared")
    print("ALL PASSED" if ok else "SOME FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
