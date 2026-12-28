#!/usr/bin/env python3
"""WS24, the four agents on practice tasks, as fixed in inputs/rq/ws24/PROTOCOL-2026-12-28.md, offline.  ws24_analyze.py trial | main
Bill and intervals of ws23_analyze.py (token counts only). Version 2 begins with the predictor's request when no reused list exists: that request and the one after it count as new text (seen in trace/policy.jsonl)."""
import collections, glob, json, multiprocessing as mp, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws23_analyze as A
W = A.R + "inputs/rq/ws24/"; ARMS = {"policy": "m5_rabk", "code": "ca", "v1 program tool": "m6_tool", "v2 code with early choice": "ca_early"}
A.PAIRS = (("v1 program tool", "policy"), ("v2 code with early choice", "policy"), ("v2 code with early choice", "code"), ("code", "policy"), ("v1 program tool", "code")); A.RS, A.WS = (0, .08, .3, 1), (1, 4, 8)


def folder(d):
    m, a = re.search(r"/sc(\w\w)-g\d-(\w+)-p1", d).groups(); S = json.load(open(d + "/stats.json"))["tasks"]; ok = {t for t, x in S.items() if x.get("exception") != "Stop"}; T = collections.defaultdict(list); out = []; pred, held = set(), collections.Counter()
    if not ok: return out
    for l in open(d + "/trace/calls.jsonl"):
        r = json.loads(l)
        if r.get("status") == "ok" and r["task"] in ok: T[r["task"]].append((r.get("prompt") or 0, r.get("cached") or 0, r.get("completion") or 0, r.get("n_tools") or 0))
    if os.path.exists(d + "/trace/policy.jsonl"):
        for l in open(d + "/trace/policy.jsonl"):
            r = json.loads(l)
            if a == "ca_early" and r["kind"] == "exposure" and r.get("predictor_used"): pred.add(r["task"])
            if r["kind"] == "module" and r.get("module") == "P": held[r["task"]] += 1
    E = json.load(open(d + "/evaluation.json"))["individual"]; prog = collections.Counter(json.loads(l)["task"] for l in open(d + "/events.jsonl") if '"type": "program"' in l) if os.path.exists(d + "/events.jsonl") else {}
    for t in ok:
        q = T[t]; code = a in ("ca", "ca_early"); b = A.parts(q, code)
        if t in pred: x, y = A.parts(q[:1], True), A.parts(q[1:], True); b = [[i + j for i, j in zip(u, v)] for u, v in zip(x, y)]
        out.append((m, a, t, b, bool(E[t]["success"]), sorted({x["requirement"] for x in E[t]["failures"]}), len(q), S[t].get("terminated"), "ended by an exception" if S[t].get("exception") else "", prog.get(t, 0), held[t]))
    return out


if __name__ == "__main__":
    st = sys.argv[1]; ds = sorted(d for d in glob.glob(A.L + {"trial": "runs-ws24-trial", "main": "runs-ws24"}[st] + "/sc*") if os.path.exists(d + "/evaluation.json")); D = collections.defaultdict(dict)
    with mp.get_context("fork").Pool(3) as P:
        for o in P.imap_unordered(folder, ds, chunksize=2):
            for m, a, t, *x in o: assert t not in D[m, a]; D[m, a][t] = x
    T = sorted({t for v in D.values() for t in v})
    if st == "trial":
        for (m, a), v in sorted(D.items()): print(m, a, {t: dict(solved=x[1], bill=round((x[0][0][0] + .08 * x[0][0][1] + 4 * x[0][0][2]) / 1e3, 1), requests=x[3], ended=x[4] + x[5], programs=x[6], held_back=x[7]) for t, x in v.items()})
        sys.exit()
    if len(D) != 12 or any(len(v) != 30 for v in D.values()): sys.exit(f"not all runs are finished ({sum(map(len, D.values()))} of 360); nothing was read")
    ks = sorted({t.split("_")[0] for t in T}); out = {"kinds": ks}
    with mp.get_context("fork").Pool(3) as P: out.update(P.starmap(A.model, [(m, {n: D[m, a] for n, a in ARMS.items()}, T, ks, set()) for m in ("ds", "gl", "gp")]))
    for m in ("ds", "gl", "gp"):
        for n, a in ARMS.items(): out[m][n].update({"programs per task": round(sum(x[6] for x in D[m, a].values()) / 30, 1), "held back": sum(x[7] for x in D[m, a].values()), "per task: solved, bill": {t: [int(x[1]), round((x[0][0][0] + .08 * x[0][0][1] + 4 * x[0][0][2]) / 1e3, 1)] for t, x in sorted(D[m, a].items())}})
    json.dump(out, open(W + "summary.json", "w"), indent=1)
    for m in ("ds", "gl", "gp"): print("\n==", m); [print(k, json.dumps({x: y for x, y in v.items() if x not in ("prices", "per task: solved, bill")})) for k, v in out[m].items()]
