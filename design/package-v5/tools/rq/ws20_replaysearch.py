"""WS20, INT-T-230: stored searches of versions 3 and 4 through version 5's search. Is every search for a tool of the own list answered with its name now, and how often is an own tool named otherwise? Offline."""
import collections, json, re, sys
B = "/home/omar/Documents/thesis-policy-design/design/package-v5/"; sys.path.insert(0, B + "tools/rq"); sys.path.insert(0, B + "tools/fixed_surface")
import ws19_states as S, policy_modules_v5 as M5, fixed_surface as FS
D = [d if "function" in d else {"type": "function", "function": d} for d in json.load(open(B + "inputs/rq/ws16/live/defs.json")).values()]; D = [d for d in D if not d["function"]["name"].startswith("tools__")]; fz = {d["function"]["name"]: json.dumps(d) for d in D}; rk = FS.BM25(D); T = collections.defaultdict(collections.Counter); EX = []
norm = lambda q: re.sub(r"[^a-z]+", "_", q.lower()).strip("_")
for run, arm in (("runs-ws18", "m3_rabk"), ("runs-ws18", "m4_rabk"), ("runs-ws15", "m3_rabk")):
    for (m, t), L in S.load(run, arm).items():
        own = {d["function"]["name"] for d in L[0][0]["tools"] if not d["function"]["name"].startswith("tools__")} & set(fz)
        for i, (x, a) in enumerate(L):
            for c in a.get("tool_calls") or []:
                if c["function"]["name"] != "tools__search": continue
                q = str(S.obj(c["function"]["arguments"]).get("query", "")); txt, h, mine = M5.search(q, set(fz) - own, own, rk.rank(q), fz, "tools__call"); k = T[m]; k["searches"] += 1; asked = {n for n in own if norm(q) in (norm(n), norm(n.split("__")[-1]))}
                k["asked for an own tool"] += bool(asked); k["of these named"] += bool(asked) and asked <= set(mine); k["own tool named otherwise"] += bool(mine) and not asked; k["no answer"] += txt is None
                if mine and not asked:
                    later = {S.inner(z)[0] for _, b in L[i + 1:] for z in b.get("tool_calls") or []} | {str(S.obj(z["function"]["arguments"]).get("name")) for _, b in L[i + 1:] for z in b.get("tool_calls") or []}; k["and used later by the run"] += bool(later & set(mine))
                    if len(EX) < 6: EX.append((m, q, mine))
for m in T: print(m, dict(T[m]))
print(*EX, sep="\n")
