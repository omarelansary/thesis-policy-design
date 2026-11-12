"""Analysis of the pilot extension arms (AUTH-039, EXTENSION-PROTOCOL.md): KS-N sweep, PS, A1M, A1 repeat, CA, against the pilot's K0 and A1.
Counts and ratios only (task text stays local). Run: python3 -I design/package-v5/tools/ext_analyze.py   -> design/package-v5/inputs/pilot/ext-results.json
Arms missing from the local runs are skipped. Tasks cut by a harness stop (exception "Stop") are dropped with their trace rows (pilot Amendments 3 and 5).
A1M note (review L2): `surface.recall` drops seeded tools from its denominator, so A1M coverage is computed here from seeds_needed and shown_names.
"""
import collections
import glob
import json
import math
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
SIZES = (30, 60, 120, 250)


def collect(patterns):
    rows, per, success = [], {}, {}
    for pat in patterns:
        for d in sorted(glob.glob(f"{RUNS}/{pat}")):
            if not (os.path.exists(f"{d}/stats.json") and os.path.exists(f"{d}/evaluation.json")) or os.path.basename(d) == "s1-mm-a1":
                continue
            st = json.load(open(f"{d}/stats.json"))["tasks"]
            ab = {t for t, r in st.items() if r.get("exception") not in (None, "TaskCap")}     # harness stops and agent crashes are rerun and dropped here
            rows += [dict(r, run=os.path.basename(d)) for r in map(json.loads, open(f"{d}/trace/calls.jsonl")) if r.get("task") not in ab]
            ev = json.load(open(f"{d}/evaluation.json"))["individual"]
            for t, rec in st.items():
                if t in ab:
                    continue
                per[t] = rec
                success[t] = bool(ev.get(t, {}).get("success"))
    return rows, per, success


def bills(rows, P):
    b = {}
    for run in {r["run"] for r in rows}:
        for t, v in A.bill_by_task([r for r in rows if r["run"] == run], P).items():
            b[t] = b.get(t, 0.0) + v
    return b


