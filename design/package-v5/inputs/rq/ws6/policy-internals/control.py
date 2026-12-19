"""WS6 policy-internals, part 2: execution control (guard-safe) -- stops, decision counts, forced-control ablations, counterfactual rule sweep.
Run from design/package-v5:  python3 -I -B inputs/rq/ws6/policy-internals/control.py   (writes control.json)

Counterfactual replays truncate stored runs (replay.py reproduces all 53 actual policy stops, rule and step, exactly).
  Bill after truncation: exact for the prefix actually run (same requests, same tokens).
  Success after truncation: a run that succeeded and is stopped before its end is counted as a success LOST.  This is pessimistic (an upper bound on
  losses): the environment state at the stop step might already pass the tests.  A run that failed is never counted as gained.  It cannot show
  what a stopped agent might have done differently, and a real deployment would face fresh sampling noise.  All rule sweeps use outcomes: oracle."""
import collections, json, math, os, statistics as st, sys
sys.path.insert(0, os.path.join(os.getcwd(), "inputs/rq/ws6/policy-internals"))
import lib, replay

rows, tp = lib.load_tp()
tr = lib.build_traj()
sc = lambda k: k[2].split("_")[0]
GS = replay.GUARD_SAFE
OUT = {}


def keys_of(m, a):
    return sorted(k for k in tp if k[0] == m and k[1] == a)


# ------------------------------------------------------------------ C1 every policy stop
stops = []
for k in sorted(tp):
    r = tp[k]
    if not r["policy_stop"]:
        continue
    m, a, t = k
    ps = r["policy_stop"]
    rule = ps["reason"].split(":")[0]
    row = {"model": m, "arm": a, "task": t, "rule": rule, "step": ps["step"], "bill_at_stop": round(r["bill"]), "pred_bill": round(r["pred_bill"]),
           "n_calls_total": r["tool_calls_total"], "n_err_results": sum(1 for q in tr[k]["reqs"] if q["all_err"]), "text_only": sum(1 for q in tr[k]["reqs"] if q["ncalls"] == 0),
           "searches": r["searches"], "difficulty": r["gt_difficulty"], "place_order": r["place_order"]}
    for twin in ("pol_nocon", "a1", "pol"):
        k2 = (m, twin, t)
        if twin != a and k2 in tp:
            q = tp[k2]
            row["twin_" + twin] = {"success": q["success"], "klass": q["klass"], "bill": round(q["bill"]), "steps": q["steps"]}
    # what the stop pattern looked like in the last 10 requests
    rq = tr[k]["reqs"]
    row["last10_names"] = [",".join(sorted(set(x["names"]))) if x["names"] else "(text)" for x in rq[-10:]]
    stops.append(row)
OUT["C1_stops"] = stops


def twin_summary(rows_, twin):
    s = [x for x in rows_ if ("twin_" + twin) in x]
    if not s:
        return None
    return {"n": len(s), "twin_success": sum(1 for x in s if x["twin_" + twin]["success"]), "twin_capped_or_stopped": sum(1 for x in s if x["twin_" + twin]["klass"] != "completed"),
            "twin_bill_sum": sum(x["twin_" + twin]["bill"] for x in s), "stop_bill_sum": sum(x["bill_at_stop"] for x in s),
            "twin_steps_mean": round(st.mean(x["twin_" + twin]["steps"] for x in s), 1), "stop_steps_mean": round(st.mean(x["step"] for x in s), 1)}


by_rule = collections.defaultdict(list)
for x in stops:
    by_rule[(x["model"], x["arm"], x["rule"])].append(x)
OUT["C1_summary"] = {}
for (m, a, rule), xs in sorted(by_rule.items()):
    OUT["C1_summary"]["%s/%s/%s" % (m, a, rule)] = {"n": len(xs), "steps": sorted(x["step"] for x in xs), "bill_at_stop_mean": round(st.mean(x["bill_at_stop"] for x in xs)),
                                                      "twin_pol_nocon": twin_summary(xs, "pol_nocon"), "twin_a1": twin_summary(xs, "a1"), "twin_pol": twin_summary(xs, "pol")}

