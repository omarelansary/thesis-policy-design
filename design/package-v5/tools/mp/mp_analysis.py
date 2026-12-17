"""Pilot P, component 8: analysis wrapper (AUTH-082; plan component 8; reading rules of m3-design.md section 5 and PROTOCOL-ADDENDUM section 4 of phase B).
Offline; no model request; no network. ESTIMATION ONLY: every number is an estimate with an interval and the smallest effect the design could resolve printed
beside it; the wrapper has no pass/fail rule, no margin and no verdict. (The interval-versus-1 label and the descriptive margins are readings of an interval,
as phase B prints them, not decisions.)

Inputs: the manifest (user, session index k, task, scenario) and the run directories of each arm (stats.json, calls.jsonl, evaluation.json as written by
`v5_pilot_mp.py`). Only MEASURED sessions (k >= 1) enter; a task enters a contrast only if it has a valid record in BOTH arms (complete-case pairing; the
numbers of missing tasks are printed, because differential attrition would bias the contrast).
Bill (rules R1 and R2, INT-T-156, "yes to the two fairness rules"): the model-agnostic billing equation of DPR-0006 in fresh-token equivalents, computed from
the logged tokens with ONE price list: per request (prompt - cached) + r*cached + 4*completion.
  R1 cold start: the PRIMARY bill prices the first request of every task as fully uncached (cached = 0) in every arm, because a real session starts cold and
     because whichever arm runs later would otherwise get a warm first request (RV-0030 S10); later requests use the measured cached tokens. The raw measured
     figures (all requests as measured) are reported as secondary.
  R2 primary r = 0.08; r = 0.02 and r = 0.23 are also reported (0.23 = Inferact as billed on 16 Dec, $0.0134 / $0.058; the 17 Dec list gives 0.26 and is not used: 0.23 stays a fixed pre-registered value; 0.02 about DeepSeek's own API).
     Completion tokens as the provider reports them; reasoning tokens are recorded separately (descriptives), not added. The ledger's provider dollars serve
     the budget guard and are reported beside, never as the primary bill.
Estimates per contrast X/Y (X the arm, Y the base):
  - bill ratio of totals (primary: total bill over total bill, DPR-0006 section 4) and, beside it, the per-session geometric mean of the ratios;
  - paired success difference (X minus Y; success from evaluation.json);
  - intervals: 95% percentile cluster bootstrap over USERS (headline) and over SCENARIOS (second cluster; the two are printed side by side, not combined),
    plus a leave-one-scenario-out range of the ratio (sensitivity); B draws, fixed seed.
Smallest resolvable effect, printed beside every estimate: (a) the design figure of m3b section 3 for the realised users U and sessions per user S:
80% power, two-sided 0.05, log scale, MDE = 1 - exp(-(z(.975)+z(.8)) * sqrt(V * DEFF / (U*S))), DEFF = 1 + (S-1)*0.25, V = 0.15 / 0.40 / 0.80 (profiles L / M / H of
M4; assumptions, not measurements); (b) the same multiplier on the bootstrap standard error of the log ratio (what THIS data could resolve).
"""
import json
import math
import os
import random
import sys
from statistics import NormalDist

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_data as D  # noqa: E402
import mp_resume as RS  # noqa: E402

Z = NormalDist().inv_cdf
MULT = Z(0.975) + Z(0.80)
PROFILES = {"L": 0.15, "M": 0.40, "H": 0.80}
RHO = 0.25
R_DEFAULT, O_DEFAULT = 0.08, 4.0
R_SWEEP = (0.02, 0.08, 0.23)                     # R2: primary 0.08, sweep beside it
DESCRIPTIVE_MARGINS = (0.05, 0.075, 0.10)


# ---------------------------------------------------------------- smallest resolvable effect
def mde_design(U, S, v, rho=RHO):
    """m3b section 3 (M4 power.py): fraction of the bill (1 - exp(-detectable log effect)) at 80% power, two-sided 0.05."""
    if U < 1 or S < 1:
        return None
    n = U * S
    deff = 1 + (S - 1) * rho
    return 1 - math.exp(-MULT * math.sqrt(v * deff / n))


def mde_table(U, S):
    return {k: mde_design(U, S, v) for k, v in PROFILES.items()}


def mde_from_se(se_log):
    return None if se_log is None else 1 - math.exp(-MULT * se_log)


