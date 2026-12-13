#!/usr/bin/env python3
"""Offline test of tools/rq/policy_config.py (no network, no stored runs needed; the evidence table is embedded).  python3 -I test_policy_config.py -> ALL OK"""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import policy_config as pc

DS, GP = "deepseek-ai/DeepSeek-V4.1-Flash", "openai/gpt-oss-120b"
KEYS = {"layout", "exposure", "control", "control_params", "exposure_params", "why"}


def route(r, p=1.0, w=4.0, warm=True): return {"r": r, "write_premium": p, "output_weight": w, "cache_warm_expected": warm}


def check(cond, msg):
    if not cond: raise AssertionError(msg)


# 1. interface
c = pc.deployment_config(route(0.08), DS)
check(KEYS <= set(c), "missing keys")
check(c["layout"] in ("message", "array") and isinstance(c["control_params"], dict) and isinstance(c["exposure_params"], dict) and isinstance(c["why"], str), "types")
check(c["control"] == "off", "control default off")
check(c["layout"] == "message" and c["exposure"] == "h_like", "DS r=0.08 warm: H expected from the stored evidence (aggregate resolved, typical tasks below 1): %r" % c["why"])
# names are parameters
c2 = pc.deployment_config(route(0.08), DS, exposure_variant="my_exposure", control_variant="my_control")
check(c2["exposure"] == "my_exposure" and c2["control"] == "my_control", "variant names pass through")
c3 = pc.deployment_config(route(0.02), DS, exposure_variant="my_exposure", control_variant="my_control")
check(c3["exposure"] == "none" and c3["control"] == "my_control", "no exposure when the default is kept; control passes through")

# 2. determinism
check(pc.deployment_config(route(0.25), GP) == pc.deployment_config(route(0.25), GP), "deterministic")

# 3. default kept where nothing is resolved (DS official r = 0.02: H unresolved at r=0.025 on the aggregate; TA dearer on typical tasks)
for warm in (True, False):
    c = pc.deployment_config(route(0.02, warm=warm), DS)
    check(c["layout"] == "message" and c["exposure"] == "none", "DS r=0.02 keeps A1 (warm=%s): %s" % (warm, c["why"]))

# 4. accuracy flag: gpt-oss never gets the array layout, and the reason is reported where TA is cheaper
for r in (0.02, 0.08, 0.25, 0.515, 1.0):
    c = pc.deployment_config(route(r, w=4.0), GP)
    check(c["layout"] == "message", "gpt-oss never array (r=%g)" % r)
c = pc.deployment_config(route(1.0), GP)
check(any("accuracy-flagged" in f for f in c["flags"]), "accuracy flag reported at equal prices: %r" % (c["flags"],))
check(pc._DATA["models"]["gptoss"]["accuracy_flag"]["ta"] is True and pc._DATA["models"]["dsflash"]["accuracy_flag"]["ta"] is False, "stored flags")

# 5. unknown model: both Stage C models must agree
c = pc.deployment_config(route(0.05), "some/other-model")
check(c["layout"] == "message" and c["exposure"] == "none" and "Unknown model" in c["why"], "models disagree at r=0.05 warm (DS: H, gpt-oss: A1) -> default: " + c["why"])
check(pc.deployment_config(route(0.05), DS)["exposure"] == "h_like" and pc.deployment_config(route(0.05), GP)["exposure"] == "none", "the two models do disagree at r=0.05 warm")
c = pc.deployment_config(route(1.0), "some/other-model")
check(c["exposure"] == "h_like", "both models choose H at equal prices: " + c["why"])

# 6. cold start is more conservative for H than warm on DS at r=0.08
check(pc.deployment_config(route(0.08, warm=False), DS)["exposure"] == "none", "DS cold r=0.08 keeps A1")

# 7. missing keys: defaults and flags; out-of-range flags
c = pc.deployment_config({"r": 0.08}, DS)
check(any("output_weight missing" in f for f in c["flags"]), "missing output weight flagged")
c = pc.deployment_config(route(0.005), DS)
check(any("outside the evaluated range" in f for f in c["flags"]), "range flagged")

