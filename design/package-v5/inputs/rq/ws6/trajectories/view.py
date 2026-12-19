"""Condensed trajectory viewer for the case study. Usage: python3 -I view.py MODEL ARM TASK [--lm TURN,...] [--w N]
Prints task header, failed tests, then one line per environment block (turn, call, first chars of output) with file:line references to environment_io.md.
--lm prints the assistant message text/reasoning for the listed agent turns (1-based) from lm_calls.jsonl (read selectively)."""
import json, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); WS6 = os.path.dirname(HERE); PKG = os.path.dirname(os.path.dirname(os.path.dirname(WS6)))
sys.path.insert(0, HERE)
model, arm, task = sys.argv[1:4]
lm_turns = []; W = 110
if "--lm" in sys.argv: lm_turns = [int(x) for x in sys.argv[sys.argv.index("--lm") + 1].split(",")]
if "--w" in sys.argv: W = int(sys.argv[sys.argv.index("--w") + 1])
tp = None
for l in open(os.path.join(WS6, "data", "taskpasses.jsonl")):
    d = json.loads(l)
    if d["model"] == model and d["arm"] == arm and d["task"] == task: tp = d; break
folder = tp["folder"]; base = os.path.join(PKG, folder, "experiments", "outputs", os.path.basename(folder), "tasks", task, "logs")
print(f"== {model}/{arm}/{task}  success={tp['success']} klass={tp['klass']} term={tp['terminated']} steps={tp['steps']} bill={tp['bill']:.0f} pred_bill={tp['pred_bill']:.0f} policy_stop={tp['policy_stop']} place_order={tp['place_order']} po_calls={tp['place_order_calls']} po_err={tp['place_order_errors']}")
print("folder:", folder, "| env_io:", os.path.relpath(os.path.join(base, "environment_io.md"), PKG))
print("INSTR:", tp["instruction"][:400].replace("\n", " "))
print("difficulty", tp["gt_difficulty"], "apps", tp["gt_num_apps"], "gt_api_calls", tp["gt_num_api_calls"])
for t in (tp["tests_failed"] or [])[:6]: print("  FAILED TEST:", t["requirement"][:160].replace("\n", " "))
t = open(os.path.join(base, "environment_io.md"), errors="replace").read()
BLK = re.compile(r"### Environment Interaction (\d+(?:\.\d+)?)\n-+\n```python\n(.*?)\n```\n\n```\n(.*?)\n```", re.S)
turns = []
for m in BLK.finditer(t):
    ln = t[:m.start()].count("\n") + 1
    code = m.group(2).replace("\n", " "); out = m.group(3).replace("\n", " ")
    code = re.sub(r"'access_token': '[^']{20,}'", "'access_token': <tok>", code)
    if code.startswith("print('[{\"function\""):
        names = re.findall(r'"name": "([\w]+)"', m.group(2)); code = "SEARCH-RESULT " + ",".join(names[:6])
    flag = "ERR " if out.startswith(("Execution failed", "error:")) else ""
    if out.startswith("Execution failed"):
        mm = re.search(r"Exception: (.*)", m.group(3)); out = (mm.group(1) if mm else out)
    tn = int(m.group(1).split(".")[0])
    if not turns or turns[-1]["t"] != tn: turns.append({"t": tn, "lines": [], "key": []})
    turns[-1]["lines"].append(f"L{ln} T{m.group(1)}: {code[:W]} -> {flag}{out[:W]}"); turns[-1]["key"].append((re.sub(r"'access_token': <tok>", "", code), flag))
i = 0
while i < len(turns):
    j = i
    while j + 1 < len(turns) and turns[j + 1]["key"] == turns[i]["key"]: j += 1
    print("\n".join(turns[i]["lines"]) + (f"   [same turn repeated x{j-i+1}, through T{turns[j]['t']}]" if j > i else ""))
    i = j + 1
if lm_turns:
    k = 0
    for l in open(os.path.join(base, "lm_calls.jsonl")):
        k += 1
        d = json.loads(l)
        if len(d["input"].get("tools") or []) == 0: k -= 1; continue
        if k in lm_turns:
            msg = d["output"]["choices"][0]["message"]
            print(f"--- LM turn {k} (lm_calls.jsonl line {k}) finish={d['output']['choices'][0]['finish_reason']}")
            print("content:", (msg.get("content") or "")[:700].replace("\n", " "))
            rc = msg.get("reasoning_content") or msg.get("reasoning") or (msg.get("provider_specific_fields") or {}).get("reasoning_content")
            if rc: print("reasoning:", str(rc)[:700].replace("\n", " "))
            print("tool_calls:", [(c["function"]["name"], c["function"]["arguments"][:120]) for c in (msg.get("tool_calls") or [])])