def summary(rows, per, success, P):
    ok = [r for r in rows if r.get("status") == "ok"]
    pr, ca = sum(r["prompt"] for r in ok), sum(r["cached"] for r in ok)
    b = bills(rows, P)
    reqs = collections.Counter(r["task"] for r in rows)
    return dict(tasks=len(per), passed=sum(success.values()), spend=round(sum(b.values()), 4), requests=sum(reqs.values()),
                requests_per_task=round(sum(reqs.values()) / max(len(reqs), 1), 2), cached_share=round(ca / pr, 3) if pr else None,
                terminated=dict(collections.Counter(p.get("terminated") for p in per.values())), http_errors=sum(1 for r in rows if r.get("status") == "error"),
                n_tools=sorted({r.get("n_tools") for r in ok}), steps_median=sorted(p["steps"] for p in per.values())[len(per) // 2] if per else None), b


def ratio(num, den, tasks):
    if not tasks:
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = E.ratio_of_totals(num, den, tasks)
        try:
            ci = E.bill_ratio_ci(num, den, tasks=tasks, B=2000, seed=0, min_B=1000)
            return dict(point=round(r, 3), low=round(ci.low, 3), high=round(ci.high, 3), clusters=ci.n_clusters, reliable=ci.reliable, tasks=len(tasks))
        except Exception:
            return dict(point=round(r, 3), tasks=len(tasks))


def pairs(sa, sb, tasks):
    return dict(tasks=len(tasks), both_pass=sum(sa[t] and sb[t] for t in tasks), both_fail=sum((not sa[t]) and (not sb[t]) for t in tasks),
                first_only=sum(sa[t] and not sb[t] for t in tasks), second_only=sum(sb[t] and not sa[t] for t in tasks))


def breakeven(rs):
    """Smallest catalogue size at which the K-N bill equals A1's (ratio KS/A1 = 1), by linear interpolation in log N between measured sizes; None if never."""
    pts = sorted((n, r) for n, r in rs.items() if r is not None)
    for (n0, r0), (n1, r1) in zip(pts, pts[1:]):
        if (r0 - 1) * (r1 - 1) <= 0 and r0 != r1:
            return round(math.exp(math.log(n0) + (1 - r0) / (r1 - r0) * (math.log(n1) - math.log(n0))), 1)
    return "none: ratio " + ("above" if pts and pts[0][1] > 1 else "below") + " 1 at every measured size" if pts else None


res = {}
for model in ("mm", "glm"):
    P = PRICES[model]
    arms = {"k0": [f"s[123]-{model}-k0*"], "a1": [f"s[123]-{model}-a1*"], "a1r2": [f"x-{model}-a1r2*"], "ps": [f"x-{model}-ps", f"x-{model}-ps-r2"], "psr2": [f"x-{model}-psr2", f"x-{model}-psr2-r2"],
            "a1m": [f"x-{model}-a1m", f"x-{model}-a1m-r2"], "a1mr2": [f"x-{model}-a1mr2", f"x-{model}-a1mr2-r2"], "a1x": [f"x-{model}-a1x", f"x-{model}-a1x-r2"], "ca": [f"x-{model}-ca", f"x-{model}-ca-smoke", f"x-{model}-ca-r2"], "car2": [f"x-{model}-car2*"]}
    arms.update({f"ks{n}": [f"x-{model}-ks{n}*"] for n in SIZES})
    data, bl, out = {}, {}, {}
    for name, pats in arms.items():
        rows, per, succ = collect(pats)
        if not per:
            continue
        data[name] = (rows, per, succ)
        out[name], bl[name] = summary(rows, per, succ, P)
    for name in data:
        if name in ("k0", "a1"):
            continue
        succ, per, rows = data[name][2], data[name][1], data[name][0]
        for base in ("k0", "a1"):
            if base in data:
                both = sorted(set(succ) & set(data[base][2]))
                out[name][f"ratio_vs_{base}"] = ratio(bl[name], bl[base], both)
                out[name][f"paired_vs_{base}"] = pairs(succ, data[base][2], both)
                capped = {t for t, p in per.items() if p.get("terminated") in ("task_cap", "step_cap")} | {t for t, p in data[base][1].items() if p.get("terminated") in ("task_cap", "step_cap")}
                if capped & set(both):
                    out[name][f"ratio_vs_{base}_excluding_capped"] = ratio(bl[name], bl[base], [t for t in both if t not in capped])
                    out[name][f"capped_tasks_vs_{base}"] = sorted(capped & set(both))
                out[name][f"{base}_spend_same_tasks"] = round(sum(bl[base][t] for t in both), 4)
                out[name]["spend_same_tasks"] = round(sum(bl[name][t] for t in both), 4)
        ok = [r for r in rows if r.get("status") == "ok"]
        if name in ("ps", "psr2"):
            out[name]["predictor_spend"] = round(sum(r["computed_cost"] for r in ok if r.get("n_tools") == 0), 4)
            nd = sum(p.get("declared_needed", 0) for p in per.values())
            nn = sum(p["needed"] for p in per.values())
            out[name]["selector"] = dict(needed=nn, needed_declared=nd, recall=round(nd / nn, 3) if nn else None, declared_mean=round(sum(p["declared"] for p in per.values()) / len(per), 1),
                                         tasks_missing_a_needed_api=sum(1 for p in per.values() if p.get("declared_needed", 0) < p["needed"]))
        if name in ("a1m", "a1mr2", "a1x"):
            a1per = data["a1"][1] if "a1" in data else {}
            same = [t for t in per if t in a1per]
            seeds = sum(len(p.get("seeds", [])) for p in per.values())
            out[name]["memory"] = dict(seeds=seeds, seeds_called=sum(p.get("seeds_called", 0) for p in per.values()), seeds_needed=sum(p.get("seeds_needed", 0) for p in per.values()),
                                       needed=sum(p["needed"] for p in per.values()),
                                       needed_seeded_or_shown=sum(len(set(p.get("seeds", [])) & set(p.get("needed_names", [])) | set(p.get("shown_names", [])) & set(p.get("needed_names", []))) for p in per.values()),
                                       searches_per_task=round(sum(p["searches"] for p in per.values()) / len(per), 2),
                                       a1_searches_per_task_same_tasks=round(sum(a1per[t]["searches"] for t in same) / len(same), 2) if same else None)
        if name == "ca":
            out[name]["code"] = dict(needed=sum(p["needed"] for p in per.values()), needed_named_in_code=sum(p.get("needed_called", 0) for p in per.values()),
                                     tool_calls_per_task=round(sum(p["tool_calls_total"] for p in per.values()) / len(per), 1))
    for rname, bname in (("a1r2", "a1"), ("car2", "ca"), ("psr2", "ps"), ("a1mr2", "a1m")):
        if rname in data and bname in data:
            both = sorted(set(data[rname][2]) & set(data[bname][2]))
            out[rname]["repeat"] = dict(first_run=bname, paired_with_first_run=pairs(data[bname][2], data[rname][2], both),
                                        flips=sum(data[bname][2][t] != data[rname][2][t] for t in both),
                                        ratio_second_over_first=ratio(bl[rname], bl[bname], both),
                                        per_task_ratio_min_max=[round(min(bl[rname][t] / bl[bname][t] for t in both), 2), round(max(bl[rname][t] / bl[bname][t] for t in both), 2)] if both else None)
    if "a1" in data:
        rs = {}
        for n in SIZES:
            if f"ks{n}" in out and out[f"ks{n}"].get("ratio_vs_a1"):
                rs[n] = out[f"ks{n}"]["ratio_vs_a1"]["point"]
        if "k0" in out and out["k0"]:
            both = sorted(set(data["k0"][2]) & set(data["a1"][2]))
            r = ratio(bl["k0"], bl["a1"], both)
            if r:
                rs[469] = r["point"]
        out["sweep"] = dict(ratio_ks_over_a1_by_size=rs, breakeven_size=breakeven(rs))
    res[model] = out
json.dump(res, open(f"{PILOT}/ext-results.json", "w"), indent=1)
print(json.dumps(res, indent=1))
