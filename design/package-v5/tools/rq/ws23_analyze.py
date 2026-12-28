#!/usr/bin/env python3
"""WS23, analysis of the second test as fixed in inputs/rq/ws23/PROTOCOL-2026-12-28.md, offline.  ws23_analyze.py prefix trial|test | bill trial|test
prefix: does every request begin with the whole request before it (the bill's assumption), per agent.   bill: solved and bill; refuses the test until all 2,520 runs are finished.
Bill = new + r x repeated + w x output, from token counts only (r .08, w 4). Attempts that were broken off count for nothing. The older program took a request without a tool list for the predictor's and billed it, and the request after it, as all new;
the code-writing agent never sends a tool list, so here only a request without tools at the START of an agent that otherwise has tools counts as the predictor's. For the other agents both ways are the same (self-check in prefix)."""
import collections, glob, json, multiprocessing as mp, os, random, re, sys
R = "/home/omar/Documents/thesis-policy-design/design/package-v5/"; L = R + "inputs/pilot/local/"; W = R + "inputs/rq/ws23/"; RUNS = {"trial": "runs-ws23-trial", "test": "runs-ws23"}
ARMS = {"search": "a1", "policy": "m5_rabk", "repairs alone": "m5_noexp", "code": "ca", "all tools": "k0"}; PAIRS = (("policy", "search"), ("repairs alone", "policy"), ("code", "policy"), ("all tools", "policy"), ("repairs alone", "search"))
WAYS = ("server-free", "measured", "no cache at all", "server-free, start text cached"); RS, WS = (0, .025, .05, .08, .1, .2, .3, .5, 1), (1, 4, 8)


def parts(q, code):
    """[new, repeated, output] in the four ways; q = [(prompt, cached, output, number of tools)]"""
    b = [[0, 0, 0] for _ in WAYS]
    for i, (p, c, o, n) in enumerate(q):
        first = i == 0 or (not code and (n == 0 or q[i - 1][3] == 0)); e = 0 if first else min(p, q[i - 1][0])
        for j, k in enumerate((e, c, 0, p if first else e)): b[j] = [b[j][0] + p - k, b[j][1] + k, b[j][2] + o]
    return b


def folder(d):
    m, a = re.search(r"/sc(\w\w)-g\d-(\w+)-p1", d).groups(); S = json.load(open(d + "/stats.json"))["tasks"]; ok = {t for t, x in S.items() if x.get("exception") != "Stop"}; T = collections.defaultdict(list); out = []
    if not ok: return out
    for l in open(d + "/trace/calls.jsonl"):
        r = json.loads(l)
        if r.get("status") == "ok" and r["task"] in ok: T[r["task"]].append((r.get("prompt") or 0, r.get("cached") or 0, r.get("completion") or 0, r.get("n_tools") or 0))
    E = json.load(open(d + "/evaluation.json"))["individual"]
    return [(m, a, t, parts(T[t], a == "ca"), bool(E[t]["success"]), sorted({x["requirement"] for x in E[t]["failures"]}), len(T[t]), S[t].get("terminated"), "ended by an exception" if S[t].get("exception") else "") for t in ok]


def prefix(f):
    a = re.search(r"/sc(\w\w)-g\d-(\w+)-p1", f).group(2); q = [json.loads(l) for l in open(f)]; q = [r["input"] for r in q if r.get("output") and (a == "ca" or r["input"].get("tools"))]; bad = 0
    for r in q: r["messages"] = [{k: v for k, v in x.items() if k != "cache_control"} for x in r["messages"]]
    for x, y in zip(q, q[1:]): bad += x.get("tools") != y.get("tools") or y["messages"][:len(x["messages"])] != x["messages"]
    return a, max(0, len(q) - 1), bad