# ---------------------------------------------------------------- loading
class AnalysisError(Exception):
    pass


def bill_ft(calls, r=R_DEFAULT, o=O_DEFAULT, cold_first=False):
    """Fresh-token-equivalent bill of one task's requests. cold_first (R1): the first successful request counts as fully uncached."""
    tot, first = 0.0, True
    for c in calls:
        if c.get("status") != "ok":
            continue
        p, ca, co = c.get("prompt") or 0, c.get("cached") or 0, c.get("completion") or 0
        if cold_first and first:
            ca = 0
        first = False
        tot += (p - ca) + r * ca + o * co
    return tot


def variants(calls, o=O_DEFAULT):
    """{"cold@r": ..., "raw@r": ...} for every r of the sweep (cold = R1 cold start, the primary; raw = as measured)."""
    out = {}
    for r in R_SWEEP:
        out[f"cold@{r:g}"] = bill_ft(calls, r, o, True)
        out[f"raw@{r:g}"] = bill_ft(calls, r, o, False)
    return out


def load_run(d, r=R_DEFAULT, o=O_DEFAULT):
    """({task: record} for the valid records (exception in None/TaskCap) of one run directory, its meta, {task: seeds that could not be placed})."""
    stats, why = RS.read_stats(d)
    if stats is None:
        if why == "no stats.json":
            return {}, {}, {}               # a run stopped or killed before it recorded anything
        raise AnalysisError(f"{os.path.basename(os.path.normpath(d))}: {why}; quarantine it before analysing")
    ev = {}
    p = os.path.join(d, "evaluation.json")
    if os.path.exists(p):
        with open(p) as f:
            ev = json.load(f).get("individual", {})
    calls = {}
    p = os.path.join(d, "trace", "calls.jsonl")
    if os.path.exists(p):
        with open(p) as f:
            for l in f:
                if l.strip():
                    c = json.loads(l)
                    calls.setdefault(c["task"], []).append(c)
    out, unplaceable = {}, {}
    for t, rec in stats.get("tasks", {}).items():
        if rec.get("exception") == "SeedUnplaceable":
            unplaceable[t] = list(rec.get("seeds_dropped") or [])
        if rec.get("exception") not in (None, "TaskCap"):
            continue
        e = ev.get(t)
        cs = calls.get(t, [])
        ok = [c for c in cs if c.get("status") == "ok"]
        bills = {k_: v_ for k_, v_ in variants(cs, o).items()}
        if f"cold@{r:g}" not in bills:                        # a primary r outside the sweep
            bills[f"cold@{r:g}"], bills[f"raw@{r:g}"] = bill_ft(cs, r, o, True), bill_ft(cs, r, o, False)
        out[t] = {"bill": bills[f"cold@{r:g}"], "bills": bills, "spend": float(rec.get("spend") or 0.0), "requests": len(ok), "failed_requests": len(cs) - len(ok),
                  "prompt": sum(c.get("prompt") or 0 for c in ok), "cached": sum(c.get("cached") or 0 for c in ok), "completion": sum(c.get("completion") or 0 for c in ok),
                  "reasoning_tokens": sum(c.get("reasoning_tokens") or 0 for c in ok),
                  "first_prompt": (ok[0].get("prompt") or 0) if ok else 0, "first_cached": (ok[0].get("cached") or 0) if ok else 0,
                  "success": (bool(e.get("success")) if isinstance(e, dict) else None), "terminated": rec.get("terminated"),
                  "n_seeds": rec.get("n_seeds", 0), "seeds_called": len(rec.get("seeds_called") or []), "seeds_needed": rec.get("seeds_needed", 0),
                  "has_eval": isinstance(e, dict), "used_beyond_seeds": len(rec.get("used_beyond_seeds") or []),
                  "found_beyond_seeds": len(rec.get("found_beyond_seeds") or []), "distinct_noncore_used": rec.get("distinct_noncore_used")}
    return out, stats.get("meta") or {}, unplaceable


