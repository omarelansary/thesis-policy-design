#!/usr/bin/env python3
"""Does an expected-cost rule choose a better start list than the predictor's list alone? Offline, stored v0 runs (INT-T-198).
Rule: add tool j to the start list if P(j is used | the predicted list) x cost of finding it later > cost of carrying its definition. P comes from logs of completed runs of the DISCOVERY kinds only
(which tools agents used beside the predicted ones; no grader); judged on the CHECK kinds. Costs are measured on the discovery runs."""
import collections, glob, json, statistics as st
import v3_tool_stages as V, ws8_memory as M
sc = V.sc; R = [r for r in V.rows() if r["arm"] == "pol_nocon" and r["runs"] in ("runs-ws8", "runs-ws10")]; docs = {d["function"]["name"]: len(json.dumps(d["function"])) / 4 for d in V.W7.catalogue()}
Q = {}
for f in glob.glob(str(V.LOCAL / "runs-ws*/sc*-pol_nocon-*/queries.jsonl")):
    p = f.split("/")
    for x in map(json.loads, open(f)): Q[p[-3], p[-2], x["task"]] = x.get("searches") or []
C = collections.defaultdict(list)
for f in glob.glob(str(V.LOCAL / "runs-ws*/sc*-pol_nocon-*/trace/calls.jsonl")):
    p = f.split("/")
    for x in map(json.loads, open(f)):
        if x["status"] == "ok" and x["n_tools"]: C[p[-4], p[-3], x["task"]].append(x)
for m in ("ds", "gl", "gp"):
    S = [r for r in R if r["m"] == m]; D = [r for r in S if sc(r["t"]) in V.DISC]; K = [r for r in S if sc(r["t"]) not in V.DISC]; key = lambda r: (r["runs"], r["tag"], r["t"])
    b = lambda x: x["prompt"] - .92 * (x["cached"] or 0) + 4 * x["completion"]
    alone = [b(x) for r in D for x in C[key(r)] if x["tool_calls"] and set(x["tool_calls"]) == {"tools__search"}]; turns = st.mean(len(C[key(r)]) for r in D); size = st.mean(docs[t] for r in D for t in r["dec"] if t in docs)
    find = (st.mean(alone) if alone else 0) + 3 * size * (1 + .08 * turns / 2); carry = size * (1 + .08 * turns); thr = carry / find
    used = lambda r: {x for x in r["called"] if x in docs and not M.core(x)}
    tot = sum(sum(map(b, C[key(r)])) for r in S)
    print(f"{m}: ROOM LEFT, all requests that only search as share of the bill {sum(b(x) for r in S for x in C[key(r)] if x['tool_calls'] and set(x['tool_calls']) == {'tools__search'})/tot:.1%}; average bill {tot/len(S):.0f}, runs {len(S)}")
    pair, base = collections.Counter(), collections.Counter()
    for r in D:
        if r["end"] != "completed_called": continue
        for i in r["dec"]:
            base[i] += 1
            for j in used(r) - r["dec"]: pair[i, j] += 1
    P = collections.defaultdict(dict)
    for (i, j), n in pair.items(): P[i][j] = (n + .0) / (base[i] + 2)      # shrunk: two empty pseudo-runs
    def add(r, t): return {j for i in r["dec"] for j, p in P.get(i, {}).items() if p > t and j not in r["dec"]}
    print(f"\n{m}: request that only searches {st.mean(alone) if alone else 0:.0f}, definition {size:.0f} tokens, turns {turns:.1f} -> finding later {find:.0f}, carrying {carry:.0f}, threshold {thr:.2f} | searches per task {st.mean(len(Q.get(key(r), [])) for r in S):.2f}, tasks with one {sum(bool(Q.get(key(r))) for r in S)/len(S):.0%}")
    for nm, X in (("discovery (fitted here)", D), ("CHECK", K)):
        for t, lab in ((9, "predicted list"), (thr, "with the rule")):
            A = [(add(r, t), r) for r in X]; save = sum(len(a & (used(r) - r["dec"])) for a, r in A) / len(X); extra = sum(len(a) for a, _ in A) / len(X)
            print(f"   {nm:24} {lab:15} complete for the task {sum(r['need'] <= r['dec'] | a for a, r in A)/len(X):.2f} | tools added {extra:.1f}, of them used later {save:.2f} | expected bill change {extra*carry - save*find:+.0f} = {(extra*carry - save*find)/st.mean(sum(map(b, C[key(r)])) for r in X):+.1%}")
