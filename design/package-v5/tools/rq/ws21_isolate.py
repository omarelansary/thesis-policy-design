#!/usr/bin/env python3
"""WS21, two questions asked after the results (writing agent, 28 December), offline, no new run. Writes inputs/rq/ws21/isolate.json.
1. What does declaring the predicted tools up front do ALONE? December's version 0 without control (DeepSeek `pol_nocon`; GLM and gpt-oss `pol`, whose control was off) against the default of the same days, on all 417 held-out tasks, on the 276 of the final test, and on the 138 practice tasks of WS14 (default, version 0, version 3 on one day). Success of December = corrected grading (ws6/data).
2. How good is the start list? Against the benchmark's own required tools (practice tasks: train and dev have required_apis.json; held-out tasks do not), and on the 276 tasks against two proxies checked on practice tasks.
Bill: server-free (ws21_serverfree.one, second value); the predictor's request is in it. Intervals: 4,000 resamples of whole kinds, seed 20."""
import collections, glob, json, multiprocessing as mp, os, random, statistics as st, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws21_serverfree as Q
R, L = Q.R, Q.L; W = R + "inputs/rq/"; TRUE = "/home/omar/r3-work/aw-root/data/tasks/"
P23 = set(json.load(open(W + "ws21/plans/heldout-parts23.json"))["tasks"]); LONG = {"ds": "deepseek", "gl": "glm", "gp": "gptoss"}


def boot(T, f):
    k = collections.defaultdict(list); [k[t.split("_")[0]].append(t) for t in T]; ks = sorted(k); r = random.Random(20)
    v = sorted(f([t for q in r.choices(ks, k=len(ks)) for t in k[q]]) for _ in range(4000)); return [round(x, 3 if abs(f(T)) < 1.5 else 1) for x in (f(T), v[100], v[3899])]


def comp(a, b, T):
    T = sorted(t for t in T if t in a and t in b)
    return {"tasks": len(T), "bill %": boot(T, lambda u: 100 * (sum(a[t][0] for t in u) / sum(b[t][0] for t in u) - 1)), "bill %, measured": boot(T, lambda u: 100 * (sum(a[t][3] for t in u) / sum(b[t][3] for t in u) - 1)), "solved, b and a": [sum(b[t][1] for t in T), sum(a[t][1] for t in T)], "difference in solved": boot(T, lambda u: sum(a[t][1] - b[t][1] for t in u)), "at the step limit, b and a": [sum(b[t][2] for t in T), sum(a[t][2] for t in T)]}


def runs(pat):
    """newest complete run of each task: bill, solved, step limit, measured bill, start list, tools used"""
    D = {}
    for d in sorted(glob.glob(L + pat), key=os.path.getmtime):
        if not all(os.path.exists(f"{d}/{f}") for f in ("stats.json", "evaluation.json", "trace/calls.jsonl")): continue
        Z = json.load(open(d + "/stats.json"))["tasks"]; E = json.load(open(d + "/evaluation.json"))["individual"]; B = Q.one(d); C = {}
        for l in open(d + "/trace/calls.jsonl"):
            x = json.loads(l)
        for t, x in Z.items():
            if x.get("exception") == "Stop" or t not in E or t not in B: continue
            f = glob.glob(f"{d}/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"); D[t] = (B[t][1], bool(E[t]["success"]), x["terminated"] == "step_cap", B[t][0], f[0] if f else None, d)
    return D


def december(m, arm):
    D = {}; fix = json.load(open(W + "ws6/data/rescore.json")); fx = {}
    for x in (fix if isinstance(fix, list) else fix.values() if all(isinstance(v, dict) and "graded" in v for v in fix.values()) else []):
        for t, g in x["graded"].items(): fx[x["folder"], t] = g["success"]
    bills = {}
    for l in open(W + "ws6/data/taskpasses.jsonl"):
        r = json.loads(l)
        if r["model"] not in MOD[m] or r["arm"] != arm or r.get("prefix", "").split("-")[1] != "c1": continue
        d = R + r["folder"]
        if d not in bills: bills[d] = Q.one(d)
        b = bills[d].get(r["task"])
        if b: D[r["task"]] = (b[1], bool(fx.get((r["folder"], r["task"]), r["success"])), cap(r), b[0], None, d)
    return D


def cap(r): return json.load(open(R + r["folder"] + "/stats.json"))["tasks"].get(r["task"], {}).get("terminated") == "step_cap"


MOD = {"ds": {"deepseek"}, "gl": {"glm", "glm-flash", "glmflash"}, "gp": {"gpt-oss", "gptoss", "gpt_oss"}}


def model(m):
    v = "pol_nocon" if m == "ds" else "pol"; a, z = december(m, "a1"), december(m, v); o = {"declaring alone against the default, 417 held-out tasks": comp(z, a, set(a)), "same, the 276 tasks of the final test": comp(z, a, P23), "same, 276 tasks, without those where the default hit the step limit": comp(z, a, {t for t in P23 if t in a and not a[t][2]})}
    w = {n: runs(f"runs-ws14/sc{m}-m14*-{x}-*") for n, x in (("default", "a1"), ("v0", "pol_nocon"), ("v3", "m3_rabk"))}
    o["practice, one day: declaring alone against the default"] = comp(w["v0"], w["default"], set(w["v0"])); o["practice, one day: version 3 against declaring alone"] = comp(w["v3"], w["v0"], set(w["v0"]))
    now = {n: runs(f"runs-ws21/sc{m}-f1-{x}-p1-*") for n, x in (("default", "a1"), ("v3", "m3_rabk"), ("v5", "m5_rabk"))}
    o["276 tasks, OTHER DAYS: version 5 against declaring alone"] = comp(now["v5"], z, P23); o["276 tasks, OTHER DAYS: default now against default then"] = comp(now["default"], a, P23)
    return m, o


if __name__ == "__main__":
    with mp.get_context("fork").Pool(3) as P: out = dict(P.imap_unordered(model, ("ds", "gl", "gp")))
    json.dump(out, open(W + "ws21/isolate.json", "w"), indent=1)
    for m in ("ds", "gl", "gp"): print("==", m); [print("  ", k, json.dumps(v)) for k, v in out[m].items()]
