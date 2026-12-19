"""Content of text-only agent turns (no tool call) for all task-passes that have at least one: classify the assistant text. Reads lm_calls.jsonl of those task-passes only. Offline, stdlib only.
Writes textturns.json, textturns.md."""
import json, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); WS6 = os.path.dirname(HERE); PKG = os.path.dirname(os.path.dirname(os.path.dirname(WS6)))
beh = [json.loads(l) for l in open(os.path.join(HERE, "behaviour.jsonl"))]
tp = {(r["model"], r["arm"], r["task"]): r for r in (json.loads(l) for l in open(os.path.join(WS6, "data", "taskpasses.jsonl")))}
def cls(txt, rc):
    t = (txt or "").lower()
    if re.search(r'"status"\s*:\s*"(fail|failure|error)', t) or re.search(r"unable to|cannot (find|locate|complete|proceed)|can't (find|locate|complete)|not possible|no (api|tool)s? (available|exist)|unavailable", t): return "give_up_or_fail_text"
    if re.search(r'"status"\s*:\s*"(success|done|completed)', t) or re.search(r"task (is )?complete|completed (the )?task|all done|done\.?$|finished", t): return "announces_done_without_complete_task"
    if not t.strip(): return "empty_text"
    if re.search(r"\?\s*$", t.strip()): return "asks_question"
    return "other_text"
out = collections.defaultdict(collections.Counter); ex = {}
for r in beh:
    if r["text_only_turns"] == 0 or r["model"] == "deepseek" and False: continue
    k = (r["model"], r["arm"]); tpr = tp[(r["model"], r["arm"], r["task"])]
    f = os.path.join(PKG, tpr["folder"], "experiments", "outputs", os.path.basename(tpr["folder"]), "tasks", r["task"], "logs", "lm_calls.jsonl")
    n = 0
    for l in open(f):
        d = json.loads(l)
        if not d["input"].get("tools"): continue
        n += 1
        ch = d["output"]["choices"][0]; msg = ch["message"]
        if msg.get("tool_calls"): continue
        c = cls(msg.get("content"), msg.get("reasoning_content") or msg.get("reasoning"))
        out[k][c] += 1; out[k]["_total"] += 1
        ex.setdefault((k, c), (r["task"], n, (msg.get("content") or "")[:160].replace("\n", " ")))
md = ["| model | arm | text-only turns | give-up / fail text | announces done, no complete_task call | empty | question | other |", "|---|---|---|---|---|---|---|---|"]
for k in sorted(out):
    c = out[k]; md.append(f"| {k[0]} | {k[1]} | {c['_total']} | {c['give_up_or_fail_text']} | {c['announces_done_without_complete_task']} | {c['empty_text']} | {c['asks_question']} | {c['other_text']} |")
md.append("\nExamples (task, agent turn, first 160 chars):")
for (k, c), v in sorted(ex.items()): md.append(f"- {k[0]}/{k[1]} {c}: {v}")
json.dump({f"{k[0]}:{k[1]}": dict(v) for k, v in out.items()}, open(os.path.join(HERE, "textturns.json"), "w"), indent=1)
open(os.path.join(HERE, "textturns.md"), "w").write("\n".join(md) + "\n"); print("\n".join(md))
