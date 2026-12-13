"""WS2 step 3: cost model from Stage C and expected bill per variant.  Offline.  Output: ws2/cost.json.
Typical tasks = the never-capped tasks of Stage C (DS 45, gp 35 tasks x 2 passes).  Bill = (prompt - cached) + r*cached + 4*output.
Model (per task-pass t, relative to A1-S, whose bill S(t) is the oracle reference):
   V(t) = S(t) * (1 + c_def * over_v(t) + rho * m_v(t)) + P(r)
   over_v : declared non-needed tools; m_v = (1-kappa) * missed/needed + kappa * [missed >= 1]; rho = sum(A1)/sum(S) - 1 on the same tasks and r
   P(r)   : the predictor call (measured prompt, cached and output tokens of the stored predictor calls of the same model; warm = measured cached share, cold = 0)
   c_def  : cost of one over-declared definition as a share of S (token cost 0.4 to 0.6 %; A1-SP vs A1-S gives 0.8 to 1.5 %); kappa: 0 = misses cost per missed tool, 1 = any miss costs the whole A1 discovery penalty.
Central c_def = 1.0 %, kappa = 0.5, warm predictor; envelope over c_def 0.4/1.0/2.0 %, kappa 0/0.5/1, warm/cold."""
import sys; sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws2")
from ws2_lib import *
ROWS = json.load(open(WS2 + "/predictor-rows.json"))
HALL = hist(TRAIN)
RS = (0.08, 0.25, 1.0)
AGENT_PRED = {"dsflash": "deepseek-v4.1-flash/h", "gptoss": "gpt-oss-120b/h"}
mkey = lambda r: r["model"].split("/")[-1].lower() + "/" + r["arm"]
CDEF, KAPPA = (0.004, 0.010, 0.020), (0.0, 0.5, 1.0)


