"""AUTH-101 / INT-T-222: the core tools (in every request of version 3): text and arguments as the model sees them, calls, and refused calls by reason. Today's 180 runs of version 3 plus version 4 for comparison. Offline."""
import collections, contextlib, glob, io, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws18_faults as W
IN = collections.Counter(); DEF = {}; runs = 0; U = collections.defaultdict(collections.Counter); E = collections.defaultdict(collections.Counter); EX = {}
for f in glob.glob(f"{W.L}sc*-m18*m3_rabk*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"):
    last = None
    for l in open(f):
        if "Real Task Instruction" in l and '"tools"' in l:
            d = json.loads(l); last = d if d["input"].get("tools") else last
    if not last: continue
    runs += 1; m = f.split("runs-ws18/")[1][2:4]
    for x in last["input"]["tools"]: IN[x["function"]["name"]] += 1; DEF[x["function"]["name"]] = x["function"]
    ms = last["input"]["messages"]; i = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); K = {}
    for q in ms[i:]:
        if q["role"] == "assistant":
            for c in q.get("tool_calls") or []: K[c["id"]] = (c["function"]["name"], c["function"]["arguments"] or "")
        elif q["role"] == "tool":
            n, a = K.get(q.get("tool_call_id"), ("?", "")); x = str(q["content"]); g = "login" if n.endswith("__login") else n; U[g][m] += 1
            bad = x.startswith(("Execution failed", "error", "Not run")) or "Traceback" in x[:200] or (n == "tools__gather" and x.startswith('[{"error"'))
            if bad:
                r = re.sub(r"\s+", " ", x.split("Exception:")[-1] if "Exception:" in x else x); r = re.sub(r"'[^']*'|\"[a-z_]+__[a-z_]+\"|\d{3,}", "*", r)[:105]; E[g][m, r] += 1; EX.setdefault((g, r), a[:170])
core = [n for n, c in IN.items() if c == runs]; print("runs", runs, "| tools in every request", len(core), "| tokens about", sum(len(json.dumps(DEF[n])) for n in core) // 4)
for n in sorted(core):
    if n.endswith("__login") and not n.startswith("amazon") and not n.startswith("phone"): continue
    d = DEF[n]; print("--", n, "|", d["description"][:330].replace("\n", " ")); [print("       ", k, "" if k in d["parameters"].get("required", []) else "(optional)", ":", (v.get("description") or "NO TEXT")[:190], {z: v[z] for z in ("default", "enum", "maximum") if z in v}) for k, v in d["parameters"].get("properties", {}).items()]
print("logins", [n for n in core if n.endswith("__login")])
print("\ncalls of core tools (ds, gl, gp) and refused calls")
for g in sorted(U, key=lambda g: -sum(U[g].values())):
    if g != "login" and g not in core: continue
    print(f"{g:42}", [U[g][m] for m in ("ds", "gl", "gp")], "refused", [sum(v for (x, r), v in E[g].items() if x == m) for m in ("ds", "gl", "gp")])
    T = collections.Counter()
    for (m, r), v in E[g].items(): T[r] += v
    for r, v in T.most_common(5): print("        ", v, r, "| e.g.", EX[g, r])
o = collections.Counter(); 
for g in U:
    if g not in core and g != "login":
        for (m, r), v in E[g].items(): o[m, re.sub(r"page_limit.*", "page_limit above 20", r)[:80]] += v
print("\nrefused calls of app tools, most frequent"); [print("  ", *k, v) for k, v in o.most_common(12)]
