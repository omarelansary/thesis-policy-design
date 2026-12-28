#!/usr/bin/env python3
"""WS21, two more questions of the writing agent, offline, after the results. Writes inputs/rq/ws21/slots.json.
1. Without Recall: the final comparison on the tasks whose start list did NOT come from an earlier task (version 5's own log), and on the others.
2. Side effects: failed tasks that break a check which an agent doing nothing would have passed (the grader's label no_op_pass), by arm: the run did something it should not have done. Intervals: 4,000 resamples of whole kinds, seed 20."""
import collections, glob, json, multiprocessing as mp, random, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws21_serverfree as Q
R, L = Q.R, Q.L; W = R + "inputs/rq/ws21/"; K = json.load(open(W + "counted.json"))["counted"]; ARMS = {"default": "a1", "v3": "m3_rabk", "v5": "m5_rabk"}


def model(m):
    B, S, F, H = {}, {}, {}, {}
    for n, a in ARMS.items():
        B[n] = {}; [B[n].update(Q.one(d)) for d in sorted(glob.glob(f"{L}runs-ws21-counted/sc{m}-f1-{a}-p1-*"))]; S[n], F[n] = {}, {}; E = {}
        for t in B[n]:
            b = K[f"{m} {a} {t}"]; d = f"{L}runs-ws21/{b}"
            if b not in E: E[b] = json.load(open(d + "/evaluation.json"))["individual"]
            S[n][t] = bool(E[b][t]["success"]); F[n][t] = [(x["requirement"], x.get("label")) for x in E[b][t]["failures"]]
            if n == "v5":
                for l in open(d + "/trace/policy.jsonl"):
                    if '"kind": "memory"' in l: x = json.loads(l); H[x["task"]] = bool(x["hit"])
    T = sorted(B["default"]); o = {}
    def ci(u0, f):
        k = collections.defaultdict(list); [k[t.split("_")[0]].append(t) for t in u0]; ks = sorted(k); r = random.Random(20); v = sorted(f([t for q in r.choices(ks, k=len(ks)) for t in k[q]]) for _ in range(4000)); return [round(x, 1) for x in (f(u0), v[100], v[3899])]
    for w, U in (("list from the predictor (no Recall)", [t for t in T if not H[t]]), ("list from an earlier task (Recall)", [t for t in T if H[t]])):
        for a, b in (("v5", "default"), ("v5", "v3")): o[f"{w}: {a} against {b}"] = {"tasks": len(U), "bill %": ci(U, lambda u: 100 * (sum(B[a][t][1] for t in u) / sum(B[b][t][1] for t in u) - 1)), "solved": [sum(S[b][t] for t in U), sum(S[a][t] for t in U)], "difference in solved": ci(U, lambda u: sum(S[a][t] - S[b][t] for t in u))}
    for n in ARMS:
        harm = lambda t: any(l == "no_op_pass" for _, l in F[n][t]); bad = [t for t in T if not S[n][t]]
        o["failures of " + n] = {"failed": len(bad), "with a side effect": sum(map(harm, bad)), "labels seen": collections.Counter(l for t in bad for _, l in F[n][t])}
    for a, b in (("v5", "default"), ("v5", "v3")):
        h = {n: {t for t in T if not S[n][t] and any(l == "no_op_pass" for _, l in F[n][t])} for n in (a, b)}; o[f"tasks with a side effect: {a} minus {b}"] = ci(T, lambda u: sum((t in h[a]) - (t in h[b]) for t in u))
    return m, o


if __name__ == "__main__":
    with mp.get_context("fork").Pool(3) as P: out = dict(P.imap_unordered(model, ("ds", "gl", "gp")))
    json.dump(out, open(W + "slots.json", "w"), indent=1)
    for m in ("ds", "gl", "gp"): print("==", m); [print("  ", k, json.dumps(v)) for k, v in out[m].items()]
