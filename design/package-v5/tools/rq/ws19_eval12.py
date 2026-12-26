"""INT-T-228: results of tests 1 (server setting) and 2 (texts of search and call). Offline.
 right     a returned change that the stored run also made later (same tool, all shared arguments equal)
 invented  a call with an id value that appears nowhere in the request"""
import collections, json, os, pickle, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws19_states as S
D = S.C.P + "rq/ws19/live/"; P = "/home/omar/Documents/thesis-policy-design/.claude/worktrees/_work-tmp/ws19-states.pkl"; s = pickle.load(open(P, "rb")); X = {(g, m, t): (x, a, i) for g in ("equal", "plain") for m, t, x, a, i in s[g]}
def same(b, L): return any((k := set(b) & set(q)) and all(str(b[z]) == str(q[z]) for z in k) for q in L)
if os.path.exists(D + "test1.json"):
    O = json.load(open(D + "test1.json")); T = collections.defaultdict(collections.Counter); N = collections.defaultdict(list); first = {}; E = []
    for (g, m, t, c), r in O:
        x, a, i = X[g, m, t]; k = T[g, m, c]; k["requests"] += 1
        if "error" in r: k["errors"] += 1; continue
        z = [S.inner(q) for q in r["calls"]]; N[g, m, c].append(len(z)); k["no call"] += not z; k["2 or more"] += len(z) > 1; k["calls"] += len(z); k["output tokens"] += r["out"] or 0; k["cut off"] += r["finish"] == "length"; k["with reasoning"] += bool(r["why"])
        txt = json.dumps(x["messages"]); inv = [(n, b) for n, b in z if any(q.endswith("_id") and str(v) not in txt for q, v in b.items())]; k["requests with an invented id"] += bool(inv); k["same call twice"] += len({json.dumps(q, sort_keys=True) for q in z}) < len(z); first[g, m, t, c] = z[0] if z else None
        if inv and c == "required": E.append((g, m, t, len(z), inv[0]))
        if g == "equal": ch = [(n, b) for n, b in z if n == i["tool"]]; k["changes of the group"] += len(ch); k["right"] += sum(same(b, i["later"]) for _, b in ch); k["2 or more changes"] += len(ch) > 1; k["other changing tools"] += sum(not S.READ(n) and n != i["tool"] for n, _ in z)
    for q in sorted(T): v = sorted(N[q]); print(*q, dict(T[q]), "| calls median, most", v[len(v) // 2] if v else None, v[-1] if v else None)
    for g, m in sorted({q[:2] for q in T}): z = [first[g, m, t, "auto"] == first.get((g, m, t, "required")) for a, b, t, c in first if (a, b, c) == (g, m, "auto")]; print("first call equal in both settings", g, m, sum(z), "of", len(z))
    print("invented, examples", E[:8])
if os.path.exists(D + "test2.json"):
    O = json.load(open(D + "test2.json")); T = collections.defaultdict(collections.Counter); Rn = collections.defaultdict(set); al = collections.defaultdict(set)
    for (g, m, t, c, last, n), r in O:
        k = T[g + (" last step" if last else " earlier step" if g == "giveup" else ""), m, c]; k["requests"] += 1
        if "error" in r: k["errors"] += 1; continue
        z = [q["function"]["name"] for q in r["calls"]]; k["searches"] += "tools__search" in z; k["ends the run"] += any("complete_task" in q for q in z); k["no call"] += not z; al[g, m, c].add(t)
        if "tools__search" in z: Rn[g, m, c].add(t)
    for q in sorted(T): print(*q, dict(T[q]), f"search {T[q]['searches'] / max(1, T[q]['requests'] - T[q]['errors']):.0%}")
    for q in sorted(al): print("tasks with a search at any of the steps", *q, len(Rn[q]), "of", len(al[q]))
if os.path.exists(D + "test2-stop.json"):
    K = collections.defaultdict(collections.Counter)
    for (g, m, t, n), r in json.load(open(D + "test2-stop.json")): z = [q["function"]["name"] for q in r["calls"]]; K[m, t]["error" if "error" in r else "searches again" if "tools__search" in z else "ends" if any("complete" in q for q in z) else "goes on" if z else "no call"] += 1
    for q in sorted(K): print("after the search stop", *q, dict(K[q]))
