#!/usr/bin/env python3
"""WS8, offline: why a wrong memory explodes on GLM, and what a repeat guard would do. No model request.  python3 -I tools/rq/ws8_loop_guard.py
Repeat = the main tool of a request is called at least K times in it, and the SAME tool was the main tool, at least K times, in the task's previous request too.
Fix priced (assumption, not a run): everything spent up to and including the request that triggers, plus the whole base run of that task (drop the memory, start again with the normal policy)."""
import collections, glob, json, os, pathlib
PK = pathlib.Path(__file__).resolve().parents[2]; R = PK / "inputs/pilot/local/runs-ws8"; OUT = {}
b = lambda r: r["prompt"] - .92 * (r["cached"] or 0) + 4 * r["completion"]


def load(m, arm):
    T = {}
    for d in sorted(glob.glob(str(R / f"sc{m}-m8t?-{arm}-p1-c*"))):
        if not (os.path.exists(d + "/stats.json") and os.path.exists(d + "/evaluation.json")): continue
        st = json.load(open(d + "/stats.json"))["tasks"]; ev = json.load(open(d + "/evaluation.json"))["individual"]; L = [json.loads(l) for l in open(d + "/trace/calls.jsonl")]
        for t, r in st.items():
            if r.get("exception") != "Stop" and t not in T and t in ev: T[t] = ([x for x in L if x["task"] == t and x["status"] == "ok"], bool(ev[t].get("success")), (r["seeds_needed"] / r["needed"]) if r.get("needed") else None)
    return T


def fire(L, K):
    prev = None
    for i, r in enumerate(L):
        c = collections.Counter(r["tool_calls"] or []).most_common(1); cur = c[0][0] if c and c[0][1] >= K else None
        if cur and cur == prev: return i
        prev = cur
    return None


for m, name in (("gl", "GLM"), ("ds", "DeepSeek"), ("gp", "gpt-oss")):
    base = load(m, "pol_nocon")
    for arm in ("pol_nocon", "pol_mtool", "pol_mproc", "pol_mwrong"):
        A = load(m, arm); T = [t for t in A if t in base]; tot = sum(b(r) for t in T for r in A[t][0]); bb = sum(b(r) for t in T for r in base[t][0])
        for K in (10, 20, 50):
            F = {t: fire(A[t][0], K) for t in T}; hit = [t for t in T if F[t] is not None]; after = sum(b(r) for t in hit for r in A[t][0][F[t] + 1:])
            fixed = sum(sum(b(r) for r in A[t][0][:F[t] + 1]) + sum(b(r) for r in base[t][0]) if F[t] is not None else sum(b(r) for r in A[t][0]) for t in T)
            cov = lambda S: round(sum(A[t][2] or 0 for t in S) / len(S), 2) if S else None
            x = OUT[f"{name}/{arm}/K{K}"] = {"tasks": len(T), "ratio": round(tot / bb, 3), "fires_in_tasks": len(hit), "of_them_solved_anyway": sum(A[t][1] for t in hit), "share_of_bill_after_firing": round(after / tot, 3), "ratio_with_restart": round(fixed / bb, 3), "coverage_fired": cov(hit), "coverage_not_fired": cov([t for t in T if F[t] is None])}
            if K == 20 or m == "gl" and arm == "pol_mwrong": print(name, arm, "K", K, x)
json.dump(OUT, open(PK / "inputs/rq/ws8/offline/loop-guard.json", "w"), indent=1)
