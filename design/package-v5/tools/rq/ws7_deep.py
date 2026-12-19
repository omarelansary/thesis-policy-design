#!/usr/bin/env python3
"""WS7 deep analysis (offline; no model request). Run from design/package-v5:  python3 -I -B tools/rq/ws7_deep.py [A|B|C|all]
A  Is the day effect common to all arms? Phase B interleaved the arms, so within the run the default's level can move while the
   policy/default ratio stays put. Scenarios are cut into thirds by their run time (mean first_ts); per third the default's success and
   bill and the policy/default contrasts are reported, plus a slope of the scenario-level log bill ratio on time.
B  Does the predictor add value beyond a static list (GLM, same 60 tasks)? (1) ratio-of-ratios: each arm against its own same-day default;
   (2) coverage: share of the proxy-gold tools (needed tools, from successful runs of the task) that the declared list contains, against
   success, for the static list and for the predictor; (3) cost per solved task; (4) drift sensitivity: the policy re-expressed as if it had
   met the default's day effect.
C  Cheaper predictor (DeepSeek, same day): why the whole bill did not fall. Bill decomposed into predictor, per-request cost and request count;
   seeds lost against requests added (paired, per task); break-even number of lost needed tools.
Success uses the offline regrading of the 33 ungraded task-passes (ws6/data/rescore.json) and ws7/rescore.json. Bill: r = 0.08, w = 4.
Intervals: scenario-clustered percentile bootstrap, B = 2000, seed 20261213."""
import collections, json, math, os, random, sys, pathlib

PK = pathlib.Path(__file__).resolve().parents[2]
os.chdir(PK)
sys.path.insert(0, str(PK / "tools/rq"))
sys.path.insert(0, str(PK / "inputs/rq/ws6/policy-internals"))
import ws7_analyze as W7
import gold
OUT = PK / "inputs/rq/ws7/deep"
OUT.mkdir(exist_ok=True)
B, SEED = 2000, 20261213


def rows_b():
    rs = json.load(open("inputs/rq/ws6/data/rescore.json"))
    g = {(e["folder"], t): v["success"] for e in rs for t, v in e["graded"].items()}
    out = {}
    for l in open("inputs/rq/ws6/data/taskpasses.jsonl"):
        r = json.loads(l)
        k = (r["folder"], r["task"])
        r["success"] = bool(g[k]) if k in g else bool(r["success"])
        out[(r["model"], r["arm"], r["task"])] = r
    return out


def scen(t):
    return t.split("_")[0]


def boot(keys, f, seed=SEED, b=B):
    by = collections.defaultdict(list)
    for k in keys:
        by[scen(k)].append(k)
    sc = sorted(by)
    rnd = random.Random(seed)
    est = f(keys)
    v = []
    for _ in range(b):
        ks = [k for _ in sc for k in by[sc[rnd.randrange(len(sc))]]]
        try:
            v.append(f(ks))
        except ZeroDivisionError:
            pass
    v.sort()
    return [round(est, 3), round(v[int(0.025 * len(v))], 3), round(v[int(0.975 * len(v)) - 1], 3)]


def ratio(A, Bm, ks):
    return sum(A[k]["bill"] for k in ks) / sum(Bm[k]["bill"] for k in ks)


def sdiff(A, Bm, ks):
    return (sum(A[k]["success"] for k in ks) - sum(Bm[k]["success"] for k in ks)) / len(ks)


