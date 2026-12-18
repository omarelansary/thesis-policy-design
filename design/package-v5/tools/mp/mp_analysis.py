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
        waited_rows = [c for c in ok if (c.get("waits_before") or 0) > 0]
        has_field = any("waits_before" in c for c in ok)
        errs = [c for c in cs if c.get("status") != "ok"]
        transient_errs = [c for c in errs if c.get("http") in (408, 425, 429) or (isinstance(c.get("http"), int) and c["http"] >= 500) or c.get("http") is None]
        # F3 (CP4 audit): did a retry wait (70 to 600 s) happen inside this task? From the per-request field `waits_before` of the harness; for logs without it,
        # from a transient error row that was followed by a good request
        waited = bool(waited_rows) if has_field else bool(transient_errs and ok)
        # T4 (smoke 2 audit, AUTH-086): a task that a provider HTTP 400 ended (the last request of the task was refused with 400, or the harness recorded `refused_400`). Such a task is a valid
        # record in mp_resume (an exception-free end with an evaluation, scored as it ended); the analysis lists it and gives every ratio with and without it, as for retry waits.
        ended_400 = rec.get("terminated") == "refused_400" or bool(cs and cs[-1].get("status") != "ok" and cs[-1].get("http") == 400)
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
                  "found_beyond_seeds": len(rec.get("found_beyond_seeds") or []), "distinct_noncore_used": rec.get("distinct_noncore_used"),
                  "ended_400": ended_400, "waited": waited, "waited_s": sum(c.get("waited_s") or 0.0 for c in ok), "n429": sum(1 for c in errs if c.get("http") == 429), "attempts": len(cs)}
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
    # F1: realised seed counts of both arms of the pair (m_plc_all can come up shorter than m_all)
    seed_counts = {"arm_mean": sum(r["x"]["n_seeds"] for r in rows) / len(rows), "base_mean": sum(r["y"]["n_seeds"] for r in rows) / len(rows),
                   "sessions_arm_shorter": sum(1 for r in rows if r["x"]["n_seeds"] < r["y"]["n_seeds"]), "sessions_arm_longer": sum(1 for r in rows if r["x"]["n_seeds"] > r["y"]["n_seeds"])}
    # F3: tasks with a retry wait, and the ratio of totals without the pairs in which either side waited (sensitivity, secondary)
    keep = [r for r in rows if not (r["x"]["waited"] or r["y"]["waited"])]
    without = {"pairs_excluded": len(rows) - len(keep), "tasks_with_wait_arm": sum(1 for r in rows if r["x"]["waited"]), "tasks_with_wait_base": sum(1 for r in rows if r["y"]["waited"]),
               "pairs": len(keep), "ratio_of_totals": None, "lo": None, "hi": None}
    if keep:
        without["ratio_of_totals"] = _est(_stats(keep))["ratio_of_totals"]
        ivk, _nk = _cluster_boot(keep, "user", max(200, B // 4), random.Random(f"pilotP-analysis|{seed}|{x_name}/{y_name}|nowait"))
        ivk = ivk.get("ratio_of_totals")
        without["lo"], without["hi"] = (ivk["lo"], ivk["hi"]) if ivk else (None, None)
    # T4: tasks a provider 400 ended, and the ratio of totals without the pairs in which either side ended so (sensitivity, secondary; the primary ratio keeps them)
    keep4 = [r for r in rows if not (r["x"]["ended_400"] or r["y"]["ended_400"])]
    without400 = {"pairs_excluded": len(rows) - len(keep4), "tasks_ended_400_arm": sum(1 for r in rows if r["x"]["ended_400"]), "tasks_ended_400_base": sum(1 for r in rows if r["y"]["ended_400"]),
                  "pairs": len(keep4), "ratio_of_totals": None, "lo": None, "hi": None}
    if keep4 and len(keep4) < len(rows):
        without400["ratio_of_totals"] = _est(_stats(keep4))["ratio_of_totals"]
        iv4, _n4 = _cluster_boot(keep4, "user", max(200, B // 4), random.Random(f"pilotP-analysis|{seed}|{x_name}/{y_name}|no400"))
        iv4 = iv4.get("ratio_of_totals")
        without400["lo"], without400["hi"] = (iv4["lo"], iv4["hi"]) if iv4 else (None, None)
    res = {"contrast": f"{x_name}/{y_name}", "primary_bill": primary, "seed_counts": seed_counts, "without_waited": without, "without_provider_400": without400, "bill_variants": sweep, "pairs": len(rows), "users": len(users), "scenarios": len(scen), "sessions_per_user": S, **missing,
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


def control_report(a1_recs, controls, r=R_DEFAULT, o=O_DEFAULT, B=4000, seed=0, allow_mock=False):
    """F2 (CP4 audit, the human said yes): for each A1 drift control j, the bill ratio control_j / original A1 on the SAME fixed tasks (R1 cold start primary, the price sweep beside,
    task-level bootstrap interval), with request counts, cached shares and the share of attempts that met a 429 beside it. A control that has no valid record is listed as not run
    (for example when the hard cap ended the run first). Controls are never used as the A1 baseline of any contrast, store or seed plan. Estimation only."""
    out = []
    for c in controls:
        base = {"id": c["id"], "after_step": c.get("after_step"), "covers": list(c.get("covers") or []), "tasks_planned": len(c.get("tasks") or [])}
        full = load_arm_full(c.get("dirs") or [], "a1", r, o, allow_mock) if c.get("dirs") else {"records": {}, "unused": {}}
        recs = {t: v for t, v in full["records"].items() if not c.get("tasks") or t in set(c["tasks"])}
        rows = [{"task": t, "user": t, "scenario": t, "x": recs[t], "y": a1_recs[t]} for t in sorted(recs) if t in a1_recs]
        if not rows:
            out.append({**base, "status": "not run" if not recs else "no overlap with the original A1", "tasks_paired": 0})
            continue
        point = _est(_stats(rows))
        iv, _n = _cluster_boot(rows, "task", B, random.Random(f"pilotP-control|{seed}|{c['id']}"))
        sweep = {}
        for key in sorted(rows[0]["x"]["bills"]):
            rv = [{**q, "x": {**q["x"], "bill": q["x"]["bills"][key]}, "y": {**q["y"], "bill": q["y"]["bills"][key]}} for q in rows]
            e = _est(_stats(rv))["ratio_of_totals"]
            ivs, _m = _cluster_boot(rv, "task", max(200, B // 4), random.Random(f"pilotP-control|{seed}|{c['id']}|{key}"))
            ivr = ivs.get("ratio_of_totals")
            sweep[key] = {"ratio_of_totals": e, "lo": ivr and ivr["lo"], "hi": ivr and ivr["hi"]}

        def share(side, a, b):
            num, den = sum(q[side][a] for q in rows), sum(q[side][b] for q in rows)
            return (num / den) if den else None
        out.append({**base, "status": "run", "tasks_paired": len(rows), "tasks_missing": len(set(c.get("tasks") or recs) - {q["task"] for q in rows}),
                    "bill_ratio_cold_primary": point["ratio_of_totals"], "interval_tasks": iv.get("ratio_of_totals"), "bill_variants": sweep,
                    "requests": {"control": sum(q["x"]["requests"] for q in rows), "original_a1": sum(q["y"]["requests"] for q in rows)},
                    "cached_share": {"control": share("x", "cached", "prompt"), "original_a1": share("y", "cached", "prompt")},
                    "share_429_of_attempts": {"control": share("x", "n429", "attempts"), "original_a1": share("y", "n429", "attempts")},
                    "tasks_with_a_retry_wait": {"control": sum(1 for q in rows if q["x"]["waited"]), "original_a1": sum(1 for q in rows if q["y"]["waited"])},
                    "valid_records_not_used": full["unused"]})
    return out


# F1 (CP4 audit): the matched contrasts the arms were built for; every own arm against its matched placebo (m_own/m_plc is the plan's primary pair)
MATCHED_PAIRS = (("m_own", "m_plc"), ("m_own", "m_plc_own"), ("m_gate", "m_plc_gate"), ("m_all", "m_plc_all"), ("m_task", "m_plc_task"))


def analyse(manifest, arm_dirs, contrasts=None, r=R_DEFAULT, o=O_DEFAULT, B=4000, seed=0, base="a1", allow_mock=False, controls=None, seed_plan=None, store=None):
    """arm_dirs = {arm: [run dirs]}. Default contrasts: every arm against `base`, and every pair of MATCHED_PAIRS whose two arms exist (m_own/m_plc is the plan's primary pair).
    `controls` (F2, CP4 audit): [{"id": "ctl1", "after_step": ..., "covers": [arms that ran before it], "dirs": [run dirs], "tasks": [the fixed control tasks]}]: A1 re-runs on the
    same fixed tasks; each is compared with the original A1 on those tasks. They are NEVER the baseline of a contrast. Estimation only: nothing is corrected or thresholded."""
    if not D.check_hashed(manifest, "manifest_sha256"):
        raise AnalysisError("the manifest hash does not match its content")
    arms, detail = {}, {}
    for a, dirs in arm_dirs.items():
        full = load_arm_full(dirs, a, r, o, allow_mock)
        arms[a] = full["records"]
        detail[a] = {"valid_records": len(full["records"]), "run_directories": len(RS.ordered_dirs(dirs)), "valid_records_not_used": full["unused"],
                     "tasks_with_unplaceable_seeds": full["unplaceable"], "tasks_with_a_retry_wait": sum(1 for v in full["records"].values() if v["waited"]),
                     "tasks_ended_by_provider_400": sorted(t for t, v in full["records"].items() if v["ended_400"])}
    if contrasts is None:
        contrasts = [(a, base) for a in sorted(arms) if a != base]
        contrasts += [(x, y) for x, y in MATCHED_PAIRS if x in arms and y in arms]
    out = {"kind": "pilot-P analysis (estimation only)", "manifest_sha256": manifest["manifest_sha256"], "bill": {"r": r, "o": o, "sweep_r": list(R_SWEEP), "primary": f"cold start (R1): request 1 of every task priced uncached; r = {r:g} (R2)", "unit": "fresh-token equivalents"},
           "pipeline_test_only": bool(allow_mock),
           "bootstrap": {"B": B, "seed": seed, "unit": "percentile, 95%"}, "arms": {a: len(v) for a, v in sorted(arms.items())}, "arms_detail": detail,
           "contrasts": [contrast(manifest, arms, x, y, B, seed, f"cold@{r:g}") for x, y in contrasts],
           "base": base, "controls": control_report(arms.get(base, {}), controls or [], r, o, B, seed, allow_mock),
           "own_tool_overlap": own_tool_overlap(seed_plan, store) if (seed_plan and store) else None,
           "reading_rules": "estimates with intervals and the smallest resolvable effect; no pass/fail rule and no accuracy margin are applied; the pilot is labelled mechanism-level (E9)"}
    return out


def own_tool_overlap(seed_plan, store):
    """T2 (smoke 2 audit, AUTH-086), DESCRIPTIVE: per arm of the seed plan, how many of the seeds offered are tools the user also used in an EARLIER included session of the user's own
    store (the placebo `plc_pool` is the most popular tools of OTHER users, so it can offer a tool the user also uses; it is not changed, see the pre-registration). For m_own it is 1 by
    construction. {arm: {"seeds": n, "own_earlier": k, "share": k/n or None, "sessions": n, "sessions_with_any_own": n}}. Offline, no outcome is read."""
    users = store["users"]
    out = {}
    for sess in seed_plan["sessions"]:
        own = set()
        for e in users[sess["user"]]:
            if e.get("included") and e["k"] < sess["k"]:
                own |= set(e.get("tools") or [])
        for arm, offers in sess["offers"].items():
            o = out.setdefault(arm, {"seeds": 0, "own_earlier": 0, "sessions": 0, "sessions_with_any_own": 0})
            k = sum(1 for t in offers if t in own)
            o["seeds"] += len(offers)
            o["own_earlier"] += k
            o["sessions"] += 1
            o["sessions_with_any_own"] += 1 if k else 0
    for o in out.values():
        o["share"] = (o["own_earlier"] / o["seeds"]) if o["seeds"] else None
    return {a: out[a] for a in sorted(out)}


def fmt(p, digits=3):
    return "n/a" if p is None else f"{p:.{digits}f}"


def format_report(rep):
    lines = ([f"PIPELINE TEST ONLY: mock run directories; the numbers mean nothing"] if rep.get("pipeline_test_only") else []) + \
            [f"Pilot P analysis (estimation only); primary bill: {rep['bill']['primary']}, o={rep['bill']['o']}; sweep r {rep['bill']['sweep_r']}; arms {rep['arms']}"]
    for a_, dd in sorted(rep.get("arms_detail", {}).items()):
        lines.append(f"arm {a_}: {dd['valid_records']} valid records; tasks with a retry wait {dd['tasks_with_a_retry_wait']}; tasks ended by a provider 400 {len(dd['tasks_ended_by_provider_400'])}"
                     + (f" {dd['tasks_ended_by_provider_400']}" if dd["tasks_ended_by_provider_400"] else ""))
        if dd["valid_records_not_used"] or dd["tasks_with_unplaceable_seeds"]:
            lines.append(f"arm {a_}: {len(dd['valid_records_not_used'])} tasks had several valid records (the first complete one counts, mp_resume); "
                         f"{len(dd['tasks_with_unplaceable_seeds'])} tasks not run because seeds could not be placed (counted missing): {sorted(dd['tasks_with_unplaceable_seeds'])[:5]}")
    ov = rep.get("own_tool_overlap")
    if ov:
        lines.append("share of the seeds offered that are tools the user also used in an earlier session (descriptive; the pool placebo is the most popular tools of other users and is not changed): "
                     + "; ".join(f"{a} {v['own_earlier']}/{v['seeds']}" + (f" = {v['share']:.2f}" if v["share"] is not None else "") for a, v in ov.items() if a.startswith("m_plc")))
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
        sc = c.get("seed_counts")
        if sc:
            lines.append(f"  realised seeds per session (arm / base): {fmt(sc['arm_mean'], 2)} / {fmt(sc['base_mean'], 2)}; sessions where the arm has fewer / more seeds than the base: {sc['sessions_arm_shorter']} / {sc['sessions_arm_longer']}")
        w4 = c.get("without_provider_400")
        if w4:
            lines.append(f"  tasks ended by a provider 400 (arm / base): {w4['tasks_ended_400_arm']} / {w4['tasks_ended_400_base']}; bill ratio of totals without those {w4['pairs_excluded']} pairs "
                         + (f"{fmt(w4['ratio_of_totals'])} ({fmt(w4['lo'])} to {fmt(w4['hi'])}; {w4['pairs']} pairs; sensitivity, secondary; the ratio above keeps them)" if w4["pairs_excluded"] else "(none excluded: the ratio above is the ratio without them)"))
        ww = c.get("without_waited")
        if ww:
            lines.append(f"  tasks with a retry wait (arm / base): {ww['tasks_with_wait_arm']} / {ww['tasks_with_wait_base']}; bill ratio of totals without those {ww['pairs_excluded']} pairs "
                         f"{fmt(ww['ratio_of_totals'])} ({fmt(ww['lo'])} to {fmt(ww['hi'])}; {ww['pairs']} pairs; sensitivity, secondary)")
        x_arm, y_arm = c["contrast"].split("/")
        if y_arm == rep.get("base", "a1"):
            for ct in rep.get("controls", []):
                if x_arm in ct["covers"]:
                    if ct["status"] != "run":
                        lines.append(f"  A1 drift control {ct['id']} (after {ct['after_step']}): {ct['status']}")
                    else:
                        iu_ = ct["interval_tasks"]
                        lines.append(f"  A1 drift control {ct['id']} (after {ct['after_step']}, the same {ct['tasks_paired']} tasks re-run): control / original A1 = {fmt(ct['bill_ratio_cold_primary'])} "
                                     f"({fmt(iu_ and iu_['lo'])} to {fmt(iu_ and iu_['hi'])}, task bootstrap); requests {ct['requests']['control']} / {ct['requests']['original_a1']}; "
                                     f"cached share {fmt(ct['cached_share']['control'])} / {fmt(ct['cached_share']['original_a1'])}; 429 share {fmt(ct['share_429_of_attempts']['control'])} / {fmt(ct['share_429_of_attempts']['original_a1'])}")
        sd = c["success_descriptive"]
        lines.append(f"  success difference {fmt(sd['difference'])}  users {fmt(sd['interval_users'] and sd['interval_users']['lo'])} to {fmt(sd['interval_users'] and sd['interval_users']['hi'])}")
    for ct in rep.get("controls", []):
        if ct["status"] != "run":
            lines.append(f"\nA1 drift control {ct['id']} (after {ct['after_step']}): {ct['status']}")
        else:
            iu_ = ct["interval_tasks"]
            lines.append(f"\nA1 drift control {ct['id']} (after {ct['after_step']}): {ct['tasks_paired']} of {ct['tasks_planned']} fixed tasks paired with the original A1; control / original A1 bill ratio "
                         f"{fmt(ct['bill_ratio_cold_primary'])} ({fmt(iu_ and iu_['lo'])} to {fmt(iu_ and iu_['hi'])}, task bootstrap; by price list "
                         + "; ".join(f"{k} {fmt(v['ratio_of_totals'])}" for k, v in sorted(ct["bill_variants"].items())) + "); estimation only, nothing is corrected")
    return "\n".join(lines)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--arm", action="append", required=True, help="ARM=DIR[,DIR...] (repeat); the base arm is a1")
    ap.add_argument("--contrast", action="append", default=None, help="X/Y (repeat); default: every arm against a1 and m_own/m_plc")
    ap.add_argument("--controls-json", default=None, help="F2: the A1 drift controls (mp_driver.py controls --out): [{id, after_step, covers, dirs, tasks}]")
    ap.add_argument("--seed-plan", default=None, help="T2: the population's seed plan (work/pop-<p>/seed-plan.json); with --store it adds the own-tool overlap line of every arm")
    ap.add_argument("--store", default=None, help="T2: the population's store (work/pop-<p>/store.json)")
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
    ctl = json.load(open(a.controls_json)) if a.controls_json else None
    rep = analyse(man, arm_dirs, cons, a.r, a.o, a.B, a.seed, allow_mock=a.allow_mock_pipeline_test, controls=ctl,
                  seed_plan=json.load(open(a.seed_plan)) if a.seed_plan and a.store else None, store=json.load(open(a.store)) if a.seed_plan and a.store else None)
    with open(a.out, "w") as f:
        json.dump(rep, f, indent=1, sort_keys=True)
        f.write("\n")
    print(format_report(rep))
