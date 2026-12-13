"""WS2 step 1: H against A1-S per task-pass on Stage C (both models).  Offline.  Output: ws2/decomposition.json.
Bill = (prompt - cached) + r*cached + 4*output (r = 0.08).  'ideal' = the same bill with an ideal cache after request 1 (provider cache-hit drift removed).
Strata: never-capped (tasks no arm capped in either pass; DS 45, gp 35 tasks), cap-prone, all."""
import sys; sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws2")
from ws2_lib import *
R = SA.R_REF
OUT = {}
for mt in ("dsflash", "gptoss"):
    D = loadall(mt); H, S, A, P = D["h"], D["a1s"], D["a1"], D["a1sp"]
    keys = sorted(set(H) & set(S) & set(A) & set(P))
    rows = []
    for k in keys:
        h, s = H[k]["rec"], S[k]["rec"]; dn = h["declared_needed"]; nd = s["needed"]; sd = len(h.get("seeds", []))
        rows.append({"k": k, "sc": k[1].split("_")[0], "cap": k[1] in CAPPRONE[mt], "both_uncapped": (not capped(H[k])) and (not capped(S[k])),
                     "needed": nd, "decl": sd, "miss": nd - dn, "over": sd - dn,
                     "A": SA.bill(A[k]["ok"], R), "S": SA.bill(S[k]["ok"], R), "SP": SA.bill(P[k]["ok"], R), "Hag": SA.bill(H[k]["ok"][1:], R), "pred": SA.bill(H[k]["ok"][:1], R),
                     "A_i": ideal_bill(A[k]["ok"]), "S_i": ideal_bill(S[k]["ok"]), "Hag_i": ideal_bill(H[k]["ok"][1:]), "SP_i": ideal_bill(P[k]["ok"]),
                     "rqH": len(H[k]["ok"]) - 1, "rqS": len(S[k]["ok"]), "rqA": len(A[k]["ok"]), "srH": h.get("searches", 0) or 0, "srS": s.get("searches", 0) or 0, "srA": A[k]["rec"].get("searches", 0) or 0,
                     "outH": sum(x["completion"] for x in H[k]["ok"][1:]), "outS": sum(x["completion"] for x in S[k]["ok"])})
    res = {}
    for lab, sel in (("never_capped", lambda r: not r["cap"]), ("cap_prone", lambda r: r["cap"]), ("all", lambda r: True), ("both_uncapped_pairs", lambda r: r["both_uncapped"])):
        rr = [r for r in rows if sel(r)]; n = len(rr)
        if not n: continue
        f = lambda key: sum(r[key] for r in rr)
        rat = lambda a, b: f(a) / f(b)
        e = {"n_task_passes": n,
             "bill_per_task_pass": {"A1": round(f("A") / n), "A1S": round(f("S") / n), "A1SP": round(f("SP") / n), "H_total": round((f("Hag") + f("pred")) / n), "H_predictor_call": round(f("pred") / n), "H_agent_part": round(f("Hag") / n)},
             "ratios_observed": {"H/A1": round((f("Hag") + f("pred")) / f("A"), 3), "A1S/A1": round(rat("S", "A"), 3), "H/A1S": round((f("Hag") + f("pred")) / f("S"), 3),
                                 "predictor_share_of_A1S": round(rat("pred", "S"), 3), "Hagent/A1S": round(rat("Hag", "S"), 3), "A1SP/A1S": round(rat("SP", "S"), 3)},
             "ratios_ideal_cache": {"A1/A1S": round(rat("A_i", "S_i"), 3), "Hagent/A1S": round(rat("Hag_i", "S_i"), 3), "A1SP/A1S": round(rat("SP_i", "S_i"), 3)},
             "agent_requests_per_task_pass": {"H_excl_predictor": round(f("rqH") / n, 2), "A1S": round(f("rqS") / n, 2), "A1": round(f("rqA") / n, 2), "H_excl/A1S": round(rat("rqH", "rqS"), 3), "H_incl_predictor/A1S": round((f("rqH") + n) / f("rqS"), 3)},
             "searches_per_task_pass": {"H": round(f("srH") / n, 2), "A1S": round(f("srS") / n, 2), "A1": round(f("srA") / n, 2)},
             "output_tokens_per_task_pass": {"H_agent": round(f("outH") / n), "A1S": round(f("outS") / n)},
             "declared_needed_over_miss": {"needed_per_tp": round(f("needed") / n, 2), "H_declared_non_core": round(f("decl") / n, 2), "over_per_tp": round(f("over") / n, 2), "miss_per_tp": round(f("miss") / n, 3), "task_passes_with_miss": sum(1 for r in rr if r["miss"] > 0)}}
        for nm, num, den in (("H/A1S", lambda r: r["Hag"] + r["pred"], lambda r: r["S"]), ("Hagent/A1S", lambda r: r["Hag"], lambda r: r["S"]), ("Hagent_ideal/A1S_ideal", lambda r: r["Hag_i"], lambda r: r["S_i"])):
            lo, hi = boot_ci(rr, lambda x: sum(num(r) for r in x) / sum(den(r) for r in x)); e.setdefault("scenario_bootstrap_95", {})[nm] = [round(lo, 3), round(hi, 3)]
        res[lab] = e
    # by recall group (never-capped and all)
    grp = {}
    for lab, sel in (("never_capped", lambda r: not r["cap"]), ("all", lambda r: True)):
        for g, pr in (("full_recall", lambda r: r["miss"] == 0), ("miss_ge_1", lambda r: r["miss"] >= 1)):
            rr = [r for r in rows if sel(r) and pr(r)]
            if not rr: continue
            lo, hi = boot_ci(rr, lambda x: sum(r["Hag"] for r in x) / sum(r["S"] for r in x))
            grp[f"{lab}/{g}"] = {"n": len(rr), "agentH/A1S": round(sum(r["Hag"] for r in rr) / sum(r["S"] for r in rr), 3), "ci95": [round(lo, 3), round(hi, 3)], "agentH_ideal/A1S_ideal": round(sum(r["Hag_i"] for r in rr) / sum(r["S_i"] for r in rr), 3),
                                 "agent_requests_H/A1S": round(sum(r["rqH"] for r in rr) / sum(r["rqS"] for r in rr), 3), "searches_H": round(sum(r["srH"] for r in rr) / len(rr), 2), "searches_A1S": round(sum(r["srS"] for r in rr) / len(rr), 2),
                                 "mean_miss": round(sum(r["miss"] for r in rr) / len(rr), 2), "mean_over": round(sum(r["over"] for r in rr) / len(rr), 2)}
    res["by_recall_group"] = grp
    # largest request outliers among pairs where both finish
    both = [r for r in rows if r["both_uncapped"]]
    d = sorted(((r["rqH"] - r["rqS"], r["k"]) for r in both), reverse=True)
    res["both_uncapped_request_difference"] = {"pairs": len(both), "sum_diff": sum(x for x, _ in d), "top5": [(x, k) for x, k in d[:5]], "sum_diff_without_top1": sum(x for x, _ in d[1:]),
                                               "H_over_A1S_incl_predictor": round((sum(r["rqH"] for r in both) + len(both)) / sum(r["rqS"] for r in both), 3), "H_over_A1S_excl_predictor": round(sum(r["rqH"] for r in both) / sum(r["rqS"] for r in both), 3),
                                               "excl_predictor_and_top1": round((sum(r["rqH"] for r in both) - d[0][0]) / sum(r["rqS"] for r in both), 3)}
    # first-request cache share by arm (cross-task prefix sharing is lost when the declared array varies per task)
    fr = {}
    for a, Dd in D.items():
        v = [(x["ok"][0]["prompt"], x["ok"][0]["cached"] or 0) for x in Dd.values() if x["ok"]]
        fr[a] = {"first_request_prompt_tokens": round(statistics.mean(p for p, c in v)), "cached_share": round(sum(c for p, c in v) / sum(p for p, c in v), 3)}
    res["first_request"] = fr
    OUT[mt] = res
json.dump(OUT, open(WS2 + "/decomposition.json", "w"), indent=1)
for mt, res in OUT.items():
    print("==", mt)
    for lab in ("never_capped", "all", "cap_prone"):
        e = res[lab]; print(lab, e["n_task_passes"], e["ratios_observed"], e["ratios_ideal_cache"], e["scenario_bootstrap_95"])
    print(res["by_recall_group"]); print(res["both_uncapped_request_difference"]); print(res["first_request"])