OUT = {"note": "development evidence (57 dev tasks, designer-seen); expected bill from a cost model, not a measurement; see README for what only a live pilot can measure"}
for mt in ("dsflash", "gptoss"):
    D = loadall(mt); S, A, SP, H = D["a1s"], D["a1"], D["a1sp"], D["h"]
    keys = [k for k in sorted(set(S) & set(A) & set(SP) & set(H)) if k[1] not in CAPPRONE[mt]]
    tasks = sorted({t for _, t in keys}); sc = {t: scen(t) for t in tasks}
    prow = [r for r in ROWS if mkey(r) == AGENT_PRED[mt]]
    answers = {t: [r["text"] for r in prow if r["task"] == t] for t in tasks}
    vs = {t: variant_sets(t, answers[t], HALL) for t in tasks}
    res = {"typical_tasks": len(tasks), "task_passes": len(keys), "predictor_model": AGENT_PRED[mt]}
    # per task-pass bill tables at each r
    bills = {r: {k: {"S": SA.bill(S[k]["ok"], r), "A": SA.bill(A[k]["ok"], r), "SP": SA.bill(SP[k]["ok"], r), "H": SA.bill(H[k]["ok"], r)} for k in keys} for r in RS}
    # c_def evidence: A1-SP vs A1-S, +n defs
    npad = statistics.mean(SP[k]["rec"]["declared"] - S[k]["rec"]["declared"] for k in keys)
    cd = {}
    for r in RS:
        items = [{"sc": sc[k[1]], "S": bills[r][k]["S"], "SP": bills[r][k]["SP"]} for k in keys]
        f = lambda x: (sum(i["SP"] for i in x) / sum(i["S"] for i in x) - 1) / npad
        lo, hi = boot_ci(items, f); cd[f"r={r}"] = {"SP/S": round(sum(i["SP"] for i in items) / sum(i["S"] for i in items), 3), "per_definition_share": round(f(items), 4), "ci95": [round(lo, 4), round(hi, 4)]}
    res["c_def_evidence"] = {"extra_definitions_in_A1SP": round(npad, 2), **cd}
    # token-only cost of a definition (first-request fresh + later requests at r)
    k0 = [x["ok"][0]["prompt"] for x in D["k0"].values() if x["ok"]]; a1_0 = [x["ok"][0]["prompt"] for x in A.values() if x["ok"]]
    dtok = (statistics.mean(k0) - statistics.mean(a1_0)) / (469 - 17); L = statistics.mean(len(S[k]["ok"]) for k in keys)
    res["token_cost_of_a_definition"] = {"tokens_per_definition": round(dtok, 1), "requests_per_task_pass_A1S": round(L, 2), **{f"share_of_S_at_r={r}": round(dtok * (1 + r * (L - 1)) / (sum(bills[r][k]["S"] for k in keys) / len(keys)), 4) for r in RS}}
    # per-task expectation arrays
    out_v = {}
    for r in RS:
        SS = sum(bills[r][k]["S"] for k in keys); AA = sum(bills[r][k]["A"] for k in keys); rho = AA / SS - 1
        e = {"A1/S": round(AA / SS, 3), "rho": round(rho, 3), "H_observed/A1": round(sum(bills[r][k]["H"] for k in keys) / AA, 3), "S/A1": round(SS / AA, 3), "variants": {}}
        for pw in ("warm", "cold"):
            pc, pinfo = pred_cost(prow, r, pw == "warm"); e["predictor_call_" + pw] = {"cost": round(pc), "tokens": pinfo, "share_of_S_per_task_pass": round(pc / (SS / len(keys)), 3)}
        Vk = {}
        for v in vs[tasks[0]]:
            if v == "none_A1": continue
            ov = {}; mi = {}; rec = {}
            for t in tasks:
                sets = vs[t][v]; N = need(t)
                ov[t] = statistics.mean(len(P - N) for P in sets); mi[t] = [statistics.mean(len(N - P) / len(N) for P in sets), statistics.mean(1.0 if (N - P) else 0.0 for P in sets)]; rec[t] = statistics.mean(len(N & P) / len(N) for P in sets)
            uses_pred = v.startswith(("model", "retrieve_plus"))
            def vk(k, cdef, kappa, warm):
                t = k[1]; m = (1 - kappa) * mi[t][0] + kappa * mi[t][1]; pc, _ = pred_cost(prow, r, warm)
                return bills[r][k]["S"] * (1 + cdef * ov[t] + rho * m) + (pc if uses_pred else 0.0)
            def total(cdef, kappa, warm, ks): return sum(vk(k, cdef, kappa, warm) for k in ks)
            Vk[v] = {k: vk(k, 0.010, 0.5, True) for k in keys}
            items = [{"sc": sc[k[1]], "k": k} for k in keys]
            ratio = lambda x, c=0.010, kp=0.5, w=True: total(c, kp, w, [i["k"] for i in x]) / sum(bills[r][i["k"]]["A"] for i in x)
            central = ratio(items); lo, hi = boot_ci(items, ratio, B=1000)
            env = [ratio(items, c, kp, w) for c in CDEF for kp in KAPPA for w in ((True, False) if uses_pred else (True,))]
            Sr = SS / AA
            cold = ratio(items, 0.010, 0.5, False) if uses_pred else None
            e["variants"][v] = {"V/A1_central": round(central, 3), "bootstrap95_central_params": [round(lo, 3), round(hi, 3)], "V/A1_cold_predictor_central": (round(cold, 3) if cold is not None else None), "envelope_over_cost_parameters": [round(min(env), 3), round(max(env), 3)],
                                "fraction_of_oracle_gap_captured": round((1 - central) / (1 - Sr), 3) if abs(1 - Sr) > 1e-9 else None,
                                "mean_recall": round(statistics.mean(rec.values()), 3), "mean_over": round(statistics.mean(ov.values()), 2), "mean_missed_share": round(statistics.mean(m[0] for m in mi.values()), 3), "task_miss_rate": round(statistics.mean(m[1] for m in mi.values()), 3),
                                "mean_declared": round(statistics.mean(statistics.mean(len(P) for P in vs[t][v]) for t in tasks), 2), "uses_predictor": uses_pred}
        # out-of-fold operating-point selection by scenario (leave one scenario out; choose the candidate with the lowest summed modelled bill on the other scenarios)
        scs = sorted({sc[k[1]] for k in keys}); oof = {}
        FAM = {"model_based": ["model", "model_plus_p0.5", "model_plus_p0.3", "model_plus_p0.2", "model_core2", "retrieve_plus_k4"], "no_model": ["core_m2", "hist_p0.4", "retrieve_k12", "retrieve_k16", "retrieve_k20"],
               "all_deployable_incl_A1": ["none_A1", "core_m2", "hist_p0.4", "retrieve_k12", "retrieve_k16", "model", "model_plus_p0.5", "model_plus_p0.3", "model_core2", "retrieve_plus_k4"]}
        Vk["none_A1"] = {k: bills[r][k]["A"] for k in keys}
        for fam, cands in FAM.items():
            tot = 0.0; picks = collections.Counter()
            for s_ in scs:
                trn = [k for k in keys if sc[k[1]] != s_]; tst = [k for k in keys if sc[k[1]] == s_]
                best = min(cands, key=lambda c: sum(Vk[c][k] for k in trn)); picks[best] += 1; tot += sum(Vk[best][k] for k in tst)
            fixed = {c: round(sum(Vk[c][k] for k in keys) / AA, 3) for c in cands}; bc = min(fixed, key=fixed.get)
            oof[fam] = {"oof_V/A1": round(tot / AA, 3), "picks_by_held_out_scenario": dict(picks), "best_fixed_in_sample": [bc, fixed[bc]], "fixed_in_sample": fixed}
        e["oof_selection"] = oof
        out_v[f"r={r}"] = e
    res["by_r"] = out_v
    # validation: the model fed with H's actual over/miss per task-pass against H's observed bill
    val = {}
    for r in RS:
        pc, _ = pred_cost(prow, r, True); SS = sum(bills[r][k]["S"] for k in keys); AA = sum(bills[r][k]["A"] for k in keys); rho = AA / SS - 1; tot = {}
        for kp in KAPPA:
            V = 0.0
            for k in keys:
                h = H[k]["rec"]; dn = h["declared_needed"]; nd = S[k]["rec"]["needed"]; ov = len(h.get("seeds", [])) - dn; ms = nd - dn
                m = (1 - kp) * ms / nd + kp * (1.0 if ms > 0 else 0.0); V += bills[r][k]["S"] * (1 + 0.010 * ov + rho * m) + pc
            tot[f"kappa={kp}"] = round(V / AA, 3)
        val[f"r={r}"] = {"model_with_H_actual_over_miss_(c_def=1%)": tot, "H_observed/A1": round(sum(bills[r][k]["H"] for k in keys) / AA, 3)}
    res["validation_on_H"] = val
    OUT[mt] = res
