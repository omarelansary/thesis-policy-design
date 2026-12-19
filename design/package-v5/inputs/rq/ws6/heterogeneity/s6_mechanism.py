"""Mechanism-oriented heterogeneity: (a) cap-proneness persistence (is a1-capped a task property or a draw?), (b) reliability-corrected cross-model correlation,
(c) predictor tax versus main-loop saving by task heaviness. Exploratory. Writes mechanism.json"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

rnd = random.Random(SEED)
out = {}
B = 2000

# ---- (a) cap persistence
def capflag(m, arm, t):
    r = D.get((m, arm, t)); return None if r is None else (r["klass"] == "capped")


per = {}
for m in MODELS:
    a1c = {t: capflag(m, "a1", t) for t in TASKS if capflag(m, "a1", t) is not None}
    others = {}
    for t in a1c:
        v = [capflag(o, "a1", t) for o in MODELS if o != m and capflag(o, "a1", t) is not None]
        others[t] = sum(v) / len(v)
    cap = [t for t in a1c if a1c[t]]; nocap = [t for t in a1c if not a1c[t]]
    per[m] = {"a1_cap_rate": len(cap) / len(a1c), "other_models_a1_cap_share_when_a1_capped": sum(others[t] for t in cap) / len(cap), "other_models_a1_cap_share_when_a1_not_capped": sum(others[t] for t in nocap) / len(nocap)}
    # variant-level persistence (ICC of capped flag across variants)
    by = collections.defaultdict(list)
    for t in a1c: by[t.split("_")[0]].append(float(a1c[t]))
    from s2_scenario_icc import icc1  # defined below (kept local)
    per[m]["icc_a1_capped_across_variants"] = icc1(list(by.values()))[0]
    # does the policy arm cap on the same tasks?
    pc = {t: capflag(m, "pol", t) for t in TASKS if capflag(m, "pol", t) is not None}
    both = [t for t in cap if t in pc]
    per[m]["P(pol capped | a1 capped)"] = sum(1 for t in both if pc[t]) / len(both); per[m]["n_a1_capped"] = len(both)
    nb = [t for t in nocap if t in pc]; per[m]["P(pol capped | a1 not capped)"] = sum(1 for t in nb if pc[t]) / len(nb)
    if m == "deepseek":
        nc = {t: capflag(m, "pol_nocon", t) for t in TASKS if capflag(m, "pol_nocon", t) is not None}
        per[m]["P(nocon capped | a1 capped)"] = sum(1 for t in cap if t in nc and nc[t]) / sum(1 for t in cap if t in nc)
        per[m]["P(nocon capped | a1 not capped)"] = sum(1 for t in nocap if t in nc and nc[t]) / sum(1 for t in nocap if t in nc)
out["cap_persistence"] = per
# cross-model overlap of a1 caps
ov = {}
for i, m1 in enumerate(MODELS):
    for m2 in MODELS[i + 1:]:
        ts = [t for t in TASKS if capflag(m1, "a1", t) is not None and capflag(m2, "a1", t) is not None]
        n11 = sum(1 for t in ts if capflag(m1, "a1", t) and capflag(m2, "a1", t)); n1 = sum(1 for t in ts if capflag(m1, "a1", t)); n2 = sum(1 for t in ts if capflag(m2, "a1", t))
        ov[f"{m1}~{m2}"] = {"both": n11, "n1": n1, "n2": n2, "expected_indep": n1 * n2 / len(ts), "n": len(ts)}
out["a1_cap_overlap"] = ov

# ---- (b) reliability-corrected cross-model scenario correlation
from s2_scenario_icc import icc1, scen_effects_all
EF = scen_effects_all()
ic = {}
for m in MODELS:
    by = collections.defaultdict(list)
    for t, a, b in pr(m + ":pol/a1"): by[a["scen"]].append(math.log(a["bill"] / b["bill"]))
    r1 = icc1(list(by.values()))[0]; ic[m] = 3 * r1 / (1 + 2 * r1)      # reliability of 3-variant scenario mean
out["scenario_mean_reliability"] = ic
common = sorted(EF["deepseek"])
dis = {}
for i, m1 in enumerate(MODELS):
    for m2 in MODELS[i + 1:]:
        x = [EF[m1][s] for s in common]; y = [EF[m2][s] for s in common]; r = pearson(x, y); ceil = math.sqrt(ic[m1] * ic[m2])
        bs = []
        for _ in range(B):
            ix = [rnd.randrange(len(x)) for _ in x]; bs.append(pearson([x[k] for k in ix], [y[k] for k in ix]))
        bs.sort()
        dis[f"{m1}~{m2}"] = {"r": r, "r_ci": [bs[int(.025 * B)], bs[int(.975 * B) - 1]], "ceiling_sqrt(rel1*rel2)": ceil, "disattenuated": r / ceil, "disatt_ci": [bs[int(.025 * B)] / ceil, bs[int(.975 * B) - 1] / ceil]}
out["disattenuated_cross_model"] = dis

# ---- (c) predictor tax vs main-loop saving by heaviness quartile
def heav_independent(model, t):
    v = [math.log(D[(o, "a1", t)]["bill"]) for o in MODELS if o != model and (o, "a1", t) in D]; return sum(v) / len(v)


tax = {}
for cn in ("deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1"):
    model = PAIRS[cn][0]; P = pr(cn)
    for hname, hf in (("own_a1_bill", lambda t, a, b: b["bill"]), ("other_models_a1_bill", lambda t, a, b: heav_independent(model, t)), ("gt_api_calls", lambda t, a, b: TASKCOV[t]["gt_num_api_calls"] + 1e-6 * hash(t) % 1)):
        srt = sorted(P, key=lambda x: hf(*x)); n = len(srt); qs = [srt[i * n // 4:(i + 1) * n // 4] for i in range(4)]
        rows = []
        for q in qs:
            S = scen_stats(q); r = boot_ci(S, ratio_stat, B=1000); acc = boot_ci(S, acc_stat, B=1000)
            sb = sum(b["bill"] for t, a, b in q); sa = sum(a["bill"] for t, a, b in q); sp = sum(a["pred_bill"] or 0 for t, a, b in q)
            rows.append({"n": len(q), "mean_a1_bill_k": sb / len(q) / 1000, "ratio": r[:3], "dacc": acc[:3], "pred_tax_share_of_B": sp / sb, "main_loop_ratio": (sa - sp) / sb})
        tax.setdefault(cn, {})[hname] = rows
out["predictor_tax_by_heaviness_quartile"] = tax
# predictor bill level
pb = {}
for m in MODELS:
    v = [r["pred_bill"] for r in ROWS if r["model"] == m and r["arm"] == "pol" and r["pred_bill"]]
    v.sort(); pb[m] = {"n": len(v), "mean": sum(v) / len(v), "median": v[len(v) // 2], "p10": v[len(v) // 10], "p90": v[9 * len(v) // 10]}
out["predictor_bill"] = pb
# a1 bill break-even: share of tasks where predictor bill alone exceeds a quarter of a1 bill
json.dump(out, open(os.path.join(HERE, "mechanism.json"), "w"), indent=1)
print(json.dumps(out["cap_persistence"], indent=1)); print(json.dumps(out["a1_cap_overlap"])); print(json.dumps(out["scenario_mean_reliability"])); print(json.dumps(out["disattenuated_cross_model"], indent=1)); print(json.dumps(out["predictor_bill"]))
for cn, d in tax.items():
    for h, rows in d.items():
        print(cn, h)
        for r in rows: print("   n=%d a1bill=%.0fk R=%.3f [%.3f,%.3f] dacc=%+.3f [%+.3f,%+.3f] tax=%.3f main=%.3f" % (r["n"], r["mean_a1_bill_k"], *r["ratio"], *r["dacc"], r["pred_tax_share_of_B"], r["main_loop_ratio"]))
