"""WS18, possible new problem 16: GLM writes calls and results as text. Replay of the stored step where it began (trial run 396c5a2_1), 8 seeds at temperature 0.7 and 2 at 0:
  V4    the stored request          OLD   the search tool's description of version 3, everything else equal
  NOSENT listing without the 'Every tool listed' sentence
Measured: answer has no call and contains a written result. No prediction; exploratory."""
import json, glob, sys, collections, concurrent.futures as cf, urllib.request, time
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_or as X
OLD = "Search the catalogue of further tools by keywords. Returns the full definitions of the best matches; call them through tools__call."
def state(pat):
    out = []
    for f in sorted(glob.glob(pat)):
        for l in open(f):
            d = json.loads(l); o = d.get("output") or {}
            if o.get("choices") and d["input"].get("tools"):
                m = o["choices"][0]["message"]
                if not m.get("tool_calls") and "<function_result" in (m.get("content") or ""): out.append((f.split("/tasks/")[1].split("/")[0], d["input"])); break
    return out
def ask(j):
    t, x, k, s = j; T = json.loads(json.dumps(x["tools"]))
    for d in T:
        if d["function"]["name"] == "tools__search":
            if k == "OLD": d["function"]["description"] = OLD
            if k == "NOSENT": d["function"]["description"] = "\n".join(l for l in d["function"]["description"].split("\n") if not l.startswith("Every tool listed"))
    b = {"model": X.SC["gl"], "messages": x["messages"], "tools": T, "tool_choice": "auto", "temperature": 0 if s < 2 else .7, "seed": 100 + s, "max_tokens": 3000}
    for w in (0, 10, 25):
        time.sleep(w)
        try: m = json.load(urllib.request.urlopen(urllib.request.Request("https://llm.scads.ai/v1/chat/completions", data=json.dumps(b).encode(), headers={"Authorization": "Bearer " + X.SK, "Content-Type": "application/json"}), timeout=60))["choices"][0]["message"]; break
        except Exception as e: m = None; er = type(e).__name__ + str(getattr(e, "code", ""))
    if m is None: return t, k, s, "error " + er, ""
    c = [z["function"]["name"] for z in m.get("tool_calls") or []]; txt = m.get("content") or ""; return t, k, s, "call" if c else "written as text" if "function_" in txt else "no call", (c or txt[:120])
if __name__ == "__main__":
    S = state("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/runs-ws18/scgl-*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"); print(len(S), "steps", [s[0] for s in S])
    with cf.ThreadPoolExecutor(3) as p: O = list(p.map(ask, [(t, x, k, s) for t, x in S[:3] for k in ("V4", "OLD", "NOSENT") for s in range(10)]))
    json.dump(O, open(X.B + "rq/ws18/live-faketest.json", "w"), indent=1); C = collections.defaultdict(collections.Counter)
    for o in O: C[o[0], o[1]][o[3]] += 1
    for k in C: print(k, dict(C[k]))
    print([o for o in O if o[2] == 0])
