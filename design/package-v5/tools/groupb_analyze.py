"""Group B analysis (AUTH-047; design/package-v5/inputs/groupb/GROUPB-PROTOCOL.md, "Analysis"). Counts and ratios only (task text stays local).
Run: python3 -I design/package-v5/tools/groupb_analyze.py            -> design/package-v5/inputs/groupb/groupb-results.json
     python3 -I design/package-v5/tools/groupb_analyze.py --selftest -> reproduces the main study's PS and CA against A1 with the generic comparison and checks them against main-results.json (no group B data needed)
Per model (mm = MiniMax-M3, glm = GLM-5.3; never pooled across models). Designs: A1, PS, CA, K0 (the main study's runs m<pass>-...), H (g<pass>-<model>-h-c*, two passes), M (A1M with sibling seeds, g1-<model>-m-c*, one pass,
tasks 2 and 3 of each scenario), KS60 and KS120 (g1-<model>-ks60|ks120-c*, one pass). Tasks cut by a harness stop or crash (exception not None/TaskCap) are dropped with their rows (reruns replace them).
Generic comparison X against Y: per task the MEAN bill over the passes each design has (so a one-pass design is compared with the per-pass mean of a two-pass design; with equal pass counts this is the ratio of totals of the main study), the ratio of
totals over the tasks both designs have, bootstrap over scenarios; the two co-primary estimates (all tasks present, and those outside the pilot's 15), metric B, success per pass, the protocol's rule (S, F), the price sweep and the cold bound.
The main study's definitions: S = |pass-2 bill / pass-1 bill - 1| per design; F = tasks whose pass/fail differs between the passes; a bill ratio differs from 1 only if both co-primary estimates lie on the same side of 1, the 57-task interval excludes 1 and the
difference exceeds both designs' S (a design with one pass has no S: the rule then says so and is not applied); a success difference is distinguishable only if it exceeds the larger available F."""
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
OUT = "design/package-v5/inputs/groupb"
RUNS = f"{PILOT}/local/runs"
PRICES = {"mm": A.PriceTable("MiniMax-M3", 0.24, 0.048, 0.96), "glm": A.PriceTable("GLM-5.3", 0.70, 0.13, 2.20)}
_MT = json.load(open(f"{MAIN}/MAIN-TASKS.json"))
ALL = _MT["tasks"]
CHUNKS = _MT["chunks"]
PILOT15 = set(json.load(open(f"{PILOT}/PILOT-TASKS.json"))["tasks"])
PAT = {"a1": "m{p}-{m}-a1-c*", "ps": "m{p}-{m}-ps-c*", "ca": "m{p}-{m}-ca-c*", "k0": "m{p}-{m}-k0-c*", "h": "g{p}-{m}-h-c*", "m": "g{p}-{m}-m-c*", "ks60": "g{p}-{m}-ks60-c*", "ks120": "g{p}-{m}-ks120-c*"}
PASSES = {"a1": (1, 2), "ps": (1, 2), "ca": (1, 2), "k0": (1,), "h": (1, 2), "m": (1,), "ks60": (1,), "ks120": (1,)}
LABEL = {"a1": "A1", "ps": "PS", "ca": "CA", "k0": "K0", "h": "H", "m": "M (A1M, sibling seeds)", "ks60": "KS-60", "ks120": "KS-120"}


def collect(model, arm, pas):
    rows, per, success, evalerr, unscored = [], {}, {}, [], []
    for d in sorted(glob.glob(f"{RUNS}/" + PAT[arm].format(p=pas, m=model))):
        if not (os.path.exists(f"{d}/stats.json") and os.path.exists(f"{d}/evaluation.json")):
            continue
        st = json.load(open(f"{d}/stats.json"))["tasks"]
        drop = {t for t, r in st.items() if r.get("exception") not in (None, "TaskCap")}
        rows += [dict(r, run=os.path.basename(d)) for r in map(json.loads, open(f"{d}/trace/calls.jsonl")) if r.get("task") not in drop]
        evj = json.load(open(f"{d}/evaluation.json"))
        evalerr += [f"{os.path.basename(d)}:{t}" for t in evj.get("per_task_errors", {}) if t in st and t not in drop]
        unscored += [f"{os.path.basename(d)}:{t}" for t in st if t not in drop and t not in evj["individual"]]
        for t, rec in st.items():
            if t not in drop:
                per[t] = rec
                success[t] = bool(evj["individual"].get(t, {}).get("success"))
    return rows, per, success, evalerr + ["UNSCORED " + u for u in unscored]


