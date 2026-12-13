#!/usr/bin/env python3
"""WS4 evaluation analysis (RQ programme, AUTH-078). Offline; standard library only; no model request.

Reads run folders in the Stage C format (per folder: stats.json["tasks"], evaluation.json["individual"], trace/calls.jsonl with one row per
request: task, id, status, prompt, cached, completion, n_tools, ts) and writes every estimate the protocol pre-declares
(inputs/rq/ws4/PROTOCOL-DRAFT.md section 9). Estimation only: no accuracy margin is chosen; the interval is reported against the candidate margins.

  python3 -I eval_analyze.py analyze --runs DIR --prefix PFX --arms a1,pol,bsf,pol_noexp,pol_noctl,pol_fixcfg
                             [--contrasts pol:a1,bsf:a1,pol:bsf,pol_noexp:pol,...] [--passes 1,2] [--boot 2000] [--seed 20261213] [--out F]
  python3 -I eval_analyze.py power   --runs DIR --prefix PFX --base a1 --arms ta,a1s,h [--hard-min-difficulty 2 --dev-root DIR] [--out F]

Run folders are discovered as RUNS/PFX-ARM-p<pass>-* (Stage C: scds-c1-a1-p1-c0, rerun folders -r2 ... -r30; a rerun only fills tasks the earlier
folder lacks; tasks whose record carries exception "Stop" were interrupted by a process stop and are skipped, as in Stage C).
Bill unit: fresh input 1; cached input r (reference 0.08); output OUT_W (reference 4); ratio of sums over matched task-passes, numerator = the first
arm of a contrast; scenario (task id without the _N suffix) is the resampling cluster.
Interface assumption to confirm with WS5: a policy stop is recorded in stats.json "terminated" as a string starting with "policy"."""
import collections, glob, json, math, os, random, re, statistics, sys

R_REF, OUT_W = 0.08, 4.0
SWEEP_R = [0.025, 0.05, 0.08, 0.1, 0.25, 0.5, 1.0]
SWEEP_OUT = [1.0, 2.0, 4.0, 8.0]
MARGINS = (0.05, 0.075, 0.10)
COMPLETED = ("completed_called", "completed", "")


# ---------------------------------------------------------------- loading
def _natkey(name):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", name)]


def discover(runs, prefix, arm, passes=(1, 2)):
    out = []
    for p in passes:
        pat = re.compile("^" + re.escape(f"{prefix}-{arm}-p{p}") + r"(-[A-Za-z0-9]+)*$")
        for d in sorted(glob.glob(os.path.join(runs, f"{prefix}-{arm}-p{p}*")), key=lambda s: _natkey(os.path.basename(s))):
            if os.path.isdir(d) and pat.match(os.path.basename(d)): out.append((p, d))
    return out


def load_arm(runs, prefix, arm, passes=(1, 2)):
    """{(pass, task): record}; a rerun folder fills only tasks the first lacks."""
    out = {}
    for p, d in discover(runs, prefix, arm, passes):
        try: st = json.load(open(d + "/stats.json"))["tasks"]
        except Exception: continue
        try: ev = json.load(open(d + "/evaluation.json"))["individual"]
        except Exception: ev = {}
        rows = collections.defaultdict(list)
        try:
            for l in open(d + "/trace/calls.jsonl"):
                r = json.loads(l); rows[r["task"]].append(r)
        except Exception: pass
        for tid, rec in st.items():
            if rec.get("exception") == "Stop" or (p, tid) in out: continue
            rs = sorted(rows.get(tid, []), key=lambda r: int(str(r["id"]).rsplit("-", 1)[1]))
            ok = [{"prompt": r.get("prompt") or 0, "cached": r.get("cached") or 0, "completion": r.get("completion") or 0, "n_tools": r.get("n_tools"), "ts": r.get("ts")} for r in rs if r.get("status") == "ok"]
            term = str(rec.get("terminated", "") or "")
            out[(p, tid)] = {"ok": ok, "n_all": len(rs), "success": bool(ev.get(tid, {}).get("success")), "term": term, "scen": tid.split("_")[0],
                             "exception": bool(rec.get("exception")) and not rec.get("refused_400"), "refused": bool(rec.get("refused_400")),
                             "place_order": any("place_order" in str(n) for n in (rec.get("called_names") or [])),
                             "policy_stop": term.startswith("policy") or "policy_stop" in term, "difficulty": (ev.get(tid) or {}).get("difficulty")}
    return out


