"""place_order audit: what the frozen 'place_order' flag measures, and whether attempts are correct for the task. Offline, stdlib only.
requires_order(task) = any test requirement of the task names a new/added amazon.Order, an 'ordered product', or lists amazon.Order among the expected model changes (read from the evaluation requirement strings in data/taskpasses.jsonl).
Writes place_order.json and place_order.md."""
import json, os, re, collections, random, math
HERE = os.path.dirname(os.path.abspath(__file__)); WS6 = os.path.dirname(HERE); PKG = os.path.dirname(os.path.dirname(os.path.dirname(WS6)))
tp = [json.loads(l) for l in open(os.path.join(WS6, "data", "taskpasses.jsonl"))]
reqs = collections.defaultdict(set)
for r in tp:
    for t in (r["tests_passed"] or []) + (r["tests_failed"] or []): reqs[r["task"]].add(t["requirement"].replace("\n", " "))
PAT = re.compile(r"new amazon\.Order|added to amazon\.Order|added amazon\.Order|new order|ordered product|ordered_quantity|model changes match amazon\.(?:Product, )?(?:amazon\.)?[^.]*?amazon\.Order(?!Item,? ignoring)|new orders")
def req_order(task):
    for q in reqs[task]:
        if re.search(r"new amazon\.Order|added to amazon\.Order|added amazon\.Order|new order|ordered product|ordered_quantity|new orders", q): return True
        m = re.match(r"assert model changes match (.*?)(?:, ignoring|$)", q)
        if m and "amazon.Order" in m.group(1).split("ignoring")[0] and "amazon.Order," in (m.group(1) + ",") and "amazon.OrderItem" in m.group(1): return True
    return False
REQ = {t: req_order(t) for t in reqs}
print("tasks requiring an order:", sum(REQ.values()), "of", len(REQ), "scenarios:", len({t.split('_')[0] for t, v in REQ.items() if v}))
rows = []
for r in tp:
    folder = r["folder"]; env = os.path.join(PKG, folder, "experiments", "outputs", os.path.basename(folder), "tasks", r["task"], "logs", "environment_io.md")
    t = open(env, errors="replace").read()
    placed = len(re.findall(r"Successfully placed the order", t))
    rows.append({"model": r["model"], "arm": r["arm"], "task": r["task"], "scen": r["scen"], "success": bool(r["success"]), "flag_direct": bool(r["place_order"]), "calls": r["place_order_calls"] or 0, "errs": r["place_order_errors"] or 0,
                 "orders_placed": placed, "requires_order": REQ[r["task"]], "bill": r["bill"], "klass": r["klass"]})
md = ["| model | arm | n | req.order tasks | attempted (calls>0) among required | attempted among NOT required | orders placed among not required | direct-flag (frozen) | flag among required | flag among not required | attempt, never routed direct (via tools__call) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
out = {}
for model in ("deepseek", "gptoss", "glm"):
    for arm in ("a1", "pol_nocon", "pol", "pol_noexp", "pol_forcectl"):
        S = [x for x in rows if x["model"] == model and x["arm"] == arm]
        if not S: continue
        R = [x for x in S if x["requires_order"]]; N = [x for x in S if not x["requires_order"]]
        att = lambda L: sum(1 for x in L if x["calls"] > 0)
        d = {"n": len(S), "req": len(R), "att_req": att(R), "att_not": att(N), "placed_not": sum(1 for x in N if x["orders_placed"] > 0), "flag": sum(x["flag_direct"] for x in S),
             "flag_req": sum(x["flag_direct"] for x in R), "flag_not": sum(x["flag_direct"] for x in N), "att_not_direct": sum(1 for x in S if x["calls"] > 0 and not x["flag_direct"])}
        out[f"{model}:{arm}"] = d
        md.append(f"| {model} | {arm} | {d['n']} | {d['req']} | {d['att_req']} ({100*d['att_req']/max(1,d['req']):.0f}%) | {d['att_not']} of {len(N)} ({100*d['att_not']/max(1,len(N)):.1f}%) | {d['placed_not']} | {d['flag']} | {d['flag_req']} | {d['flag_not']} | {d['att_not_direct']} |")
# the success of attempts among required tasks: did the order go through?
md.append("\n| model | arm | required tasks | order placed (any success) | placed and task success | no attempt and task success |\n|---|---|---|---|---|---|")
for model in ("deepseek", "gptoss", "glm"):
    for arm in ("a1", "pol_nocon", "pol", "pol_forcectl"):
        R = [x for x in rows if x["model"] == model and x["arm"] == arm and x["requires_order"]]
        if not R: continue
        pl = [x for x in R if x["orders_placed"] > 0]; na = [x for x in R if x["calls"] == 0]
        md.append(f"| {model} | {arm} | {len(R)} | {len(pl)} ({100*len(pl)/len(R):.0f}%) | {sum(x['success'] for x in pl)}/{len(pl)} | {sum(x['success'] for x in na)}/{len(na)} |")
        out[f"{model}:{arm}:req_detail"] = {"required": len(R), "placed": len(pl), "placed_success": sum(x["success"] for x in pl), "noattempt": len(na), "noattempt_success": sum(x["success"] for x in na)}
# E7 partition: which tasks does the frozen flag remove? (tasks where either arm of the pair had the flag)
md.append("\nFrozen E7 exclusion set = tasks where place_order was a DIRECT call in either arm of the pair. Share of the excluded tasks that need an order vs share of kept:\n")
for model, a, b in [("deepseek", "pol", "a1"), ("gptoss", "pol", "a1"), ("glm", "pol", "a1")]:
    A = {x["task"]: x for x in rows if x["model"] == model and x["arm"] == a}; Bd = {x["task"]: x for x in rows if x["model"] == model and x["arm"] == b}
    ks = sorted(set(A) & set(Bd)); ex = [t for t in ks if A[t]["flag_direct"] or Bd[t]["flag_direct"]]; kp = [t for t in ks if t not in ex]
    d = {"matched": len(ks), "excluded": len(ex), "excluded_req": sum(REQ[t] for t in ex), "kept": len(kp), "kept_req": sum(REQ[t] for t in kp), "req_total": sum(REQ[t] for t in ks),
         "excl_a1_attempt_via_call": sum(1 for t in ex if Bd[t]["calls"] > 0), "kept_a1_attempt": sum(1 for t in kp if Bd[t]["calls"] > 0), "kept_pol_attempt": sum(1 for t in kp if A[t]["calls"] > 0)}
    out[f"E7:{model}"] = d
    md.append(f"- {model} {a}/{b}: matched {d['matched']}; excluded {d['excluded']} (of which require an order {d['excluded_req']}; {b} attempted place_order anyway in {d['excl_a1_attempt_via_call']}); kept {d['kept']} (require order {d['kept_req']}; {b} attempted in {d['kept_a1_attempt']}, {a} attempted in {d['kept_pol_attempt']}); required-order tasks in total {d['req_total']}")
json.dump(out, open(os.path.join(HERE, "place_order.json"), "w"), indent=1)
open(os.path.join(HERE, "place_order.md"), "w").write("\n".join(md) + "\n"); print("\n".join(md))