def bills(rows, P, cold=False):
    out = {}
    for run in {r["run"] for r in rows}:
        rr = [r for r in rows if r["run"] == run]
        for t, v in A.bill_by_task(A.cold_first_request(rr) if cold else rr, P).items():
            out[t] = out.get(t, 0.0) + v
    return out


def ratio(num, den, tasks):
    if not tasks:
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = E.ratio_of_totals(num, den, tasks)
        n_clusters = len({t.split("_")[0] for t in tasks})
        if n_clusters < 2:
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


def load(model):
    P, D = PRICES[model], {}
    for arm, passes in PASSES.items():
        for pas in passes:
            rows, per, succ, ee = collect(model, arm, pas)
            if per:
                D[(arm, pas)] = (rows, per, succ, bills(rows, P), ee)
    return P, D


def compare(D, P, X, Y, px=None, py=None, only=None):
    """Design X against design Y over the passes each has (or the given ones); None if either has no data."""
    px = tuple(p for p in (px or PASSES[X]) if (X, p) in D)
    py = tuple(p for p in (py or PASSES[Y]) if (Y, p) in D)
    if not px or not py:
        return None
    tasks = sorted(set.intersection(*[set(D[(X, p)][1]) for p in px], *[set(D[(Y, p)][1]) for p in py], *([set(only)] if only else [])))
    if not tasks:
        return None
    mean = lambda arm, ps, idx, t: sum(D[(arm, p)][idx].get(t, 0.0) for p in ps) / len(ps)
    num = {t: mean(X, px, 3, t) for t in tasks}
    den = {t: mean(Y, py, 3, t) for t in tasks}
    sx = {t: mean(X, px, 2, t) for t in tasks}
    sy = {t: mean(Y, py, 2, t) for t in tasks}
    t42 = [t for t in tasks if t not in PILOT15]
    t15 = [t for t in tasks if t in PILOT15]
    capped = {t for arm, ps in ((X, px), (Y, py)) for p in ps for t, rec in D[(arm, p)][1].items() if rec.get("terminated") in ("task_cap", "step_cap")}
    out = dict(designs=f"{LABEL[X]} / {LABEL[Y]}", passes_x=list(px), passes_y=list(py), coverage=f"{len(tasks)} tasks", ratio_all=ratio(num, den, tasks), ratio_other42=ratio(num, den, t42), ratio_pilot15_exploratory=ratio(num, den, t15),
               metric_B_all=metric_b(num, den, tasks), metric_B_other42=metric_b(num, den, t42),
               successes_per_pass=dict(x=round(sum(sx.values()), 2), y=round(sum(sy.values()), 2), of=len(tasks)),
               cost_per_passed_task=dict(x=per_success(num, sx, tasks), y=per_success(den, sy, tasks)),
               ratio_excluding_capped=dict(excluded=sorted(capped & set(tasks)), **(ratio(num, den, [t for t in tasks if t not in capped]) or {})) if capped & set(tasks) else None)
    def _mean(arm, ps, key, tt):
        vals = [D[(arm, p)][1][t][key] for p in ps for t in tt if t in D[(arm, p)][1] and key in D[(arm, p)][1][t]]
        return round(sum(vals) / len(vals), 3) if vals else None
    out["searches_per_task_on_these_tasks"] = dict(x=_mean(X, px, "searches", tasks), y=_mean(Y, py, "searches", tasks))      # amendment of 2026-11-20: the protocol's measure, over the compared tasks (the cell-level mean covers all of the cell's tasks)
    out["requests_per_task_on_these_tasks"] = dict(x=round(sum(1 for p in px for r in D[(X, p)][0] if r["task"] in set(tasks)) / (len(px) * len(tasks)), 2), y=round(sum(1 for p in py for r in D[(Y, p)][0] if r["task"] in set(tasks)) / (len(py) * len(tasks)), 2))
    rec_x = D[(X, px[0])][1]
    need_n = {t: rec_x[t].get("needed", 0) for t in tasks}
    out["by_tools_needed"] = {lab: ratio(num, den, [t for t in tasks if lo <= need_n[t] <= hi]) for lab, lo, hi in (("2_to_3_tools", 2, 3), ("4_to_6_tools", 4, 6))}
    apps = {t: sorted({n.split("__")[0] for n in rec_x[t].get("needed_names", [])}) for t in tasks}
    out["by_app"] = {app: ratio(num, den, [t for t in tasks if app in apps[t]]) for app in sorted({a for v in apps.values() for a in v} - {"supervisor"}) if len([t for t in tasks if app in apps[t]]) >= 3}
    rows_x = [r for p in px for r in D[(X, p)][0] if r["task"] in set(tasks)]
    rows_y = [r for p in py for r in D[(Y, p)][0] if r["task"] in set(tasks)]
    sw = A.reprice_sweep({"x": rows_x, "y": rows_y}, P)
    out["repricing_sweep_ratio"] = {str(r_): round((sw["x"][r_] / len(px)) / (sw["y"][r_] / len(py)), 4) for r_ in sw["x"]}
    out["cold_first_request_ratio"] = round((sum(bills(rows_x, P, True).values()) / len(px)) / (sum(bills(rows_y, P, True).values()) / len(py)), 4)
    return out


