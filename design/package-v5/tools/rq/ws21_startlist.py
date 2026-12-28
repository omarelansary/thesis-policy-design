#!/usr/bin/env python3
"""WS21, how good is the start list? Asked after the results (28 December), offline, no new run. Run from design/package-v5. Writes inputs/rq/ws21/startlist.json.
List = the tools really declared in the agent's first request, without the 17 every agent has. Needed tools:
  true    practice tasks (train, dev): the benchmark's required_apis.json, without logins and supervisor tools;
  size    held-out tasks have no such file: the k most used tools of December's solved runs (all three models), k = number of tools of the reference solution (its metadata);
  most    tools used in at least half of December's solved runs. Neither uses a run of versions 3 or 5. On practice tasks both came within 1 to 4 points of the true value (ws6/policy-internals).
Recall = found needed tools / needed tools, summed over tasks. Intervals: 4,000 resamples of whole kinds, seed 20."""
import collections, functools, glob, json, os, random, statistics as st, sys
P = os.getcwd(); sys.path[:0] = [P + "/inputs/rq/ws6/policy-internals", P + "/tools/rq"]; import lib, gold
lib.build_traj = functools.partial(lib.build_traj, cache=sys.argv[1]); L = P + "/inputs/pilot/local/"; TRUE = "/home/omar/r3-work/aw-root/data/tasks/"; CLOCK = "phone__get_current_date_and_time"
rows, tp, tr, cat, U, A, G, tasks = gold.build(); P23 = set(json.load(open(P + "/inputs/rq/ws21/plans/heldout-parts23.json"))["tasks"])
true = {}
for t in os.listdir(TRUE): true[t] = {n for n in (x.replace(".", "__") for x in json.load(open(f"{TRUE}{t}/ground_truth/required_apis.json"))) if n in cat and not lib.is_core(n)}
size = {}
for t in tasks:
    ok = [k for k in tp if k[2] == t and tp[k]["success"]]
    if len(ok) < 2: continue
    c = collections.Counter(n for k in ok for n in U[k]); r = tp[ok[0]]; size[t] = {n for n, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:max(1, r["gt_num_apis"] - 3 - r["gt_num_apps"])]}


def lists(pat):
    D, H = {}, {}
    for f in sorted(glob.glob(L + pat + "/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"), key=os.path.getmtime):
        t = f.split("/")[-3]
        for l in open(f):
            q = json.loads(l)["input"]
            if q.get("tools"): D[t] = {n for n in (x["function"]["name"] for x in q["tools"]) if n in cat and not lib.is_core(n)}; break
    for f in glob.glob(L + pat + "/trace/policy.jsonl"):
        for l in open(f):
            if '"kind": "memory"' in l: x = json.loads(l); H[x["task"]] = x["hit"]
    return D, H


def score(D, N, T=None):
    T = sorted(t for t in D if N.get(t) and (T is None or t in T))
    if len(T) < 8: return {"tasks": len(T)}
    k = collections.defaultdict(list); [k[t.split("_")[0]].append(t) for t in T]; ks = sorted(k); r = random.Random(20); draws = [[t for q in r.choices(ks, k=len(ks)) for t in k[q]] for _ in range(4000)]
    def ci(f): v = sorted(map(f, draws)); return [round(100 * x, 1) for x in (f(T), v[100], v[3899])]
    miss = collections.Counter(n for t in T for n in N[t] - D[t])
    return {"tasks": len(T), "needed tools per task": round(st.mean(len(N[t]) for t in T), 1), "tools in the list": round(st.mean(len(D[t]) for t in T), 1), "recall %": ci(lambda u: sum(len(D[t] & N[t]) for t in u) / sum(len(N[t]) for t in u)), "precision %": ci(lambda u: sum(len(D[t] & N[t]) for t in u) / max(1, sum(len(D[t]) for t in u))), "all needed tools in the list, % of tasks": ci(lambda u: sum(N[t] <= D[t] for t in u) / len(u)), "most missed": miss.most_common(3)}


out = {}
for m in ("ds", "gl", "gp"):
    o = out[m] = {}; v0, _ = lists(f"runs-ws14/sc{m}-m14*-pol_nocon-*"); v3, h3 = lists(f"runs-ws14/sc{m}-m14*-m3_rabk-*"); p5, _ = lists(f"runs-ws20/sc{m}-*20[dt]*-m5_rabk-*")
    o["practice, TRUE: predictor alone (version 0)"] = score(v0, true); o["practice, TRUE: predictor plus the clock, as in version 5"] = score({t: s | {CLOCK} for t, s in v0.items()}, true); o["practice, TRUE: version 3"] = score(v3, true); o["practice, TRUE: version 5 (WS20)"] = score(p5, true)
    v5, h5 = lists(f"runs-ws21/sc{m}-f1-m5_rabk-p1-*"); assert set(v5) >= P23
    for w, N in (("size", size), ("most", G["maj"])):
        o[f"final test, proxy '{w}': version 5"] = score(v5, N, P23); o[f"final test, proxy '{w}': version 5, list from the predictor"] = score(v5, N, {t for t in P23 if not h5.get(t)}); o[f"final test, proxy '{w}': version 5, list from an earlier task"] = score(v5, N, {t for t in P23 if h5.get(t)})
    print("==", m); [print("  ", k, json.dumps(v)) for k, v in o.items()]
json.dump(out, open(P + "/inputs/rq/ws21/startlist.json", "w"), indent=1)
