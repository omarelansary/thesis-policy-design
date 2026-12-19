"""Prints compact tables from the JSON outputs (to copy into REPORT.md). Run: python3 -I render.py [section]"""
import json, sys
D = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws6/bill-anatomy/"
A = json.load(open(D + "anatomy-all.json"))
f3 = lambda t: f"{t[0]:.3f} [{t[1]:.3f}, {t[2]:.3f}]"
f2 = lambda t: f"{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}]"
sec = sys.argv[1] if len(sys.argv) > 1 else "all"
if sec in ("all", "add"):
    print("## additive (points of B bill)")
    for k, r in A.items():
        a = r["additive"]
        print(k, "| total", f2(a["total_minus_1"]), "| main fresh", f2(a["fresh"]), "| cached", f2(a["cached"]), "| reason", f2(a["reason"]), "| visible", f2(a["visible"]),
              "| pred fresh", f2(a["pred_fresh"]), "| pred cached", f2(a["pred_cached"]), "| pred out", f2(a["pred_out"]))
if sec in ("all", "mult"):
    print("## multiplicative")
    for k, r in A.items():
        m = r["mult"]
        print(k, "| total", f3(m["total"]), "| requests", f3(m["requests"]), "| prompt", f3(m["prompt"]), "| cache", f3(m["cache"]), "| output", f3(m["output"]), "| pred overhead", f3(m["predictor_overhead"]))
    print("## descriptives A | B")
    for k, r in A.items():
        d = r["desc"]
        for nm in "AB":
            x = d[nm]
            print(k, nm, {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in x.items()})
if sec in ("all", "profile"):
    for k, r in A.items():
        print("## profile", k)
        for b in r["profile"]:
            print("  ", b["bucket"], "billA %.0f billB %.0f reqA %.2f reqB %.2f saving pts" % (b["bill_A_per_task"], b["bill_B_per_task"], b["requests_A_per_task"], b["requests_B_per_task"]), f2(b["saving_in_points_of_B_bill"]))
        print("  first request", {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in r["first_request"].items()})
if sec in ("all", "robust"):
    for k, r in A.items():
        print("## robust", k)
        for kk, v in r["robust"].items(): print("  ", kk, f3(v))
if sec in ("all", "tails"):
    for k, r in A.items():
        t = r["tails"]
        print("## tails", k, {kk: (round(v, 1) if isinstance(v, float) else v) for kk, v in t.items() if kk in ("n", "mean_bill_A", "mean_bill_B", "median_bill_A", "median_bill_B", "p90_A", "p90_B", "p99_A", "p99_B", "max_A", "max_B", "share_tasks_A_cheaper")})
        print("  top-share of bill A", [round(x, 3) for x in t["share_of_total_bill_top_1_5_10pct_tasks_A"]], "B", [round(x, 3) for x in t["share_of_total_bill_top_1_5_10pct_tasks_B"]])
        for kk, v in t["share_of_total_saving"].items(): print("  ", kk, f3(v))
        for kk, v in t["drop_k_largest_abs_diff"].items(): print("   drop |d| k=", kk, f3(v))
        for kk, v in t["drop_k_largest_saving_only"].items(): print("   drop biggest savings k=", kk, f3(v))
        for kk, v in t["drop_k_largest_dearer_only"].items(): print("   drop biggest losses k=", kk, f3(v))
        for g in t["klass_pairs"]: print("   klass", g["klass_A"], g["klass_B"], "n", g["n"], "ratio %.3f" % g["ratio"], "pts", f2(g["points_ci"]), "meanA %.0f meanB %.0f accA %.2f accB %.2f" % (g["mean_bill_A"], g["mean_bill_B"], g["acc_A"], g["acc_B"]))
if sec in ("all", "strata"):
    for k, r in A.items():
        s = r["strata"]
        print("## strata", k)
        for g in ("both succeed", "both fail", "only A succeeds", "only B succeeds"):
            x = s[g]
            if x["n"]: print("  ", g, "n", x["n"], "meanA %.0f meanB %.0f" % (x["mean_bill_A"], x["mean_bill_B"]), "ratio", f3(x["ratio"]), "pts", f2(x["points_of_B_total"]))
        print("   cost per solved ratio", f3(s["cost_per_solved_ratio"]), "A %.0f B %.0f" % (s["cost_per_solved_A"], s["cost_per_solved_B"]), "succ", s["successes_A"], s["successes_B"],
              "| r0.02", f3(s["cost_per_solved_ratio_r0.02"]), "| r0.5", f3(s["cost_per_solved_ratio_r0.5"]))
        print("   incremental/extra success", s["incremental_bill_per_extra_success"], "waste share A %.3f B %.3f" % (s["share_of_bill_on_failed_tasks_A"], s["share_of_bill_on_failed_tasks_B"]),
              "mean bill success A %.0f B %.0f fail A %.0f B %.0f" % (s["mean_bill_of_successes_A"], s["mean_bill_of_successes_B"], s["mean_bill_of_failures_A"], s["mean_bill_of_failures_B"]))
if sec in ("all", "res"):
    for k, r in A.items():
        x = r["resources"]
        print("## resources", k, {kk: f3(v) for kk, v in x.items() if kk.endswith("ratio") or kk.endswith("_ratio")})
        print("   ", {kk: round(v, 2) for kk, v in x["per_task"].items()})
if sec in ("all", "schema"):
    print(json.dumps(json.load(open(D + "anatomy-schema.json")), indent=1))
