"""WS20: one run in short, offline: python3 -I ws20_read.py MODEL ARM TASK [chars per answer] [first step] [last step]. Failed checks of the benchmark first, then per step the calls, the start of each answer and the agent's own words."""
import glob, json, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws19_states as S
m, a, t = sys.argv[1:4]; n = int((sys.argv + ["150"] * 9)[4]) if len(sys.argv) > 4 else 150; lo = int(sys.argv[5]) if len(sys.argv) > 5 else 1; hi = int(sys.argv[6]) if len(sys.argv) > 6 else 99
f = sorted(glob.glob(f"{S.C.L}runs-ws20/sc{m}-m20*-{a}_rabk-*/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"))[-1]; e = json.load(open(f.split("/experiments/")[0] + "/evaluation.json"))["individual"][t]
print("##", m, a, t, "solved" if e["success"] else "FAILED"); [print("   check failed:", str(x.get("requirement"))[:200], "|", " ".join(str(x.get("trace", "")).split())[:500]) for x in e.get("failures", [])]
R = [json.loads(l) for l in open(f)]; R = [(r["input"], r["output"]["choices"][0]["message"]) for r in R if r.get("output") and r["input"].get("tools")]; ms = R[-1][0]["messages"]; res = {q["tool_call_id"]: str(q["content"]) for q in ms if q.get("role") == "tool"}
i0 = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); print("   task:", str(ms[i0]["content"]).split("Real Task Instruction")[-1][-700:].replace("\n", " "))
for i, (x, o) in enumerate(R, 1):
    if not lo <= i <= hi: continue
    th = " ".join(str(o.get("reasoning_content") or o.get("reasoning") or o.get("content") or "").split()); print(f"{i}. " + (f"«{th[:n]}…{th[-n:]}»" if len(th) > 2 * n else f"«{th}»")); c = o.get("tool_calls") or []
    for y in c[:6]:
        q = res.get(y["id"], "(end)"); print("    ", y["function"]["name"], y["function"]["arguments"][:n + 60].replace("\n", " "), "->", " ".join(q.split())[:n])
    if len(c) > 6: print("      …", len(c) - 6, "more calls")
