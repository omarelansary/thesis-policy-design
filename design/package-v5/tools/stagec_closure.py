#!/usr/bin/env python3
"""Stage C closure checks (AUTH-077, INT-T-132; offline; reads run folders and ledgers only; no model request).
  python3 -I tools/stagec_closure.py MODELTAG --out F      MODELTAG dsflash | gptoss
Sections: reconciliation (ledgers against traces), VC1 to VC4, P3 formal score, the earlier studies' reading rules (S and F; applied
post hoc, Stage C did not pre-declare them), robustness of the bill contrasts (jointly successful pairs; capped or refused excluded;
bill per success; capped share of the bill), H's predictor, and the selector re-analysis (deployable menus, cross-pass validation,
per-task stability, LOSO with the decision-time feature). Reuses stagec_analysis.load / bill / pair_stats / acc_pair unchanged."""
import collections, glob, json, math, os, random, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stagec_analysis as SA

WS = SA.WS; PH = WS + "/design/package-v5/inputs/stagec/phase-"
EARLIER_S_A1 = {"main study OpenRouter A1": 0.07, "D4 ScaDS A1": 0.08, "DeepSeek study A1": 0.27, "A0 DeepSeek A1": 0.267}
ORACLE_ARMS = {"a1s", "a1sp", "x0"}          # need the task's needed-tool list (ground truth) at decision time
DEPLOYABLE = ["a1", "ta", "h"]               # need nothing beyond the task text (H's predictor is a model call on the task text)


def spearman(x, y):
    def rk(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
            for k in range(i, j + 1): r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    if len(x) < 3: return None
    a, b = rk(x), rk(y); ma, mb = statistics.mean(a), statistics.mean(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b)); den = math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b))
    return round(num / den, 3) if den else None


def capped(x): return str(x["rec"].get("terminated", "")) not in ("completed_called", "completed", "")


def boot_ratio_of_means(keys, scen, fnum, fden, B=2000, seed=11):
    sc = collections.defaultdict(list)
    for k in keys: sc[scen(k)].append(k)
    cl = sorted(sc); rnd = random.Random(seed); out = []
    def val(ks):
        d = sum(fden(k) for k in ks)
        return sum(fnum(k) for k in ks) / d if d else float("nan")
    est = val(keys)
    for _ in range(B):
        v = val([k for c in (rnd.choice(cl) for _ in cl) for k in sc[c]])
        if v == v: out.append(v)
    out.sort()
    return {"estimate": round(est, 3), "boot95": (round(out[int(.025 * len(out))], 3), round(out[int(.975 * len(out)) - 1], 3)) if out else None, "n": len(keys), "clusters": len(cl)}