# ---------------------------------------------------------------- bill and classes
def bill(x, r=R_REF, out_w=OUT_W, cold_first=False):
    """Bill of one task-pass record. cold_first: the first request counts fully fresh, and so does the second if the first made no tool declaration
    (n_tools == 0: a predictor request, as in Stage C's H cold start)."""
    s = 0.0; ok = x["ok"]; ncold = 0
    if cold_first and ok: ncold = 2 if (ok[0].get("n_tools") == 0 and len(ok) > 1) else 1
    for i, q in enumerate(ok):
        c = 0 if i < ncold else q["cached"]
        s += (q["prompt"] - c) + r * c + out_w * q["completion"]
    return s


def klass(x):
    """completed | policy_stop | capped (step or task cap, context refusal, harness exception: any other non-completed end)."""
    if x["policy_stop"]: return "policy_stop"
    if x["term"] in COMPLETED and not x["exception"] and not x["refused"]: return "completed"
    return "capped"


def runaway(x): return klass(x) != "completed"      # a policy stop counts as a prevented runaway in the stratification and is reported separately


# ---------------------------------------------------------------- statistics
def _clusters(keys, scen):
    c = collections.defaultdict(list)
    for k in keys: c[scen(k)].append(k)
    return c


def ratio_est(A, B, keys, f):
    d = sum(f(B[k]) for k in keys)
    return sum(f(A[k]) for k in keys) / d if d else float("nan")


def ratio_ci(A, B, f, keys=None, boot=2000, seed=7):
    keys = sorted(set(A) & set(B)) if keys is None else sorted(keys)
    if not keys: return None
    sc = _clusters(keys, lambda k: A[k]["scen"]); cl = sorted(sc)
    est = ratio_est(A, B, keys, f)
    rnd = random.Random(seed); bs = []
    for _ in range(boot):
        ks = [k for c in (rnd.choice(cl) for _ in cl) for k in sc[c]]; v = ratio_est(A, B, ks, f)
        if v == v: bs.append(v)
    bs.sort()
    loo = []
    for c in cl:
        ks = [k for cc in cl if cc != c for k in sc[cc]]
        if ks: loo.append(ratio_est(A, B, ks, f))
    G = len(cl); sb = sum(f(B[k]) for k in keys)
    se = math.sqrt(G / (G - 1) * sum((sum(f(A[k]) for k in sc[c]) - est * sum(f(B[k]) for k in sc[c])) ** 2 for c in cl)) / sb if G > 1 and sb else float("nan")
    return {"n_task_passes": len(keys), "clusters": G, "ratio": round(est, 4), "boot95": [round(bs[int(.025 * len(bs))], 4), round(bs[max(0, int(.975 * len(bs)) - 1)], 4)] if bs else None,
            "se_ratio_linearised": round(se, 4), "loo_min_max": [round(min(loo), 4), round(max(loo), 4)] if loo else None}


_T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 12: 2.179, 15: 2.131, 18: 2.101, 20: 2.086, 25: 2.060, 30: 2.042, 40: 2.021, 60: 2.000, 120: 1.980}


def _t975(df):
    if df < 1: return float("nan")
    for k in sorted(_T975):
        if df <= k: return _T975[k]
    return 1.96


def acc_diff(A, B, keys=None, boot=2000, seed=7):
    """success(A) - success(B) per matched task-pass, scenario-clustered. Reported against the candidate margins; no margin is chosen."""
    keys = sorted(set(A) & set(B)) if keys is None else sorted(keys)
    if not keys: return None
    sc = _clusters(keys, lambda k: A[k]["scen"]); cl = sorted(sc); G = len(cl)
    d = lambda ks: sum(int(A[k]["success"]) - int(B[k]["success"]) for k in ks) / len(ks)
    est = d(keys); rnd = random.Random(seed)
    bs = sorted(d([k for c in (rnd.choice(cl) for _ in cl) for k in sc[c]]) for _ in range(boot))
    n = len(keys)
    se = math.sqrt(G / (G - 1) * sum((sum(int(A[k]["success"]) - int(B[k]["success"]) for k in sc[c]) - est * len(sc[c])) ** 2 for c in cl)) / n if G > 1 else float("nan")
    t = _t975(G - 1); lo_t, hi_t = est - t * se, est + t * se
    only_a = sum(1 for k in keys if A[k]["success"] and not B[k]["success"]); only_b = sum(1 for k in keys if B[k]["success"] and not A[k]["success"])
    lo_b, hi_b = bs[int(.025 * boot)], bs[int(.975 * boot) - 1]
    return {"n_task_passes": n, "clusters": G, "acc_A": round(sum(int(A[k]["success"]) for k in keys) / n, 4), "acc_B": round(sum(int(B[k]["success"]) for k in keys) / n, 4),
            "diff": round(est, 4), "boot95": [round(lo_b, 4), round(hi_b, 4)], "se_cluster": round(se, 4), "t95": [round(lo_t, 4), round(hi_t, 4)],
            "only_A_succeeds": only_a, "only_B_succeeds": only_b,
            "vs_margins": {str(m): {"boot_lower_above_-m": lo_b > -m, "t_lower_above_-m": lo_t > -m, "point_above_-m": est > -m} for m in MARGINS},
            "note": "estimation only; 'lower_above_-m' = the 95% interval excludes a loss of m or more; no margin is chosen"}


