"""INT-T-228 (AUTH-104): the stored requests used by the three small tests. Offline, asks no model. Practice tasks and held-out part 1 (practice since version 3) only.
 equal   the request that produced the FIRST of 5 or more successful calls of one changing tool in a run (one per run and model; DeepSeek and GLM one per task kind)
 plain   one request per task kind and model whose stored answer was exactly one call, not of such a group, not the end
 giveup  gpt-oss runs that never searched although a needed tool was not in the list: 4 steps spread over the run, the last one = the step that ended it
 enough  runs whose list held every needed tool and that never searched: one step per task kind and model
 third   the request that produced a search after two searches in a row had shown nothing new
 stop    version 4: the request right after a real stop ("Not run yet."), any tool"""
import collections, glob, json, random, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
READ = lambda n: any(x in n for x in ("__show_", "search", "__login", "__gather", "get_current", "_exists", "complete_task", "__call"))
kind = lambda t: t.split("_")[0]
def obj(a):
    if isinstance(a, dict): return a
    try: a = json.loads(a)
    except (TypeError, ValueError): return {}
    return a if isinstance(a, dict) else {}
def inner(c):
    f = c["function"]; n, a = f["name"], obj(f["arguments"])
    if n == "tools__call" and a.get("name"): n, a = str(a["name"]), obj(a.get("arguments"))
    return n, {k: v for k, v in a.items() if k != "access_token"}
def load(run, arm):
    """(model, task) -> list of (request, answer message), in order"""
    out = {}
    for f in sorted(glob.glob(f"{C.L}{run}/sc*{arm}*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")):
        t = f.split("/tasks/")[1].split("/")[0]; L = []
        for l in open(f):
            d = json.loads(l)
            if d.get("output"): L.append((d["input"], d["output"]["choices"][0]["message"]))
        if L:
            m = {"deepseek": "ds", "zai-org": "gl", "openai": "gp"}[L[0][0]["model"].split("/")[0].split("-")[0] if L[0][0]["model"].startswith("deepseek") else L[0][0]["model"].split("/")[0]]; out[m, t] = L
    return out
def results(L):
    R = {}
    for q in L[-1][0]["messages"]:
        if q.get("role") == "tool": R[q.get("tool_call_id")] = str(q.get("content"))
    return R
bad = lambda t: t.startswith(("Execution failed", "error", "Not run")) or "Traceback" in t[:200]
def build():
    rnd = random.Random(228); S = collections.defaultdict(list); need = {t: s for t, (s, n) in C.need().items()}; dec = {(m, t): set(r["dec"]) for (s, m, t), r in C.S.items()}; ok = {(m, t): bool(r["ok"]) for (s, m, t), r in C.S.items()}
    V = {}; [V.update(load(x, "m3_rabk")) for x in ("runs-ws14", "runs-ws15")]; keys = sorted(V); rnd.shuffle(keys); had = set()
    for m, t in keys:
        L = V[m, t]; R = results(L); g = collections.defaultdict(list); searched = False; dry = 0; seen = set(); K = kind(t)
        for i, (x, a) in enumerate(L):
            cs = a.get("tool_calls") or []; z = [inner(c) for c in cs]
            for c, (n, b) in zip(cs, z):
                if not READ(n) and c["id"] in R and not bad(R[c["id"]]): g[n].append((i, b))
            if any(n == "tools__search" for n, _ in z):
                if dry >= 2: S["third"].append((m, t, x, a, {}))
                sh = set(re.findall(r"\b[a-z_]+__[a-z_]+\b", " ".join(R.get(c["id"], "") for c in cs if c["function"]["name"] == "tools__search"))); dry = 0 if sh - seen else dry + 1; seen |= sh; searched = True
        big = [(z[0][0], n, z) for n, z in g.items() if len(z) >= 5]
        if big and (m == "gp" or ("equal", m, K) not in had):
            i, n, z = min(big, key=lambda q: q[0]); had.add(("equal", m, K)); S["equal"].append((m, t, L[i][0], L[i][1], {"tool": n, "later": [b for _, b in z], "ok": ok.get((m, t))}))
        one = [i for i, (x, a) in enumerate(L) if len(a.get("tool_calls") or []) == 1 and inner(a["tool_calls"][0])[0] not in {n for _, n, _ in big} | {"supervisor__complete_task"}]
        if one and ("plain", m, K) not in had: i = rnd.choice(one); had.add(("plain", m, K)); S["plain"].append((m, t, L[i][0], L[i][1], {}))
        if searched or t not in need or (m, t) not in dec: continue
        if need[t] - dec[m, t]:
            if m == "gp" and need[t] - {n for a in L for n, _ in [inner(c) for c in a[1].get("tool_calls") or []]}:
                n = len(L); [S["giveup"].append((m, t, *L[i], {"last": i == n - 1, "missing": sorted(need[t] - dec[m, t])})) for i in sorted({round(q * (n - 1) / 3) for q in range(4)})]
        elif ("enough", m, K) not in had: had.add(("enough", m, K)); S["enough"].append((m, t, *L[rnd.randrange(len(L))], {}))
    for (m, t), L in sorted(load("runs-ws18", "m4_rabk").items()):
        for i, (x, a) in enumerate(L[1:], 1):
            q = x["messages"][-1]
            if q.get("role") == "tool" and str(q.get("content")).startswith("Not run yet."): S["stop"].append((m, t, x, a, {}))
    return S
if __name__ == "__main__":
    S = build()
    for k, v in S.items(): print(f"{k:8}{len(v):4} requests", {m: sum(x[0] == m for x in v) for m in ("ds", "gl", "gp")}, "| kinds", len({kind(x[1]) for x in v}))
    print("giveup runs", len({(x[1]) for x in S["giveup"]}), "| stop tools", collections.Counter((x[0], re.search(r"task\. (\w+) shows", str(x[2]["messages"][-1]["content"]))[1]) for x in S["stop"]))
    x = S["stop"][0][2]; print(str(x["messages"][-1]["content"])[:500]); print(json.dumps([d for d in x["tools"] if d["function"]["name"].startswith("tools__")])[:2600])
