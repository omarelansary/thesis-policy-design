"""INT-T-227: how much could one call for many equal changes serve? Stored runs of version 3, 279 tasks per model. A group = 5 or more SUCCESSFUL calls of one changing tool in a run. Offline.
 steps to save = steps that hold nothing but calls of the group, minus one per group (upper bound: all items must be known before the first change)
 bill to save  = for these steps: 0.08 x text sent again + 4 x (output beyond 40 tokens, the arguments that must be written anyway); derived"""
import collections, json, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
READ = lambda n: any(x in n for x in ("__show_", "search", "__login", "__gather", "get_current", "_exists", "complete_task"))
T = collections.defaultdict(collections.Counter); TOOL = collections.defaultdict(collections.Counter); VAR = collections.Counter(); LEN = collections.defaultdict(list); BY = collections.defaultdict(set); OUT = collections.defaultdict(list)
def obj(a):
    if isinstance(a, dict): return a
    try: a = json.loads(a)
    except (TypeError, ValueError): return {}
    return a if isinstance(a, dict) else {}
for l in open(C.P + "rq/ws16/live/steps.jsonl"):
    r = json.loads(l)
    if r["arm"] != "v3": continue
    m = r["m"]; c = T[m]; c["runs"] += 1; g = collections.defaultdict(list); st = collections.defaultdict(list); bad = collections.Counter()
    for i, n, a, _, b in C.calls(r):
        o = obj(a); n = str(o.get("name")) if n == "tools__call" and o.get("name") else n; o = obj(o.get("arguments")) if "arguments" in o else o; st[i].append((n, b))
        if not READ(n):
            if b: bad[n] += 1
            else: g[n].append((i, o))
    B = [.08 * (s.get("usage") or {}).get("prompt_tokens", 0) + 4 * (s.get("usage") or {}).get("completion_tokens", 0) for s in r["steps"]]; c["all"] += sum(B)
    big = {n: z for n, z in g.items() if len(z) >= 5}; lim = len(r["steps"]) >= 48
    if not big: continue
    c["runs with a group"] += 1; c["of these solved"] += bool(r["ok"]); c["of these at the limit"] += lim; c["steps of these runs"] += len(r["steps"]); BY[m].add(r["t"].split("_")[0]); off = min(st)
    for n, z in big.items():
        only = sorted(i for i in st if all(x[0] == n for x in st[i]) and any(not x[1] for x in st[i])); c["steps to save"] += max(0, len(only) - 1); c["groups"] += 1; c["changes in groups"] += len(z); c["refused calls of the same tools"] += bad[n]; TOOL[m][n] += 1; LEN[m].append(len(z))
        for i in only[1:]:
            k = min(i - off, len(B) - 1); u = r["steps"][k].get("usage") or {}; c["save"] += .08 * u.get("prompt_tokens", 0) + 4 * max(0, u.get("completion_tokens", 0) - 40)
        VAR[sum(len({json.dumps(a.get(k), default=str) for _, a in z}) > 1 for k in {k for _, a in z for k in a})] += 1
    if lim and not r["ok"]: OUT[m].append(r["t"])
for m in ("ds", "gl", "gp"):
    t = T[m]; print(m, {k: v for k, v in t.items() if k not in ("all", "save")}, "kinds", len(BY[m]), "| changes per group median, most", sorted(LEN[m])[len(LEN[m]) // 2], max(LEN[m]), f"| bill to save {t['save'] / t['all']:.1%} (text sent again and output only)"); print("    failed at the limit with a group:", len(OUT[m]), sorted(OUT[m])); print("   ", TOOL[m].most_common(8))
print("arguments that differ between the calls of a group: number of groups", sorted(VAR.items()))
