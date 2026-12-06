# read-only: imports the committed A0 analysis module (no bytecode written), dumps per-task bill/success/terminated/requests for A0 cells to scratch json
import sys, json, os
sys.dont_write_bytecode = True
os.chdir('/home/omar/Documents/thesis-policy-design')
sys.path.insert(0, 'design/package-v5/tools'); sys.path.insert(0, 'design/package-v5/tools/bill_analysis')
import a0_analyze as A0
G = A0.G
P, D = G.load("ds")
sens = A0.first_attempt_sensitivity(P, D)
out = {}
for (arm, pas), (rows, per, succ, b, ee) in D.items():
    n = {}
    for r in rows:
        if r.get("status") == "ok":
            n[r["task"]] = n.get(r["task"], 0) + 1
    out[f"{arm}|{pas}"] = {t: dict(bill=b.get(t, 0.0), passed=bool(succ.get(t)), term=per[t].get("terminated"), req=n.get(t, 0)) for t in per}
out["_first_attempts"] = sens["first_attempts"] if sens else []
# rebuild D2 as first_attempt_sensitivity does, to get the sensitivity per-task H bill
if sens:
    for fa in sens["first_attempts"]:
        key = f"h|{fa['pass_']}"
        t = fa["task"]
        out[key + "|sens"] = {"task": t, "bill": fa["bill"]}
json.dump(out, open('/tmp/claude-1000/s/323883559803/scratchpad/estimand/a0_pertask.json', 'w'))
print({k: len(v) for k, v in out.items() if isinstance(v, dict) and 'task' not in v}, out["_first_attempts"])
