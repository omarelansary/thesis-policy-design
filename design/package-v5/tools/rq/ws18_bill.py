"""WS18: where the bill differs between version 4 and 3: parts of the bill per task, start size, steps, use of gather, size of answers. Offline."""
import collections, glob, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws18_faults as W
R = collections.defaultdict(lambda: collections.Counter())
for d in glob.glob(W.L + "sc*-m18*"):
    tag = d.split("/")[-1]; m, a = tag[2:4], re.search(r"m\d_rabk", tag)[0]; first = set(); n = collections.Counter()
    try: st = json.load(open(d + "/stats.json"))["tasks"]
    except OSError: continue
    for l in open(d + "/trace/calls.jsonl"):
        x = json.loads(l)
        if x.get("status") != "ok" or x["task"] not in st: continue
        z = R[m, a, x["task"]]; p, c, o = x.get("prompt") or 0, x.get("cached") or 0, x.get("completion") or 0; k = "pred " if x["n_tools"] == 0 else ""
        z[k + "new"] += p - c; z[k + "cached"] += .08 * c; z[k + "out"] += 4 * o; z["reasoning"] += 4 * (x.get("reasoning_tokens") or 0)
        if not k:
            z["steps"] += 1; z["last prompt"] = p
            if x["task"] not in first: first.add(x["task"]); z["first prompt"] = p; z["tools"] = x["n_tools"]
    for f in glob.glob(d + "/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"):
        t = f.split("/tasks/")[1].split("/")[0]; last = None
        for l in open(f):
            if "Real Task Instruction" in l and '"tools"' in l:
                q = json.loads(l); last = q if q["input"].get("tools") else last
        if not last or t not in st: continue
        ms = last["input"]["messages"]; i = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); z = R[m, a, t]
        for q in ms[i:]:
            if q["role"] == "assistant":
                for c in q.get("tool_calls") or []: z["calls"] += 1; z["gather"] += c["function"]["name"] == "tools__gather"; z["via call"] += c["function"]["name"] == "tools__call"
            elif q["role"] == "tool": x = str(q["content"]); z["answer chars"] += len(x); z["answers over 8000 chars"] += len(x) > 8000; z["errors"] += x.startswith(("Execution failed", "error", "Not run"))
KS = ("new", "cached", "out", "reasoning", "pred new", "pred out", "steps", "calls", "gather", "via call", "tools", "first prompt", "last prompt", "answer chars", "answers over 8000 chars", "errors")
if __name__ == "__main__":
    for m in ("ds", "gl", "gp"):
        T = [t for (x, a, t) in R if x == m and a == "m4_rabk"]; print("##", m, len(T), "tasks, mean per task: version 4, version 3, difference")
        for k in KS: a, b = (sum(R[m, v, t][k] for t in T) / len(T) for v in ("m4_rabk", "m3_rabk")); print(f"   {k:25}{a:10.1f}{b:10.1f}{a - b:+10.1f}")
        B = lambda v, t: sum(R[m, v, t][k] for k in ("new", "cached", "out", "pred new", "pred cached", "pred out")); D = sorted(((B("m4_rabk", t) - B("m3_rabk", t)), t) for t in T); s = sum(x for x, _ in D)
        print("   total difference", round(s), "| the 6 largest rises", [(t, round(x)) for x, t in D[-6:]], "| the 3 largest falls", [(t, round(x)) for x, t in D[:3]], "| median", round(D[len(D) // 2][0]), "| tasks dearer", sum(x > 0 for x, _ in D))
