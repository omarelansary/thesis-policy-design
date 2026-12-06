"""Repair plan (WD-149): families of a finished E0 block whose realised gap (probe send minus last warm completion) is outside 25% of plan, or that were interrupted, are re-planned whole with new nonces and ids and re-packed on the slot grid.
Usage: make_repair_plan.py PLAN LEDGER OUT [--slot S]   (offline; sends nothing)"""
import json, sys, secrets, random
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools")
import e_probe as E, e_probe_lib as L, e_analysis as A
plan_p, led_p, out_p = sys.argv[1:4]; slot = float(sys.argv[sys.argv.index("--slot") + 1]) if "--slot" in sys.argv else None
plan = json.load(open(plan_p)); slot = slot or plan["slot_s"]
_, fams, rows, _ = A.load([plan_p + ":" + led_p]); vals = {v["f"]["id"]: v for v in A.family_values(plan, fams, rows)}
rem = []
for f in plan["families"]:
    v = vals[f["id"]]; why = "interrupted" if not v["complete"] else ("gap" if abs(v["gap"] / f["gap_s"] - 1) > 0.25 else None)
    if not why: continue
    g = json.loads(json.dumps(f)); g["id"] = f["id"] + "-rp"; g["repair_of"] = f["id"]; g["repair_reason"] = why; g["nonce"] = secrets.token_hex(6); g.pop("t0_s", None)
    spec = plan["sizes"][f["size"]]; L.variant(spec, g["nonce"], "control"); _, g["meta"] = L.variant(spec, g["nonce"], f["variant"])
    g["steps"] = [{"name": s["name"], "delay_s": s["delay_s"]} for s in f["steps"]]; rem.append(g)
random.Random(plan["seed"] + 149).shuffle(rem); dur = E.pack(rem, slot, plan["seed"] + 149)
new = {k: v for k, v in plan.items() if k != "families"}; new["families"] = rem; new["n_requests_planned"] = sum(len(f["steps"]) for f in rem); new["planned_duration_s"] = dur; new["repair_of_plan_sha"] = L.protocol_sha(E.plan_for_auth(plan)); new["slot_s"] = slot
json.dump(new, open(out_p, "w")); print(len(rem), "families,", new["n_requests_planned"], "requests, planned %.2f h" % (dur / 3600), "reasons", {r: sum(1 for f in rem if f["repair_reason"] == r) for r in ("gap", "interrupted")})
