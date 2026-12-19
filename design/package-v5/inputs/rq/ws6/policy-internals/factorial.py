"""WS6 policy-internals, part 3: 2x2 factorial of exposure x control on the 20 ablation scenarios (DeepSeek: a1, pol_noexp, pol_nocon, pol).
Run from design/package-v5:  python3 -I -B inputs/rq/ws6/policy-internals/factorial.py   (writes factorial.json)
Cells: (E,C) = a1 (0,0); pol_noexp (0,1); pol_nocon (1,0); pol (1,1).  Estimates on (i) log bill per task (geometric), (ii) the ratio of sums (the frozen
estimand), (iii) success.  Scenario-clustered percentile bootstrap, B = 2000.  A replay-based control effect (guard-safe replayed on the control-off
trajectories) is added because the realised control contrast is confounded with run-to-run sampling noise in who runs away."""
import collections, json, math, os, statistics as st, sys
sys.path.insert(0, os.path.join(os.getcwd(), "inputs/rq/ws6/policy-internals"))
import lib, replay

rows, tp = lib.load_tp(); tr = lib.build_traj()
sc = lambda t: t.split("_")[0]
M = "deepseek"
tasks = sorted(t for (m, a, t) in tp if m == M and a == "pol_noexp")
full = [t for t in tasks if all((M, a, t) in tp for a in ("a1", "pol_noexp", "pol_nocon", "pol"))]
miss = [t for t in tasks if t not in full]
CELL = {"a1": (0, 0), "pol_noexp": (0, 1), "pol_nocon": (1, 0), "pol": (1, 1)}
b = lambda a, t: tp[(M, a, t)]["bill"]
s = lambda a, t: int(tp[(M, a, t)]["success"])
OUT = {"n_tasks": len(full), "n_scenarios": len({sc(t) for t in full}), "missing_cells": miss}


def boot(ts, stat, B=lib.BOOT, seed=lib.SEED):
    return lib.boot_stat(ts, sc, stat, B, seed)


def rnd(t, d=3):
    return [round(x, d) for x in t]


def L(a, t):
    return math.log(b(a, t))


contrasts = {
    "exposure_main": lambda ts: st.mean(0.5 * ((L("pol_nocon", t) - L("a1", t)) + (L("pol", t) - L("pol_noexp", t))) for t in ts),
    "control_main": lambda ts: st.mean(0.5 * ((L("pol_noexp", t) - L("a1", t)) + (L("pol", t) - L("pol_nocon", t))) for t in ts),
    "interaction": lambda ts: st.mean((L("pol", t) - L("pol_nocon", t)) - (L("pol_noexp", t) - L("a1", t)) for t in ts),
    "exposure_without_control(nocon/a1)": lambda ts: st.mean(L("pol_nocon", t) - L("a1", t) for t in ts),
    "exposure_with_control(pol/noexp)": lambda ts: st.mean(L("pol", t) - L("pol_noexp", t) for t in ts),
    "control_without_exposure(noexp/a1)": lambda ts: st.mean(L("pol_noexp", t) - L("a1", t) for t in ts),
    "control_with_exposure(pol/nocon)": lambda ts: st.mean(L("pol", t) - L("pol_nocon", t) for t in ts),
}
OUT["log_bill_effects"] = {k: rnd(boot(full, f), 3) for k, f in contrasts.items()}
OUT["log_bill_effects_note"] = "mean over tasks of log(bill ratio); exp() of the estimate is a geometric-mean ratio"

# ratio of sums (the frozen estimand)
def rs(a1, a2, ts):
    return sum(b(a1, t) for t in ts) / sum(b(a2, t) for t in ts)