def rule(cmp, spread, X, Y):
    """The protocol's rule applied to a comparison: needs both designs' S (and F for the success statement); says so when a design has one pass."""
    if cmp is None:
        return None
    r57, r42 = cmp["ratio_all"], cmp["ratio_other42"]
    Sx, Sy = (spread.get(X) or {}).get("S"), (spread.get(Y) or {}).get("S")
    Fx, Fy = (spread.get(X) or {}).get("F"), (spread.get(Y) or {}).get("F")
    excl1 = lambda r_: r_ is not None and r_.get("low") is not None and not (r_["low"] <= 1 <= r_["high"])
    same_side = (r57["point"] - 1) * (r42["point"] - 1) > 0 if (r57 and r42) else None
    if Sx is None or Sy is None:
        return dict(applicable=False, reason="a design has one pass: no pass-to-pass spread S, the main study's rule cannot be applied in full", both_estimates_same_side_of_1=same_side, interval_excludes_1_57=excl1(r57))
    dist = abs(r57["point"] - 1) > max(Sx, Sy) and excl1(r57)
    return dict(applicable=True, S_x=Sx, S_y=Sy, F_x=Fx, F_y=Fy, bill_ratio_distinguishable=bool(dist), both_estimates_same_side_of_1=same_side, stated_as_different=bool(dist and same_side))


def spreads(D):
    out = {}
    for arm in ("a1", "ps", "ca", "h"):
        if (arm, 1) in D and (arm, 2) in D:
            both = sorted(set(D[(arm, 1)][1]) & set(D[(arm, 2)][1]))
            b1, b2 = sum(D[(arm, 1)][3][t] for t in both), sum(D[(arm, 2)][3][t] for t in both)
            out[arm] = dict(tasks=len(both), S=round(abs(b2 / b1 - 1), 4), F=sum(D[(arm, 1)][2][t] != D[(arm, 2)][2][t] for t in both))
    return out


def cells(D, P):
    out = {}
    for (arm, pas), (rows, per, succ, b, ee) in sorted(D.items()):
        ok = [r for r in rows if r.get("status") == "ok"]
        pr, ca = sum(r["prompt"] for r in ok), sum(r["cached"] for r in ok)
        reqs = collections.Counter(r["task"] for r in rows)
        srch = [p["searches"] for p in per.values() if "searches" in p]
        need = sum(p.get("needed", 0) for p in per.values() if "declared_needed" in p)
        out[f"{arm}_pass{pas}"] = dict(
            tasks=len(per), coverage=f"{len(per)} tasks", missing_vs_all57=len(set(ALL) - set(per)), evaluation_errors=ee, passed=sum(succ.values()), spend=round(sum(b.values()), 3),
            requests_per_task=round(sum(reqs.values()) / max(len(reqs), 1), 2), cached_share=round(ca / pr, 4) if pr else None, http_errors=sum(1 for r in rows if r.get("status") == "error"),
            capped=sorted(t for t, p in per.items() if p.get("terminated") in ("task_cap", "step_cap")), cost_per_passed_task=per_success(b, succ, list(per)),
            mean_searches_per_task=round(sum(srch) / len(srch), 3) if srch else None,
            mean_declared_non_core=round(statistics.mean(p["declared_non_core"] - (2 if arm in ("h", "m") else 0) for p in per.values() if "declared_non_core" in p), 3) if any("declared_non_core" in p for p in per.values()) else None,      # AU5: the record counts tools__search and tools__call as non-core; they are not tools of the catalogue
            needed_tools_in_array_share=round(sum(p["declared_needed"] for p in per.values() if "declared_needed" in p) / need, 4) if need else None,
            seeds_declared=sum(len(p.get("seeds", [])) for p in per.values()), seeds_called=sum(p.get("seeds_called", 0) for p in per.values()), seeds_needed=sum(p.get("seeds_needed", 0) for p in per.values()))
    return out


