#!/usr/bin/env python3
"""WS28, the real Executor on the 30 practice tasks against the stored agents of WS24, offline; written before the runs ended (inputs/rq/ws28/PROTOCOL-PRACTICE-2026-12-29.md).  ws28_analyze.py [selfcheck]
Bill, pairs and intervals of ws24_analyze.py / ws23_analyze.py (token counts only, nothing carried over). selfcheck: the stored agents alone must give the numbers of ws24/summary.json."""
import collections, glob, json, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws24_analyze as Z
A = Z.A; OLD = {"policy": "m5_rabk", "code": "ca", "v1 program tool": "m6_tool"}; EX = {"executor": "a1_execsearch"}

if __name__ == "__main__":
    self = sys.argv[1:] == ["selfcheck"]; ARMS = OLD if self else {**OLD, **EX}
    A.PAIRS = (("v1 program tool", "policy"), ("code", "policy")) if self else (("executor", "v1 program tool"), ("executor", "policy"), ("executor", "code"))
    ds = sorted(d for r in (["runs-ws24"] if self else ["runs-ws24", "runs-ws28"]) for d in glob.glob(A.L + r + "/sc*") if os.path.exists(d + "/evaluation.json")); D = collections.defaultdict(dict)
    with mp.get_context("fork").Pool(3) as P:
        for o in P.imap_unordered(Z.folder, ds, chunksize=2):
            for m, a, t, *x in o:
                if a in ARMS.values(): assert t not in D[m, a]; D[m, a][t] = x
    dead = [(k[0], t) for k, v in D.items() for t, x in v.items() if x[3] == 0]  # x[3]: requests; a run in which the model was never asked is no result
    if dead: sys.exit(f"runs without any request to the model: {dead}; nothing was read")
    T = sorted({t for v in D.values() for t in v})
    if len(T) != 30 or len(D) != 3 * len(ARMS) or any(sorted(v) != T for v in D.values()): sys.exit(f"not all runs are finished ({ {k: len(v) for k, v in D.items() if len(v) != 30} }); nothing was read")
    ks = sorted({t.split("_")[0] for t in T}); out = {"kinds": ks}
    with mp.get_context("fork").Pool(3) as P: out.update(P.starmap(A.model, [(m, {n: D[m, a] for n, a in ARMS.items()}, T, ks, set()) for m in ("ds", "gl", "gp")]))
    for m in ("ds", "gl", "gp"):
        for n, a in ARMS.items(): out[m][n]["per task: solved, bill"] = {t: [int(x[1]), round((x[0][0][0] + .08 * x[0][0][1] + 4 * x[0][0][2]) / 1e3, 1)] for t, x in D[m, a].items()}
    if self:
        S = json.load(open(A.R + "inputs/rq/ws24/summary.json")); bad = [(m, n) for m in ("ds", "gl", "gp") for n in OLD if S[m][n]["per task: solved, bill"] != out[m][n]["per task: solved, bill"]]
        print("differences to ws24/summary.json:", bad or "none"); print(json.dumps(out["ds"]["v1 program tool against policy"])[:700]); print(json.dumps(S["ds"]["v1 program tool against policy"])[:700]); sys.exit(bool(bad))
    json.dump(out, open(A.R + "inputs/rq/ws28/summary-practice.json", "w"), indent=1)
    for m in ("ds", "gl", "gp"): print("\n==", m); [print(k, json.dumps({x: y for x, y in v.items() if x not in ("prices", "per task: solved, bill")})) for k, v in out[m].items()]
