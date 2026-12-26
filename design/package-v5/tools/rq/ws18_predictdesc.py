"""INT-T-224: what can a better description of search and call, plus the clock in the core, bring? From stored runs, gpt-oss first. Offline.
 1 runs of version 3 with a needed tool never reached: how often do OTHER stored runs of the same task and model (default, v0, versions 1 to 3) that reached every needed tool solve it = value of a rescued run
 2 after a search by gpt-oss: how often is the missing tool then reached"""
import collections, json, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
N = {t: s for t, (s, n) in C.need().items()}; A = collections.defaultdict(list)
for l in open(C.P + "rq/ws16/live/steps.jsonl"):
    r = json.loads(l)
    if r["dec"] is None or r["t"] not in N: continue
    cs = list(C.calls(r)); used = {C.opened(n, a) for _, n, a, _, b in cs if not b}; A[r["m"], r["t"]].append((r["arm"], bool(r["ok"]), N[r["t"]] - used, N[r["t"]] - set(r["dec"]), any(n == "tools__search" for _, n, *_ in cs)))
for m in ("ds", "gl", "gp"):
    T = [t for (x, t) in A if x == m]; bad = [t for t in T for z in A[m, t] if z[0] == "v3" and z[2] - (N[t] - z[3])]
    V = [sum(z[1] for z in A[m, t] if not z[2]) / len([z for z in A[m, t] if not z[2]]) for t in bad if any(not z[2] for z in A[m, t])]
    print(m, "runs of version 3 with a tool outside the list never reached:", len(bad), "| with another run of the same model that reached all:", len(V), "| solved there on average", f"{sum(V) / max(1, len(V)):.0%}")
    for lab, s in (("searched at least once", True), ("never searched", False)):
        Z = [(len(z[3]), len(z[3] & z[2])) for t in T for z in A[m, t] if z[0] == "v3" and z[3] and z[4] == s]; print("     tasks with an incomplete list,", lab, len(Z), "| missing tools", sum(a for a, _ in Z), "reached", sum(a - b for a, b in Z), "| runs that reached all", sum(b == 0 for _, b in Z))