json.dump(OUT, open(WS2 + "/cost.json", "w"), indent=1)
for mt in ("dsflash", "gptoss"):
    res = OUT[mt]; print("==", mt, res["typical_tasks"], res["c_def_evidence"], res["token_cost_of_a_definition"]); print(" validation", json.dumps(res["validation_on_H"]))
    for rk, e in res["by_r"].items():
        print(rk, "A1/S", e["A1/S"], "rho", e["rho"], "H obs/A1", e["H_observed/A1"], "S/A1", e["S/A1"], "pred warm", e["predictor_call_warm"]["share_of_S_per_task_pass"], "cold", e["predictor_call_cold"]["share_of_S_per_task_pass"])
        print("   OOF", json.dumps({f: (o["oof_V/A1"], o["best_fixed_in_sample"], o["picks_by_held_out_scenario"]) for f, o in e["oof_selection"].items()}))
        for v, x in e["variants"].items(): print("   %-17s V/A1 %.3f ci %s env %s captured %s | rec %.3f decl %.2f over %.2f miss-tasks %.2f" % (v, x["V/A1_central"], x["bootstrap95_central_params"], x["envelope_over_cost_parameters"], x["fraction_of_oracle_gap_captured"], x["mean_recall"], x["mean_declared"], x["mean_over"], x["task_miss_rate"]))
