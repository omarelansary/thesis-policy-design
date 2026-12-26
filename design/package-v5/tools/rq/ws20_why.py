"""WS20, offline: where does version 5's bill differ from version 3's, and how far does version 3 differ from itself on the same tasks (older stored runs)? Nothing carried over from earlier runs (compare_check.py). Intervals: 4,000 resamples of whole kinds, seed 20."""
import collections, glob, json, math, random, statistics as st, sys, multiprocessing as mp
R = "/home/omar/Documents/thesis-policy-design/design/package-v5/"; sys.path.insert(0, R + "tools/rq"); import compare_check as K
def one(d):
    T = collections.defaultdict(list)
    for l in open(d + "/trace/calls.jsonl"):
        try: r = json.loads(l)
        except ValueError: continue
        if r.get("status") == "ok": T[r["task"]].append((r.get("prompt") or 0, r.get("cached") or 0, r.get("completion") or 0, r.get("n_tools") or 0))
    out = {}
    for t, q in T.items():
        c = collections.Counter(requests=len(q))
        for i, (p, k, o, n) in enumerate(q):
            e = 0 if i == 0 or n == 0 or q[i-1][3] == 0 else max(k, min(p, q[i-1][0])) if i >= 2 else k
            c["start" if i == 0 or n == 0 or q[i-1][3] == 0 else "new"] += p - e; c["reread"] += .08 * e; c["output"] += 4 * o
        c["bill"] = c["start"] + c["new"] + c["reread"] + c["output"]; out[t] = c
    try: S = {t: bool(e["success"]) for t, e in json.load(open(d + "/evaluation.json"))["individual"].items()}
    except OSError: S = {}
    return d, out, S
def arm(pat):
    B, S = {}, {}
    ds = [d for d in sorted(glob.glob(K.L + pat)) if glob.glob(d + "/trace/calls.jsonl")]
    with mp.get_context("fork").Pool(3) as p:
        for d, o, s in p.map(one, ds, chunksize=4): B.update(o); S.update(s)
    return B, S
def cmp(name, A, B, T):
    (a, sa), (b, sb) = A, B; T = sorted(t for t in T if t in a and t in b); kinds = collections.defaultdict(list)
    for t in T: kinds[t.split("_")[0]].append(t)
    ks = sorted(kinds); r = random.Random(20); D = [[t for k in r.choices(ks, k=len(ks)) for t in kinds[k]] for _ in range(4000)]
    f = lambda ts: sum(b[t]["bill"] for t in ts) / sum(a[t]["bill"] for t in ts) - 1
    v = sorted(map(f, D)); A0 = sum(a[t]["bill"] for t in T); lr = sorted(math.log(b[t]["bill"] / a[t]["bill"]) for t in T); h = sorted(map(lambda ts: st.mean(math.log(b[t]["bill"] / a[t]["bill"]) for t in ts), D))
    x = dict(tasks=len(T), solved=[sum(sa.get(t, 0) for t in T), sum(sb.get(t, 0) for t in T)], total=[round(100 * z, 1) for z in (f(T), v[100], v[3899])], typical=[round(100 * (math.exp(z) - 1), 1) for z in (st.mean(lr), h[100], h[3899])],
        dearer=sum(z > 0 for z in lr), points={k: round(100 * sum(b[t][k] - a[t][k] for t in T) / A0, 1) for k in ("start", "new", "reread", "output")}, requests=[sum(z[t]["requests"] for t in T) for z in (a, b)], top3=[(t, round(100 * (b[t]["bill"] - a[t]["bill"]) / A0, 1)) for t in sorted(T, key=lambda t: -abs(b[t]["bill"] - a[t]["bill"]))[:4]])
    print(name, json.dumps(x)); return x
if __name__ == "__main__":
    out = {}
    for m in ("ds", "gl", "gp"):
        v3, v5 = arm(f"runs-ws20/sc{m}-m20*-m3_rabk-*"), arm(f"runs-ws20/sc{m}-m20*-m5_rabk-*"); T = set(v3[0]); print()
        out[m + " v5/v3"] = cmp(m + " v5 against v3    ", v3, v5, T)
        old = {}, {}
        for ws in ("ws14", "ws15"):
            o = arm(f"runs-{ws}/sc{m}-*m3_rabk-*"); old[0].update(o[0]); old[1].update(o[1])
        if old[0]: out[m + " v3/v3 old"] = cmp(m + " v3 against itself", old, v3, T); out[m + " v5/v3 old"] = cmp(m + " v5 against old v3", old, v5, T)
        a, b = arm(f"runs-ws18/sc{m}-*m3_rabk-*"), arm(f"runs-ws18/sc{m}-*m4_rabk-*")
        if a[0] and b[0]: out[m + " v4/v3 ws18"] = cmp(m + " v4 against v3 WS18", a, b, set(a[0]))
    json.dump(out, open(R + "inputs/rq/ws20/why.json", "w"), indent=1)
