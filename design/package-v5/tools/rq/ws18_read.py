"""WS18: one run in short lines: calls and the start and end of every answer, then the failed checks. ws18_read.py MODEL ARM TASK [chars]"""
import glob, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws18_faults as W
m, arm, t = sys.argv[1:4]; k = int(sys.argv[4]) if len(sys.argv) > 4 else 150
f = [f for f in sorted(glob.glob(f"{W.L}sc{m}-*18*-{arm}-*/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"))][-1]; last = None; fin = None
for l in open(f):
    if "Real Task Instruction" not in l: continue
    d = json.loads(l)
    if d["input"].get("tools"): last = d
ms = last["input"]["messages"] + [last["output"]["choices"][0]["message"]]; i = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); s = 0
print("=====", m, arm, t, "|", str(ms[i]["content"]).split("# Real Task Instruction")[-1].split("Disclaimer")[0].strip()[-330:].replace("\n", " ")); print("tools in the request:", " ".join(x["function"]["name"] for x in last["input"]["tools"]))
for q in ms[i + 1:]:
    x = re.sub(r"\s+|\^{4,}", " ", str(q.get("content") or ""))
    if q["role"] == "assistant":
        s += 1; print(f"{s:3} A", "; ".join(("[search] " if c["function"]["name"] == "tools__search" else "[via call] " if c["function"]["name"] == "tools__call" else "") + W.inner(c)[0] + " " + json.dumps({a: b for a, b in W.inner(c)[1].items() if a not in ("access_token", "password")})[:k] for c in q.get("tool_calls") or []), "|", x[:k] if x else "")
    else: print("      " + q["role"][0], x if len(x) < 2 * k else x[:k] + " … " + x[-k:])
e = json.load(open(f.split("/experiments/")[0] + "/evaluation.json"))["individual"][t]; print("solved" if e["success"] else "FAILED: " + " || ".join(re.sub(r"\s+", " ", x["requirement"])[:140] + " => " + re.sub(r"\s+", " ", x["trace"].split("----------")[-1])[:160] for x in e["failures"]))
