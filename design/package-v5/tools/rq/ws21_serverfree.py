"""Does the server's cache decide our comparisons? Offline. The same stored runs are billed in four ways: measured; server-free (only token counts: every request counts the text of the request before it as cached, a task's first request as new); no cache at all; and server-free with the start text cached.
Server-free needs that each request begins with the whole request before it; checked on the stored messages and tool lists. Intervals: 4,000 resamples of whole kinds, seed 20. Writes inputs/rq/ws21/serverfree.json."""
import collections, glob, json, random, multiprocessing as mp
R = "/home/omar/Documents/thesis-policy-design/design/package-v5/"; L = R + "inputs/pilot/local/"
def one(d):
    T = collections.defaultdict(list)
    for l in open(d + "/trace/calls.jsonl"):
        try: r = json.loads(l)
        except ValueError: continue
        if r.get("status") == "ok": T[r["task"]].append((r.get("prompt") or 0, r.get("cached") or 0, r.get("completion") or 0, r.get("n_tools") or 0))
    out = {}
    for t, q in T.items():
        b = [0] * 4
        for i, (p, c, o, n) in enumerate(q):
            first = i == 0 or n == 0 or q[i-1][3] == 0; e = 0 if first else min(p, q[i-1][0])
            for j, k in enumerate((c, e, 0, p if first else e)): b[j] += p - k + .08 * k + 4 * o
        out[t] = b
    return out
def prefix(f):
    q = [json.loads(l) for l in open(f)]; q = [r["input"] for r in q if r.get("output") and r["input"].get("tools")]; bad = 0
    for r in q: r["messages"] = [{k: v for k, v in x.items() if k != "cache_control"} for x in r["messages"]]      # a marker that moves to the last message, not text
    for a, b in zip(q, q[1:]): bad += a["tools"] != b["tools"] or b["messages"][:len(a["messages"])] != a["messages"]
    return len(q) - 1, bad
def arm(p):
    B = {}
    with mp.get_context("fork").Pool(3) as P: [B.update(o) for o in P.map(one, [d for d in sorted(glob.glob(L + p)) if glob.glob(d + "/trace/calls.jsonl")], chunksize=4)]
    return B
if __name__ == "__main__":
    out = {}
    for m in ("ds", "gl", "gp"):
        for name, A, B in (("v5 against v3, WS20", f"runs-ws20/sc{m}-m20*-m3_rabk-*", f"runs-ws20/sc{m}-m20*-m5_rabk-*"), ("v3 against default, WS14 same days", f"runs-ws14/sc{m}-*-a1-*", f"runs-ws14/sc{m}-*m3_rabk-*")):
            a, b = arm(A), arm(B); T = sorted(set(a) & set(b)); K = collections.defaultdict(list); [K[t.split("_")[0]].append(t) for t in T]; ks = sorted(K); r = random.Random(20); D = [[t for k in r.choices(ks, k=len(ks)) for t in K[k]] for _ in range(4000)]; x = {}
            for j, w in enumerate(("measured", "server-free", "no cache at all", "server-free, start text cached")):
                g = lambda ts: 100 * (sum(b[t][j] for t in ts) / sum(a[t][j] for t in ts) - 1); s = sorted(map(g, D)); x[w] = [round(v, 1) for v in (g(T), s[100], s[3899])]
            F = [f for p in (A, B) for f in sorted(glob.glob(f"{L}{p}/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"))][::4]
            with mp.get_context("fork").Pool(3) as P: z = P.map(prefix, F, chunksize=8)
            x["tasks"] = len(T); x["requests checked, not an extension of the one before"] = [sum(v[0] for v in z), sum(v[1] for v in z)]; out[f"{m} {name}"] = x; print(m, name, json.dumps(x))
    json.dump(out, open(R + "inputs/rq/ws21/serverfree.json", "w"), indent=1)