# ---------------------------------------------------------------- variance components (balanced scenario x task x pass)
def nested_components(vals):
    """vals: {(scenario, task, pass): number}. Balanced-design moment (ANOVA) estimators of sigma_s2 (scenario), sigma_t2 (task within scenario,
    persistent across passes), sigma_p2 (pass noise within task). Unbalanced cells are dropped to the modal shape. Negative estimates truncated at 0."""
    byst = collections.defaultdict(dict)
    for (s, t, p), v in vals.items(): byst[s].setdefault(t, {})[p] = v
    if not byst: return None
    P = collections.Counter(len(v) for s in byst.values() for v in s.values()).most_common(1)[0][0]
    T = collections.Counter(len(s) for s in byst.values()).most_common(1)[0][0]
    S = {s: {t: v for t, v in ts.items() if len(v) == P} for s, ts in byst.items()}
    S = {s: ts for s, ts in S.items() if len(ts) == T}
    n_s = len(S)
    if n_s < 2: return None
    tm = {s: {t: sum(v.values()) / P for t, v in ts.items()} for s, ts in S.items()}
    sm = {s: sum(m.values()) / T for s, m in tm.items()}; gm = sum(sm.values()) / n_s
    ms_p = (sum((x - tm[s][t]) ** 2 for s, ts in S.items() for t, v in ts.items() for x in v.values()) / (n_s * T * (P - 1))) if P > 1 else 0.0
    ms_t = (P * sum((tm[s][t] - sm[s]) ** 2 for s in S for t in S[s]) / (n_s * (T - 1))) if T > 1 else 0.0
    ms_s = P * T * sum((sm[s] - gm) ** 2 for s in S) / (n_s - 1)
    sp = ms_p if P > 1 else 0.0
    st = max(0.0, (ms_t - ms_p) / P) if (P > 1 and T > 1) else (max(0.0, ms_t) / P if T > 1 else 0.0)
    ss = max(0.0, (ms_s - ms_t) / (P * T)) if T > 1 else max(0.0, ms_s / P)
    c = {"scenarios": n_s, "tasks_per_scenario": T, "passes": P, "sigma_scenario2": ss, "sigma_task2": st, "sigma_pass2": sp, "mean": gm}
    c["var_cluster_mean_at_stored_design"] = ms_s / (P * T)          # exact (untruncated) variance of a scenario mean at the stored design
    return c


def project_var_cluster_mean(comp, T=3, P=1):
    """Variance of the mean over one scenario's T tasks x P passes. Anchored on the exact variance at the stored design (no truncation bias) and moved to P
    passes by the pass-noise term: V(P) = V_stored + sigma_p2/T * (1/P - 1/P_stored). With all components positive this equals sigma_s2 + sigma_t2/T + sigma_p2/(T P)."""
    Ps = comp["passes"]
    return max(1e-12, comp["var_cluster_mean_at_stored_design"] + comp["sigma_pass2"] / T * (1.0 / P - 1.0 / Ps))


def se_at(comp, G, T=3, P=1, se_inflation=1.0):
    """Standard error of a ratio (or difference) from G scenarios x T tasks x P passes; se_inflation multiplies the SE (harder population)."""
    return se_inflation * math.sqrt(project_var_cluster_mean(comp, T, P) / G)


def bill_components(A, B, r=R_REF):
    """Components of the linearised residual e = (bill_B - R * bill_A) / mean(bill_A) for R = sum B / sum A over matched task-passes (B comparator, A base).
    SE(R) at G scenarios = sqrt(var_cluster_mean / G); SE(log R) = SE(R) / R."""
    keys = sorted(set(A) & set(B))
    if not keys: return None
    a = {k: bill(A[k], r) for k in keys}; b = {k: bill(B[k], r) for k in keys}
    R = sum(b.values()) / sum(a.values()); ma = sum(a.values()) / len(keys)
    c = nested_components({(k[1].split("_")[0], k[1], k[0]): (b[k] - R * a[k]) / ma for k in keys})
    if c: c["R"] = R
    return c


