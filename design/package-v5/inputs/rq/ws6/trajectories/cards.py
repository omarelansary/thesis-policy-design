"""Case cards: one compact line-block per selected task-pass (header facts from behaviour.jsonl, last calls and the failed tests from the run). Usage: python3 -I cards.py MODEL:ARM:TASK ...
Offline. The selection logic is in cases_select.py; the cards only summarise, the reading is in REPORT.md."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WS6 = os.path.dirname(HERE); PKG = os.path.dirname(os.path.dirname(os.path.dirname(WS6)))
beh = {(r["model"], r["arm"], r["task"]): r for r in (json.loads(l) for l in open(os.path.join(HERE, "behaviour.jsonl")))}
tp = {(r["model"], r["arm"], r["task"]): r for r in (json.loads(l) for l in open(os.path.join(WS6, "data", "taskpasses.jsonl")))}
loops = {(d["model"], d["arm"], d["task"]): d for d in json.load(open(os.path.join(HERE, "loops.json")))}
BLK = re.compile(r"### Environment Interaction (\d+(?:\.\d+)?)\n-+\n```python\n(.*?)\n```\n\n```\n(.*?)\n```", re.S)
for spec in sys.argv[1:]:
    m, a, t = spec.split(":"); k = (m, a, t); b = beh[k]; r = tp[k]
    f = os.path.join(PKG, r["folder"], "experiments", "outputs", os.path.basename(r["folder"]), "tasks", t, "logs", "environment_io.md")
    blocks = BLK.findall(open(f, errors="replace").read())
    names = []
    for _, c, o in blocks:
        mm = re.match(r"print\((\w+)\(", c); names.append(mm.group(1) if mm else ("SEARCH" if "function" in c[:20] or "no_match" in c else ("TEXT" if not c.strip() else "ERRTXT")))
    lr = [(x["class"], x["name"], x["len"], x["start_turn"]) for x in loops[k]["runs"]]
    ft = [x["requirement"].replace("\n", " ")[:90] for x in (r["tests_failed"] or [])[:2]]
    print(f"## {m}/{a}/{t} succ={r['success']} {r['klass']} stop={r['policy_stop']} turns={b['n_agent_turns']} bill={b['bill']:.0f} pred={b['pred_bill']:.0f} | search={b['n_search_env']} fric={b['err_friction']} err={b['err_total']} setup={b['setup_calls']} work={b['work_calls']} firstwork=T{b['first_work_turn']} maxident={b['max_identical']} loops={lr} complete={b['complete_called']}@{b['complete_turn']} po={r['place_order_calls']}/{r['place_order_errors']}")
    print("   INSTR:", r["instruction"][:170].replace("\n", " "))
    print("   LAST:", names[-6:], "| FAIL:", ft)
