"""Generate the provisional Stage A plans for the two available university-route models (lead, 2026-12-06). Offline; sends nothing.
Scales are per size from the stage 0 sizing and are re-derived after the calibration plan. Usage: python3 -I make_stageA_plans.py"""
import subprocess, os, json, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools")
import e_probe as E, e_probe_lib as L
ROOT = "/home/omar/Documents/thesis-policy-design/design/package-v5"; P = ROOT + "/tools/e_probe.py"; OUT = ROOT + "/inputs/e0e1a/plans/stageA"
BASE = "https://llm.scads.ai/v1"
VARS = "control,fresh,append_tool,edit_first,edit_mid,edit_last,remove_last,append_turn,append_defs_msg"
ONLY = set(sys.argv[1:])  # optional: names of plans to (re)generate; others are left untouched
E1A_EXTRA = {"dsflash": ["--extra-json", json.dumps({"chat_template_kwargs": {"enable_thinking": False}})], "gptoss": []}  # DeepSeek's default thinking consumed the whole output cap and ignored forced choice (WD-148)
MODELS = {  # tag: (model id, per-size scale from stage 0, E0 families per cell)
    "dsflash": ("deepseek-ai/DeepSeek-V4.1-Flash", "s5k=0.61,s20k=0.72,s70k=0.78", 3),
    "gptoss": ("openai/gpt-oss-120b", "s5k=0.73,s20k=0.86,s70k=0.95", 4)}
def run(*a): subprocess.run(["python3", "-I", P, *map(str, a)], check=True, stdout=subprocess.DEVNULL)
rows = []
for tag, (model, scale, reps) in MODELS.items():
    d = f"{OUT}/{tag}"; os.makedirs(d, exist_ok=True); common = ["--base-url", BASE, "--model", model, "--key-env", "SCADS_API_KEY", "--scale", scale, "--nonce", "unique"]
    seed = {"dsflash": 20261301, "gptoss": 20261401}[tag]
    plans = [("cal", ["e0-plan", "--variants", "control", "--sizes", "s5k,s20k,s70k", "--gaps", "10", "--reps", 1, "--warm", 1, "--warm-spacing", 10, "--recheck-delay", 10, "--slot", 10, "--min-interval", 10, "--ascending"]),
             ("e1a-pilot", ["e1a-plan", "--max-tokens", 1024, "--instruct", *E1A_EXTRA[tag], "--sizes", "s20k", "--reps", 1, "--forced", "--warm", 3, "--warm-spacing", 10, "--step-delay", 10, "--slot", 10, "--min-interval", 10])]
    for size, slot in (("s20k", 10), ("s5k", 10), ("s70k", 20)):
        plans.append((f"e0-{size}", ["e0-plan", "--variants", VARS, "--sizes", size, "--gaps", "20,60,300", "--reps", reps, "--warm", 3, "--warm-spacing", slot, "--recheck-delay", slot, "--probe-repeat", "--slot", slot, "--min-interval", slot]))
    plans.append(("e1a-full", ["e1a-plan", "--max-tokens", 1024, "--instruct", *E1A_EXTRA[tag], "--sizes", "s5k,s20k,s70k", "--reps", 6, "--forced", "--warm", 3, "--warm-spacing", 20, "--step-delay", 20, "--slot", 20, "--min-interval", 20]))
    for i, (name, args) in enumerate(plans):
        if ONLY and name not in ONLY: continue
        f = f"{d}/{name}.json"; run(args[0], "--out", f, "--route-label", f"ScaDS-{tag}-A-{name}", "--seed", seed + i, *common, *args[1:])
        p = json.load(open(f)); rows.append((tag, name, p["n_requests_planned"], len(p["families"]), p["slot_s"], round(p["planned_duration_s"] / 3600, 2), L.protocol_sha(E.plan_for_auth(p))[:16]))
import glob
rows = []
for f in sorted(glob.glob(OUT + "/*/*.json")):
    p = json.load(open(f)); rows.append((f.split("/")[-2], os.path.basename(f)[:-5], p["n_requests_planned"], len(p["families"]), p["slot_s"], round(p["planned_duration_s"] / 3600, 2), L.protocol_sha(E.plan_for_auth(p))[:16]))
with open(f"{OUT}/PLANS.tsv", "w") as o:
    o.write("model\tplan\trequests\tfamilies\tslot_s\tplanned_hours\tprotocol_sha256_16\n")
    for r in rows: o.write("\t".join(map(str, r)) + "\n")
for tag in MODELS:
    rr = [r for r in rows if r[0] == tag]; print(tag, "requests", sum(r[2] for r in rr), "hours", round(sum(r[5] for r in rr), 1))
for r in rows: print(r)