# ------------------------------------------------------------------ C2 decision counts
dec = {}
for m, a in (("deepseek", "pol"), ("deepseek", "pol_nocon"), ("deepseek", "pol_noexp"), ("gptoss", "pol"), ("glm", "pol"), ("gptoss", "pol_forcectl"), ("glm", "pol_forcectl")):
    c = collections.Counter()
    ntask = 0
    for k in keys_of(m, a):
        pc = tp[k]["policy_control"]
        if pc:
            ntask += 1
            for kk, v in pc.items():
                c[kk] += v
    dec["%s/%s" % (m, a)] = {"tasks_with_controller": ntask, **dict(c)}
OUT["C2_decisions"] = dec

# ------------------------------------------------------------------ C3 forced-control ablations vs the control-off twin
C3 = {}
for m in ("gptoss", "glm"):
    ks = keys_of(m, "pol_forcectl")
    out = {"n": len(ks), "stops": sum(1 for k in ks if tp[k]["policy_stop"]), "rules": dict(collections.Counter(tp[k]["policy_stop"]["reason"].split(":")[0] for k in ks if tp[k]["policy_stop"]))}
    P = {k: tp[k]["bill"] for k in ks}
    Q = {k: tp[(m, "pol", k[2])]["bill"] for k in ks}
    out["bill_forcectl_over_pol"] = [round(x, 3) for x in lib.boot_ratio(P, Q, ks, sc)]
    out["acc_forcectl"] = round(sum(tp[k]["success"] for k in ks) / len(ks), 3)
    out["acc_pol_same_tasks"] = round(sum(tp[(m, "pol", k[2])]["success"] for k in ks) / len(ks), 3)
    out["acc_diff"] = [round(x, 3) for x in lib.boot_stat(ks, sc, lambda s: sum(int(tp[k]["success"]) - int(tp[(m, "pol", k[2])]["success"]) for k in s) / len(s))]
    st_ = [k for k in ks if tp[k]["policy_stop"]]
    out["stopped_twin_pol_success"] = sum(1 for k in st_ if tp[(m, "pol", k[2])]["success"])
    out["stopped_twin_pol_klass"] = dict(collections.Counter(tp[(m, "pol", k[2])]["klass"] for k in st_))
    out["stopped_bill_sum"] = round(sum(tp[k]["bill"] for k in st_)); out["stopped_twin_bill_sum"] = round(sum(tp[(m, "pol", k[2])]["bill"] for k in st_))
    out["stopped_steps"] = sorted(tp[k]["policy_stop"]["step"] for k in st_)
    out["stopped_twin_steps"] = sorted(tp[(m, "pol", k[2])]["steps"] for k in st_)
    # replay check: what would guard-safe do on the control-off pol twin tasks of these 60 tasks
    rep = [(k, replay.replay(tr[(m, "pol", k[2])]["reqs"], GS)) for k in ks]
    out["replay_on_pol_twin_fires"] = sum(1 for _, r in rep if r)
    C3[m] = out
OUT["C3_forced"] = C3


# ------------------------------------------------------------------ C4 counterfactual sweep
def evaluate(model, arm, params, ks=None, allow=False):
    """(full bill sum, truncated bill sum, successes, successes lost, n stopped) for rule `params` replayed on arm's runs"""
    ks = ks or keys_of(model, arm)
    fb = tb = lost = nst = 0
    for k in ks:
        full = replay.bill_upto(tr[k], None)
        res = replay.replay(tr[k]["reqs"], params)
        fb += full
        if res:
            nst += 1
            tb += replay.bill_upto(tr[k], res[0])
            lost += 1 if tp[k]["success"] else 0
        else:
            tb += full
    return fb, tb, sum(1 for k in ks if tp[k]["success"]), lost, nst


def per_task(model, arm, params, ks):
    """dict key -> (full, trunc, lost)"""
    d = {}
    for k in ks:
        full = replay.bill_upto(tr[k], None)
        res = replay.replay(tr[k]["reqs"], params)
        d[k] = (full, replay.bill_upto(tr[k], res[0]) if res else full, 1 if (res and tp[k]["success"]) else 0)
    return d