def partA():
    R = rows_b()
    res = {}
    for m, pol, base in (("deepseek", "pol", "a1"), ("gptoss", "pol", "a1"), ("glm", "pol", "a1")):
        P = {t: r for (mm, a, t), r in R.items() if mm == m and a == pol}
        A = {t: r for (mm, a, t), r in R.items() if mm == m and a == base}
        keys = sorted(set(P) & set(A))
        st = {}
        for t in keys:
            st.setdefault(scen(t), []).append((P[t]["first_ts"] + "|" + A[t]["first_ts"]))
        tm = {s: sorted(x.split("|")[0] for x in v)[0] for s, v in st.items()}   # scenario time = earliest policy start
        order = sorted(tm, key=lambda s: tm[s])
        third = {s: min(2, i * 3 // len(order)) for i, s in enumerate(order)}
        rows = []
        for q in range(3):
            ks = [k for k in keys if third[scen(k)] == q]
            rows.append({"third": q + 1, "from": tm[[s for s in order if third[s] == q][0]], "to": tm[[s for s in order if third[s] == q][-1]],
                         "scenarios": len({scen(k) for k in ks}), "default_success": round(sum(A[k]["success"] for k in ks) / len(ks), 3),
                         "default_bill_per_task": round(sum(A[k]["bill"] for k in ks) / len(ks)), "policy_bill_per_task": round(sum(P[k]["bill"] for k in ks) / len(ks)),
                         "bill_ratio": boot(ks, lambda z: ratio(P, A, z)), "success_diff": boot(ks, lambda z: sdiff(P, A, z))})
        # slope of the scenario-level log bill ratio on the scenario's time rank, bootstrap over scenarios
        rank = {s: i / (len(order) - 1) for i, s in enumerate(order)}

        def slope(ks):
            by = collections.defaultdict(list)
            for k in ks:
                by[scen(k)].append(k)
            xs, ys = [], []
            for s, z in by.items():
                xs.append(rank[s]); ys.append(math.log(sum(P[k]["bill"] for k in z) / sum(A[k]["bill"] for k in z)))
            mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
            return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        res[m] = {"n_tasks": len(keys), "thirds": rows, "slope_log_ratio_per_run": boot(keys, slope)}
    json.dump(res, open(OUT / "A-time-stability.json", "w"), indent=1)
    for m, v in res.items():
        print("\nA.", m, "tasks", v["n_tasks"])
        for r in v["thirds"]:
            print("  third", r["third"], r["from"][5:16], "->", r["to"][5:16], "scen", r["scenarios"], "default success", r["default_success"],
                  "default bill/task", r["default_bill_per_task"], "| pol/A1 bill", r["bill_ratio"], "succ diff", r["success_diff"])
        print("  slope of log(bill ratio) over the run:", v["slope_log_ratio_per_run"])
    return res


def glm_arm_info():
    """per task: success, bill, declared non-core tools (policy.jsonl) for static_today, A1_today, pol_B, A1_B"""
    out = {}
    for lab in ("A1_B", "pol_B", "A1_today", "static_today"):
        a = W7.load("glm", lab)
        prefix, arm = W7.ARMS["glm"][lab]
        dec = {}
        for p, d in W7.EA.discover(W7.RUNS, prefix, arm, (1,)):
            try:
                for l in open(d + "/trace/policy.jsonl"):
                    e = json.loads(l)
                    if e.get("kind") == "exposure" and e.get("task") in a and e["task"] not in dec:
                        dec[e["task"]] = [n for n in (e.get("declared") or []) if not gold.lib.is_core(n)]
            except FileNotFoundError:
                pass
        for t, x in a.items():
            x["declared"] = dec.get(t)
        out[lab] = a
    return out


def partB():
    arms = glm_arm_info()
    keys = sorted(set.intersection(*[set(v) for v in arms.values()]))
    A1b, Pb, A1t, St = arms["A1_B"], arms["pol_B"], arms["A1_today"], arms["static_today"]
    res = {"n_tasks": len(keys), "n_scenarios": len({scen(k) for k in keys})}
    # 1 ratio of ratios and difference of differences (each arm against its own same-day default)
    rr = lambda ks: (ratio(Pb, A1b, ks)) / (ratio(St, A1t, ks))
    dd = lambda ks: (sdiff(Pb, A1b, ks)) - (sdiff(St, A1t, ks))
    res["ratio_of_ratios_pol_over_static"] = boot(keys, rr)
    res["diff_of_diffs_success_pol_minus_static"] = boot(keys, dd)
    res["pol_vs_own_default_phaseB"] = {"bill": boot(keys, lambda ks: ratio(Pb, A1b, ks)), "success": boot(keys, lambda ks: sdiff(Pb, A1b, ks))}
    res["static_vs_own_default_sameday"] = {"bill": boot(keys, lambda ks: ratio(St, A1t, ks)), "success": boot(keys, lambda ks: sdiff(St, A1t, ks))}
    # 3 cost per solved task (ratio of sums), same 60 tasks
    cps = lambda X: lambda ks: sum(X[k]["bill"] for k in ks) / max(1, sum(X[k]["success"] for k in ks))
    res["cost_per_solved_task"] = {n: boot(keys, cps(X)) for n, X in (("A1_B", A1b), ("pol_B", Pb), ("A1_today", A1t), ("static_today", St))}
    res["cost_per_solved_pol_over_static"] = boot(keys, lambda ks: cps(Pb)(ks) / cps(St)(ks))
    # 4 drift sensitivity: apply the default's day effect (logit shift of success, multiplicative bill shift) to the policy
    s0, s1 = sum(A1b[k]["success"] for k in keys) / len(keys), sum(A1t[k]["success"] for k in keys) / len(keys)
    lg = lambda p: math.log(p / (1 - p))
    shift = lg(s1) - lg(s0)
    sp = sum(Pb[k]["success"] for k in keys) / len(keys)
    sp_adj = 1 / (1 + math.exp(-(lg(sp) + shift)))
    bshift = sum(A1t[k]["bill"] for k in keys) / sum(A1b[k]["bill"] for k in keys)
    res["drift_sensitivity"] = {"default_success_b_to_today": [round(s0, 3), round(s1, 3)], "logit_shift": round(shift, 3), "policy_success_b": round(sp, 3),
                                "policy_success_if_same_logit_shift": round(sp_adj, 3), "default_bill_shift": round(bshift, 3),
                                "policy_bill_per_task_b": round(sum(Pb[k]["bill"] for k in keys) / len(keys)),
                                "policy_bill_per_task_if_same_bill_shift": round(bshift * sum(Pb[k]["bill"] for k in keys) / len(keys)),
                                "static_bill_per_task": round(sum(St[k]["bill"] for k in keys) / len(keys)),
                                "static_success": round(sum(St[k]["success"] for k in keys) / len(keys), 3)}
    # 2 coverage against success; proxy gold (maj: needed in at least half of successful runs; any: union) from phase B runs of all models
    rows, tp, tr, cat, U, A, G, tasks = gold.build()
    cov = {}
    for gname in ("maj", "any"):
        tab = {}
        for lab, X in (("static_today", St), ("pol_B", Pb), ("A1_today", A1t), ("A1_B", A1b)):
            r = []
            for k in keys:
                g = G[gname].get(k)
                if not g:
                    continue
                if lab.startswith("A1"):
                    c = 0.0
                else:
                    c = len(set(X[k]["declared"] or []) & g) / len(g)
                r.append((k, c, X[k]["success"], len(g)))
            tab[lab] = r
        cov[gname] = tab
    bins = [(0, 0.001, "0"), (0.001, 0.5, "(0,0.5)"), (0.5, 0.999, "[0.5,1)"), (0.999, 1.01, "1")]
    out = {}
    for gname, tab in cov.items():
        o = {}
        for lab in ("static_today", "pol_B"):
            o[lab] = {}
            for lo, hi, nm in bins:
                z = [x for x in tab[lab] if lo <= x[1] < hi]
                o[lab][nm] = {"n": len(z), "success": round(sum(x[2] for x in z) / len(z), 3) if z else None}
            o[lab]["mean_recall"] = round(sum(x[1] for x in tab[lab]) / len(tab[lab]), 3)
            o[lab]["n_gold_tasks"] = len(tab[lab])
        # same tasks, same-day default success (A1 has no declared list)
        o["A1_today_on_same_tasks"] = round(sum(x[2] for x in tab["A1_today"]) / len(tab["A1_today"]), 3)
        o["A1_B_on_same_tasks"] = round(sum(x[2] for x in tab["A1_B"]) / len(tab["A1_B"]), 3)
        # tasks where the static list covers everything needed: does static match the policy there?
        fullS = {x[0] for x in tab["static_today"] if x[1] >= 0.999}
        o["static_full_coverage_tasks"] = {"n": len(fullS), "static_success": round(sum(St[k]["success"] for k in fullS) / max(1, len(fullS)), 3),
                                           "pol_success_same_tasks": round(sum(Pb[k]["success"] for k in fullS) / max(1, len(fullS)), 3),
                                           "A1_today_same_tasks": round(sum(A1t[k]["success"] for k in fullS) / max(1, len(fullS)), 3)}
        # success of static with and without any needed tool the list lacks: logistic-free comparison by missing count
        out[gname] = o
    res["coverage"] = out
    # 5 cost anatomy of the static arm: requests, capped, tokens per request
    anat = {}
    for lab, X in (("A1_B", A1b), ("pol_B", Pb), ("A1_today", A1t), ("static_today", St)):
        n = len(keys)
        anat[lab] = {"requests_per_task": round(sum(X[k]["requests"] for k in keys) / n, 1), "bill_per_request": round(sum(X[k]["bill"] for k in keys) / sum(X[k]["requests"] for k in keys)),
                     "capped": sum(X[k]["capped"] for k in keys), "success_among_capped": sum(X[k]["success"] for k in keys if X[k]["capped"])}
    res["anatomy"] = anat
    json.dump(res, open(OUT / "B-predictor-vs-static.json", "w"), indent=1)
    print("\nB. GLM, tasks", len(keys), "scenarios", res["n_scenarios"])
    for k in ("pol_vs_own_default_phaseB", "static_vs_own_default_sameday", "ratio_of_ratios_pol_over_static", "diff_of_diffs_success_pol_minus_static", "cost_per_solved_task", "cost_per_solved_pol_over_static", "drift_sensitivity", "anatomy"):
        print(" ", k, json.dumps(res[k]))
    for g, o in out.items():
        print("  coverage", g, json.dumps(o))
    return res


def partC():
    P = W7.load("deepseek", "pol_today")
    C = W7.load("deepseek", "pol_cheap_today")
    keys = sorted(set(P) & set(C))
    # seeds per task from policy.jsonl
    seeds = {}
    for lab, (prefix, arm) in (("P", ("scds-pr", "pol")), ("C", ("scds-pc", "pol"))):
        s = {}
        for p, d in W7.EA.discover(W7.RUNS, prefix, arm, (1,)):
            try:
                for l in open(d + "/trace/policy.jsonl"):
                    e = json.loads(l)
                    if e.get("kind") == "exposure" and e.get("task") in P and e["task"] not in s:
                        s[e["task"]] = set(n for n in (e.get("declared") or []) if not gold.lib.is_core(n))
            except FileNotFoundError:
                pass
        seeds[lab] = s
    rows, tp, tr, cat, U, A, G, tasks = gold.build()
    res = {"n_tasks": len(keys), "n_scenarios": len({scen(k) for k in keys})}
    n = len(keys)
    res["per_task"] = {a: {"bill": round(sum(X[k]["bill"] for k in keys) / n), "predictor_bill": round(sum(X[k]["pred_bill"] for k in keys) / n),
                           "agent_bill": round(sum(X[k]["bill"] - X[k]["pred_bill"] for k in keys) / n), "requests": round(sum(X[k]["requests"] for k in keys) / n, 2),
                           "searches": round(sum(X[k]["searches"] for k in keys) / n, 2), "success": round(sum(X[k]["success"] for k in keys) / n, 3),
                           "agent_bill_per_request": round(sum(X[k]["bill"] - X[k]["pred_bill"] for k in keys) / sum(X[k]["requests"] for k in keys))}
                       for a, X in (("pol_today", P), ("pol_cheap_today", C))}
    # decomposition of the change in the whole bill per task: predictor saving, agent-side change
    dp = res["per_task"]["pol_cheap_today"]["predictor_bill"] - res["per_task"]["pol_today"]["predictor_bill"]
    da = res["per_task"]["pol_cheap_today"]["agent_bill"] - res["per_task"]["pol_today"]["agent_bill"]
    res["decomposition_per_task"] = {"predictor": dp, "agent_side": da, "total": dp + da, "share_agent_side_of_pol_today_bill": round(da / res["per_task"]["pol_today"]["bill"], 3)}
    res["agent_side_ratio"] = boot(keys, lambda ks: sum(C[k]["bill"] - C[k]["pred_bill"] for k in ks) / sum(P[k]["bill"] - P[k]["pred_bill"] for k in ks))
    res["predictor_ratio"] = boot(keys, lambda ks: sum(C[k]["pred_bill"] for k in ks) / sum(P[k]["pred_bill"] for k in ks))
    res["whole_ratio"] = boot(keys, lambda ks: ratio(C, P, ks))
    # seeds lost (in the full predictor's list, not in the cheap one), against requests and searches added, per task
    pts = []
    for k in keys:
        if k in seeds["P"] and k in seeds["C"]:
            lost = len(seeds["P"][k] - seeds["C"][k])
            gained = len(seeds["C"][k] - seeds["P"][k])
            g = G["maj"].get(k)
            needed_lost = len((seeds["P"][k] - seeds["C"][k]) & g) if g else None
            pts.append({"task": k, "lost": lost, "gained": gained, "needed_lost": needed_lost, "d_requests": C[k]["requests"] - P[k]["requests"],
                        "d_searches": C[k]["searches"] - P[k]["searches"], "d_agent_bill": (C[k]["bill"] - C[k]["pred_bill"]) - (P[k]["bill"] - P[k]["pred_bill"]),
                        "pol_recall": (len(seeds["P"][k] & g) / len(g)) if g else None, "cheap_recall": (len(seeds["C"][k] & g) / len(g)) if g else None})
    res["n_with_seeds"] = len(pts)

    def slope(ks, xf, yf):
        z = [p for p in pts if p["task"] in set(ks) and xf(p) is not None]
        xs, ys = [xf(p) for p in z], [yf(p) for p in z]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    tk = [p["task"] for p in pts]
    res["searches_per_lost_seed"] = boot(tk, lambda ks: slope(ks, lambda p: p["lost"], lambda p: p["d_searches"]))
    res["requests_per_lost_seed"] = boot(tk, lambda ks: slope(ks, lambda p: p["lost"], lambda p: p["d_requests"]))
    res["agent_bill_per_lost_seed"] = boot(tk, lambda ks: slope(ks, lambda p: p["lost"], lambda p: p["d_agent_bill"]))
    zn = [p for p in pts if p["needed_lost"] is not None]
    tn = [p["task"] for p in zn]
    res["agent_bill_per_needed_lost_seed"] = boot(tn, lambda ks: slope(ks, lambda p: p["needed_lost"], lambda p: p["d_agent_bill"]))
    res["searches_per_needed_lost_seed"] = boot(tn, lambda ks: slope(ks, lambda p: p["needed_lost"], lambda p: p["d_searches"]))
    res["mean_lost_seeds_per_task"] = round(sum(p["lost"] for p in pts) / len(pts), 2)
    res["mean_needed_lost_per_task"] = round(sum(p["needed_lost"] for p in zn) / len(zn), 2)
    res["mean_recall_vs_maj_gold"] = {"pol_today": round(sum(p["pol_recall"] for p in zn if p["pol_recall"] is not None) / len(zn), 3),
                                      "pol_cheap_today": round(sum(p["cheap_recall"] for p in zn if p["cheap_recall"] is not None) / len(zn), 3)}
    # by recall class of the cheap predictor: tasks it covered fully against not
    for nm, f in (("cheap_full_cover", lambda p: p["cheap_recall"] is not None and p["cheap_recall"] >= 0.999), ("cheap_partial", lambda p: p["cheap_recall"] is not None and p["cheap_recall"] < 0.999)):
        z = {p["task"] for p in pts if f(p)}
        if z:
            res.setdefault("by_cheap_recall_class", {})[nm] = {"n": len(z), "whole_ratio": boot(sorted(z), lambda ks: ratio(C, P, ks)),
                                                              "searches_cheap": round(sum(C[k]["searches"] for k in z) / len(z), 2), "searches_pol": round(sum(P[k]["searches"] for k in z) / len(z), 2)}
    # break-even: the predictor saving per task divided by the agent cost of one needed seed lost
    sav = -dp
    res["break_even"] = {"predictor_saving_per_task": sav, "agent_cost_per_needed_lost_seed_point": res["agent_bill_per_needed_lost_seed"][0],
                         "needed_lost_seeds_that_cancel_the_saving": round(sav / res["agent_bill_per_needed_lost_seed"][0], 2) if res["agent_bill_per_needed_lost_seed"][0] > 0 else None,
                         "observed_needed_lost_per_task": res["mean_needed_lost_per_task"]}
    json.dump(res, open(OUT / "C-cheaper-predictor.json", "w"), indent=1)
    print("\nC. DeepSeek cheaper predictor, tasks", len(keys))
    for k, v in res.items():
        if k not in ("n_tasks",):
            print(" ", k, json.dumps(v))
    return res


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for nm, f in (("A", partA), ("B", partB), ("C", partC)):
        if which in (nm, "all"):
            f()
