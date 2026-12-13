#!/usr/bin/env python3
"""Stage C analysis (AUTH-076; offline; reads run folders only; estimation only, INT-T-022). Declared in 22, section 4.4, and in STAGE-C-METHOD-NOTES M1 to M3, M6.
  python3 -I tools/stagec_analysis.py c0   MODELTAG            C0 gate report (operation and validity; accuracy only descriptive, exact counts)
  python3 -I tools/stagec_analysis.py c1   MODELTAG [--out F]  arm summaries, labelled contrasts, price sweep, two-way decomposition of TA/A1, TA event retention, P1-P4, S and F, selector headroom
Bill unit: fresh input = 1; cached input = r (reference 0.08 = 0.1/1.25; equal prices r = 1); output = 4 (reference 5.0/1.25); cold-first bound: the first request of every task counted fully fresh.
Intervals: bootstrap over scenarios (19 clusters: flagged as unreliable) with min-max of the cluster ratios; accuracy differences also against the candidate margins 0.05, 0.075, 0.10 without choosing one."""
import collections, json, math, os, random, statistics, sys
WS = "/home/omar/Documents/thesis-policy-design"; RUNS = os.environ.get("STAGEC_RUNS") or WS + "/design/package-v5/inputs/pilot/local/runs-scads"
M = {"dsflash": "ds", "gptoss": "gp"}; ARMS = ["a1", "ta", "a1s", "a1sp", "x0", "k0", "h"]; R_REF, OUT_W = 0.08, 4.0
LABEL = {("ta", "a1"): "layout only (QC1, QC2)", ("a1s", "a1"): "information: needed tools declared, discovery unnecessary, search present",
         ("a1sp", "a1s"): "SURFACE SIZE at fixed information (the only size contrast)", ("a1sp", "a1"): "discovery plus definitions declared from request 1 (size equal to A1's end of session)",
         ("x0", "a1sp"): "MIXED: search and wrapper presence, 20 vs about 26 declared, native calling", ("x0", "a1"): "CEILING REFERENCE (oracle-informed small surface; mixed; not a size contrast, not a target)",
         ("k0", "a1"): "price-region contrast (size, information and discovery together; pass 1 only)", ("k0", "x0"): "MIXED (size and information)", ("h", "a1"): "staged hybrid against A1 (QC5)"}
SWEEP = [0.025, 0.05, 0.08, 0.1, 0.25, 0.5, 1.0]


def tags(m, arm, phase):
    out = []
    for p in (1, 2):
        for c in (0, 1, 2, 3):
            for sfx in [""] + [f"-r{k}" for k in range(2, 31)]:      # 2026-12-13: matches stagec_drive.variants (r2 to r30); r7 and r8 runs were missed before
                t = f"sc{m}-{phase}-{arm}-p{p}-c{c}{sfx}"
                if os.path.isdir(f"{RUNS}/{t}"): out.append((p, t))
    return out


def load(mt, arm, phase):
    """{(pass, task): record} with requests; a rerun tag fills only tasks the first run lacks."""
    m = M[mt]; out = {}
    for p, t in tags(m, arm, phase):
        d = f"{RUNS}/{t}"
        try: st = json.load(open(d + "/stats.json"))["tasks"]
        except Exception: continue
        try: ev = json.load(open(d + "/evaluation.json"))["individual"]
        except Exception: ev = {}
        rows = collections.defaultdict(list)
        try:
            for l in open(d + "/trace/calls.jsonl"):
                r = json.loads(l); rows[r["task"]].append(r)
        except Exception: pass
        qs = {}
        if os.path.exists(d + "/queries.jsonl"):
            for l in open(d + "/queries.jsonl"): j = json.loads(l); qs[j["task"]] = j["searches"]
        for tid, rec in st.items():
            if rec.get("exception") == "Stop" or (p, tid) in out: continue
            rs = sorted(rows.get(tid, []), key=lambda r: int(str(r["id"]).rsplit("-", 1)[1])); ok = [r for r in rs if r.get("status") == "ok"]
            out[(p, tid)] = {"rec": rec, "ok": ok, "n_all": len(rs), "success": bool(ev.get(tid, {}).get("success")), "searches_q": qs.get(tid, []), "tag": t, "scen": tid.split("_")[0]}
    return out


