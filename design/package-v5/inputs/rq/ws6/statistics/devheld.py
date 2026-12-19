"""Q4: development (pre-freeze) predictions against held-out observations. Held-out numbers are recomputed from the data (percentile CI B=2000 seed 20261213, frozen procedure);
train-pilot numbers come from train-*.json (eval_analyze.py analyze on inputs/pilot/local/runs-rq-train, recomputed here); other development values are transcribed from the cited files
(source given per row) because their runs are not in this data set. Output devheld.json. python3 -I devheld.py"""
import sys, os, json, math, random, operator, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_lib as L

rows, d = L.load()
held = {}
for label, (m, n, dn) in L.CONTRASTS.items():
    S = L.scen_stats(d, m, n, dn); sc, a, b, dd, nn = L.arrays(S)
    G = len(sc); rnd = random.Random(20261213); bs = []; bd = []
    for _ in range(2000):
        idx = [rnd.randrange(G) for _ in range(G)]
        bs.append(sum(a[i] for i in idx) / sum(b[i] for i in idx))
    bs.sort()
    R, se = L.lin_se_ratio(a, b); est, sed = L.lin_se_diff(dd, nn)
    held[label] = {"ratio": round(R, 3), "ci": [round(bs[50], 3), round(bs[1949], 3)], "acc": round(est, 3), "acc_ci_lin": [round(est - 1.96 * sed, 3), round(est + 1.96 * sed, 3)],
                   "se_log": round(se / R, 4), "se_acc": round(sed, 4), "cluster_var_ratio_resid": round((se ** 2) * G, 4), "cluster_var_acc": round(sed ** 2 * G, 4)}
# requests per task-pass, held-out
req = {}
for (m, arm), D in d.items():
    if arm in ("pol_noexp", "pol_forcectl"): continue
    req[f"{m}/{arm}"] = round(statistics.mean(r["n_ok"] + (0 if arm == "a1" else 0) for r in D.values()), 2)
out = {"held_out": held, "requests_per_task_pass_held_out_ok_rows": req}
# train pilot (recomputed)
pil = {}
for tag, fn in (("DeepSeek", "train-ds.json"), ("gpt-oss", "train-gp.json"), ("GLM", "train-gl.json")):
    j = json.load(open(os.path.join(L.HERE, fn)))
    pil[tag] = {"arms": {a: {"n": v["task_passes"], "success_rate": v["success_rate"], "cap_rate": v["cap_rate"], "requests_per_task_pass": v["requests_per_task_pass"]} for a, v in j["arms"].items() if v},
                "contrasts": {c: {"n": v["matched_task_passes"], "scenarios": v["scenarios"], "ratio": v["headline_bill_ratio_ref"]["ratio"], "ci": v["headline_bill_ratio_ref"]["boot95"], "acc": v["accuracy_difference"]["diff"], "acc_ci": v["accuracy_difference"]["boot95"]} for c, v in j["contrasts"].items()}}
out["train_pilot"] = pil
# predicted vs observed precision (ws4 design-calc central, G=139, P=1, H stand-in; whole bill; accuracy half-width)
pred = {"DeepSeek (H stand-in)": {"whole_bill_halfwidth_pct_central": 17.5, "high": 22.4, "acc_halfwidth_central": 0.0595, "acc_halfwidth_high": 0.0793, "cluster_var_bill_dev_V_P1": 0.575, "cluster_var_acc_dev_V_P1": 0.057},
        "gpt-oss (H stand-in)": {"whole_bill_halfwidth_pct_central": 8.0, "high": 10.3, "acc_halfwidth_central": 0.0534, "acc_halfwidth_high": 0.0694, "cluster_var_bill_dev_V_P1": 0.121, "cluster_var_acc_dev_V_P1": 0.103}}
obs = {"DeepSeek (H stand-in)": held["DS H/a1"], "gpt-oss (H stand-in)": held["GP pol/a1"]}
prec = {}
for k in pred:
    o = obs[k]; hw = 100 * (math.exp(1.96 * o["se_log"]) - 1)
    prec[k] = {"predicted": pred[k], "observed_se_log": o["se_log"], "observed_bill_halfwidth_pct": round(hw, 1), "observed_acc_halfwidth": round(1.96 * o["se_acc"], 4),
               "observed_cluster_var_bill": o["cluster_var_ratio_resid"], "observed_cluster_var_acc": o["cluster_var_acc"],
               "ratio_observed_to_central_halfwidth_bill": round(hw / pred[k]["whole_bill_halfwidth_pct_central"], 2),
               "ratio_observed_to_central_halfwidth_acc": round(1.96 * o["se_acc"] / pred[k]["acc_halfwidth_central"], 2)}
out["precision_predicted_vs_observed"] = prec
json.dump(out, open(os.path.join(L.HERE, "devheld.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