OUT["bill_ratio_of_sums"] = {
    "nocon/a1": rnd(boot(full, lambda ts: rs("pol_nocon", "a1", ts))), "pol/a1": rnd(boot(full, lambda ts: rs("pol", "a1", ts))),
    "noexp/a1": rnd(boot(full, lambda ts: rs("pol_noexp", "a1", ts))), "pol/nocon": rnd(boot(full, lambda ts: rs("pol", "pol_nocon", ts))),
    "pol/noexp": rnd(boot(full, lambda ts: rs("pol", "pol_noexp", ts))),
    "interaction_ratio_of_ratios[(pol/nocon)/(noexp/a1)]": rnd(boot(full, lambda ts: rs("pol", "pol_nocon", ts) / rs("pol_noexp", "a1", ts))),
    "exposure_main_geomean_of_ratios": rnd(boot(full, lambda ts: math.sqrt(rs("pol_nocon", "a1", ts) * rs("pol", "pol_noexp", ts)))),
    "control_main_geomean_of_ratios": rnd(boot(full, lambda ts: math.sqrt(rs("pol_noexp", "a1", ts) * rs("pol", "pol_nocon", ts)))),
}
# success: linear probability model contrasts
S = {
    "acc_by_cell": {a: round(sum(s(a, t) for t in full) / len(full), 3) for a in CELL},
    "exposure_main": rnd(boot(full, lambda ts: st.mean(0.5 * ((s("pol_nocon", t) - s("a1", t)) + (s("pol", t) - s("pol_noexp", t))) for t in ts))),
    "control_main": rnd(boot(full, lambda ts: st.mean(0.5 * ((s("pol_noexp", t) - s("a1", t)) + (s("pol", t) - s("pol_nocon", t))) for t in ts))),
    "interaction": rnd(boot(full, lambda ts: st.mean((s("pol", t) - s("pol_nocon", t)) - (s("pol_noexp", t) - s("a1", t)) for t in ts))),
    "nocon_minus_a1": rnd(boot(full, lambda ts: st.mean(s("pol_nocon", t) - s("a1", t) for t in ts))),
    "pol_minus_a1": rnd(boot(full, lambda ts: st.mean(s("pol", t) - s("a1", t) for t in ts))),
    "noexp_minus_a1": rnd(boot(full, lambda ts: st.mean(s("pol_noexp", t) - s("a1", t) for t in ts))),
    "pol_minus_nocon": rnd(boot(full, lambda ts: st.mean(s("pol", t) - s("pol_nocon", t) for t in ts))),
}
OUT["success_effects"] = S

# widths: how wide are the intervals, in the units of the question
OUT["interval_halfwidths"] = {k: round((v[2] - v[1]) / 2, 3) for k, v in OUT["log_bill_effects"].items()}

# runaways in the cells (what control can act on)
OUT["runaway_counts"] = {a: {"capped_or_stopped": sum(1 for t in full if tp[(M, a, t)]["klass"] != "completed"), "bill_share_of_capped": round(sum(b(a, t) for t in full if tp[(M, a, t)]["klass"] != "completed") / sum(b(a, t) for t in full), 3)} for a in CELL}
# replay: guard-safe on the control-off cells' own trajectories (paired, noise-free for the control effect)
rep = {}
for a in ("a1", "pol_nocon"):
    tb = {}; lost = 0; fire = 0
    for t in full:
        k = (M, a, t); res = replay.replay(tr[k]["reqs"], replay.GUARD_SAFE)
        tb[t] = replay.bill_upto(tr[k], res[0]) if res else tp[k]["bill"]
        if res:
            fire += 1; lost += 1 if tp[k]["success"] else 0
    rep[a] = {"fires": fire, "succ_lost": lost, "ratio_trunc_over_full": rnd(boot(full, lambda ts: sum(tb[t] for t in ts) / sum(b(a, t) for t in ts)))}
