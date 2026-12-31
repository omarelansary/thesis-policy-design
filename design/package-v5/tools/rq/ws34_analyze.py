#!/usr/bin/env python3
"""WS34: version 6 and ODFuse on the 168 tasks of the second test, against stored runs of the same tasks, as fixed in inputs/rq/ws34/PROTOCOL-2026-12-31.md, offline. Totals only, no task is named.  ws34_analyze.py count | test | selfcheck
Bill, intervals and tables of ws23_analyze.py and ws25_analyze.py; reading of runs by ws31_analyze.py (it knows that agents that only write code send no tool list). selfcheck: the stored agents alone must give ws28/summary-test.json."""
import collections, json, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws31_analyze as C, ws25_analyze as B
A = C.A; V6, OD, VP, S, SS, EX, CO = "version 6", "ODFuse", "v5 + programs", "normal search", "strong search", "Executor", "code-only"; MS = ("ds", "gl", "gp")
NEW = {"runs-ws34": {V6: "m7_step", OD: "ca_odf"}}; OLD = {"runs-ws25": {VP: "m6_tool", S: "a1", CO: "ca", "v5": "m5_rabk"}, "runs-ws27-test": {SS: "a1_strong"}, "runs-ws28-test": {EX: "a1_execsearch"}}
A.RS, A.WS = (0, .02, .08, .2, 1), (2, 4, 6); read = lambda sets: C.read([(r, tuple(v.values())) for r, v in sets.items()])

if __name__ == "__main__":
    st = sys.argv[1]
    if st == "count": D = read(NEW); sys.exit(f"{sum(map(len, D.values()))} of 1008 finished: " + ", ".join(f"{m} {a} {len(v)}" for (m, a), v in sorted(D.items())))
    sets = OLD if st == "selfcheck" else {**NEW, **OLD}; D = read(sets); ARMS = {k: a for v in sets.values() for k, a in v.items()}; T = sorted({t for v in D.values() for t in v})
    if len(D) != 3 * len(ARMS) or len(T) != 168 or any(len(v) != 168 for v in D.values()): sys.exit(f"not all runs are finished ({sum(map(len, D.values()))} of {504 * len(ARMS)}); nothing was read")
    if any(x[3] == 0 for v in D.values() for x in v.values()): sys.exit("runs in which the model was never asked; nothing was read")
    A.PAIRS = ((VP, EX), (EX, S), (EX, CO)) if st == "selfcheck" else ((V6, VP), (OD, VP), (V6, OD), (V6, S), (V6, SS), (V6, EX), (V6, CO), (OD, S), (OD, CO))
    ks = sorted({t.split("_")[0] for t in T}); G = {m: {k: D[m, a] for k, a in ARMS.items()} for m in MS}
    with mp.get_context("fork").Pool(3) as P: O = dict(P.starmap(A.model, [(m, G[m], T, ks, set()) for m in MS])); Q = dict(zip(MS, P.starmap(B.solved, [(G[m], T, ks) for m in MS])))
    if st == "selfcheck":
        Z = json.load(open(A.R + "inputs/rq/ws28/summary-test.json")); N = {VP: "version 1", S: "search", CO: "code", "v5": "policy", SS: "strong search", EX: "executor"}
        bad = [(m, k) for m in MS for k, z in N.items() for q in ("solved", "bill per task, thousand units") if O[m][k][q] != Z[m][z][q]] + [(m, a, b) for m in MS for a, b in A.PAIRS if O[m][f"{a} against {b}"]["bill % server-free"] != Z[m][f"{N[a]} against {N[b]}"]["bill % server-free"]]
        print("differences to ws28/summary-test.json:", bad or "none"); sys.exit(bool(bad))
    for m in MS:
        O[m]["bill per solved task"] = Q[m]
        for k, a in {**NEW["runs-ws34"], VP: "m6_tool"}.items(): c = collections.Counter(); [c.update(x[6]) for x in D[m, a].values()]; O[m][k]["per task"] = {x: round(y / 168, 2) for x, y in sorted(c.items())}
    s = {k: sum(O[m][k]["solved"] for m in MS) for k in ARMS}; b = [O[m][f"{V6} against {VP}"]["bill % server-free"][0] for m in MS]; rule = all(x < 0 for x in b) and s[V6] >= s[VP] - 15
    json.dump({"tasks": 168, "solved of 504": s, "version 6 meets the rule": rule, **O}, open(A.R + "inputs/rq/ws34/summary.json", "w"), indent=1)
    for m in MS: print("\n==", m); [print(k, json.dumps({x: y for x, y in v.items() if x not in ("prices", "without doubtful grading")})) for k, v in O[m].items()]
    print("\nsolved of 504", s, "\nversion 6 against v5 + programs, bill", b, "-> rule met" if rule else "-> rule not met")
