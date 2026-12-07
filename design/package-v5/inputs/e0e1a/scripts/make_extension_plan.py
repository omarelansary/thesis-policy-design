"""Extension plan per method note N1 (offline; sends nothing): N_ADD more families for one non-unanimous key cell, new nonces, same steps and slot as the base plan.
Usage: make_extension_plan.py PLAN SIZE VARIANT GAP N_ADD FIRST_REP OUT"""
import json, sys, secrets, random
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools")
import e_probe as E, e_probe_lib as L
pp, size, var, gap, n, r0, out = sys.argv[1:8]; plan = json.load(open(pp)); gap = float(gap); n = int(n); r0 = int(r0)
tmpl = next(f for f in plan["families"] if f["size"] == size and f["variant"] == var and f["gap_s"] == gap)
rem = []
for r in range(r0, r0 + n):
    g = {"id": f"e0-{size}-{var}-g{int(gap)}-r{r}", "size": size, "variant": var, "gap_s": gap, "rep": r, "nonce": secrets.token_hex(6)}
    spec = plan["sizes"][size]; _, g["meta"] = L.variant(spec, g["nonce"], var); g["steps"] = [{"name": s["name"], "delay_s": s["delay_s"]} for s in tmpl["steps"]]; rem.append(g)
dur = E.pack(rem, plan["slot_s"], plan["seed"] + 7)
new = {k: v for k, v in plan.items() if k != "families"}; new["families"] = rem; new["n_requests_planned"] = sum(len(f["steps"]) for f in rem); new["planned_duration_s"] = dur; new["extension_of_plan_sha"] = L.protocol_sha(E.plan_for_auth(plan))
json.dump(new, open(out, "w")); print(len(rem), "families,", new["n_requests_planned"], "requests, planned %.2f h" % (dur / 3600))