def load_arm_full(dirs, arm, r=R_DEFAULT, o=O_DEFAULT, allow_mock=False):
    """All valid records of one arm over several run directories (chunks, resumes, reruns). Refuses a directory of another arm. A task with several valid records
    (a run killed after its evaluation and rerun): the FIRST COMPLETE one counts (mp_resume.pick_first_complete: runs by start time, then name; a record with an
    evaluation beats one without) and the others are listed as unused, never averaged or summed. Tasks whose seeds could not be placed are listed as missing."""
    cands, metas, unpl = {}, [], {}
    for d in RS.ordered_dirs(dirs):
        recs, meta, up = load_run(d, r, o)
        if not meta:
            continue                        # an empty run directory (nothing was recorded in it)
        if meta.get("arm") != arm:
            raise AnalysisError(f"{os.path.basename(os.path.normpath(d))}: meta.arm is {meta.get('arm')!r}, not {arm!r}")
        if meta.get("mock") and not allow_mock:
            raise AnalysisError(f"{os.path.basename(os.path.normpath(d))}: a mock run directory cannot be analysed as results")
        for t, rec in recs.items():
            cands.setdefault(t, []).append((d, rec, rec["has_eval"]))
        for t, names in up.items():
            unpl.setdefault(t, names)
        metas.append(meta)
    out, unused = {}, {}
    for t, c in cands.items():
        (d, rec, _e), rest = RS.pick_first_complete(c)
        out[t] = rec
        if rest:
            unused[t] = [os.path.basename(os.path.normpath(x[0])) for x in rest]
    return {"records": out, "metas": metas, "unused": unused, "unplaceable": {t: n for t, n in unpl.items() if t not in out}}


def load_arm(dirs, arm, r=R_DEFAULT, o=O_DEFAULT, allow_mock=False):
    """(records {task: record}, metas): see load_arm_full."""
    full = load_arm_full(dirs, arm, r, o, allow_mock)
    return full["records"], full["metas"]


# ---------------------------------------------------------------- estimates
def _pairs(manifest, X, Y):
    """Per-session pairs of measured sessions valid in both arms, and the counts of what is missing."""
    rows, miss_x, miss_y, both_missing = [], 0, 0, 0
    for u in manifest["users"]:
        for s in u["sessions"]:
            if s["k"] < 1:
                continue
            t = s["task"]
            a, b = X.get(t), Y.get(t)
            if a is None and b is None:
                both_missing += 1
            elif a is None:
                miss_x += 1
            elif b is None:
                miss_y += 1
            else:
                rows.append({"user": u["user"], "scenario": s["scenario"], "k": s["k"], "task": t, "x": a, "y": b})
    return rows, {"missing_in_arm": miss_x, "missing_in_base": miss_y, "missing_in_both": both_missing}


def _stats(rows):
    """Sufficient statistics of a set of pairs."""
    bx = sum(r["x"]["bill"] for r in rows)
    by = sum(r["y"]["bill"] for r in rows)
    sx = sum(r["x"]["spend"] for r in rows)
    sy = sum(r["y"]["spend"] for r in rows)
    lr = [math.log(r["x"]["bill"] / r["y"]["bill"]) for r in rows if r["x"]["bill"] > 0 and r["y"]["bill"] > 0]
    sd = [(1.0 if r["x"]["success"] else 0.0) - (1.0 if r["y"]["success"] else 0.0) for r in rows if r["x"]["success"] is not None and r["y"]["success"] is not None]
    return {"bx": bx, "by": by, "sx": sx, "sy": sy, "lr_sum": sum(lr), "lr_n": len(lr), "sd_sum": sum(sd), "sd_n": len(sd), "n": len(rows)}


def _est(s):
    return {"ratio_of_totals": (s["bx"] / s["by"]) if s["by"] > 0 else None,
            "ratio_of_spend": (s["sx"] / s["sy"]) if s["sy"] > 0 else None,
            "geomean_ratio": math.exp(s["lr_sum"] / s["lr_n"]) if s["lr_n"] else None,
            "success_diff": (s["sd_sum"] / s["sd_n"]) if s["sd_n"] else None}


def _add(a, b):
    return {k: a[k] + b[k] for k in a}