def size_table(D, P):
    """The bill as a function of the number of declared tools (KS is the oracle-complete best case): ratio to A1 pass 1 and to the mean of A1's two passes, with the interpolated crossing of 1.
    Each point is also given on the tasks COMMON to all points (a design may cover fewer tasks than another, e.g. when a provider stopped serving a model: protocol amendment of 2026-11-21)."""
    arms = (("ks60", 60), ("ks120", 120), ("k0", 469))
    common = None
    for arm, _ in arms:
        if (arm, 1) in D:
            common = set(D[(arm, 1)][1]) if common is None else common & set(D[(arm, 1)][1])
    pts = []
    for arm, size in arms:
        c1, c2 = compare(D, P, arm, "a1", None, (1,)), compare(D, P, arm, "a1")
        cc = compare(D, P, arm, "a1", None, (1,), only=common) if common else None
        if c1:
            pts.append(dict(design=LABEL[arm], declared=size, tasks=int(c1["coverage"].split()[0]), ratio_to_a1_pass1=c1["ratio_all"]["point"], ratio_to_a1_mean_of_passes=c2["ratio_all"]["point"] if c2 else None,
                            ratio_to_a1_pass1_on_common_tasks=cc["ratio_all"]["point"] if cc else None))
    def crossing(key):
        for a, b_ in zip(pts, pts[1:]):
            ra, rb = a[key], b_[key]
            if ra is not None and rb is not None and (ra - 1) * (rb - 1) < 0:
                return round(a["declared"] + (1 - ra) * (b_["declared"] - a["declared"]) / (rb - ra), 1)
        return None
    cross, cross_c = crossing("ratio_to_a1_pass1"), crossing("ratio_to_a1_pass1_on_common_tasks")
    note = "below the smallest measured size" if pts and cross is None and pts[0]["ratio_to_a1_pass1"] > 1 else ("above the largest measured size" if pts and cross is None else None)
    return dict(points=pts, common_tasks=len(common) if common else None, crossing_declared_tools=cross, crossing_declared_tools_common_tasks=cross_c, note=note,
                label="linear interpolation between measured sizes; KS is the oracle-complete best case for declaring; KS declares its tools directly, A1 calls through the wrapper")


def size_extras(D):
    """Pre-registered items (3), (4) and (8) of the amendment of 2026-11-24: bounds on the missing KS-120 tasks (sensitivity, never a result), successes on the common tasks, and a per-chunk table."""
    if ("ks120", 1) not in D:
        return None
    b = lambda arm, p: D[(arm, p)][3]
    have = set(D[("ks120", 1)][1])
    a1, k6, k12, k0 = b("a1", 1), b("ks60", 1), b("ks120", 1), b("k0", 1)
    missing = [t for t in ALL if t not in have]
    a_all = sum(a1[t] for t in ALL)
    avail = sum(k12[t] for t in have)
    k6_missing = sum(k6[t] for t in missing)
    covered = [c for c in range(len(CHUNKS)) if set(CHUNKS[c]) <= have]
    q = [sum(k12[t] for t in CHUNKS[c]) / sum(k6[t] for t in CHUNKS[c]) for c in covered]
    out = dict(tasks_covered=len(have), tasks_missing=len(missing), fully_covered_chunks=covered,
               ks120_over_a1_available_tasks_only=round(avail / sum(a1[t] for t in have), 4),
               bounds_on_all_57_tasks=dict(lower_missing_cost_nothing=round(avail / a_all, 4), floor_missing_at_ks60_bill=round((avail + k6_missing) / a_all, 4),
                                           bridge_min=round((avail + k6_missing * min(q)) / a_all, 4) if q else None, bridge_max=round((avail + k6_missing * max(q)) / a_all, 4) if q else None,
                                           ks120_over_ks60_on_covered_chunks=[round(x, 3) for x in q]))
    common = have & set(D[("ks60", 1)][1]) & set(D[("k0", 1)][1]) & set(D[("a1", 1)][1])
    succ = lambda arm, p: sum(D[(arm, p)][2][t] for t in common if t in D[(arm, p)][2])
    out["successes_on_common_tasks"] = dict(tasks=len(common), a1_pass1=succ("a1", 1), a1_pass2=succ("a1", 2), ks60=succ("ks60", 1), ks120=succ("ks120", 1), k0=succ("k0", 1),
                                           a1_flip_count_on_these_tasks=sum(D[("a1", 1)][2][t] != D[("a1", 2)][2][t] for t in common if t in D[("a1", 2)][2]),
                                           a1_flip_count_all_57_tasks=spreads(D).get("a1", {}).get("F"))
    pc = []
    for c in range(len(CHUNKS)):
        tt = CHUNKS[c]
        cov = [t for t in tt if t in have]
        ac = sum(a1[t] for t in tt)
        pc.append(dict(chunk=c, tasks=len(tt), ks120_tasks_covered=len(cov), ks60_over_a1=round(sum(k6[t] for t in tt) / ac, 4), k0_over_a1=round(sum(k0[t] for t in tt) / ac, 4),
                       ks120_over_a1=round(sum(k12[t] for t in tt) / ac, 4) if len(cov) == len(tt) else None))
    out["per_chunk_ratios_to_a1_pass1"] = pc
    return out


