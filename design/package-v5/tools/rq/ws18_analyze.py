"""WS18: version 4 against version 3 on the same 60 tasks (protocol: Measured 1 to 4). Offline. ws18_analyze.py  -> prints tables, writes inputs/rq/ws18/live-result.json
Per run: solved, bill as measured and with an even cache, steps, and per problem whether the behaviour occurred. The same counting for both versions."""
import collections, glob, json, multiprocessing as mp, random, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws18_faults as W, compare_check as CC, ws17_census as C
Q = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws18/"; KIND = json.load(open(Q + "plans/chosen.json"))["kinds"]; NEED = {}
def one(f):
    last = None
    for l in open(f):
        if "Real Task Instruction" in l and '"tools"' in l:
            d = json.loads(l); last = d if d["input"].get("tools") and (d.get("output") or {}).get("choices") else last
    if not last: return None
    ms = last["input"]["messages"] + [last["output"]["choices"][0]["message"]]; i = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); d = f.split("/experiments/")[0]; tag = d.split("/")[-1]; t = f.split("/tasks/")[1].split("/")[0]
    names = {x["function"]["name"] for x in last["input"]["tools"]}; K = {}; ok = set(); steps = []; r = collections.Counter(); after = None; looked = ""; stopped = set(); done = False
    for q in ms[i:]:
        if q["role"] == "assistant":
            cs = [(c["id"], W.inner(c), c["function"]["name"], c["function"]["arguments"] or "") for c in q.get("tool_calls") or []]; steps.append(tuple((n, json.dumps(a, sort_keys=True)) for _, (n, a), _, _ in cs)); K.update({c[0]: c[1:] for c in cs})
            done = done or any(n == "supervisor__complete_task" for _, (n, _), _, _ in cs) and q is ms[-1]
            if not cs and "<function_result" in str(q.get("content")): r["fake text"] += 1
            if after is not None and cs:
                r["id refused"] += 1; r["id refused, then a listing or search call"] += any(re.search(r"__(show|search)_", n + a) for _, (n, _), o, a in cs); after = None
        elif q["role"] == "tool":
            (n, a), o, raw = K.get(q.get("tool_call_id"), (("?", {}), "?", "")); x = str(q.get("content")); bad = x.startswith(("Execution failed", "error", "Not run")) or "Traceback" in x[:200]; n2 = C.opened(n, raw) if n == "tools__gather" else n
            if not bad: ok.add(n2)
            if re.search(r"The given [a-z_ ]+ does not (exist|belong)|[Tt]he [a-z_ ]+ with id [^ ]+ does not exist", x) and bad: after = n
            if n in W.ST:
                rd = W.ST[n] if isinstance(W.ST[n], list) else [W.ST[n]]
                if x.startswith("Not run yet."): r["stop"] += 1; stopped.add(n); looked += " " + " ".join(rd)
                elif not bad: r["undoable run"] += 1; r["undoable run, never looked"] += not any(z in looked for z in rd)
            if n == "supervisor__complete_task" and not bad: done = True
            r["search"] += o == "tools__search"; r["refused repeat"] += x.startswith("Not run: you made exactly"); looked += " " + n + " " + raw
    best = run = 1
    for a, b in zip(steps, steps[1:]): run = run + 1 if a and a == b else 1; best = max(best, run)
    nd = NEED.get(t); miss = sorted(nd - ok) if nd else []
    try: g = json.load(open(d + "/evaluation.json"))["individual"][t]["success"]
    except Exception: g = None
    return dict(m=tag[2:4], arm=re.search(r"m\d_rabk", tag)[0], t=t, tag=tag, ok=g, steps=len(steps), loop=best >= 4, nosend=not done, missing=miss, missing_unlisted=[x for x in miss if x not in names], **{k: v for k, v in r.items() if v})
def boot(P, k):
    """95% interval of the ratio of sums, resampling kinds"""
    G = collections.defaultdict(list); [G[p[0].split("_")[0]].append(p) for p in P]; ks = sorted(G); R = random.Random(18); v = []
    for _ in range(4000):
        s = [p for x in R.choices(ks, k=len(ks)) for p in G[x]]; v.append(sum(p[1][k] for p in s) / sum(p[2][k] for p in s) - 1)
    v.sort(); return v[100], v[3899]
if __name__ == "__main__":
    NEED.update({t: s for t, (s, n) in C.need().items()})
    with mp.get_context("fork").Pool(3) as p: O = [o for o in p.map(one, sorted(glob.glob(f"{W.L}sc*-m18*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")), chunksize=8) if o and o["ok"] is not None]
    for r in CC.load(sorted({W.L + o["tag"] for o in O})):
        for o in O:
            if o["tag"] == r[0].split("/")[-1] and o["t"] in r[4]: o["bill"], o["even"] = r[4][o["t"]][:2]
    D = {}
    for o in O: assert (o["m"], o["arm"], o["t"]) not in D, o["tag"]; D[o["m"], o["arm"], o["t"]] = o
    json.dump(O, open(Q + "live-result.json", "w"), indent=0); F = ("missing", "loop", "undoable run, never looked", "id refused", "id refused, then a listing or search call", "stop", "nosend", "fake text", "search", "refused repeat")
    for m in ("ds", "gl", "gp"):
        for a in ("m4_rabk", "m3_rabk"):
            R = [o for o in O if o["m"] == m and o["arm"] == a]
            if R: print(m, a, "runs", len(R), "solved", sum(o["ok"] for o in R), "| mean bill", round(sum(o["bill"] for o in R) / len(R)), "even", round(sum(o["even"] for o in R) / len(R)), "steps", round(sum(o["steps"] for o in R) / len(R), 1), "| runs with:", {k: sum(bool(o.get(k)) for o in R) for k in F})
        T = sorted(t for (x, a, t) in D if x == m and a == "m4_rabk" and (m, "m3_rabk", t) in D)
        if not T: continue
        P = [(t, D[m, "m4_rabk", t], D[m, "m3_rabk", t]) for t in T]
        for k in ("bill", "even"): b = boot(P, k); print(f"   {m} {k}: version 4 against 3 on {len(P)} tasks {sum(p[1][k] for p in P) / sum(p[2][k] for p in P) - 1:+.1%} [{b[0]:+.1%}, {b[1]:+.1%}]")
        print("   won", [t for t, a, b in P if a["ok"] and not b["ok"]], "\n   lost", [t for t, a, b in P if b["ok"] and not a["ok"]], "\n   largest rises", [(t, round(a["even"] - b["even"])) for t, a, b in sorted(P, key=lambda p: p[2]["even"] - p[1]["even"])[:5]])
    G = collections.defaultdict(lambda: [0, 0]); [G[o["m"], KIND[o["t"].split("_")[0]][1], o["arm"]].__setitem__(slice(0, 2), [G[o["m"], KIND[o["t"].split("_")[0]][1], o["arm"]][0] + 1, G[o["m"], KIND[o["t"].split("_")[0]][1], o["arm"]][1] + o["ok"]]) for o in O]
    print("group: runs, solved"); [print("  ", *k, v) for k, v in sorted(G.items())]