def _cluster_boot(rows, key, B, rng):
    """Percentile intervals from resampling whole clusters (all pairs of a user, or of a scenario) with replacement."""
    groups = {}
    for r in rows:
        groups.setdefault(r[key], []).append(r)
    stats = {g: _stats(v) for g, v in groups.items()}
    names = sorted(stats)
    zero = {k: 0 for k in next(iter(stats.values()))} if stats else {}
    draws = {"ratio_of_totals": [], "ratio_of_spend": [], "geomean_ratio": [], "success_diff": []}
    for _ in range(B):
        tot = dict(zero)
        for _i in range(len(names)):
            tot = _add(tot, stats[names[rng.randrange(len(names))]])
        e = _est(tot)
        for k, v in e.items():
            if v is not None:
                draws[k].append(v)
    out = {}
    for k, v in draws.items():
        v.sort()
        if len(v) < max(20, B // 2):
            out[k] = None
            continue
        lo, hi = v[int(0.025 * (len(v) - 1))], v[int(math.ceil(0.975 * (len(v) - 1)))]
        out[k] = {"lo": lo, "hi": hi}
        if k in ("ratio_of_totals", "geomean_ratio"):
            logs = [math.log(x) for x in v if x > 0]
            m = sum(logs) / len(logs)
            out[k]["se_log"] = math.sqrt(sum((x - m) ** 2 for x in logs) / (len(logs) - 1)) if len(logs) > 1 else None
    return out, len(names)


def _reading(iv):
    if not iv:
        return None
    return "interval below 1" if iv["hi"] < 1 else "interval above 1" if iv["lo"] > 1 else "interval contains 1"


def contrast(manifest, arms, x_name, y_name, B=4000, seed=0, primary=f"cold@{R_DEFAULT:g}"):
    """One contrast X/Y as a dict (see the module docstring). `arms` = {arm: {task: record}}."""
    rows, missing = _pairs(manifest, arms[x_name], arms[y_name])
    if not rows:
        raise AnalysisError(f"{x_name}/{y_name}: no measured session is valid in both arms")
    point = _est(_stats(rows))
    rng = random.Random(f"pilotP-analysis|{seed}|{x_name}/{y_name}")
    by_user, n_users = _cluster_boot(rows, "user", B, rng)
    by_scen, n_scen = _cluster_boot(rows, "scenario", B, rng)
    users = sorted({r["user"] for r in rows})
    S = len(rows) / len(users)
    # leave-one-scenario-out range of the ratio of totals
    scen = sorted({r["scenario"] for r in rows})
    loo = []
    for sc in scen:
        e = _est(_stats([r for r in rows if r["scenario"] != sc]))["ratio_of_totals"]
        if e is not None:
            loo.append(e)
    se_u = (by_user.get("ratio_of_totals") or {}).get("se_log")
    se_s = (by_scen.get("ratio_of_totals") or {}).get("se_log")
    sd = point["success_diff"]
    sweep = {}
    for key in sorted(rows[0]["x"]["bills"]):
        rv = [{**q, "x": {**q["x"], "bill": q["x"]["bills"][key]}, "y": {**q["y"], "bill": q["y"]["bills"][key]}} for q in rows]
        e = _est(_stats(rv))["ratio_of_totals"]
        iv, _n = _cluster_boot(rv, "user", max(200, B // 4), random.Random(f"pilotP-analysis|{seed}|{x_name}/{y_name}|{key}"))
        ivr = iv.get("ratio_of_totals")
        sweep[key] = {"ratio_of_totals": e, "lo": ivr and ivr["lo"], "hi": ivr and ivr["hi"]}
    res = {"contrast": f"{x_name}/{y_name}", "primary_bill": primary, "bill_variants": sweep, "pairs": len(rows), "users": len(users), "scenarios": len(scen), "sessions_per_user": S, **missing,
           "point": point, "interval_users": by_user, "interval_scenarios": by_scen,
           "reading_users": {k: _reading(v) for k, v in by_user.items() if k != "success_diff"},
           "leave_one_scenario_out": {"min": min(loo), "max": max(loo)} if loo else None,
           "smallest_resolvable": {"design_L_M_H": mde_table(len(users), S), "design_basis": "m3b section 3: 80% power, two-sided 0.05, DEFF 1+(S-1)*0.25, V 0.15/0.40/0.80",
                                   "observed_user_bootstrap": mde_from_se(se_u), "observed_scenario_bootstrap": mde_from_se(se_s)},
           "success_descriptive": {"difference": sd, "interval_users": by_user.get("success_diff"),
                                   "lower_bound_above_minus_m": ({str(m): (by_user["success_diff"]["lo"] >= -m) for m in DESCRIPTIVE_MARGINS} if by_user.get("success_diff") else None),
                                   "note": "descriptive margins as phase B prints them; no margin is chosen and nothing here is a decision"}}
    # mechanism descriptives for the arm
    res["arm_descriptives"] = {nm: _descr([r[w] for r in rows]) for nm, w in (("arm", "x"), ("base", "y"))}
    return res


def _descr(recs):
    n = len(recs)
    pr, ca = sum(r["prompt"] for r in recs), sum(r["cached"] for r in recs)
    return {"sessions": n, "requests_per_session": sum(r["requests"] for r in recs) / n, "cached_share": (ca / pr) if pr else None,
            "completion_per_session": sum(r["completion"] for r in recs) / n, "bill_per_session": sum(r["bill"] for r in recs) / n,
            "seeds_offered_per_session": sum(r["n_seeds"] for r in recs) / n, "seeds_called_per_session": sum(r["seeds_called"] for r in recs) / n,
            "failed_requests": sum(r["failed_requests"] for r in recs), "reasoning_tokens_per_session": sum(r["reasoning_tokens"] for r in recs) / n,
            "used_beyond_seeds_per_session": sum(r["used_beyond_seeds"] for r in recs) / n, "found_beyond_seeds_per_session": sum(r["found_beyond_seeds"] for r in recs) / n,
            "request1_cached_share": (sum(r["first_cached"] for r in recs) / sum(r["first_prompt"] for r in recs)) if sum(r["first_prompt"] for r in recs) else None}


def analyse(manifest, arm_dirs, contrasts=None, r=R_DEFAULT, o=O_DEFAULT, B=4000, seed=0, base="a1", allow_mock=False):
    """arm_dirs = {arm: [run dirs]}. Default contrasts: every arm against `base`, and m_own/m_plc when both exist (the plan's two primary contrasts)."""
    if not D.check_hashed(manifest, "manifest_sha256"):
        raise AnalysisError("the manifest hash does not match its content")
    arms, detail = {}, {}
    for a, dirs in arm_dirs.items():
        full = load_arm_full(dirs, a, r, o, allow_mock)
        arms[a] = full["records"]
        detail[a] = {"valid_records": len(full["records"]), "run_directories": len(RS.ordered_dirs(dirs)), "valid_records_not_used": full["unused"],
                     "tasks_with_unplaceable_seeds": full["unplaceable"]}
    if contrasts is None:
        contrasts = [(a, base) for a in sorted(arms) if a != base]
        if "m_own" in arms and "m_plc" in arms:
            contrasts.append(("m_own", "m_plc"))
    out = {"kind": "pilot-P analysis (estimation only)", "manifest_sha256": manifest["manifest_sha256"], "bill": {"r": r, "o": o, "sweep_r": list(R_SWEEP), "primary": f"cold start (R1): request 1 of every task priced uncached; r = {r:g} (R2)", "unit": "fresh-token equivalents"},
           "pipeline_test_only": bool(allow_mock),
           "bootstrap": {"B": B, "seed": seed, "unit": "percentile, 95%"}, "arms": {a: len(v) for a, v in sorted(arms.items())}, "arms_detail": detail,
           "contrasts": [contrast(manifest, arms, x, y, B, seed, f"cold@{r:g}") for x, y in contrasts],
           "reading_rules": "estimates with intervals and the smallest resolvable effect; no pass/fail rule and no accuracy margin are applied; the pilot is labelled mechanism-level (E9)"}
    return out


def fmt(p, digits=3):
    return "n/a" if p is None else f"{p:.{digits}f}"


def format_report(rep):
    lines = ([f"PIPELINE TEST ONLY: mock run directories; the numbers mean nothing"] if rep.get("pipeline_test_only") else []) + \
            [f"Pilot P analysis (estimation only); primary bill: {rep['bill']['primary']}, o={rep['bill']['o']}; sweep r {rep['bill']['sweep_r']}; arms {rep['arms']}"]
    for a_, dd in sorted(rep.get("arms_detail", {}).items()):
        if dd["valid_records_not_used"] or dd["tasks_with_unplaceable_seeds"]:
            lines.append(f"arm {a_}: {len(dd['valid_records_not_used'])} tasks had several valid records (the first complete one counts, mp_resume); "
                         f"{len(dd['tasks_with_unplaceable_seeds'])} tasks not run because seeds could not be placed (counted missing): {sorted(dd['tasks_with_unplaceable_seeds'])[:5]}")
    for c in rep["contrasts"]:
        pt, iu, isc = c["point"], c["interval_users"], c["interval_scenarios"]
        ru, rs = iu.get("ratio_of_totals"), isc.get("ratio_of_totals")
        lines.append(f"\n{c['contrast']}: {c['pairs']} paired sessions, {c['users']} users, {c['scenarios']} scenarios; missing in arm/base/both "
                     f"{c['missing_in_arm']}/{c['missing_in_base']}/{c['missing_in_both']}")
        lines.append(f"  bill ratio of totals {fmt(pt['ratio_of_totals'])}  users {fmt(ru and ru['lo'])} to {fmt(ru and ru['hi'])}  scenarios {fmt(rs and rs['lo'])} to {fmt(rs and rs['hi'])}"
                     f"  ({c['reading_users'].get('ratio_of_totals')})")
        bv = c["bill_variants"]
        lines.append("  bill ratio of totals, user-bootstrap interval, by price list (cold = request 1 uncached, the primary rule R1; raw = as measured, secondary): "
                     + "; ".join(f"{k} {fmt(v['ratio_of_totals'])} ({fmt(v['lo'])} to {fmt(v['hi'])})" for k, v in sorted(bv.items())))
        ad = c["arm_descriptives"]
        lines.append(f"  tools used / found by search beyond the seeds per session (arm): {fmt(ad['arm']['used_beyond_seeds_per_session'], 2)} / {fmt(ad['arm']['found_beyond_seeds_per_session'], 2)}")
        lines.append(f"  request-1 cached share (arm / base): {fmt(ad['arm']['request1_cached_share'])} / {fmt(ad['base']['request1_cached_share'])}; reasoning tokens per session (arm / base): "
                     f"{fmt(ad['arm']['reasoning_tokens_per_session'], 0)} / {fmt(ad['base']['reasoning_tokens_per_session'], 0)}")
        lines.append(f"  geometric mean of per-session ratios {fmt(pt['geomean_ratio'])}; dollar-spend ratio {fmt(pt['ratio_of_spend'])}; leave-one-scenario-out "
                     f"{fmt(c['leave_one_scenario_out'] and c['leave_one_scenario_out']['min'])} to {fmt(c['leave_one_scenario_out'] and c['leave_one_scenario_out']['max'])}")
        sr = c["smallest_resolvable"]
        t = sr["design_L_M_H"]
        lines.append(f"  smallest resolvable bill effect: design L/M/H {fmt(t['L'] and 100 * t['L'], 1)}% / {fmt(t['M'] and 100 * t['M'], 1)}% / {fmt(t['H'] and 100 * t['H'], 1)}%  "
                     f"(U={c['users']}, S={c['sessions_per_user']:.1f}); this data (user bootstrap) {fmt(sr['observed_user_bootstrap'] and 100 * sr['observed_user_bootstrap'], 1)}%")
        sd = c["success_descriptive"]
        lines.append(f"  success difference {fmt(sd['difference'])}  users {fmt(sd['interval_users'] and sd['interval_users']['lo'])} to {fmt(sd['interval_users'] and sd['interval_users']['hi'])}")
    return "\n".join(lines)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--arm", action="append", required=True, help="ARM=DIR[,DIR...] (repeat); the base arm is a1")
    ap.add_argument("--contrast", action="append", default=None, help="X/Y (repeat); default: every arm against a1 and m_own/m_plc")
    ap.add_argument("--allow-mock-pipeline-test", action="store_true", help="accept mock run directories (end-to-end pipeline test only; the report is marked)")
    ap.add_argument("--r", type=float, default=R_DEFAULT)
    ap.add_argument("--o", type=float, default=O_DEFAULT)
    ap.add_argument("--B", type=int, default=4000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.manifest) as f:
        man = json.load(f)
    arm_dirs = {}
    for spec in a.arm:
        name, dirs = spec.split("=", 1)
        arm_dirs[name] = dirs.split(",")
    cons = [tuple(c.split("/")) for c in a.contrast] if a.contrast else None
    rep = analyse(man, arm_dirs, cons, a.r, a.o, a.B, a.seed, allow_mock=a.allow_mock_pipeline_test)
    with open(a.out, "w") as f:
        json.dump(rep, f, indent=1, sort_keys=True)
        f.write("\n")
    print(format_report(rep))