def main():
    res = {"note": "per model; never pooled across models"}
    for model in ("mm", "glm"):
        P, D = load(model)
        sp = spreads(D)
        out = dict(cells=cells(D, P), spread=sp, comparisons={}, size_sweep=size_table(D, P))
        out["size_sweep"]["extras"] = size_extras(D)
        for X, Y in (("h", "a1"), ("h", "ps"), ("h", "ca"), ("m", "a1"), ("ks60", "a1"), ("ks120", "a1"), ("ks60", "k0"), ("ks120", "k0")):
            blk = {"pooled": compare(D, P, X, Y)}
            if X == "h":
                blk["pass1"], blk["pass2"] = compare(D, P, X, Y, (1,), (1,)), compare(D, P, X, Y, (2,), (2,))
            if blk["pooled"]:
                blk["rule"] = rule(blk["pooled"], sp, X, Y)
                out["comparisons"][f"{X}_vs_{Y}"] = blk
        res[model] = out
    json.dump(res, open(f"{OUT}/groupb-results.json", "w"), indent=1)
    print("written", f"{OUT}/groupb-results.json")


def selftest():
    main_res = json.load(open(f"{MAIN}/main-results.json"))
    ok = True
    for model in ("mm", "glm"):
        P, D = load(model)
        for X in ("ps", "ca"):
            c = compare(D, P, X, "a1")
            ref = main_res[model]["comparisons"][f"{X}_vs_a1"]["pooled"]
            for k_new, k_ref in (("ratio_all", "ratio_to_a1_all57"), ("ratio_other42", "ratio_to_a1_other42"), ("ratio_pilot15_exploratory", "ratio_to_a1_pilot15_exploratory")):
                same = abs(c[k_new]["point"] - ref[k_ref]["point"]) < 1.5e-3 and abs(c[k_new]["low"] - ref[k_ref]["low"]) < 1.5e-3 and abs(c[k_new]["high"] - ref[k_ref]["high"]) < 1.5e-3
                ok &= same
                print(("PASS " if same else "FAIL ") + f"{model} {X}/a1 {k_new}: {c[k_new]['point']} ({c[k_new]['low']} to {c[k_new]['high']}) vs main {ref[k_ref]['point']} ({ref[k_ref]['low']} to {ref[k_ref]['high']})")
            b = abs(c["metric_B_all"]["geomean"] - ref["metric_B_all57"]["geomean"]) < 1.5e-3
            sw = all(abs(c["repricing_sweep_ratio"][r_] - v) < 1.5e-3 for r_, v in ref["repricing_sweep_ratio_to_a1"].items())
            cold = abs(c["cold_first_request_ratio"] - ref["cold_first_request_ratio_to_a1"]) < 1.5e-3
            ok &= b and sw and cold
            print(("PASS " if b and sw and cold else "FAIL ") + f"{model} {X}/a1 metric B geomean, price sweep and cold bound reproduce the main study")
    print("ALL PASSED" if ok else "SOME FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
