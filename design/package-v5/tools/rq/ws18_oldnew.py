"""WS18: is today's version 3 the same program as the stored one? Same 60 tasks, old runs (WS14, WS15) against WS18: start request compared word for word, then steps, errors, solved. Offline."""
import collections, glob, hashlib, json, re, sys, multiprocessing as mp
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws18_faults as W
B = W.L.split("runs-ws18")[0]; KN = set(json.load(open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws18/plans/chosen.json"))["kinds"])
def one(f):
    first = last = None; fin = collections.Counter(); emp = 0
    for l in open(f):
        d = json.loads(l); o = d.get("output") or {}
        if not d["input"].get("tools") or not o.get("choices"): continue
        first = first or d; last = d; c = o["choices"][0]; fin[c.get("finish_reason")] += 1; emp += not c["message"].get("tool_calls")
    if not first: return None
    i = first["input"]; ms = last["input"]["messages"]; k = max(k for k, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); T = [str(q["content"]) for q in ms[k:] if q["role"] == "tool"]; d = f.split("/experiments/")[0]; t = f.split("/tasks/")[1].split("/")[0]
    try: ok = json.load(open(d + "/evaluation.json"))["individual"][t]["success"]
    except Exception: return None
    h = lambda x: hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()[:8]; par = {k: v for k, v in i.items() if k not in ("messages", "tools")}
    return ("new" if "runs-ws18" in f else "old"), d.split("/")[-1][2:4], t, dict(ok=ok, steps=sum(fin.values()), nocall=emp, err=sum(x.startswith(("Execution failed", "error")) for x in T), tools=tuple(sorted(x["function"]["name"] for x in i["tools"])), th=h(i["tools"]), mh=h(i["messages"]), par=json.dumps(par, sort_keys=True)[:300], fin=dict(fin), first=[(c["function"]["name"]) for c in first["output"]["choices"][0]["message"].get("tool_calls") or []])
if __name__ == "__main__":
    F = [f for g in ("runs-ws14/sc*m3_rabk*", "runs-ws15/sc*m3_rabk*", "runs-ws18/sc*-m18*m3_rabk*") for f in glob.glob(f"{B}{g}/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl") if f.split("/tasks/")[1].split("_")[0] in KN]
    with mp.get_context("fork").Pool(3) as p: O = [o for o in p.map(one, F, chunksize=8) if o]
    D = {(a, m, t): r for a, m, t, r in O}
    for m in ("ds", "gl", "gp"):
        T = sorted(t for a, x, t in D if a == "new" and x == m and ("old", m, t) in D); g = lambda a, k: sum(D[a, m, t][k] for t in T) / len(T); same = [t for t in T if D["new", m, t]["mh"] == D["old", m, t]["mh"]]; tl = [t for t in T if D["new", m, t]["th"] == D["old", m, t]["th"]]
        print(m, len(T), "tasks | first messages identical", len(same), "| tool list and definitions identical", len(tl), "| parameters identical", sum(D["new", m, t]["par"] == D["old", m, t]["par"] for t in T))
        for k in ("ok", "steps", "err", "nocall"): print(f"    {k:7} old {g('old', k):6.2f}  new {g('new', k):6.2f}")
        print("    solved, tool list identical: old", sum(D["old", m, t]["ok"] for t in tl), "new", sum(D["new", m, t]["ok"] for t in tl), "| only old", sum(D["old", m, t]["ok"] and not D["new", m, t]["ok"] for t in T), "only new", sum(D["new", m, t]["ok"] and not D["old", m, t]["ok"] for t in T)); print("    finish old", dict(sum((collections.Counter(D["old", m, t]["fin"]) for t in T), collections.Counter())), "new", dict(sum((collections.Counter(D["new", m, t]["fin"]) for t in T), collections.Counter())))
        x = [t for t in T if t not in tl][:3]
        for t in x: print("    differs", t, "only old", sorted(set(D["old", m, t]["tools"]) - set(D["new", m, t]["tools"]))[:8], "only new", sorted(set(D["new", m, t]["tools"]) - set(D["old", m, t]["tools"]))[:8])
        if T: print("    parameters", D["new", m, T[0]]["par"], "\n               ", D["old", m, T[0]]["par"])