def main(mt, outp):
    data = {a: SA.load(mt, a, "c1") for a in SA.ARMS}; m = SA.M[mt]; rep = {"model": mt, "note": "closure checks; offline; AUTH-077"}
    # 1. reconciliation: ledger attempts (pending rows) against trace rows, per tag, and over the phase directory
    led = collections.Counter(); done = collections.Counter()
    for f in glob.glob(PH + mt + "/ledger-*.jsonl"):
        tag = os.path.basename(f)[7:-6]
        for l in open(f):
            r = json.loads(l)
            if r.get("kind") == "pending": led[tag] += 1
            elif r.get("kind") == "done": done[tag] += 1
    tr = collections.Counter(); st = collections.Counter(); usage_missing = 0
    for d in glob.glob(f"{SA.RUNS}/sc{m}-c[01]-*"):
        tag = os.path.basename(d)
        if os.path.exists(d + "/trace/calls.jsonl"):
            for l in open(d + "/trace/calls.jsonl"):
                r = json.loads(l); tr[tag] += 1; st[r.get("status")] += 1
                if r.get("status") == "ok" and (r.get("prompt") is None or r.get("completion") is None): usage_missing += 1
    run_tags = set(tr); mism = {t: (led.get(t, 0), tr.get(t, 0)) for t in run_tags | {t for t in led if not t.startswith("probe")} if led.get(t, 0) != tr.get(t, 0)}
    rep["reconciliation"] = {"ledger_attempts_all": sum(led.values()), "ledger_attempts_probes": sum(v for t, v in led.items() if t.startswith("probe")), "ledger_attempts_runs": sum(v for t, v in led.items() if not t.startswith("probe")),
                             "ledger_done_runs": sum(v for t, v in done.items() if not t.startswith("probe")), "trace_rows_runs": sum(tr.values()), "trace_status": dict(st), "tags_where_ledger_differs_from_trace": mism,
                             "used_in_analysis_ok_rows": {a: sum(len(x["ok"]) for x in data[a].values()) for a in SA.ARMS}, "used_in_analysis_all_rows": {a: sum(x["n_all"] for x in data[a].values()) for a in SA.ARMS}}
    # 2. VC1 to VC3
    vc1 = {}
    for a in SA.ARMS:
        bad = []; sizes = collections.Counter()
        for k, x in data[a].items():
            rs = x["ok"]; dec = x["rec"].get("declared")
            if not rs: continue
            body = rs[1:] if a == "h" else rs
            if a == "h" and rs[0]["n_tools"] != 0: bad.append((k, "predictor request declares tools"))
            if not body: bad.append((k, f"no agent request after the predictor (exception {x['rec'].get('exception')})")); continue
            if a == "ta":
                ns = [r["n_tools"] for r in body]
                if ns[0] != 17 or any(q < p for p, q in zip(ns, ns[1:])): bad.append((k, "TA array not starting at 17 or shrinking"))
                sizes[max(ns)] += 1
            else:
                ns = {r["n_tools"] for r in body}
                if len(ns) != 1 or (dec is not None and ns != {dec}): bad.append((k, f"declared {dec}, observed {sorted(ns)}"))
                sizes[next(iter(ns))] += 1
            if a == "a1" and {r["n_tools"] for r in body} != {17}: bad.append((k, "A1 not 17"))
            if a == "x0" and {r["n_tools"] for r in body} != {20}: bad.append((k, "X0 not 20"))
            if a == "k0" and {r["n_tools"] for r in body} != {469}: bad.append((k, "K0 not 469"))
        vc1[a] = {"task_passes": len(data[a]), "violations": len(bad), "examples": [f"{k}: {why}" for k, why in bad[:5]], "declared_size_min_median_max": (min(sizes), statistics.median(list(sizes.elements())), max(sizes)) if sizes else None}
    rep["VC1_declared_tool_count"] = vc1
    rep["VC2_billing"] = {"ok_rows_with_missing_usage": usage_missing, "note": "bills are computed from usage of ok rows; error rows (no usage) are counted as attempts and carry no billed tokens"}
    rep["VC3_harness_exceptions"] = {a: {"exceptions_excluding_context_refusals": sum(1 for x in data[a].values() if x["rec"].get("exception") and not x["rec"].get("refused_400")), "task_passes": len(data[a])} for a in SA.ARMS}
    # VC4: A1 pass-to-pass per chunk
    a1 = data["a1"]; chunk = lambda x: x["tag"].split("-")[4][:2]; v4 = {}
    for c in ("c1", "c2", "c3"):
        ts = sorted({t for (p, t), x in a1.items() if chunk(x) == c and (1, t) in a1 and (2, t) in a1})
        b1 = sum(SA.bill(a1[(1, t)]["ok"]) for t in ts); b2 = sum(SA.bill(a1[(2, t)]["ok"]) for t in ts)
        s = abs(b1 - b2) / (0.5 * (b1 + b2)) if ts else None
        v4[c] = {"tasks": len(ts), "pass2_over_pass1": round(b2 / b1, 3) if b1 else None, "S_bill": round(s, 3) if s is not None else None, "flips": sum(a1[(1, t)]["success"] != a1[(2, t)]["success"] for t in ts),
                 "drift_flag (S above 2 x the largest earlier A1 S, 0.27)": bool(s is not None and s > 2 * max(EARLIER_S_A1.values()))}
    rep["VC4_A1_pass_to_pass_per_chunk"] = {"chunks": v4, "earlier_A1_S": EARLIER_S_A1}
    # 3. P3 formal score
    A1, AS = data["a1"], data["a1s"]; keys = sorted(set(A1) & set(AS)); scen = lambda k: k[1].split("_")[0]
    p3 = {}
    for r in (1.0, SA.R_REF):
        unit_as = sum(SA.bill(AS[k]["ok"], r) for k in keys) / sum(len(AS[k]["ok"]) for k in keys)
        unit_a1 = sum(SA.bill(A1[k]["ok"], r) for k in keys) / sum(len(A1[k]["ok"]) for k in keys)
        num = lambda k, r=r: SA.bill(A1[k]["ok"], r) - SA.bill(AS[k]["ok"], r)
        den = lambda k: (A1[k]["rec"].get("searches", 0) or 0) - (AS[k]["rec"].get("searches", 0) or 0)
        res = boot_ratio_of_means(keys, scen, lambda k: num(k) / unit_as, den)
        p3[f"r={r}"] = {"bill_difference_per_avoided_search_in_A1S_request_bills": res, "unit_A1S_mean_request_bill": round(unit_as, 1), "unit_A1_mean_request_bill": round(unit_a1, 1),
                        "same_in_A1_request_bills": round(res["estimate"] * unit_as / unit_a1, 3), "avoided_searches_per_pass": round(sum(den(k) for k in keys) / len(keys), 3),
                        "extra_requests_per_avoided_search": round(sum(len(A1[k]["ok"]) - len(AS[k]["ok"]) for k in keys) / max(1e-9, sum(den(k) for k in keys)), 3)}
    p3["prediction"] = "at least about one request bill per avoided search at equal prices (E1a gross 0.89 to 1.03); excess behavioural"
    p3["scoring"] = ("met" if p3["r=1.0"]["bill_difference_per_avoided_search_in_A1S_request_bills"]["boot95"][0] >= 0.89 else
                     "not contradicted (interval includes about one)" if p3["r=1.0"]["bill_difference_per_avoided_search_in_A1S_request_bills"]["boot95"][1] >= 0.89 else "not met")
    rep["P3_formal"] = p3
    # 4. reading rules of the earlier studies (post hoc here)
    sf = {}
    for a in SA.ARMS:
        d = data[a]; ts = sorted({t for (_, t) in d}); both = [t for t in ts if (1, t) in d and (2, t) in d]
        if both: sf[a] = {"S": abs(sum(SA.bill(d[(1, t)]["ok"]) for t in both) - sum(SA.bill(d[(2, t)]["ok"]) for t in both)) / (0.5 * sum(SA.bill(d[(p, t)]["ok"]) for t in both for p in (1, 2))), "F": sum(d[(1, t)]["success"] != d[(2, t)]["success"] for t in both)}
    rr = []
    for (x, y) in SA.LABEL:
        if not data[x] or not data[y]: continue
        ps = SA.pair_stats(data[x], data[y], lambda t: SA.bill(t["ok"])); ac = SA.acc_pair(data[x], data[y])
        Smax = max(sf[a]["S"] for a in (x, y) if a in sf) if any(a in sf for a in (x, y)) else None
        Fmax = max(sf[a]["F"] for a in (x, y) if a in sf) if any(a in sf for a in (x, y)) else None
        passes = 1 if "k0" in (x, y) else 2; gain_tasks_per_pass = ac["diff"] * ac["n"] / passes
        excl = ps["boot95"][0] > 1 or ps["boot95"][1] < 1
        rr.append({"contrast": f"{x} vs {y}", "bill_ratio": ps["ratio"], "boot95": ps["boot95"], "interval_excludes_1": excl, "larger_S": round(Smax, 3) if Smax is not None else None,
                   "bill_resolved_by_S_rule": bool(excl and Smax is not None and abs(ps["ratio"] - 1) > Smax), "accuracy_diff": ac["diff"], "net_tasks_per_pass": round(gain_tasks_per_pass, 1), "larger_F": Fmax,
                   "accuracy_distinguished_by_F_rule": bool(Fmax is not None and abs(gain_tasks_per_pass) > Fmax)})
    rep["reading_rules_post_hoc"] = {"S_F_per_arm": {a: {"S": round(v["S"], 3), "F": v["F"]} for a, v in sf.items()}, "contrasts": rr,
                                     "rule": "bill: interval excludes 1 and distance from 1 exceeds the larger S of the two arms (D5, A0 protocols); accuracy: net tasks per pass exceed the larger flip count (A0). Not pre-declared for Stage C: a sensitivity reading."}
    # 5. robustness of bill contrasts
    rob = []
    for (x, y) in SA.LABEL:
        X, Y = data[x], data[y]
        if not X or not Y: continue
        k_all = sorted(set(X) & set(Y)); k_js = [k for k in k_all if X[k]["success"] and Y[k]["success"]]; k_nc = [k for k in k_all if not capped(X[k]) and not capped(Y[k])]
        f = lambda t: SA.bill(t["ok"])
        rob.append({"contrast": f"{x} vs {y}", "all": SA.pair_stats(X, Y, f)["ratio"],
                    "jointly_successful": SA.pair_stats({k: X[k] for k in k_js}, {k: Y[k] for k in k_js}, f) if k_js else None,
                    "neither_capped_nor_refused": SA.pair_stats({k: X[k] for k in k_nc}, {k: Y[k] for k in k_nc}, f) if k_nc else None,
                    "bill_per_success_ratio": round((sum(f(X[k]) for k in k_all) / max(1, sum(X[k]["success"] for k in k_all))) / (sum(f(Y[k]) for k in k_all) / max(1, sum(Y[k]["success"] for k in k_all))), 3)})
    rep["robustness_bill"] = rob
    # per-pass ratios and the median per-task ratio (a tail-robust view; the pre-declared estimand stays the ratio of sums)
    pp = []
    for (x, y) in SA.LABEL:
        X, Y = data[x], data[y]
        if not X or not Y: continue
        f = lambda t: SA.bill(t["ok"]); e = {"contrast": f"{x} vs {y}"}
        for p in (1, 2):
            kx = {k: v for k, v in X.items() if k[0] == p}; ky = {k: v for k, v in Y.items() if k[0] == p}
            if set(kx) & set(ky): s = SA.pair_stats(kx, ky, f); e[f"pass{p}"] = (s["ratio"], s["boot95"])
        ts = sorted({t for (_, t) in X} & {t for (_, t) in Y})
        def tmean(D, t): v = [f(D[(p, t)]) for p in (1, 2) if (p, t) in D]; return sum(v) / len(v)
        lr = {t: math.log(tmean(X, t) / tmean(Y, t)) for t in ts if tmean(Y, t) > 0 and tmean(X, t) > 0}
        sc = collections.defaultdict(list)
        for t in lr: sc[t.split("_")[0]].append(t)
        rnd = random.Random(5); cl = sorted(sc); bs = sorted(statistics.median([lr[t] for c in (rnd.choice(cl) for _ in cl) for t in sc[c]]) for _ in range(2000))
        e["median_task_ratio"] = (round(math.exp(statistics.median(lr.values())), 3), (round(math.exp(bs[50]), 3), round(math.exp(bs[1949]), 3)))
        e["tasks_where_A_cheaper"] = f"{sum(v < 0 for v in lr.values())}/{len(lr)}"
        pp.append(e)
    rep["per_pass_and_median"] = pp
    # audit follow-ups (2026-12-13, findings F1 to F6, F9, F10, F12 to F14): task-level stratification symmetric across arms, price and
    # output-weight sweeps, cold-first bound, scenario jackknife, winsorised ratios, accuracy among uncapped task-passes, discordant pairs
    cap_task = {t for a in SA.ARMS for (p, t), x in data[a].items() if str(x["rec"].get("terminated", "")) == "step_cap" or x["rec"].get("refused_400")}
    def billw(rs, r=SA.R_REF, w=SA.OUT_W, cold=False):
        s = 0.0
        for i, x in enumerate(rs):
            c = 0 if (cold and i == 0) else (x["cached"] or 0); s += (x["prompt"] - c) + r * c + w * x["completion"]
        return s
    def cold_h(rs, arm):        # cold session start: H's predictor call and its first agent request both fully fresh
        s = 0.0
        for i, x in enumerate(rs):
            c = 0 if (i == 0 or (arm == "h" and i == 1)) else (x["cached"] or 0); s += (x["prompt"] - c) + SA.R_REF * c + SA.OUT_W * x["completion"]
        return s
    allb = sorted(SA.bill(x["ok"]) for a in SA.ARMS for x in data[a].values())
    q = lambda f: allb[min(len(allb) - 1, int(f * len(allb)))]
    strat = []
    for (x, y) in SA.LABEL:
        X, Y = data[x], data[y]
        if not X or not Y: continue
        keys = sorted(set(X) & set(Y)); e = {"contrast": f"{x} vs {y}"}
        for nm, ks in (("never_capped_tasks", [k for k in keys if k[1] not in cap_task]), ("cap_prone_tasks", [k for k in keys if k[1] in cap_task])):
            if ks:
                sub = lambda D: {k: D[k] for k in ks}
                e[nm] = {"n": len(ks), **{f"r={r}": (lambda s: (s["ratio"], s["boot95"]))(SA.pair_stats(sub(X), sub(Y), lambda t, r=r: SA.bill(t["ok"], r))) for r in (0.025, 0.08, 0.25, 0.5, 1.0)},
                         "success_A_B": (sum(X[k]["success"] for k in ks), sum(Y[k]["success"] for k in ks))}
        e["cold_first_ref"] = (lambda s: (s["ratio"], s["boot95"]))(SA.pair_stats(X, Y, lambda t: SA.bill(t["ok"], SA.R_REF, cold_first=True)))
        e["output_weight_sweep_whole"] = {f"w={w}": SA.pair_stats(X, Y, lambda t, w=w: billw(t["ok"], w=w))["ratio"] for w in (1, 2, 4, 8)}
        e["winsorised_whole"] = {f"p{int(f * 100)}": SA.pair_stats(X, Y, lambda t, f=f: min(SA.bill(t["ok"]), q(f)))["ratio"] for f in (0.90, 0.95, 0.98)}
        jk = {}
        for sc in sorted({k[1].split("_")[0] for k in keys}):
            ks = [k for k in keys if k[1].split("_")[0] != sc]; jk[sc] = round(sum(SA.bill(X[k]["ok"]) for k in ks) / sum(SA.bill(Y[k]["ok"]) for k in ks), 3)
        lo = min(jk, key=jk.get); hi = max(jk, key=jk.get); e["jackknife_drop_one_scenario"] = {"min": (jk[lo], lo), "max": (jk[hi], hi)}
        unc = [k for k in keys if not capped(X[k]) and not capped(Y[k])]
        e["accuracy"] = {"uncapped_success_A": f"{sum(X[k]['success'] for k in keys if not capped(X[k]))}/{sum(1 for k in keys if not capped(X[k]))}", "uncapped_success_B": f"{sum(Y[k]['success'] for k in keys if not capped(Y[k]))}/{sum(1 for k in keys if not capped(Y[k]))}",
                         "net_per_pass": {p: sum(X[k]["success"] - Y[k]["success"] for k in keys if k[0] == p) for p in (1, 2) if any(k[0] == p for k in keys)},
                         "discordant_A_only_B_only": (sum(1 for k in keys if X[k]["success"] and not Y[k]["success"]), sum(1 for k in keys if Y[k]["success"] and not X[k]["success"])),
                         "exact_two_sided_p_on_discordant (ignores clustering)": None}
        a_, b_ = e["accuracy"]["discordant_A_only_B_only"]; n_ = a_ + b_
        if n_: e["accuracy"]["exact_two_sided_p_on_discordant (ignores clustering)"] = round(min(1.0, 2 * sum(math.comb(n_, i) for i in range(0, min(a_, b_) + 1)) / 2 ** n_), 4)
        strat.append(e)
    # H cold session start (predictor call and first agent request fresh; other arms: first request fresh)
    for e in strat:
        x, y = e["contrast"].split(" vs ")
        if "h" in (x, y):
            fx = lambda t, a=x: cold_h(t["ok"], a); fy = lambda t, a=y: cold_h(t["ok"], a)
            keys = sorted(set(data[x]) & set(data[y])); num = sum(fx(data[x][k]) for k in keys); den = sum(fy(data[y][k]) for k in keys)
            e["cold_session_start_H_two_requests_fresh"] = round(num / den, 3)
    rep["audit_followups_by_contrast"] = strat
    rep["cap_prone_tasks"] = {"n": len(cap_task), "tasks": sorted(cap_task), "scenarios": sorted({t.split("_")[0] for t in cap_task})}
    rep["two_part_bill"] = {a: {"cap_rate (step cap or context refusal)": round(sum(1 for x in data[a].values() if str(x["rec"].get("terminated", "")) == "step_cap" or x["rec"].get("refused_400")) / len(data[a]), 3),
                                "harness_exceptions": sum(1 for x in data[a].values() if x["rec"].get("exception") and not x["rec"].get("refused_400")),
                                "mean_bill_uncapped": round(statistics.mean(SA.bill(x["ok"]) for x in data[a].values() if not capped(x))),
                                "mean_bill_uncapped_never_capped_tasks": round(statistics.mean([SA.bill(x["ok"]) for (p, t), x in data[a].items() if not capped(x) and t not in cap_task] or [0])),
                                "mean_bill_capped": round(statistics.mean([SA.bill(x["ok"]) for x in data[a].values() if capped(x)] or [0]))} for a in SA.ARMS if data[a]}
    # P3 on pairs where neither arm is capped
    A1, AS = data["a1"], data["a1s"]; kk = [k for k in sorted(set(A1) & set(AS)) if not capped(A1[k]) and not capped(AS[k])]
    unit = sum(SA.bill(AS[k]["ok"], 1.0) for k in kk) / sum(len(AS[k]["ok"]) for k in kk)
    rep["P3_neither_capped"] = boot_ratio_of_means(kk, lambda k: k[1].split("_")[0], lambda k: (SA.bill(A1[k]["ok"], 1.0) - SA.bill(AS[k]["ok"], 1.0)) / unit, lambda k: (A1[k]["rec"].get("searches", 0) or 0) - (AS[k]["rec"].get("searches", 0) or 0))
    # harness versions and timing per arm
    hv = collections.defaultdict(set); tm = {}
    for d in glob.glob(f"{SA.RUNS}/sc{m}-c1-*"):
        arm = os.path.basename(d).split("-")[2]
        try: hv[arm].add(json.load(open(d + "/run-meta.json")).get("harness_sha256", "?")[:8])
        except Exception: pass
        if os.path.exists(d + "/trace/calls.jsonl"):
            ts_ = [json.loads(l)["ts"] for l in open(d + "/trace/calls.jsonl")]
            if ts_: lo_, hi_ = tm.get(arm, (ts_[0], ts_[0])); tm[arm] = (min(lo_, min(ts_)), max(hi_, max(ts_)))
    rep["harness_versions_and_time_span_per_arm"] = {a: {"harness_sha256_prefixes": sorted(hv[a]), "first_last_request_utc": tm.get(a)} for a in sorted(hv)}
    rep["capped_share_of_bill"] = {a: {"capped_or_refused": sum(capped(x) for x in data[a].values()), "share_of_bill": round(sum(SA.bill(x["ok"]) for x in data[a].values() if capped(x)) / max(1, sum(SA.bill(x["ok"]) for x in data[a].values())), 3),
                                       "successes_among_capped": sum(x["success"] for x in data[a].values() if capped(x))} for a in SA.ARMS if data[a]}
    # 6. H's predictor
    H = data["h"]
    if H:
        rec = [x["rec"] for x in H.values()]
        need = sum(r.get("needed", 0) or 0 for r in rec); hit = sum(r.get("seeds_needed", 0) or 0 for r in rec)
        pred_bill = sum(SA.bill(x["ok"][:1]) for x in H.values() if x["ok"]); tot = sum(SA.bill(x["ok"]) for x in H.values())
        rep["H_predictor"] = {"needed_tools_total": need, "needed_among_seeds": hit, "recall": round(hit / need, 3) if need else None, "full_recall_task_passes": sum(1 for r in rec if (r.get("needed") or 0) and r.get("seeds_needed") == r.get("needed")),
                              "seeds_per_task_pass": round(statistics.mean(len(r.get("seeds") or []) for r in rec), 2), "predictor_share_of_H_bill": round(pred_bill / tot, 3), "searches_per_pass": round(statistics.mean(r.get("searches", 0) or 0 for r in rec), 2),
                              "searches_per_pass_full_recall": round(statistics.mean([r.get("searches", 0) or 0 for r in rec if (r.get("needed") or 0) and r.get("seeds_needed") == r.get("needed")] or [0]), 2),
                              "searches_per_pass_partial_recall": round(statistics.mean([r.get("searches", 0) or 0 for r in rec if (r.get("needed") or 0) and r.get("seeds_needed") != r.get("needed")] or [0]), 2)}
    # 7. selector re-analysis
    per = collections.defaultdict(dict); perp = collections.defaultdict(dict)
    for a in SA.ARMS:
        if a == "k0": continue
        for (p, t), x in data[a].items(): perp[(t, p)][a] = (float(x["success"]), SA.bill(x["ok"]))
    for a in SA.ARMS:
        if a == "k0": continue
        for t in sorted({t for (_, t) in data[a]}):
            ps = [perp[(t, p)][a] for p in (1, 2) if a in perp.get((t, p), {})]
            per[t][a] = (sum(s for s, _ in ps) / len(ps), sum(b for _, b in ps) / len(ps))
    def lex(cands, sb):        # max success, then min bill
        best = max(sb[a][0] for a in cands); return min((a for a in cands if sb[a][0] == best), key=lambda a: sb[a][1])
    def anchored(cands, train, ref="a1"):   # cheapest arm whose success over the training tasks is not below the reference arm's
        s = {a: sum(per[t][a][0] for t in train) for a in cands}; b = {a: sum(per[t][a][1] for t in train) for a in cands}
        ok = [a for a in cands if s[a] >= s[ref] - 1e-9]; return min(ok, key=lambda a: b[a])
    sel = {}
    tasks = sorted(t for t in per if all(a in per[t] for a in DEPLOYABLE + sorted(ORACLE_ARMS)))
    for name, menu in (("deployable {a1, ta, h}", DEPLOYABLE), ("with oracle arms {a1, ta, h, a1s, a1sp, x0} (as in the c1 output)", DEPLOYABLE + sorted(ORACLE_ARMS))):
        single = {a: (sum(per[t][a][0] for t in tasks), sum(per[t][a][1] for t in tasks)) for a in menu}
        ora = [lex(menu, per[t]) for t in tasks]
        e = {"tasks": len(tasks), "single_arms_successes_bill": {a: (round(v[0], 1), round(v[1])) for a, v in single.items()},
             "in_sample_oracle (uses outcomes of the same passes)": (round(sum(per[t][a][0] for t, a in zip(tasks, ora)), 1), round(sum(per[t][a][1] for t, a in zip(tasks, ora))))}
        # cross-pass: choose per task from pass 1 outcomes, score on pass 2; single best arm chosen on pass 1, scored on pass 2
        ts2 = [t for t in tasks if all(a in perp.get((t, 1), {}) and a in perp.get((t, 2), {}) for a in menu)]
        pick1 = {t: lex(menu, perp[(t, 1)]) for t in ts2}
        s1 = {a: (sum(perp[(t, 1)][a][0] for t in ts2), -sum(perp[(t, 1)][a][1] for t in ts2)) for a in menu}; one = max(menu, key=lambda a: s1[a])
        e["cross_pass (choose on pass 1, score on pass 2)"] = {"tasks": len(ts2), "per_task_oracle_from_pass1": (sum(perp[(t, 2)][pick1[t]][0] for t in ts2), round(sum(perp[(t, 2)][pick1[t]][1] for t in ts2))),
                                                               "single_best_from_pass1": one, "single_best_scored_on_pass2": (sum(perp[(t, 2)][one][0] for t in ts2), round(sum(perp[(t, 2)][one][1] for t in ts2))),
                                                               "pass2_in_sample_oracle": (sum(perp[(t, 2)][lex(menu, perp[(t, 2)])][0] for t in ts2), round(sum(perp[(t, 2)][lex(menu, perp[(t, 2)])][1] for t in ts2)))}
        # LOSO with the decision-time feature, two criteria
        try:
            feats = {t: SA.json.load(open(os.path.expanduser("~/r3-work/aw-root/data/tasks/" + t + "/specs.json")))["instruction"].lower() for t in tasks}
        except Exception: feats = None
        if feats:
            APPS = ("spotify", "venmo", "amazon", "gmail", "phone", "simplenote", "splitwise", "todoist", "filesystem")
            g = lambda t: "apps>=2" if sum(1 for a in APPS if a in feats[t].replace(" ", "").replace("_", "")) >= 2 else "apps<=1"
            for crit in ("lexicographic", "a1_anchored_cheapest"):
                res = {"selector": [0.0, 0.0], "single": [0.0, 0.0]}; picks = collections.Counter()
                for sc in sorted({t.split("_")[0] for t in tasks}):
                    test = [t for t in tasks if t.split("_")[0] == sc]; train = [t for t in tasks if t.split("_")[0] != sc]
                    agg = lambda ts: {a: (sum(per[u][a][0] for u in ts), sum(per[u][a][1] for u in ts)) for a in menu}
                    chooser = (lambda ts: lex(menu, agg(ts))) if crit == "lexicographic" else (lambda ts: anchored(menu, ts))
                    one = chooser(train)
                    for t in test:
                        tr_ = [u for u in train if g(u) == g(t)] or train; a = chooser(tr_); picks[f"{g(t)}:{a}"] += 1
                        res["selector"][0] += per[t][a][0]; res["selector"][1] += per[t][a][1]; res["single"][0] += per[t][one][0]; res["single"][1] += per[t][one][1]
                e[f"LOSO_{crit}"] = {"selector_successes_bill": (round(res["selector"][0], 1), round(res["selector"][1])), "single_best_same_way": (round(res["single"][0], 1), round(res["single"][1])), "picks": dict(picks),
                                     "group_sizes": dict(collections.Counter(g(t) for t in tasks))}
        sel[name] = e
    rep["selector_reanalysis"] = sel
    # per-task stability of arm preferences between passes (is a per-task preference reproducible?)
    stab = {}
    for x in ("ta", "h", "a1s", "x0"):
        ts = [t for t in tasks if all(a in perp.get((t, p), {}) for a in (x, "a1") for p in (1, 2)) and all(perp[(t, p)]["a1"][1] > 0 for p in (1, 2))]
        l1 = [math.log(perp[(t, 1)][x][1] / perp[(t, 1)]["a1"][1]) for t in ts]; l2 = [math.log(perp[(t, 2)][x][1] / perp[(t, 2)]["a1"][1]) for t in ts]
        stab[f"{x}/a1"] = {"tasks": len(ts), "spearman_pass1_vs_pass2_log_bill_ratio": spearman(l1, l2), "sign_agreement": round(sum((p < 0) == (q < 0) for p, q in zip(l1, l2)) / len(ts), 3) if ts else None}
    rep["per_task_preference_stability"] = stab
    # task-by-arm interaction in log bill: d_tp = mu + u_t + e_tp; var(u) = var(mean_t d) - var(d_t1 - d_t2) / 4 (method of moments; can be negative = none detectable)
    inter = {}
    for x, y in (("ta", "a1"), ("h", "a1"), ("a1s", "a1"), ("x0", "a1"), ("a1s", "h"), ("a1sp", "a1s")):
        ts = [t for t in tasks if all(a in perp.get((t, p), {}) and perp[(t, p)][a][1] > 0 for a in (x, y) for p in (1, 2))]
        d1 = [math.log(perp[(t, 1)][x][1] / perp[(t, 1)][y][1]) for t in ts]; d2 = [math.log(perp[(t, 2)][x][1] / perp[(t, 2)][y][1]) for t in ts]
        vm = statistics.variance([(a + b) / 2 for a, b in zip(d1, d2)]); vd = statistics.variance([a - b for a, b in zip(d1, d2)])
        inter[f"{x}/{y}"] = {"tasks": len(ts), "sd_task_interaction": round(math.sqrt(max(0.0, vm - vd / 4)), 3), "sd_pass_noise": round(math.sqrt(vd / 2), 3), "var_interaction_raw": round(vm - vd / 4, 4),
                             "share_of_per_task_variance_that_is_stable": round(max(0.0, vm - vd / 4) / (max(0.0, vm - vd / 4) + vd / 2), 3)}
    rep["task_by_arm_interaction_log_bill"] = inter
    rep["per_task_table"] = {t: {a: [round(per[t][a][0], 2), round(per[t][a][1])] for a in per[t]} for t in tasks}
    # interaction decomposition on never-capped tasks
    inter2 = {}
    for x, y in (("ta", "a1"), ("h", "a1"), ("a1s", "a1"), ("x0", "a1")):
        ts = [t for t in tasks if t not in cap_task and all(a in perp.get((t, p), {}) and perp[(t, p)][a][1] > 0 for a in (x, y) for p in (1, 2))]
        d1 = [math.log(perp[(t, 1)][x][1] / perp[(t, 1)][y][1]) for t in ts]; d2 = [math.log(perp[(t, 2)][x][1] / perp[(t, 2)][y][1]) for t in ts]
        vm = statistics.variance([(a + b) / 2 for a, b in zip(d1, d2)]); vd = statistics.variance([a - b for a, b in zip(d1, d2)])
        inter2[f"{x}/{y}"] = {"tasks": len(ts), "sd_task_interaction": round(math.sqrt(max(0.0, vm - vd / 4)), 3), "sd_pass_noise": round(math.sqrt(vd / 2), 3), "spearman_pass1_pass2": spearman(d1, d2)}
    rep["task_by_arm_interaction_never_capped_tasks"] = inter2
    open(outp, "w").write(json.dumps(rep, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[sys.argv.index("--out") + 1])
