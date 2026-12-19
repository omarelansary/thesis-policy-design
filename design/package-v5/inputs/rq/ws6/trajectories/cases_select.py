"""Stratified case selection (deterministic: ordered by a seeded hash of the task key within each stratum). Writes cases_candidates.json. Offline."""
import json, os, hashlib, collections
HERE = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(HERE, "behaviour.jsonl"))]
I = {(r["model"], r["arm"], r["task"]): r for r in rows}
def h(*k): return hashlib.sha256(("ws6|" + "|".join(map(str, k))).encode()).hexdigest()
def pairs(model, a, b): return sorted(t for (m, ar, t) in I if m == model and ar == a and (model, b, t) in I)
out = {}
# (i) GLM a1 fails, pol succeeds
g = [t for t in pairs("glm", "pol", "a1") if I[("glm", "pol", t)]["success"] and not I[("glm", "a1", t)]["success"]]
out["i_glm_a1fail_polsucc"] = {"n": len(g), "a1_klass": dict(collections.Counter(I[("glm", "a1", t)]["klass"] for t in g)), "pool": sorted(g, key=lambda t: h("i", t))}
g2 = [t for t in pairs("glm", "pol", "a1") if not I[("glm", "pol", t)]["success"] and I[("glm", "a1", t)]["success"]]
out["i_glm_a1succ_polfail"] = {"n": len(g2), "pool": sorted(g2, key=lambda t: h("i2", t))}
# (ii) gpt-oss discordant
up = [t for t in pairs("gptoss", "pol", "a1") if I[("gptoss", "pol", t)]["success"] and not I[("gptoss", "a1", t)]["success"]]
dn = [t for t in pairs("gptoss", "pol", "a1") if not I[("gptoss", "pol", t)]["success"] and I[("gptoss", "a1", t)]["success"]]
out["ii_gptoss_pol_up"] = {"n": len(up), "pool": sorted(up, key=lambda t: h("ii", t))}
out["ii_gptoss_pol_down"] = {"n": len(dn), "pool": sorted(dn, key=lambda t: h("iid", t))}
# (iii) DeepSeek policy stops
ps = [t for t in pairs("deepseek", "pol", "a1") if I[("deepseek", "pol", t)]["klass"] == "policy_stop"]
rec = []
for t in ps:
    p = I[("deepseek", "pol", t)]; a = I[("deepseek", "a1", t)]; hh = I.get(("deepseek", "pol_nocon", t))
    rec.append({"task": t, "stop": p["policy_stop"], "pol_succ": p["success"], "a1_succ": a["success"], "a1_klass": a["klass"], "h_succ": hh["success"] if hh else None, "h_klass": hh["klass"] if hh else None,
                "bill_pol": p["bill"], "bill_a1": a["bill"], "bill_h": hh["bill"] if hh else None})
out["iii_ds_policy_stops"] = {"n": len(ps), "rows": sorted(rec, key=lambda r: h("iii", r["task"]))}
out["iii_summary"] = {"twin_a1_succeeded": sum(1 for r in rec if r["a1_succ"]), "twin_a1_capped": sum(1 for r in rec if r["a1_klass"] == "capped"), "twin_h_succeeded": sum(1 for r in rec if r["h_succ"]), "twin_h_capped": sum(1 for r in rec if r["h_klass"] == "capped"),
                      "both_twins_ok": sum(1 for r in rec if r["a1_succ"] and r["h_succ"])}
# (iv) most expensive 5 per model and arm
top = {}
for m in ("deepseek", "gptoss", "glm"):
    for arm in ("a1", "pol"):
        rs = sorted([r for r in rows if r["model"] == m and r["arm"] == arm], key=lambda r: -r["bill"])[:5]
        top[f"{m}:{arm}"] = [{"task": r["task"], "bill": round(r["bill"]), "klass": r["klass"], "success": r["success"], "steps": r["steps"]} for r in rs]
out["iv_expensive"] = top
# (v) place_order
po = {}
for m in ("deepseek", "gptoss", "glm"):
    ps_ = [t for t in pairs(m, "pol", "a1") if I[(m, "pol", t)]["place_order"] and not I[(m, "a1", t)]["place_order"]]
    po[m] = {"n": len(ps_), "pool": sorted(ps_, key=lambda t: h("v", t))}
out["v_place_order_exposure_only"] = po
# (vi) gpt-oss forcectl losses
fc = [t for t in pairs("gptoss", "pol_forcectl", "pol") if I[("gptoss", "pol", t)]["success"] and not I[("gptoss", "pol_forcectl", t)]["success"]]
out["vi_gptoss_forcectl_loss"] = {"n": len(fc), "pool": sorted(fc, key=lambda t: h("vi", t)),
                                  "stops": {t: I[("gptoss", "pol_forcectl", t)]["policy_stop"] for t in fc}}
json.dump(out, open(os.path.join(HERE, "cases_candidates.json"), "w"), indent=1)
for k, v in out.items():
    if isinstance(v, dict) and "n" in v: print(k, v["n"], (v.get("pool") or [r["task"] for r in v.get("rows", [])])[:8])
print(out["iii_summary"], out["i_glm_a1fail_polsucc"]["a1_klass"])
for k, v in top.items(): print(k, v)
for k, v in po.items(): print("po", k, v["n"])
