#!/usr/bin/env python3
"""WS21, two checks made AFTER the results were seen (not in the protocol), offline. Writes inputs/rq/ws21/doubts.json.
1. Is the default agent of the final test the same as December's on the same tasks?  2. Is version 3's saving the same on part 1 (WS15, default from December) as on parts 2 and 3, billed the same way?  3. The comparison without the tasks in which the default ran into the step limit (chosen by the default's result, so it favours the default)."""
import collections, glob, json, os, random, statistics as st, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws21_serverfree as Q
L, W = Q.L, Q.R + "inputs/rq/"; P23 = set(json.load(open(W + "ws21/plans/heldout-parts23.json"))["tasks"]); P1 = set(json.load(open(W + "ws15/plans/heldout-part1.json"))["tasks"]); out = {}


def arm(pat, T):
    D = {}
    for d in sorted(glob.glob(L + pat)):
        if not all(os.path.exists(f"{d}/{f}") for f in ("stats.json", "evaluation.json", "trace/calls.jsonl")): continue
        Z = json.load(open(d + "/stats.json"))["tasks"]; E = json.load(open(d + "/evaluation.json"))["individual"]; B = Q.one(d); C = collections.Counter(json.loads(l)["task"] for l in open(d + "/trace/calls.jsonl"))
        for t, x in Z.items():
            if t in T and x.get("exception") != "Stop" and t in E and t in B: D[t] = (B[t][1], bool(E[t]["success"]), x["terminated"] == "step_cap", C[t])
    return D


def comp(a, b, keep=None):
    T = sorted(t for t in set(a) & set(b) if keep is None or t in keep); k = collections.defaultdict(list); [k[t.split("_")[0]].append(t) for t in T]; ks = sorted(k); r = random.Random(20); D = [[t for q in r.choices(ks, k=len(ks)) for t in k[q]] for _ in range(4000)]
    ci = lambda f: (lambda v: [round(x, 1) for x in (f(T), v[100], v[3899])])(sorted(map(f, D)))
    return {"tasks": len(T), "bill %": ci(lambda u: 100 * (sum(a[t][0] for t in u) / sum(b[t][0] for t in u) - 1)), "solved": [sum(b[t][1] for t in T), sum(a[t][1] for t in T)], "bill per task": [round(st.mean(b[t][0] for t in T) / 1e3, 1), round(st.mean(a[t][0] for t in T) / 1e3, 1)], "at the limit": [sum(b[t][2] for t in T), sum(a[t][2] for t in T)]}


w15 = sorted({d.split("/")[-2] for d in glob.glob(L + "runs-*15*/")}); print("WS15 folder:", w15)
for m in ("ds", "gl", "gp"):
    now = {n: arm(f"runs-ws21/sc{m}-f1-{a}-p1-*", P23) for n, a in (("default", "a1"), ("v3", "m3_rabk"), ("v5", "m5_rabk"))}; dec = arm(f"runs-rq-heldout/sc{m}-c1-a1-p1-c*", P23 | P1); v3p1 = arm(f"{w15[0]}/sc{m}-*m3_rabk-*", P1)
    lim = {t for t in now["default"] if not now["default"][t][2]}
    o = out[m] = {"default now against December, same tasks": comp(now["default"], dec), "part 1: version 3 against December's default": comp(v3p1, dec), "parts 2 and 3: version 3 against December's default": comp(now["v3"], dec), "parts 2 and 3: version 3 against the default beside it": comp(now["v3"], now["default"]),
        "only tasks where the default did not reach the step limit: version 5 against the default": comp(now["v5"], now["default"], lim), "same: version 3 against the default": comp(now["v3"], now["default"], lim)}
    print("==", m); [print("  ", k, v) for k, v in o.items()]
json.dump(out, open(W + "ws21/doubts.json", "w"), indent=1)
