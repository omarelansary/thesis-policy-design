"""INT-T-223: is a core tool missing? Which app tools are needed in many tasks (used in every solved run of the task, 2 or more runs), how often were they not in version 3's start list, and never reached? By app and tool; practice (138 tasks) and held-out part 1 (141) apart, so that a choice made on practice can be checked. Offline."""
import collections, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
N = {t: s for t, (s, n) in C.need().items()}; T = collections.defaultdict(set); K = collections.defaultdict(set); G = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0])); M = collections.defaultdict(collections.Counter)
for (src, m, t), r in C.S.items():
    if t not in N: continue
    T[src].add(t); used = {C.opened(n, a) for _, n, a, _, b in C.calls(r) if not b}; dec = set(r["dec"])
    for n in N[t]:
        K[src, n].add(t); z = G[src, n][m]
        if n not in dec: z[0] += 1; z[1] += n not in used; M[src, m][n] += n not in used
for src in ("practice", "held1"):
    print(src, len(T[src]), "tasks with a known need; most needed tools: tasks | not in the start list / never used, for DeepSeek, GLM, gpt-oss")
    for n in sorted({n for s, n in K if s == src}, key=lambda n: -len(K[src, n]))[:12]: print(f"   {n:44}{len(K[src, n]):4} tasks ({len(K[src, n]) / len(T[src]):.0%}), {len({t.split('_')[0] for t in K[src, n]})} kinds |", {m: tuple(G[src, n][m]) for m in ("ds", "gl", "gp")})
    print("   never reached, gpt-oss, by tool:", M[src, "gp"].most_common(8), "of", sum(M[src, "gp"].values()))