OUT["replay_control_effect"] = rep
# the same contrast among tasks where the uncontrolled twin did not run away (control cannot matter there)
OUT["pol_vs_nocon_by_runaway_of_nocon"] = {}
for lab, f in (("nocon_completed", lambda t: tp[(M, "pol_nocon", t)]["klass"] == "completed"), ("nocon_capped", lambda t: tp[(M, "pol_nocon", t)]["klass"] != "completed")):
    ts = [t for t in full if f(t)]
    if len(ts) >= 3:
        OUT["pol_vs_nocon_by_runaway_of_nocon"][lab] = {"n": len(ts), "bill_pol_over_nocon": rnd(boot(ts, lambda x: rs("pol", "pol_nocon", x))), "acc_pol": round(sum(s("pol", t) for t in ts) / len(ts), 3), "acc_nocon": round(sum(s("pol_nocon", t) for t in ts) / len(ts), 3)}

# sampling noise: how different are two independent runs of the same task? (only available between arms that should behave the same): a1 vs pol_noexp on tasks that
# neither stopped nor capped (control cannot have acted in either)
quiet = [t for t in full if tp[(M, "a1", t)]["klass"] == "completed" and tp[(M, "pol_noexp", t)]["klass"] == "completed"]
d = [L("pol_noexp", t) - L("a1", t) for t in quiet]
OUT["a1_vs_noexp_quiet_tasks"] = {"n": len(quiet), "mean_log_ratio": round(st.mean(d), 4), "sd_log_ratio": round(st.pstdev(d), 3), "ratio_of_sums": rnd(boot(quiet, lambda ts: rs("pol_noexp", "a1", ts))),
                                    "note": "pol_noexp is A1 plus an inactive-or-active controller; on tasks where neither ran away the two are the same configuration, so the spread is run-to-run noise"}

# noise floor: pol and pol_nocon are the SAME configuration wherever the controller never acts (pol not stopped and the nocon trajectory would never trigger guard-safe)
M2 = "deepseek"
allk = sorted(t for (m, a, t) in tp if m == M2 and a == "pol" and (M2, "pol_nocon", t) in tp)
quiet2 = [t for t in allk if tp[(M2, "pol", t)]["klass"] != "policy_stop" and not replay.replay(tr[(M2, "pol_nocon", t)]["reqs"], replay.GUARD_SAFE) and not replay.replay(tr[(M2, "pol", t)]["reqs"], replay.GUARD_SAFE)]
def rs2(a1, a2, ts):
    return sum(tp[(M2, a1, t)]["bill"] for t in ts) / sum(tp[(M2, a2, t)]["bill"] for t in ts)
OUT["noise_floor_pol_vs_nocon_same_configuration"] = {
    "n_tasks_all": len(quiet2), "bill_ratio_pol_over_nocon": rnd(boot(quiet2, lambda ts: rs2("pol", "pol_nocon", ts))),
    "acc_diff_pol_minus_nocon": rnd(boot(quiet2, lambda ts: st.mean(int(tp[(M2, "pol", t)]["success"]) - int(tp[(M2, "pol_nocon", t)]["success"]) for t in ts))),
    "sd_log_ratio_per_task": round(st.pstdev([math.log(tp[(M2, "pol", t)]["bill"] / tp[(M2, "pol_nocon", t)]["bill"]) for t in quiet2]), 3),
    "discordant_success_pairs(pol only, nocon only)": [sum(1 for t in quiet2 if tp[(M2, "pol", t)]["success"] and not tp[(M2, "pol_nocon", t)]["success"]), sum(1 for t in quiet2 if tp[(M2, "pol_nocon", t)]["success"] and not tp[(M2, "pol", t)]["success"])]}
q20 = [t for t in quiet2 if t in set(full)]
OUT["noise_floor_pol_vs_nocon_same_configuration"]["ablation_20_scenarios"] = {"n": len(q20), "bill_ratio": rnd(boot(q20, lambda ts: rs2("pol", "pol_nocon", ts))),
    "acc_diff": rnd(boot(q20, lambda ts: st.mean(int(tp[(M2, "pol", t)]["success"]) - int(tp[(M2, "pol_nocon", t)]["success"]) for t in ts)))}
json.dump(OUT, open(os.path.join(lib.OUT, "factorial.json"), "w"), indent=1)
print(json.dumps(OUT["noise_floor_pol_vs_nocon_same_configuration"], indent=1))