def acc_components(A, B):
    keys = sorted(set(A) & set(B))
    return nested_components({(k[1].split("_")[0], k[1], k[0]): int(B[k]["success"]) - int(A[k]["success"]) for k in keys}) if keys else None


def _phi(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def design_row(comp_bill, comp_acc, G, P, se_infl=1.0, acc_infl=1.0, R_true=1.0, z=1.96, zp=0.8416):
    se_log = se_at(comp_bill, G, 3, P, se_infl) / R_true
    se_a = se_at(comp_acc, G, 3, P, acc_infl)
    return {"G": G, "tasks": 3 * G, "P": P, "se_log_ratio": round(se_log, 4), "halfwidth_ratio_pct": round(100 * z * se_log, 1),
            "min_detectable_saving_pct_80power": round(100 * (1 - math.exp(-(z + zp) * se_log)), 1),
            "p_interval_excludes_1_if_true_saving_10pct": round(_phi(-math.log(0.9) / se_log - z), 3),
            "acc_se": round(se_a, 4), "acc_halfwidth_95": round(z * se_a, 4), "acc_upper_bound_loss_one_sided_95": round(1.645 * se_a, 4)}


# ---------------------------------------------------------------- analysis driver
def arm_summary(d):
    n = len(d)
    if not n: return None
    cls = collections.Counter(klass(x) for x in d.values())
    unc = [x for x in d.values() if klass(x) == "completed"]
    P = sum(q["prompt"] for x in d.values() for q in x["ok"]); C = sum(q["cached"] for x in d.values() for q in x["ok"])
    tot = sum(bill(x) for x in d.values())
    return {"task_passes": n, "success": sum(int(x["success"]) for x in d.values()), "success_rate": round(sum(int(x["success"]) for x in d.values()) / n, 4), "completed": cls["completed"], "capped": cls["capped"], "policy_stop": cls["policy_stop"],
            "cap_rate": round(cls["capped"] / n, 4), "runaway_or_stop_rate": round((cls["capped"] + cls["policy_stop"]) / n, 4),
            "mean_bill_all": round(tot / n, 1), "mean_bill_completed": round(sum(bill(x) for x in unc) / len(unc), 1) if unc else None,
            "mean_bill_capped": round(statistics.mean([bill(x) for x in d.values() if klass(x) == "capped"]), 1) if cls["capped"] else None,
            "share_of_bill_in_capped": round(sum(bill(x) for x in d.values() if klass(x) == "capped") / tot, 4) if tot else None,
            "requests_per_task_pass": round(sum(len(x["ok"]) for x in d.values()) / n, 2), "error_rows": sum(x["n_all"] - len(x["ok"]) for x in d.values()),
            "cached_share": round(C / P, 4) if P else None, "harness_exceptions": sum(1 for x in d.values() if x["exception"]), "context_refusals": sum(1 for x in d.values() if x["refused"]),
            "place_order_attempted_task_passes": sum(1 for x in d.values() if x["place_order"])}


def pass_noise(d):
    """Stage C definitions: S = |bill pass1 - bill pass2| / mean pass bill over tasks with both passes; flips = tasks whose success differs between passes."""
    ts = sorted({t for (_, t) in d}); both = [t for t in ts if (1, t) in d and (2, t) in d]
    if not both: return None
    b1 = sum(bill(d[(1, t)]) for t in both); b2 = sum(bill(d[(2, t)]) for t in both)
    return {"tasks_with_two_passes": len(both), "flips": sum(d[(1, t)]["success"] != d[(2, t)]["success"] for t in both), "S_bill": round(abs(b1 - b2) / (0.5 * (b1 + b2)), 4) if (b1 + b2) else None}


def _round_comp(c): return None if not c else {k: (round(v, 5) if isinstance(v, float) else v) for k, v in c.items()}


def contrast(A, B, boot, seed):
    keys = sorted(set(A) & set(B))
    if not keys: return None
    q = max(50, boot // 4)
    rep = {"matched_task_passes": len(keys), "scenarios": len({k[1].split("_")[0] for k in keys})}
    rep["headline_bill_ratio_ref"] = ratio_ci(A, B, lambda x: bill(x, R_REF), keys, boot, seed)          # numerator = the arm, denominator = the comparator
    rep["accuracy_difference"] = acc_diff(A, B, keys, boot, seed)
    rep["two_part"] = {"cap_rate_A": round(sum(klass(A[k]) == "capped" for k in keys) / len(keys), 4), "cap_rate_B": round(sum(klass(B[k]) == "capped" for k in keys) / len(keys), 4),
                       "policy_stop_rate_A": round(sum(klass(A[k]) == "policy_stop" for k in keys) / len(keys), 4)}
    for nm, X in (("A", A), ("B", B)):
        u = [k for k in keys if klass(X[k]) == "completed"]
        rep["two_part"][f"mean_bill_completed_{nm}"] = round(sum(bill(X[k]) for k in u) / len(u), 1) if u else None
    rt = {t for (_, t) in keys if any(runaway(X[(p, t)]) for X in (A, B) for p in (1, 2) if (p, t) in X)}
    nev = [k for k in keys if k[1] not in rt]; prone = [k for k in keys if k[1] in rt]
    rep["strata"] = {"never_capped_tasks": len({k[1] for k in nev}), "cap_prone_tasks": len(rt),
                     "never_capped_ratio_ref": ratio_ci(A, B, lambda x: bill(x, R_REF), nev, boot, seed) if nev else None,
                     "cap_prone_ratio_ref": ratio_ci(A, B, lambda x: bill(x, R_REF), prone, boot, seed) if prone else None}
    rep["price_sweep_r"] = {f"r={r}": ratio_ci(A, B, lambda x, r=r: bill(x, r), keys, q, seed) for r in SWEEP_R}
    rep["output_weight_sweep"] = {f"w={w}": round(ratio_est(A, B, keys, lambda x, w=w: bill(x, R_REF, w)), 4) for w in SWEEP_OUT}
    rep["cold_first_request"] = ratio_ci(A, B, lambda x: bill(x, R_REF, cold_first=True), keys, q, seed)
    rep["cold_minus_warm_ratio"] = round(rep["cold_first_request"]["ratio"] - rep["headline_bill_ratio_ref"]["ratio"], 4) if rep["cold_first_request"] else None
    rr = []
    for t in sorted({t for (_, t) in keys}):
        pp = [p for p in (1, 2) if (p, t) in A and (p, t) in B]
        a = sum(bill(A[(p, t)]) for p in pp); b = sum(bill(B[(p, t)]) for p in pp)
        if b > 0: rr.append(a / b)
    rep["median_task_ratio"] = round(statistics.median(rr), 4) if rr else None
    po = {t for (_, t) in keys if any(X[(p, t)]["place_order"] for X in (A, B) for p in (1, 2) if (p, t) in X)}
    if po:
        ks = [k for k in keys if k[1] not in po]
        rep["excluding_place_order_tasks"] = {"tasks_excluded": len(po), "bill_ratio_ref": ratio_ci(A, B, lambda x: bill(x, R_REF), ks, q, seed) if ks else None, "accuracy_difference": acc_diff(A, B, ks, q, seed) if ks else None}
    rep["variance_components_observed"] = {"bill": _round_comp(bill_components(B, A)), "accuracy": _round_comp(acc_components(B, A))}
    return rep


def contemporaneity(data):
    """Spread (hours) of the first-request timestamps of the arms that ran the same task-pass: median and maximum; and the share of the overall time span shared by all arms."""
    import datetime
    f = lambda s: datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").timestamp()
    first = collections.defaultdict(dict); span = {}
    for arm, d in data.items():
        ts = []
        for k, x in d.items():
            if x["ok"] and x["ok"][0].get("ts"):
                try: t = f(x["ok"][0]["ts"])
                except Exception: continue
                first[k][arm] = t; ts.append(t)
        if ts: span[arm] = (min(ts), max(ts))
    sp = [(max(v.values()) - min(v.values())) / 3600 for v in first.values() if len(v) > 1]
    ov = None
    if len(span) > 1:
        lo = max(v[0] for v in span.values()); hi = min(v[1] for v in span.values()); tot = max(v[1] for v in span.values()) - min(v[0] for v in span.values())
        ov = round(max(0.0, hi - lo) / tot, 3) if tot else 1.0
    return {"task_passes_with_two_or_more_arms": len(sp), "median_spread_h": round(statistics.median(sp), 2) if sp else None, "max_spread_h": round(max(sp), 2) if sp else None, "shared_time_span_share": ov}


def analyze(runs, prefix, arms, contrasts, passes=(1, 2), boot=2000, seed=20261213):
    def _load(tok):      # lead 2026-12-13: "ARM@PREFIX" loads ARM from PREFIX (ablation arms run under their own phase label, e.g. pol_noexp@scds-c1x); the label is the token
        arm, _, pfx = tok.partition("@")
        return load_arm(runs, pfx or prefix, arm, passes)
    data = {a: _load(a) for a in arms}
    rep = {"prefix": prefix, "arms": {a: arm_summary(d) for a, d in data.items()}, "pass_to_pass": {a: pass_noise(d) for a, d in data.items()},
           "contemporaneity": contemporaneity({a: d for a, d in data.items() if d}), "contrasts": {}, "estimation_only": True, "margins_reported_against": list(MARGINS)}
    for x, y in contrasts:
        if data.get(x) and data.get(y): rep["contrasts"][f"{x}/{y}"] = contrast(data[x], data[y], boot, seed)
    return rep


def power(runs, prefix, base, arms, passes=(1, 2), hard=None):
    """Variance components from stored runs; hard = set of task ids (e.g. difficulty >= 2) for the harder-population estimate."""
    B0 = load_arm(runs, prefix, base, passes); rep = {"base": base, "arms": {}}
    sub = lambda D, f: {k: v for k, v in D.items() if f(k[1])}
    for a in arms:
        X = load_arm(runs, prefix, a, passes)
        if not X or not B0: continue
        keys = set(B0) & set(X)
        rt = {t for (_, t) in keys if any(runaway(Z[(p, t)]) for Z in (B0, X) for p in (1, 2) if (p, t) in Z)}
        e = {"bill_all": _round_comp(bill_components(B0, X)), "acc_all": _round_comp(acc_components(B0, X)),
             "bill_never_capped": _round_comp(bill_components(sub(B0, lambda t: t not in rt), sub(X, lambda t: t not in rt)))}
        if hard is not None:
            e["bill_hard"] = _round_comp(bill_components(sub(B0, lambda t: t in hard), sub(X, lambda t: t in hard)))
            e["acc_hard"] = _round_comp(acc_components(sub(B0, lambda t: t in hard), sub(X, lambda t: t in hard)))
        r = ratio_ci(X, B0, lambda x: bill(x, R_REF), None, 400, 7)
        e["direct_se_log_ratio_at_stored_design"] = round(r["se_ratio_linearised"] / r["ratio"], 4); e["ratio_at_stored_design"] = r["ratio"]; e["scenarios"] = r["clusters"]
        e["cap_rate"] = {base: arm_summary(B0)["cap_rate"], a: arm_summary(X)["cap_rate"]}
        rep["arms"][a] = e
    return rep


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analyze"); a.add_argument("--runs", required=True); a.add_argument("--prefix", required=True); a.add_argument("--arms", required=True); a.add_argument("--contrasts", default="")
    a.add_argument("--passes", default="1,2"); a.add_argument("--boot", type=int, default=2000); a.add_argument("--seed", type=int, default=20261213); a.add_argument("--out")
    p = sub.add_parser("power"); p.add_argument("--runs", required=True); p.add_argument("--prefix", required=True); p.add_argument("--base", required=True); p.add_argument("--arms", required=True)
    p.add_argument("--hard-min-difficulty", type=int); p.add_argument("--dev-root"); p.add_argument("--out")
    args = ap.parse_args(argv)
    if args.cmd == "analyze":
        arms = args.arms.split(","); cons = [tuple(c.split(":")) for c in args.contrasts.split(",") if c] or [(x, arms[0]) for x in arms[1:]]
        rep = analyze(args.runs, args.prefix, arms, cons, tuple(int(x) for x in args.passes.split(",")), args.boot, args.seed)
    else:
        hard = None
        if args.hard_min_difficulty and args.dev_root:
            hard = set()
            for l in open(os.path.join(args.dev_root, "data/datasets/dev.txt")):
                t = l.strip()
                if t and json.load(open(os.path.join(args.dev_root, f"data/tasks/{t}/ground_truth/metadata.json")))["difficulty"] >= args.hard_min_difficulty: hard.add(t)
        rep = power(args.runs, args.prefix, args.base, args.arms.split(","), hard=hard)
    txt = json.dumps(rep, indent=1)
    if args.out: open(args.out, "w").write(txt + "\n")
    else: print(txt)


if __name__ == "__main__":
    main(sys.argv[1:])