def bill(rs, r=R_REF, cold_first=False, cached_fn=None):
    s = 0.0
    for i, x in enumerate(rs):
        c = (x["cached"] or 0) if cached_fn is None else cached_fn(i, x)
        if cold_first and i == 0: c = 0
        s += (x["prompt"] - c) + r * c + OUT_W * x["completion"]
    return s


def events_ta(rs):
    return [i for i in range(1, len(rs)) if rs[i]["n_tools"] > rs[i - 1]["n_tools"]]


def events_msg(rs, searches):
    shown, k, ev = set(), 0, []
    for i, x in enumerate(rs):
        for name in x.get("tool_calls") or []:
            if name == "tools__search":
                new = [n for n in searches[k]["returned"] if n not in shown] if k < len(searches) else ["?"]
                if k < len(searches): shown.update(searches[k]["returned"])
                k += 1
                if new and i + 1 < len(rs): ev.append(i + 1)
    return ev


def rule(mt, L0, rho=0.9): return int(rho * L0 // 64) * 64 if mt == "dsflash" else 80


def pair_stats(a, b, f, B=2000, seed=7):
    keys = sorted(set(a) & set(b)); sc = collections.defaultdict(list)
    for k in keys: sc[a[k]["scen"]].append(k)
    if not keys: return None
    def ratio(ks): num = sum(f(a[k]) for k in ks); den = sum(f(b[k]) for k in ks); return num / den if den else float("nan")
    est = ratio(keys); rnd = random.Random(seed); cl = list(sc); bs = []
    for _ in range(B):
        ks = [k for c in (rnd.choice(cl) for _ in cl) for k in sc[c]]; v = ratio(ks)
        if v == v: bs.append(v)
    bs.sort(); per = sorted(ratio(sc[c]) for c in cl if f and sum(f(b[k]) for k in sc[c]))
    return {"n_matched": len(keys), "ratio": round(est, 3), "boot95": (round(bs[int(.025 * len(bs))], 3), round(bs[int(.975 * len(bs)) - 1], 3)) if bs else None, "clusters": len(cl), "cluster_min_max": (round(per[0], 3), round(per[-1], 3)) if per else None}


def acc_pair(a, b, B=2000, seed=7):
    keys = sorted(set(a) & set(b))
    if not keys: return None
    sc = collections.defaultdict(list)
    for k in keys: sc[a[k]["scen"]].append(k)
    d = lambda ks: sum(a[k]["success"] - b[k]["success"] for k in ks) / len(ks)
    est = d(keys); rnd = random.Random(seed); cl = list(sc); bs = sorted(d([k for c in (rnd.choice(cl) for _ in cl) for k in sc[c]]) for _ in range(B))
    return {"n": len(keys), "acc_a": round(sum(a[k]["success"] for k in keys) / len(keys), 3), "acc_b": round(sum(b[k]["success"] for k in keys) / len(keys), 3), "diff": round(est, 3), "boot95": (round(bs[int(.025 * B)], 3), round(bs[int(.975 * B) - 1], 3)),
            "vs_margins": {str(mg): ("diff above -margin" if est > -mg else "diff at or below -margin") for mg in (0.05, 0.075, 0.10)}}


def summ(d, mt):
    rs = list(d.values()); n = len(rs)
    if not n: return None
    req = sum(len(x["ok"]) for x in rs); P = sum(y["prompt"] for x in rs for y in x["ok"]); C = sum((y["cached"] or 0) for x in rs for y in x["ok"])
    return {"task_passes": n, "success": f"{sum(x['success'] for x in rs)}/{n}", "requests_per_tp": round(req / n, 2), "cached_share": round(C / P, 3) if P else None, "bill_ref_per_tp": round(sum(bill(x["ok"]) for x in rs) / n, 0),
            "searches_per_tp": round(sum(x["rec"].get("searches", 0) or 0 for x in rs) / n, 2), "steps_per_tp": round(sum(x["rec"].get("steps", 0) or 0 for x in rs) / n, 2),
            "friction_per_tp": round(sum(sum((x["rec"].get("surface") or {}).get(k, 0) for k in ("unknown_calls", "bad_args", "executor_errors", "undiscovered_calls")) for x in rs) / n, 2),
            "harness_exceptions": sum(1 for x in rs if x["rec"].get("exception") and not x["rec"].get("refused_400")), "context_refusals": sum(1 for x in rs if x["rec"].get("refused_400")), "refused_or_capped": sum(1 for x in rs if str(x["rec"].get("terminated", "")) not in ("completed_called", "completed", "")),
            "out_tokens_per_tp": round(sum(y["completion"] for x in rs for y in x["ok"]) / n, 0)}


def c0(mt):
    print(f"C0 gate report, {mt} (operation and validity only; accuracy is descriptive and gates nothing; M3)")
    allok = True
    for arm in ARMS:
        d = load(mt, arm, "c0"); s = summ(d, mt)
        if not s: print(f"  {arm}: no data"); allok = False; continue
        ex = s["harness_exceptions"] + (0 if arm == "k0" else s["context_refusals"]); done = s["task_passes"] - ex      # a context refusal is a result for K0 and an operational problem for every other arm
        gate = done >= 4
        print(f"  {arm}: {json.dumps(s)}  | completed without harness exception{'' if arm == 'k0' else ' or refusal'} {done}/{s['task_passes']} -> {('not gated: context refusals are a result of K0 (M3)' if arm == 'k0' else ('ok' if gate else 'FAILS (needs at least 4 of 6)'))}")
        if arm not in ("k0",): allok = allok and gate
    hp = f"{RUNS}/../../../inputs/stagec"; print("  K0 on gpt-oss: context refusals are a result, not a gate (M3)")
    print("  rate-limit headers: see phase directory headers-*.jsonl (absent = unknown)")
    print("  C0 gate (operation, validity, excluding K0):", "PASS" if allok else "NOT PASSED: lead diagnoses before C1")


def c1(mt, out=None):
    data = {a: load(mt, a, "c1") for a in ARMS}; rep = {"model": mt, "arms": {}, "contrasts": [], "notes": []}
    for a in ARMS:
        s = summ(data[a], mt)
        if s: rep["arms"][a] = s
    for (x, y), lab in LABEL.items():
        A, Bm = data[x], data[y]
        if not A or not Bm: continue
        e = {"contrast": f"{x} vs {y}", "label": lab, "bill": {}, "accuracy": acc_pair(A, Bm)}
        for r in SWEEP: e["bill"][f"r={r}"] = pair_stats(A, Bm, lambda t, r=r: bill(t["ok"], r))
        e["bill"]["ref_cold_first"] = pair_stats(A, Bm, lambda t: bill(t["ok"], R_REF, cold_first=True)); rep["contrasts"].append(e)
        if "k0" in (x, y):       # K0 refusals (context length) count as failed tasks in the headline above; this second view keeps only the tasks K0 completed without a refusal, so a model comparison is not driven by refusals alone
            K = A if x == "k0" else Bm; keep = {k for k, v in K.items() if not v["rec"].get("refused_400")}
            A2 = {k: v for k, v in A.items() if k in keep}; B2 = {k: v for k, v in Bm.items() if k in keep}
            rep["contrasts"].append({"contrast": f"{x} vs {y} (K0 tasks completed without a context refusal only)", "label": lab + " [subset: selection by K0's own refusals; report beside the full contrast, never instead]", "k0_refusals": len(K) - len(keep), "k0_task_passes": len(K),
                                     "bill": {f"r={r}": pair_stats(A2, B2, lambda t, r=r: bill(t["ok"], r)) for r in SWEEP}, "accuracy": acc_pair(A2, B2)})
    # S and F per arm: pass-to-pass bill spread and flips
    sf = {}
    for a in ARMS:
        d = data[a]; ts = sorted({t for (_, t) in d})
        both = [t for t in ts if (1, t) in d and (2, t) in d]
        if both: sf[a] = {"tasks_with_two_passes": len(both), "flips": sum(d[(1, t)]["success"] != d[(2, t)]["success"] for t in both), "S_bill": round(abs(sum(bill(d[(1, t)]["ok"]) for t in both) - sum(bill(d[(2, t)]["ok"]) for t in both)) / (0.5 * sum(bill(d[(p, t)]["ok"]) for t in both for p in (1, 2))), 3)}
    rep["pass_to_pass"] = sf
    # two-way decomposition of TA/A1 (M2) and event retention
    A, T = data["a1"], data["ta"]
    if A and T:
        keys = sorted(set(A) & set(T)); dec = {"n_matched": len(keys)}
        if keys:
            def arr(rs, L0): ev = set(events_ta(rs)); return bill(rs, cached_fn=lambda i, x: min(x["cached"] or 0, rule(mt, L0)) if i in ev else (x["cached"] or 0))
            def msg_cf(rs): ev = set(events_ta(rs)); return bill(rs, cached_fn=lambda i, x: (min(x["prompt"], int(rs[i - 1]["prompt"] // 64) * 64)) if i in ev else (x["cached"] or 0))
            def a1_arr(k): rs = A[k]["ok"]; ev = set(events_msg(rs, A[k]["searches_q"])); L0 = rs[0]["prompt"]; return bill(rs, cached_fn=lambda i, x: min(x["cached"] or 0, rule(mt, L0)) if i in ev else (x["cached"] or 0))
            O_t = sum(bill(T[k]["ok"]) for k in keys); O_a = sum(bill(A[k]["ok"]) for k in keys); Ba_t = sum(arr(T[k]["ok"], T[k]["ok"][0]["prompt"]) for k in keys); Bm_t = sum(msg_cf(T[k]["ok"]) for k in keys); Ba_a = sum(a1_arr(k) for k in keys)
            dec.update({"observed_ratio_TA_over_A1": round(O_t / O_a, 3),
                        "order1 [misfit x mechanical_at_TA x trajectory]": {"misfit_obs_over_rule(TA traj)": round(O_t / Ba_t, 3), "mechanical_at_TA (rule vs message layout on TA's trajectory)": round(Ba_t / Bm_t, 3), "trajectory (TA traj in message layout vs A1 observed)": round(Bm_t / O_a, 3)},
                        "order2 [mechanical_at_A1 x trajectory_in_array_layout x misfit]": {"mechanical_at_A1 = P1 definition": round(Ba_a / O_a, 3), "trajectory (TA obs rule vs A1 rule)": round(Ba_t / Ba_a, 3), "misfit": round(O_t / Ba_t, 3)}})
            ev_rows = []
            for k in keys:
                rs = T[k]["ok"]; L0 = rs[0]["prompt"]
                for i in events_ta(rs): ev_rows.append(((rs[i]["cached"] or 0) / max(1, rs[i - 1]["prompt"]), (rs[i]["cached"] or 0), rule(mt, L0)))
            if ev_rows: dec["TA_append_events"] = {"n": len(ev_rows), "cached_share_of_previous_prompt_median": round(statistics.median(x[0] for x in ev_rows), 3), "share_below_0.05": round(sum(x[0] < 0.05 for x in ev_rows) / len(ev_rows), 3), "observed_cached_median": statistics.median(x[1] for x in ev_rows), "rule_median": statistics.median(x[2] for x in ev_rows)}
        rep["decomposition_TA_vs_A1"] = dec
    # predictions
    pr = {}
    if A: pr["P4_A1_cached_share_ge_0.9"] = rep["arms"].get("a1", {}).get("cached_share")
    if mt == "dsflash" and A and T:
        o = next((c for c in rep["contrasts"] if c["contrast"] == "ta vs a1"), None)
        if o: pr["P1_TA_over_A1_at_reference_weights_(predicted 1.19 to 1.22; 1.00 at equal prices)"] = {"ref": o["bill"]["r=0.08"]["ratio"] if o["bill"].get("r=0.08") else None, "equal": o["bill"]["r=1.0"]["ratio"] if o["bill"].get("r=1.0") else None}
    if mt == "gptoss" and T and rep.get("decomposition_TA_vs_A1", {}).get("TA_append_events"): pr["P2_cached_share_after_append_below_0.05"] = rep["decomposition_TA_vs_A1"]["TA_append_events"]["share_below_0.05"]
    rep["predictions_scored"] = pr
    # decision-time features (observable from the task text before any request) versus oracle-derived ones (M6; REQ INT-T-127)
    APPS = ("spotify", "venmo", "amazon", "gmail", "phone", "simple note", "simplenote", "splitwise", "todoist", "file system", "file_system")
    def feats(tid):
        try: ins = json.load(open(os.path.expanduser("~/r3-work/aw-root/data/tasks/" + tid + "/specs.json")))["instruction"].lower()
        except Exception: return None
        return {"n_words": len(ins.split()), "n_apps_named": sum(1 for a in set(x.replace(" ", "").replace("_", "") for x in APPS) if a in ins.replace(" ", "").replace("_", "")) or 0}
    # selector headroom (oracle upper bound, exploratory; M6)
    arms_present = [a for a in ARMS if data[a] and a != "k0"]; per = collections.defaultdict(dict)
    for a in arms_present:
        d = data[a]
        for t in sorted({t for (_, t) in d}):
            ps = [d[(p, t)] for p in (1, 2) if (p, t) in d]; per[t][a] = (sum(x["success"] for x in ps) / len(ps), sum(bill(x["ok"]) for x in ps) / len(ps))
    tasks = [t for t in per if len(per[t]) == len(arms_present)]
    if tasks and len(arms_present) > 1:
        orc_b = orc_s = 0.0; single = {a: [sum(per[t][a][1] for t in tasks), sum(per[t][a][0] for t in tasks)] for a in arms_present}
        for t in tasks:
            best = max(per[t][a][0] for a in arms_present); a = min((a for a in arms_present if per[t][a][0] == best), key=lambda a: per[t][a][1]); orc_b += per[t][a][1]; orc_s += per[t][a][0]
        grp = {t: feats(t) for t in tasks}
        if all(grp.values()):
            g = lambda t: "apps>=2" if grp[t]["n_apps_named"] >= 2 else "apps<=1"; scen = lambda t: t.split("_")[0]
            def pick(train, key):
                best = None
                for a in arms_present:
                    ss = sum(per[t][a][0] for t in train) / len(train); bb = sum(per[t][a][1] for t in train) / len(train)
                    best = (ss, -bb, a) if best is None or (round(ss, 6), -bb) > (round(best[0], 6), best[1]) else best
                return best[2]
            lo = {"bill": 0.0, "succ": 0.0}; lo_single = {"bill": 0.0, "succ": 0.0}; picks = collections.Counter()
            for sc_ in sorted({scen(t) for t in tasks}):
                test = [t for t in tasks if scen(t) == sc_]; train = [t for t in tasks if scen(t) != sc_]; one = pick(train, None)
                for t in test:
                    tr = [u for u in train if g(u) == g(t)] or train; a = pick(tr, None); picks[(g(t), a)] += 1
                    lo["bill"] += per[t][a][1]; lo["succ"] += per[t][a][0]; lo_single["bill"] += per[t][one][1]; lo_single["succ"] += per[t][one][0]
            rep["selector_deployable_check_leave_one_scenario_out"] = {"features_used (observable before any request)": ["instruction mentions two or more apps (keyword count)"], "tasks": len(tasks), "selector": {k: round(v, 2) for k, v in lo.items()}, "single_best_arm_chosen_the_same_way": {k: round(v, 2) for k, v in lo_single.items()}, "arm_picks_by_group": {f"{k[0]}:{k[1]}": v for k, v in picks.items()},
                "note": "decision-time features only; the needed-tool count, needed apps and the outcomes are ORACLE-derived and are never used here; 57 tasks, 19 scenarios: hypothesis generation, no policy"}
        rep["selector_headroom_ORACLE_UPPER_BOUND_not_achievable"] = {"tasks": len(tasks), "oracle_bill": round(orc_b, 0), "oracle_successes": round(orc_s, 2), "single_arm_bill_and_successes": {a: [round(v[0], 0), round(v[1], 2)] for a, v in single.items()}, "note": "uses outcomes; hypothesis generation only; no policy, threshold or margin is chosen"}
    open(out or "/dev/stdout", "w").write(json.dumps(rep, indent=1) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "c0": c0(sys.argv[2])
    else: c1(sys.argv[2], sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None)
