"""WS18, before version 3 runs: every call of a tool that cannot be undone, in order, with the stops and the earlier calls of its reading tools (also inside gathered programs). Lists calls that ran with neither. No grade is read."""
import collections, glob, json, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws18_faults as W
RD = W.ST; out = collections.defaultdict(collections.Counter); miss = []
def readers(n):
    v = RD[n]; return [v] if isinstance(v, str) else list(v) if isinstance(v, (list, tuple)) else [str(x) for x in v.values()] if isinstance(v, dict) else []
print("rule:", {k: readers(k) for k in RD})
for f in sorted(glob.glob(f"{W.L}sc*-m18*-m4_rabk-*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")):
    last = None
    for l in open(f):
        if "Real Task Instruction" in l and '"tools"' in l:
            d = json.loads(l); last = d if d["input"].get("tools") else last
    if not last: continue
    ms = last["input"]["messages"]; i = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); m = f.split("runs-ws18/")[1][2:4]; t = f.split("/tasks/")[1].split("/")[0]; K = {}; looked = ""; stopped = set()
    for q in ms[i:]:
        if q["role"] == "assistant":
            for c in q.get("tool_calls") or []: K[c["id"]] = (W.inner(c), c["function"]["arguments"] or "")
        elif q["role"] == "tool":
            (n, a), raw = K.get(q.get("tool_call_id"), (("?", {}), "")); x = str(q.get("content"))
            if n in RD:
                ok = any(r in looked for r in readers(n)); s = "stopped" if x.startswith("Not run yet.") else "error" if "Execution failed" in x else "ran after stop" if n in stopped else "ran, looked before" if ok else "ran, NOT looked, no stop"
                out[m][s] += 1
                if s == "stopped": stopped.add(n)
                if "NOT" in s: miss.append((m, t, n, json.dumps(a)[:110], x[:90].replace("\n", " ")))
            looked += " " + n + " " + raw
for m in out: print(m, dict(out[m]))
for x in miss: print("  ", *x)
