"""INT-T-226: one version 4 run in short lines with the model's own reasoning. ws18_think.py MODEL ARM TASK [chars of reasoning] [chars of result]"""
import glob, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws18_faults as W
m, arm, t = sys.argv[1:4]; k = int(sys.argv[4]) if len(sys.argv) > 4 else 220; z = int(sys.argv[5]) if len(sys.argv) > 5 else 130
f = sorted(glob.glob(f"{W.L}sc{m}-*18*-{arm}-*/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"))[-1]; c = lambda x: re.sub(r"\s+", " ", str(x or "")); D = [json.loads(l) for l in open(f) if "Real Task Instruction" in l]; D = [d for d in D if d["input"].get("tools") and (d.get("output") or {}).get("choices")]
ms = D[-1]["input"]["messages"]; i = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); print("=====", m, arm, t, "|", c(str(ms[i]["content"]).split("# Real Task Instruction")[-1].split("Disclaimer")[0])[-330:])
R = {q.get("tool_call_id"): c(q["content"]) for q in ms if q["role"] == "tool"}
for s, d in enumerate(D, 1):
    o = d["output"]["choices"][0]["message"]; w = c(o.get("reasoning_content") or o.get("reasoning")); w = w if len(w) <= k else w[:k // 2] + " … " + w[-k // 2:]
    print(f"{s:2} T {w}")
    for q in o.get("tool_calls") or []: n, a = W.inner(q)[:2]; r = R.get(q["id"], ""); print("     >", n, json.dumps({x: y for x, y in a.items() if x not in ("access_token", "password")})[:150], "=>", r if len(r) <= z else r[:z * 2 // 3] + " … " + r[-z // 3:])
    if not o.get("tool_calls") and o.get("content"): print("     SAYS", c(o["content"])[:200])
e = json.load(open(f.split("/experiments/")[0] + "/evaluation.json"))["individual"][t]; print("solved" if e["success"] else "FAILED: " + " || ".join(c(x["requirement"])[:120] + " => " + c(x["trace"].split("----------")[-1])[:220] for x in e["failures"][:3]))