# 8. the embedded evidence reproduces the Stage C closure ratios (r=0.08, premium 1, weight 4, warm)
for mk, est, want_ta, want_h in (("dsflash", "aggregate", 0.812, 0.677), ("dsflash", "never_capped", 1.204, 0.970), ("gptoss", "aggregate", 1.171, 0.950), ("gptoss", "never_capped", 1.234, 0.850)):
    rat = pc._ratios(pc._DATA["models"][mk]["tables"][est], "warm", 0.08, 1.0, 4.0, b=200)
    check(abs(rat["ta/a1"][0] - want_ta) < 0.0015 and abs(rat["h/a1"][0] - want_h) < 0.0015, "%s %s: %r" % (mk, est, rat))

# 9. consistency with the map (grid.csv) when present: point and interval at the same cell
grid = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "inputs", "rq", "ws3", "out", "grid.csv")
if os.path.exists(grid):
    rows = list(csv.DictReader(open(grid)))
    n = 0
    for x in rows:
        if x["contrast"] in ("ta/a1", "h/a1") and x["write_premium"] == "1.25" and x["output_weight"] == "2" and x["r"] in ("0.08", "0.5") and x["cache"] == "cold" and x["estimand"] == "never_capped":
            rat = pc._ratios(pc._DATA["models"][x["model"]]["tables"][x["estimand"]], "cold", float(x["r"]), 1.25, 2.0)[x["contrast"]]
            check(abs(rat[0] - float(x["ratio"])) < 2e-4 and abs(rat[1] - float(x["lo95"])) < 2e-4 and abs(rat[2] - float(x["hi95"])) < 2e-4, "grid mismatch %r %r" % (x, rat)); n += 1
    check(n == 8, "grid cells compared: %d" % n)

# 9b. mode "point": H wherever its point ratio is below 1 on both estimands and accuracy is not flagged; invalid mode refused
c = pc.deployment_config(route(0.025, warm=True), GP, mode="point")
check(c["exposure"] == "h_like" and c["mode"] == "point", "point mode on gpt-oss r=0.025 warm: " + c["why"])
check(pc.deployment_config(route(0.025, warm=False), DS, mode="point")["exposure"] == "none", "DS cold r=0.025: H typical-task point above 1 -> A1")
check(all(pc.deployment_config(route(r), GP, mode="point")["layout"] == "message" for r in (0.025, 0.25, 1.0)), "gpt-oss never array in point mode")
try:
    pc.deployment_config(route(0.1), DS, mode="x"); check(False, "bad mode accepted")
except ValueError:
    pass

# 10. stub equivalence: whenever A1 is returned the config is the A1 stub (message, exposure none)
for m in (DS, GP):
    for r in (0.025, 0.1, 0.5):
        c = pc.deployment_config(route(r), m)
        if c["layout"] == "message" and c["exposure"] == "none": check(c["arm_equivalent"].startswith("A1"), "stub")
# policy v0 (lead, 2026-12-13; POLICY-V0): message layout and the model predictor always; control guard-safe on DeepSeek only; forced-control mode for the ablation
for r in (0.025, 0.08, 1.0):
    cd, cg = pc.deployment_config(route(r), DS, mode="v0"), pc.deployment_config(route(r), GP, mode="v0")
    check(cd["layout"] == cg["layout"] == "message" and cd["exposure"] == cg["exposure"] == "model" and cd["exposure_params"] == {"variant": "model"}, "v0 layout/exposure")
    check(cd["control"] == "guard-safe" and cd["control_params"] == {"variant": "guard-safe"} and cg["control"] == "off" and cg["control_params"] == {}, "v0 control per model")
check(pc.deployment_config(route(0.08), GP, mode="v0_forcectl")["control"] == "guard-safe", "v0_forcectl")
check(pc.deployment_config(route(0.08), "some/other-model", mode="v0")["control"] == "off", "v0 unknown model: control off")
print("ALL OK")
