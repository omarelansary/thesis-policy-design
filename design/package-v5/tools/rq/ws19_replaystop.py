"""INT-T-227: the corrected refusing stop, replayed on the stored runs of versions 3 and 4. Every step's calls go through the old and the new module in order. Offline. Refusals: old, new, and those no longer made, split by 'a changing call of the same app succeeded earlier in the step' (then the refusal was wrong).
A call that is no longer refused has no stored answer; it is given one that is new."""
import collections, glob, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import policy_modules_next as X, policy_modules_v3 as M3, policy_modules_v2 as M2, ws18_faults as W
B = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/"; T = collections.defaultdict(collections.Counter)
arg = sys.argv[1] if len(sys.argv) > 1 else "458"
for f in sorted(glob.glob(B + f"runs-ws1[{arg}]/*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")):
    a = re.search(r"m([34])_rabk", f)
    if not a: continue
    last = None
    for l in open(f):
        if "Real Task Instruction" in l and '"tools"' in l: last = l
    if not last: continue
    ms = json.loads(last)["input"]["messages"]; i = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); res = {q.get("tool_call_id"): str(q["content"]) for q in ms[i:] if q["role"] == "tool"}
    k = (f.split("/runs-")[1][:4], "version " + a[1], f.split("/runs-")[1].split("/")[1][2:4]); old, new = M3.Modules3("ABK"), X.Next3("ABK"); T[k]["runs"] += 1
    for s, q in enumerate(ms[i:]):
        if q["role"] != "assistant" or not q.get("tool_calls"): continue
        ro, rn, ch = [], [], []
        for c in q["tool_calls"]:
            n, b = W.inner(c)[:2]; w = c["function"]["name"]; r = res.get(c["id"], ""); bad = r.startswith(("Execution failed", "error")) or "Traceback" in r[:200]
            if w == "tools__search" or not r: continue
            x = M2.GATHER if w == M2.GATHER else n
            try: args = json.loads(c["function"]["arguments"]) if w == M2.GATHER else b
            except ValueError: args = b
            o, z = old.repeat(x, args), new.repeat(x, args); T[k]["stored refusals"] += r.startswith("Not run: you"); T[k]["old"] += bool(o); T[k]["new"] += bool(z)
            if o and not z: T[k]["no longer refused, was wrong" if [y for y in ch if y.split("__")[0] == n.split("__")[0]] else "no longer refused, other"] += 1
            if z and not o: T[k]["newly refused"] += 1
            if not (bad or r.startswith("Not run") or M2.READS.search(n) or n.endswith("__login") or w == M2.GATHER): ch.append(n)
            ro.append((x, n, args, o or (r if not r.startswith("Not run: you") else f"[{s}{len(ro)}]"), bad)); rn.append((x, n, args, z or (r if not r.startswith("Not run: you") else f"[{s}{len(rn)}]"), bad))
        old.step(ro); new.step(rn)
for k in sorted(T): print(*k, dict(T[k]))
