"""Strata of the pol/a1 contrast for the behavioural mechanisms: seeded place_order (deployable once the predictor has run), task requires an order (oracle), pre/post network switch,
number of apps, and the GLM loop. Reports ratio of sums (frozen ratio_ci) of bill, agent turns, search calls, plus paired accuracy difference (frozen acc_diff). Offline, stdlib only."""
import json, os, sys, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); WS6 = os.path.dirname(HERE); PKG = os.path.dirname(os.path.dirname(os.path.dirname(WS6)))
sys.path.insert(0, os.path.join(PKG, "tools", "rq")); import eval_analyze as EA
B, SEED = 2000, 20261213
tp = {(r["model"], r["arm"], r["task"]): r for r in (json.loads(l) for l in open(os.path.join(WS6, "data", "taskpasses.jsonl")))}
beh = {(r["model"], r["arm"], r["task"]): r for r in (json.loads(l) for l in open(os.path.join(HERE, "behaviour.jsonl")))}
loops = {(d["model"], d["arm"], d["task"]): d for d in json.load(open(os.path.join(HERE, "loops.json")))}
reqs = collections.defaultdict(set)
for r in tp.values():
    for t in (r["tests_passed"] or []) + (r["tests_failed"] or []): reqs[r["task"]].add(t["requirement"].replace("\n", " "))
RO = {t: any(re.search(r"new amazon\.Order|added to amazon\.Order|added amazon\.Order|new order|ordered product|ordered_quantity|new orders", q) for q in qs) for t, qs in reqs.items()}
def mk(model, arm, tasks, field):
    return {t: {"scen": tp[(model, arm, t)]["scen"], "v": field(model, arm, t), "success": tp[(model, arm, t)]["success"]} for t in tasks}
fields = {"bill": lambda m, a, t: tp[(m, a, t)]["bill"], "agent_turns": lambda m, a, t: beh[(m, a, t)]["n_agent_turns"], "search_calls": lambda m, a, t: beh[(m, a, t)]["n_search_env"],
          "pred_bill": lambda m, a, t: tp[(m, a, t)]["pred_bill"], "setup_calls": lambda m, a, t: beh[(m, a, t)]["setup_calls"]}
SWITCH = "2026-12-18T08:41:00Z"
def strata(model):
    ks = sorted(t for (m, a, t) in tp if m == model and a == "pol" and (model, "a1", t) in tp)
    S = {"all": ks, "pol seeded place_order (flag)": [t for t in ks if tp[(model, "pol", t)]["place_order"]], "pol not seeded place_order": [t for t in ks if not tp[(model, "pol", t)]["place_order"]],
         "task requires order (oracle)": [t for t in ks if RO[t]], "task does not require order": [t for t in ks if not RO[t]],
         "both arms started before 2026-12-18 08:41Z": [t for t in ks if (tp[(model, "pol", t)]["first_ts"] or "") < SWITCH and (tp[(model, "a1", t)]["first_ts"] or "") < SWITCH],
         "either arm started at or after 08:41Z": [t for t in ks if not ((tp[(model, "pol", t)]["first_ts"] or "") < SWITCH and (tp[(model, "a1", t)]["first_ts"] or "") < SWITCH)],
         "1 app": [t for t in ks if tp[(model, "pol", t)]["gt_num_apps"] == 1], "2+ apps": [t for t in ks if tp[(model, "pol", t)]["gt_num_apps"] >= 2]}
    if model == "glm":
        S["a1 login-loop (run >= 4)"] = [t for t in ks if any(r["class"] == "login" for r in loops[(model, "a1", t)]["runs"])]
        S["a1 no login-loop"] = [t for t in ks if not any(r["class"] == "login" for r in loops[(model, "a1", t)]["runs"])]
        S["a1 no loop and no search"] = [t for t in ks if not any(r["class"] == "login" for r in loops[(model, "a1", t)]["runs"]) and beh[(model, "a1", t)]["n_search_env"] == 0]
    return S
out = {}; md = []
for model in ("deepseek", "gptoss", "glm"):
    md.append(f"\n### {model}: pol / a1 by stratum\n\n| stratum | n (scen.) | bill ratio [95%] | agent-turn ratio [95%] | search-call ratio | accuracy pol vs a1, diff [95%] |\n|---|---|---|---|---|---|")
    for name, ks in strata(model).items():
        if len(ks) < 8: continue
        res = {}
        for f in ("bill", "agent_turns", "search_calls"):
            A = mk(model, "pol", ks, fields[f]); Bd = mk(model, "a1", ks, fields[f])
            res[f] = EA.ratio_ci(A, Bd, lambda x: x["v"], keys=ks, boot=B, seed=SEED)
        A = mk(model, "pol", ks, fields["bill"]); Bd = mk(model, "a1", ks, fields["bill"]); ad = EA.acc_diff(A, Bd, keys=ks, boot=B, seed=SEED)
        out[f"{model}|{name}"] = {"n": len(ks), "res": res, "acc": ad}
        fm = lambda r: (f"{r['ratio']:.3f} [{r['boot95'][0]:.3f}, {r['boot95'][1]:.3f}]" if r and r["boot95"] else "NA")
        md.append(f"| {name} | {len(ks)} ({res['bill']['clusters']}) | {fm(res['bill'])} | {fm(res['agent_turns'])} | {fm(res['search_calls'])} | {ad['acc_A']:.3f} vs {ad['acc_B']:.3f}, {ad['diff']:+.3f} [{ad['boot95'][0]:+.3f}, {ad['boot95'][1]:+.3f}] |")
# GLM: search -> login loop conditional rates
md.append("\n### GLM: login-loop rate by whether the task-pass searched at all\n\n| arm | searched >=1 | n | with login loop | share | no search | n | with login loop | share |\n|---|---|---|---|---|---|---|---|---|")
for arm in ("a1", "pol"):
    ks = [t for (m, a, t) in tp if m == "glm" and a == arm]
    s1 = [t for t in ks if beh[("glm", arm, t)]["n_search_env"] > 0]; s0 = [t for t in ks if beh[("glm", arm, t)]["n_search_env"] == 0]
    L = lambda L_: sum(1 for t in L_ if any(r["class"] == "login" for r in loops[("glm", arm, t)]["runs"]))
    md.append(f"| {arm} | yes | {len(s1)} | {L(s1)} | {L(s1)/max(1,len(s1)):.3f} | no | {len(s0)} | {L(s0)} | {L(s0)/max(1,len(s0)):.3f} |")
json.dump(out, open(os.path.join(HERE, "strata.json"), "w"), indent=1)
open(os.path.join(HERE, "strata.md"), "w").write("\n".join(md) + "\n"); print("\n".join(md))
