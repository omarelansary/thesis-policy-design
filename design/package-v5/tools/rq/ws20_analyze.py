"""WS20: version 5 against version 3 on the same 60 tasks, offline. Writes inputs/rq/ws20/summary.json.
Bills: even cache; and even cache with nothing carried over from other tasks or earlier runs (compare_check.py, WD-232). Intervals: 4,000 resamples of whole kinds, seed 20."""
import collections, glob, json, random, statistics as st, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import compare_check as K
W = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws20/"; KIND = json.load(open(W + "plans/chosen.json"))["kinds"]; out = {}
for m in ("ds", "gl", "gp"):
    D = {}
    for a in ("m3", "m5"):
        B, S = {}, {}
        for d in sorted(glob.glob(f"{K.L}runs-ws20/sc{m}-m20*-{a}_rabk-*")):
            B.update(K.one(d)[4])
            try: S.update({t: bool(e["success"]) for t, e in json.load(open(d + "/evaluation.json"))["individual"].items()})
            except OSError: pass
        D[a] = B, S
    (B3, S3), (B5, S5) = D["m3"], D["m5"]; T = sorted(B3); assert T == sorted(B5) == sorted(S3) == sorted(S5) and len(T) == 60
    ks = sorted({t.split("_")[0] for t in T}); R = random.Random(20); draws = [[f"{k}_{i}" for k in R.choices(ks, k=len(ks)) for i in (1, 2, 3)] for _ in range(4000)]
    def ci(f): v = sorted(map(f, draws)); return [f(T), v[100], v[3899]]
    r = lambda j: lambda ts: sum(B5[t][j] for t in ts) / sum(B3[t][j] for t in ts) - 1
    dear = sorted(T, key=lambda t: B5[t][4] - B3[t][4]); g = collections.defaultdict(lambda: [0, 0, 0])
    for t in T: x = g[KIND[t.split("_")[0]]]; x[0] += 1; x[1] += S3[t]; x[2] += S5[t]
    o = out[m] = {"solved v3": sum(S3.values()), "solved v5": sum(S5.values()), "solved difference": ci(lambda ts: sum(S5[t] - S3[t] for t in ts)), "bill measured": ci(r(0)), "bill even cache": ci(r(1)), "bill nothing carried over": ci(r(4)), "nothing carried over, without the dearest task": r(4)(dear[:-1]), "median task, nothing carried over": st.median(B5[t][4] / B3[t][4] - 1 for t in T), "won": [t for t in T if S5[t] and not S3[t]], "lost": [t for t in T if S3[t] and not S5[t]], "dearest five": dear[::-1][:5], "groups: tasks, v3, v5": g}
    print(m, json.dumps(o, default=lambda x: x)[:1500], "\n")
json.dump(out, open(W + "summary.json", "w"), indent=1)
