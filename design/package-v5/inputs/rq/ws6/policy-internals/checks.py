"""WS6 policy-internals, part 5: adversarial checks of the headline internals (network switch, place_order, influence of single tasks, runaway size, ceiling of control).
Run from design/package-v5:  python3 -I -B inputs/rq/ws6/policy-internals/checks.py   (writes checks.json)"""
import collections, json, os, statistics as st, sys
sys.path.insert(0, os.path.join(os.getcwd(), "inputs/rq/ws6/policy-internals"))
import lib, gold, replay

rows, tp, tr, cat, U, A, G, tasks = gold.build()
sc = lambda k: k[2].split("_")[0]
GS = replay.GUARD_SAFE
OUT = {}


def keys_of(m, a):
    return sorted(k for k in tp if k[0] == m and k[1] == a)


# (1) network switch: first request after 2026-12-18T08:41Z
post = {}
for (m, a, t), r in tp.items():
    post.setdefault("%s/%s" % (m, a), [0, 0])
    post["%s/%s" % (m, a)][1] += 1
    if r["first_ts"] > lib.SWITCH_TS:
        post["%s/%s" % (m, a)][0] += 1
OUT["tasks_started_after_switch(post,total)"] = post

# (2) control replay with and without post-switch tasks and place_order tasks
def replay_stats(m, a, ks):
    fb = tb = lost = nst = 0
    for k in ks:
        full = replay.bill_upto(tr[k], None); fb += full
        res = replay.replay(tr[k]["reqs"], GS)
        if res:
            nst += 1; tb += replay.bill_upto(tr[k], res[0]); lost += 1 if tp[k]["success"] else 0
        else:
            tb += full
    if not fb:
        return {"n": len(ks)}
    return {"n": len(ks), "saved_share": round(1 - tb / fb, 4), "succ_lost": lost, "n_stopped": nst}


C = {}
for m, a in (("deepseek", "pol_nocon"), ("deepseek", "a1"), ("gptoss", "pol"), ("glm", "a1")):
    ks = keys_of(m, a)
    C["%s/%s" % (m, a)] = {"all": replay_stats(m, a, ks), "before_switch": replay_stats(m, a, [k for k in ks if tp[k]["first_ts"] <= lib.SWITCH_TS]),
                           "no_place_order": replay_stats(m, a, [k for k in ks if not tp[k]["place_order"]]),
                           "place_order_only": replay_stats(m, a, [k for k in ks if tp[k]["place_order"]])}
OUT["control_replay_robustness"] = C

# (3) single-task influence on guard-safe saving (DeepSeek pol_nocon): share of the total saving contributed by the top k tasks
ks = keys_of("deepseek", "pol_nocon")
contrib = []
for k in ks:
    res = replay.replay(tr[k]["reqs"], GS)
    if res:
        contrib.append((replay.bill_upto(tr[k], None) - replay.bill_upto(tr[k], res[0]), k, tp[k]["success"], res[1], res[0]))
contrib.sort(reverse=True)
tot = sum(c[0] for c in contrib)
OUT["gs_saving_concentration_ds_nocon"] = {"n_fired": len(contrib), "saved_units_total": round(tot), "top5_share": round(sum(c[0] for c in contrib[:5]) / tot, 3), "top10_share": round(sum(c[0] for c in contrib[:10]) / tot, 3),
                                           "saved_per_fired_median": round(st.median(c[0] for c in contrib)),
                                           "saved_on_failed_runs_share": round(sum(c[0] for c in contrib if not c[2]) / tot, 3),
                                           "lost_success_runs": [{"task": c[1][2], "saved": round(c[0]), "rule": c[3], "step": c[4]} for c in contrib if c[2]]}

# (4) runaway size: dev vs held-out (mean bill of capped runs), and the ceiling of any control that never touches a success
for m, a in (("deepseek", "a1"), ("deepseek", "pol_nocon"), ("gptoss", "a1"), ("glm", "a1")):
    ks = keys_of(m, a)
    cap = [k for k in ks if tp[k]["klass"] == "capped"]
    fail = [k for k in ks if not tp[k]["success"]]
    tot = sum(tp[k]["bill"] for k in ks)
    OUT.setdefault("runaway_size", {})["%s/%s" % (m, a)] = {"n": len(ks), "n_capped": len(cap), "capped_mean_bill": round(st.mean(tp[k]["bill"] for k in cap)) if cap else None,
                                                             "uncapped_mean_bill": round(st.mean(tp[k]["bill"] for k in ks if k not in set(cap))),
                                                             "capped_share_of_bill": round(sum(tp[k]["bill"] for k in cap) / tot, 3), "failed_share_of_bill(ceiling if every failure were free)": round(sum(tp[k]["bill"] for k in fail) / tot, 3),
                                                             "bill_after_request_30_in_capped": round(sum(sum(replay.request_bills(tr[k]["reqs"][30:])) for k in cap) / tot, 3),
                                                             "bill_after_request_44_in_capped": round(sum(sum(replay.request_bills(tr[k]["reqs"][44:])) for k in cap) / tot, 3)}
# (5) exposure recall robustness: before/after switch, no place_order
E = {}
for m, a in (("deepseek", "pol"), ("gptoss", "pol"), ("glm", "pol")):
    for lab, f in (("all", lambda k: True), ("before_switch", lambda k: tp[k]["first_ts"] <= lib.SWITCH_TS), ("no_place_order", lambda k: not tp[k]["place_order"])):
        kk = [k for k in keys_of(m, a) if G["maj"][k[2]] and f(k)]
        E["%s/%s/%s" % (m, a, lab)] = {"n": len(kk), "recall_micro": [round(x, 3) for x in lib.boot_stat(kk, sc, lambda s: sum(len(set(tp[k]["seeds"] or []) & G["maj"][k[2]]) for k in s) / sum(len(G["maj"][k[2]]) for k in s), B=500)]}
OUT["exposure_recall_robustness"] = E
# (6) factorial cells: timing of the four arms (non-contemporaneous running)
F = {}
M = "deepseek"
fts = sorted({k[2] for k in tp if k[0] == M and k[1] == "pol_noexp"})
for a in ("a1", "pol_noexp", "pol_nocon", "pol"):
    t_ = [tp[(M, a, t)]["first_ts"] for t in fts if (M, a, t) in tp]
    F[a] = {"first": min(t_), "last": max(t_), "median": sorted(t_)[len(t_) // 2]}
OUT["factorial_cell_timing"] = F
json.dump(OUT, open(os.path.join(lib.OUT, "checks.json"), "w"), indent=1)
print(json.dumps(OUT, indent=1))