BASES = [("deepseek", "pol_nocon"), ("deepseek", "a1"), ("gptoss", "pol"), ("gptoss", "a1"), ("glm", "pol"), ("glm", "a1")]
grids = []
for s in (10, 15, 20, 25, 30, 35, 40, 44, 48):
    grids.append(("steps<=%d" % s, {"max_steps": s}))
for b in (40000, 60000, 80000, 100000, 150000, 200000, 300000, 450000, 600000, 800000):
    grids.append(("budget<%dk" % (b // 1000), {"budget_tokens": b}))
for e in (3, 5, 8, 12, 16, 20, 30):
    grids.append(("err>=%d" % e, {"err_requests": e}))
for n in (1, 2, 3, 4, 6, 8):
    grids.append(("notool>=%d" % n, {"notool_requests": n}))
grids += [("guard-safe", GS), ("guard-tight", {"max_steps": 40, "budget_tokens": 450000, "err_requests": 16, "notool_requests": 4}),
          ("loops(err20+notool4)", {"err_requests": 20, "notool_requests": 4}),
          ("gs minus steps", {"budget_tokens": 600000, "err_requests": 20, "notool_requests": 4}), ("gs minus budget", {"max_steps": 44, "err_requests": 20, "notool_requests": 4}),
          ("gs minus err", {"max_steps": 44, "budget_tokens": 600000, "notool_requests": 4}), ("gs minus notool", {"max_steps": 44, "budget_tokens": 600000, "err_requests": 20})]
# a denser grid for the frontier (steps x budget x err x notool) from combos of the single-rule values
dense = []
for s in (None, 20, 25, 30, 35, 40, 44):
    for b in (None, 100000, 150000, 200000, 300000, 450000, 600000):
        for e in (None, 8, 12, 20):
            for n in (None, 2, 4):
                p = {k: v for k, v in (("max_steps", s), ("budget_tokens", b), ("err_requests", e), ("notool_requests", n)) if v is not None}
                if p:
                    dense.append(p)

C4 = {}
for m, a in BASES:
    ks = keys_of(m, a)
    n_succ = sum(1 for k in ks if tp[k]["success"])
    full_total = sum(replay.bill_upto(tr[k], None) for k in ks)
    runaway = [k for k in ks if tp[k]["klass"] != "completed"]
    d = {"n": len(ks), "n_success": n_succ, "n_capped": len(runaway), "capped_share_of_bill": round(sum(tp[k]["bill"] for k in runaway) / full_total, 3), "rules": {}}
    # step distribution of successes (what a step cap costs)
    ns = sorted(len(tr[k]["reqs"]) for k in ks if tp[k]["success"])
    d["success_requests_quantiles"] = {q: ns[min(len(ns) - 1, int(q * len(ns)))] for q in (0.5, 0.9, 0.95, 0.99, 1.0)}
    d["success_longer_than"] = {s: sum(1 for x in ns if x > s) for s in (20, 30, 40, 44)}
    for name, p in grids:
        fb, tb, ns_, lost, nst = evaluate(m, a, p, ks)
        d["rules"][name] = {"saved_share": round(1 - tb / fb, 4), "succ_lost": lost, "n_stopped": nst}
    # clustered CI for guard-safe saving and loss rate
    pt = per_task(m, a, GS, ks)
    sv = lib.boot_stat(ks, sc, lambda s: 1 - sum(pt[k][1] for k in s) / sum(pt[k][0] for k in s))
    ls = lib.boot_stat(ks, sc, lambda s: sum(pt[k][2] for k in s) / max(1, sum(1 for k in s if tp[k]["success"])))
    d["guard_safe_saved_share"] = [round(x, 4) for x in sv]
    d["guard_safe_success_loss_rate"] = [round(x, 4) for x in ls]
    # frontier on the dense grid: for each number of lost successes the best saving
    best = {}
    allp = []
    for p in dense:
        fb, tb, ns_, lost, nst = evaluate(m, a, p, ks)
        allp.append((lost, 1 - tb / fb, p, nst))
    for lost, sv_, p, nst in allp:
        if lost not in best or sv_ > best[lost][0]:
            best[lost] = (sv_, p, nst)
    d["frontier_best_saving_by_losses"] = {str(l): {"saved_share": round(best[l][0], 4), "params": best[l][1], "n_stopped": best[l][2]} for l in sorted(best) if l <= 12}
    gs_saved = d["rules"]["guard-safe"]
    d["guard_safe_dominated_by"] = [{"succ_lost": l, "saved_share": round(v[0], 4)} for l, v in sorted(best.items()) if l <= gs_saved["succ_lost"] and v[0] > gs_saved["saved_share"] + 1e-9][:3]
    # leave-one-scenario-out: choose from the dense grid the rule with max saving subject to zero successes lost on the OTHER scenarios; evaluate on the held-out scenario
    scs = sorted({sc(k) for k in ks})
    cache = {}
    for i, p in enumerate(dense):
        cache[i] = per_task(m, a, p, ks)
    tot_full = 0.0; tot_trunc = 0.0; tot_lost = 0
    chosen = collections.Counter()
    for s_out in scs:
        tr_ks = [k for k in ks if sc(k) != s_out]; te_ks = [k for k in ks if sc(k) == s_out]
        bestp, bests = None, -1
        for i, p in enumerate(dense):
            pt_ = cache[i]
            if sum(pt_[k][2] for k in tr_ks) == 0:
                sv_ = 1 - sum(pt_[k][1] for k in tr_ks) / sum(pt_[k][0] for k in tr_ks)
                if sv_ > bests:
                    bests, bestp = sv_, i
        if bestp is None:
            tot_full += sum(replay.bill_upto(tr[k], None) for k in te_ks); tot_trunc += sum(replay.bill_upto(tr[k], None) for k in te_ks); continue
        chosen[json.dumps(dense[bestp], sort_keys=True)] += 1
        pt_ = cache[bestp]
        tot_full += sum(pt_[k][0] for k in te_ks); tot_trunc += sum(pt_[k][1] for k in te_ks); tot_lost += sum(pt_[k][2] for k in te_ks)
    d["loso_zero_loss_rule"] = {"saved_share": round(1 - tot_trunc / tot_full, 4), "succ_lost": tot_lost, "n_scenarios": len(scs), "rules_chosen_top": chosen.most_common(4)}
    # which rule does the saving: only runaway runs?
    C4["%s/%s" % (m, a)] = d
OUT["C4_sweep"] = C4

# ------------------------------------------------------------------ C5 realised guard-safe on DeepSeek pol vs its uncontrolled twin
ks = [k for k in keys_of("deepseek", "pol") if ("deepseek", "pol_nocon", k[2]) in tp]
P = {k: tp[k]["bill"] for k in ks}; Q = {k: tp[("deepseek", "pol_nocon", k[2])]["bill"] for k in ks}
OUT["C5_pol_over_pol_nocon_DS"] = {"n": len(ks), "bill_ratio": [round(x, 3) for x in lib.boot_ratio(P, Q, ks, sc)],
                                    "acc_diff": [round(x, 3) for x in lib.boot_stat(ks, sc, lambda s: sum(int(tp[k]["success"]) - int(tp[("deepseek", "pol_nocon", k[2])]["success"]) for k in s) / len(s))]}
# replay of guard-safe on pol_nocon vs realised pol: how close is the replay (same rule, different sampled runs)?
ks2 = keys_of("deepseek", "pol_nocon")
fb, tb, ns_, lost, nst = evaluate("deepseek", "pol_nocon", GS, ks2)
OUT["C5_replay_guard_safe_on_pol_nocon"] = {"saved_share": round(1 - tb / fb, 4), "succ_lost": lost, "n_stopped": nst, "realised_bill_ratio_pol_over_pol_nocon": OUT["C5_pol_over_pol_nocon_DS"]["bill_ratio"][0]}
# the 2026-12-18 network switch: control effect restricted to tasks run before/after (DeepSeek pol_nocon first timestamps)
json.dump(OUT, open(os.path.join(lib.OUT, "control.json"), "w"), indent=1, default=str)
print("done")
