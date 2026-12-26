"""WS18, before version 3 runs: does every part of version 4 do what its description says? Reads what the agents saw; no grade is read. Prints counts and every case that looks wrong."""
import collections, glob, json, multiprocessing as mp, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import policy_modules_v4 as M4
L = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/runs-ws18/"; ST = json.load(open(M4.__file__.split("tools/rq")[0] + "inputs/rq/ws18/plans/stop-tools.json"))["stop"]
def inner(c):
    n, a = c["function"]["name"], c["function"]["arguments"] or "{}"
    try: a = json.loads(a)
    except ValueError: a = {}
    a = a if isinstance(a, dict) else {}
    if n == "tools__call":
        n = str(a.get("name")); a = a.get("arguments") or {}
        if isinstance(a, str):
            try: a = json.loads(a)
            except ValueError: a = {}
    return n, a if isinstance(a, dict) else {}
def one(f):
    last = None
    for l in open(f):
        if "Real Task Instruction" in l and '"tools"' in l:
            d = json.loads(l)
            if d["input"].get("tools"): last = d
    if not last: return None
    ms = last["input"]["messages"]; i = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); names = {t["function"]["name"] for t in last["input"]["tools"]}; C = collections.Counter(); bad = []; tag = f.split("runs-ws18/")[1].split("/")[0]; t = f.split("/tasks/")[1].split("/")[0]; seen = set(); K = {}; steps = []
    for q in ms[i:]:
        if q["role"] == "assistant":
            steps.append([inner(c) for c in q.get("tool_calls") or []])
            for c in q.get("tool_calls") or []: K[c["id"]] = (c["function"]["name"], *inner(c), len(steps) - 1)
            if not q.get("tool_calls") and "function_result" in str(q.get("content")): C["fake text step"] += 1
        if q["role"] != "tool": continue
        x = str(q.get("content")); o, n, a, s = K.get(q.get("tool_call_id"), ("?", "?", {}, 0))
        if "eyJhbGci" in x: bad.append(("login code visible", n, x[:80]))
        if "_v4_first" in x or "_s is None" in x and "status code" not in x: bad.append(("helper code visible", n, x[-300:]))
        if x.startswith("Not run yet."):
            C["stop"] += 1
            if n not in ST: bad.append(("stop on another tool", n, x[:120]))
            if "(cut)" in x: C["stop, items cut"] += 1
        elif n in ST and "Execution failed" not in x: C["cannot-undo call ran"] += 1
        if "The id must come from an earlier answer" in x: C["id named"] += 1
        elif re.search(r"does not (exist|belong)", x) and "Execution failed" in x: C["id refused, nothing named"] += 1; bad.append(("id refused, nothing named", n, sorted(a), x[-130:]))
        if o == "tools__search": C["search, definition" if x.startswith("[") else "search, lines" if "best matches" in x[:20] else "search, nothing"] += 1
        if "status code is 422" in x and "alidation" in x: C["wrong arguments, " + ("listed tool only by name" if n not in names else "declared tool")] += 1
        if o not in names and o != "?": C["called unlisted by name"] += 1; bad += [("unlisted call not run", n, x[:160])] if "not a direct tool" in x or "not an offered" in x else []
        if o == "tools__call" and "unknown tool" in x: C["unknown name"] += 1
        if "Traceback" in x and not re.search(r"status code is \d", x): bad.append(("other error", n, x[-260:]))
    return tag[2:4], t, dict(C), bad
if __name__ == "__main__":
    F = [f for f in sorted(glob.glob(f"{L}sc*-m18*-m4_rabk-*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"))]
    with mp.get_context("fork").Pool(2) as p: O = [o for o in p.map(one, F) if o]
    T = collections.defaultdict(collections.Counter); R = collections.defaultdict(collections.Counter)
    for m, t, C, b in O: T[m].update(C); R[m].update({k: 1 for k in C}); T[m]["runs"] += 1
    ks = sorted({k for c in T.values() for k in c}); print(f"{'':45}   ds        gl        gp      (times / runs)"); [print(f"{k:45}", *[f"{T[m][k]:4}/{R[m][k]:<3} " for m in ("ds", "gl", "gp")]) for k in ks]
    B = collections.defaultdict(list); [B[x[0]].append((m, t, *x[1:])) for m, t, C, b in O for x in b]
    for k, v in B.items(): print("##", k, len(v)); [print("    ", *map(str, x)) for x in v[:int(sys.argv[1]) if len(sys.argv) > 1 else 6]]