def model(m, D, T, ks, doubt):
    g = random.Random(20); K = range(len(ks)); C = [g.choices(K, k=len(ks)) for _ in range(4000)]; o = {}; n = len(T); bill = lambda x, r=.08, w=4: x[0] + r * x[1] + w * x[2]
    def iv(f): v = sorted(x for x in map(f, C) if x is not None); return [round(x, 2) for x in (f(K), v[len(v) // 40], v[len(v) - 1 - len(v) // 40])]
    by = lambda f, keep: [sum(f(t) for t in T if t in keep and t.split("_")[0] == k) for k in ks]
    for a, v in D.items():
        o[a] = {"solved": sum(v[t][1] for t in T), "bill per task, thousand units": round(sum(bill(v[t][0][0]) for t in T) / n / 1e3, 1), "new, repeated, output per task, thousand tokens": [round(sum(v[t][0][0][j] for t in T) / n / 1e3, 1) for j in range(3)], "requests per task": round(sum(v[t][3] for t in T) / n, 1),
                "ended": dict(collections.Counter(str(v[t][4]) + (" / " + v[t][5] if v[t][5] else "") for t in T))}
    for a, b in PAIRS:
        A, B = D[a], D[b]; al = set(T); dear = max(T, key=lambda t: abs(bill(A[t][0][0]) - bill(B[t][0][0]))); d = [sum(A[t][0][0][j] - B[t][0][0][j] for t in T) for j in range(3)]; turn = -(d[0] + 4 * d[2]) / d[1] if d[1] else -1
        def pct(keep, way=0, r=.08, w=4):
            x, y = (by(lambda t: bill(V[t][0][way], r, w), keep) for V in (A, B)); return iv(lambda c: (lambda z: 100 * (sum(x[i] for i in c) / z - 1) if z else None)(sum(y[i] for i in c)))
        def dif(keep): x = by(lambda t: A[t][1] - B[t][1], keep); return iv(lambda c: sum(x[i] for i in c))
        cut = lambda keep: {"tasks": len(keep), "solved": dif(keep), "bill %": pct(keep)}
        o[f"{a} against {b}"] = {"solved": dif(al), **{"bill % " + w: pct(al, j) for j, w in enumerate(WAYS)}, "only one of the two solved": [sum(A[t][1] > B[t][1] for t in T), sum(A[t][1] < B[t][1] for t in T)], "bill % without the task that differs most": pct(al - {dear})[0],
            "without doubtful grading": cut(al - doubt), "first tasks of a kind": cut({t for t in T if t[-1] == "1"}), "later tasks": cut({t for t in T if t[-1] != "1"}),
            "price of repeated text at which both cost the same (output 4)": round(turn, 3) if 0 <= turn <= 1 else "none between 0 and 1", "prices": {f"repeated {r}, output {w}": pct(al, 0, r, w) for w in WS for r in RS}}
    return m, o


if __name__ == "__main__":
    what, st = sys.argv[1:3]; ds = sorted(d for d in glob.glob(L + RUNS[st] + "/sc*") if os.path.exists(d + "/stats.json"))
    with mp.get_context("fork").Pool(3) as P:
        if what == "prefix":
            Z = collections.defaultdict(lambda: [0, 0])
            for a, n, b in P.imap_unordered(prefix, [f for d in ds for f in glob.glob(d + "/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")], chunksize=8): Z[a][0] += n; Z[a][1] += b
            for a, (n, b) in sorted(Z.items()): print(f"{a}: {n} requests after the first, {b} do not begin with the whole request before")
            sys.exit()
        D = collections.defaultdict(dict)
        for o in P.imap_unordered(folder, ds, chunksize=4):
            for m, a, t, *x in o: assert t not in D[m, a], (m, a, t); D[m, a][t] = x
    T = sorted({t for v in D.values() for t in v}); full = len(D) == 15 and all(len(v) == len(T) for v in D.values())
    if not full or len(T) != {"trial": 9, "test": 168}[st]: sys.exit(f"not all runs are finished ({sum(map(len, D.values()))}); nothing was read")
    ks = sorted({t.split("_")[0] for t in T}); doubt = {t for t in T if not any(D[k][t][1] for k in D) and max(collections.Counter(q for k in D for q in D[k][t][2]).values(), default=0) >= 12}
    out = {"tasks": len(T), "doubtful grading, left out in the second reading": sorted(doubt)}
    with mp.get_context("fork").Pool(3) as P: out.update(P.starmap(model, [(m, {n: D[m, a] for n, a in ARMS.items()}, T, ks, doubt) for m in ("ds", "gl", "gp")]))
    json.dump(out, open(W + {"trial": "live/summary-trial.json", "test": "summary.json"}[st], "w"), indent=1); print(len(T), "tasks;", len(doubt), "of doubtful grading")
    for m in ("ds", "gl", "gp"): print("\n==", m); [print(k, json.dumps({x: y for x, y in v.items() if x != "prices"})) for k, v in out[m].items()]
