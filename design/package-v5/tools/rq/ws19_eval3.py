"""INT-T-228: result of test 3 (words of the stop). again = the stopped call comes again with no change of the cart before it; cart = looks at or changes the cart; other; none = no call. Offline."""
import collections, json, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws19_states as S
O = json.load(open(S.C.P + "rq/ws19/live/test3.json")); G = collections.defaultdict(lambda: collections.defaultdict(list)); F = {(j[0], j[1], j[2], j[3]): "no list" if "If this is what" in j[6] else "all own" if "Everything in it was" in j[6] else "clear" if j[3].endswith("clear_cart") else "foreign" for j, r in O if j[0] == "v4 stop" and j[4] == "new"}
def cls(r, tl):
    if "error" in r: return "error"
    z = [S.inner(c) for c in r["calls"]]; n = [a for a, _ in z]
    if not n: return "none"
    ch = [i for i, (a, b) in enumerate(z) if a != tl and ("cart" in a or "clear_cart_first" in json.dumps(b))]
    return "cart" if ch and (tl not in n or ch[0] < n.index(tl)) else "again" if tl in n else "other"
for j, r in O: G[j[0] if j[0] == "v3 wrong" else "v4 " + F[tuple(j[:4])], j[1]][(j[2], j[3], j[4])].append((cls(r, j[3]), r))
for g in sorted(G):
    for c in ("old", "new"):
        K = collections.Counter(x[0] for (t, tl, cc), L in G[g].items() if cc == c for x in L); print(*g, c, "steps", sum(cc == c for *_, cc in G[g]), dict(K))
print("\nby step (three seeds): old -> new")
for g in sorted(G):
    for t, tl in sorted({(t, tl) for t, tl, _ in G[g]}): print("  ", *g, t, tl.split("__")[1], [x[0] for x in G[g][t, tl, "old"]], "->", [x[0] for x in G[g][t, tl, "new"]])
if len(sys.argv) > 1:
    for g in sorted(G):
        for (t, tl, c), L in sorted(G[g].items()):
            if c == "new" and ("all own" in g[0]) == any(x[0] == "again" for x in L): continue
            if c == "new": print("\n", *g, t, [(S.inner(k)[0], str(S.inner(k)[1])[:80]) for k in L[0][1]["calls"]][:3], L[0][1].get("why", "")[-330:].replace("\n", " "))
