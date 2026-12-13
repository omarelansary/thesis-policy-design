#!/usr/bin/env python3
"""Inject the evidence table (per-scenario bill components from ws3_map.py output, accuracy flags, pass-to-pass spreads S) into tools/rq/policy_config.py.
  python3 -I build_policy_table.py"""
import json
W = "/home/omar/Documents/thesis-policy-design/design/package-v5/"
O = W + "inputs/rq/ws3/out/"; P = W + "tools/rq/policy_config.py"
comp = json.load(open(O + "components.json")); acc = json.load(open(O + "accuracy.json"))
data = {"note": "development evidence from the 57 Stage C dev tasks x 2 passes (ws3_map.py); components [F, C, W, O] per scenario and arm",
        "models": {}, "spass": {}}
for m in ("dsflash", "gptoss"):
    data["models"][m] = {"tables": {est: comp[f"{m}|{est}"] for est in ("aggregate", "never_capped")},
                         "accuracy_flag": {"ta": acc[m]["ta/a1"]["flag_loss"], "h": acc[m]["h/a1"]["flag_loss"]}}
    S = json.load(open(W + f"inputs/stagec/closure-{m}.json"))["reading_rules_post_hoc"]["S_F_per_arm"]
    data["spass"][m] = {a: S[a]["S"] for a in ("a1", "ta", "h")}
blob = json.dumps(data, separators=(",", ":"))
src = open(P).read(); a = src.index("# BEGIN GENERATED DATA"); b = src.index("# END GENERATED DATA")
new = src[:a] + "# BEGIN GENERATED DATA (build_policy_table.py)\n_DATA_JSON = " + repr(blob) + "\n" + src[b:]
open(P, "w").write(new); print("injected", len(blob), "bytes")
