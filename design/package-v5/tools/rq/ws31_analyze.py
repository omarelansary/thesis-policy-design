#!/usr/bin/env python3
"""WS31, version 6 (two variants) and ODFuse on 30 practice tasks, against the stored runs of 28 December (runs-ws24), as fixed in inputs/rq/ws31/PROTOCOL-2026-12-30.md, offline.  ws31_analyze.py trial | trial2 | main
Bill and intervals of ws23_analyze.py; the code-writing agents send no tool list, so only their first request counts as new. The rule of the protocol is applied by the program."""
import collections, glob, json, multiprocessing as mp, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws23_analyze as A
W = A.R + "inputs/rq/ws31/"; CODE = ("ca", "ca_odf"); BASE, V6, V6S = "v5 + programs", "version 6", "version 6 with step rule"
ARMS = {"version 5": "m5_rabk", BASE: "m6_tool", "code-only": "ca", "ODFuse": "ca_odf", V6: "m7_lean", V6S: "m7_step"}; NEW = ("ca_odf", "m7_lean", "m7_step")
A.PAIRS = ((V6, BASE), (V6S, BASE), (V6S, V6), (V6, "code-only"), (V6S, "code-only"), ("ODFuse", "code-only"), (V6, "ODFuse"), (BASE, "ODFuse")); A.RS, A.WS = (0, .02, .08, .2, 1), (4,); PDF = "76f2c72"
bill = lambda x: (x[0] + .08 * x[1] + 4 * x[2]) / 1e3


def folder(d):
    m, a = re.search(r"/sc(\w\w)-g\d-(\w+)-p1", d).groups(); S = json.load(open(d + "/stats.json"))["tasks"]; ok = {t for t, x in S.items() if x.get("exception") != "Stop"}; T = collections.defaultdict(list); X = collections.defaultdict(collections.Counter)
    if not ok: return []
    for l in open(d + "/trace/calls.jsonl"):
        r = json.loads(l)
        if r.get("status") == "ok" and r["task"] in ok: T[r["task"]].append((r.get("prompt") or 0, r.get("cached") or 0, r.get("completion") or 0, r.get("n_tools") or 0))
    for l in open(d + "/events.jsonl"):
        r = json.loads(l); c = X[r.get("task")]; k = r.get("type")
        if k == "program": c["programs"] += 1; c["refused in programs"] += sum(h == "refused" for _, h in r.get("calls") or [])
        elif k == "call": c["searches"] += r.get("name") == "tools__search"; c["calls"] += 1; c["not run"] += bool(r.get("error_text"))
        elif k == "result": c["errors"] += bool(r.get("error"))
    if os.path.exists(d + "/queries.jsonl"):
        for l in open(d + "/queries.jsonl"):
            r = json.loads(l); X[r.get("task")]["asked by name"] += sum("__" in str(s.get("query") if isinstance(s, dict) else s) for s in r.get("searches") or [])
    E = json.load(open(d + "/evaluation.json"))["individual"]; out = []
    for t in ok:
        q = T[t]; pred = [x for i, x in enumerate(q) if a not in CODE and x[3] == 0]; X[t]["predictions"] = len(pred); X[t]["prediction text"] = sum(x[0] for x in pred); f = next((x for x in q if a in CODE or x[3]), (0,)); X[t]["start text"] = f[0]
        out.append((m, a, t, A.parts(q, a in CODE), bool(E[t]["success"]), sorted({x["requirement"] for x in E[t]["failures"]}), len(q), S[t].get("terminated"), "ended by an exception" if S[t].get("exception") else "", dict(X[t])))
    return out


def read(roots):
    D = collections.defaultdict(dict); ds = [d for r, arms in roots for a in arms for d in sorted(glob.glob(f"{A.L}{r}/sc*-{a}-p1*")) if os.path.exists(d + "/evaluation.json") and os.path.exists(d + "/stats.json")]
    with mp.get_context("fork").Pool(3) as P:
        for o in P.imap_unordered(folder, ds, chunksize=2):
            for m, a, t, *x in o: assert t not in D[m, a], (m, a, t); D[m, a][t] = x
    return D


if __name__ == "__main__":
    st = sys.argv[1]
    if st.startswith("trial"):
        D = read(((f"runs-ws31-{st}", NEW if st == "trial" else NEW[1:]), ("runs-ws24-trial", ("m6_tool",))))
        for (m, a), v in sorted(D.items()):
            for t, x in sorted(v.items()): print(m, f"{a:8}", t, "solved" if x[1] else "NOT   ", f"bill {bill(x[0][0]):6.1f} requests {x[3]:3}", x[4], x[5], x[6], "" if x[1] else x[2][:3])
        sys.exit()
    D = read((("runs-ws31", NEW), ("runs-ws24", ("m5_rabk", "m6_tool", "ca")))); T = sorted({t for v in D.values() for t in v}); n = sum(len(v) for (m, a), v in D.items() if a in NEW)
    if len(D) != 18 or any(len(v) != 30 for v in D.values()): sys.exit(f"not all runs are finished ({n} of 270); nothing was read")
    ks = sorted({t.split("_")[0] for t in T}); out = {"kinds": ks}; MS = ("ds", "gl", "gp")
    for name, TT in (("all 30", T), ("without the unreadable PDF, 27", [t for t in T if not t.startswith(PDF)])):
        K = sorted({t.split("_")[0] for t in TT})
        with mp.get_context("fork").Pool(3) as P: out[name] = dict(P.starmap(A.model, [(m, {k: D[m, a] for k, a in ARMS.items()}, TT, K, set()) for m in MS]))
        for m in MS:
            for k, a in ARMS.items():
                c = collections.Counter()
                for t in TT: c.update(D[m, a][t][6])
                out[name][m][k]["per task"] = {x: round(y / len(TT), 1) for x, y in sorted(c.items())}; out[name][m][k]["task: solved, bill"] = {t: [int(D[m, a][t][1]), round(bill(D[m, a][t][0][0]), 1)] for t in TT}
        print("\n#", name)
        for m in MS:
            o = out[name][m]; print(m, "| ".join(f"{k}: {o[k]['solved']}, {o[k]['bill per task, thousand units']}, {o[k]['requests per task']} req " for k in ARMS))
            for a, b in A.PAIRS: p = o[f"{a} against {b}"]; print(f"   {a} against {b}: bill {p['bill % server-free']} (without the most different task {p['bill % without the task that differs most']}), solved {p['solved']}, only one solved {p['only one of the two solved']}")
            for k in (BASE, V6, V6S, "code-only", "ODFuse"): print("     ", k, o[k]["per task"])
    o = out["all 30"]; s = {k: sum(o[m][k]["solved"] for m in MS) for k in ARMS}; print("\nsolved of 90:", s); good = {}
    for k in (V6, V6S): b = [o[m][f"{k} against {BASE}"]["bill % server-free"][0] for m in MS]; good[k] = all(x < 0 for x in b) and s[k] >= s[BASE] - 3; print("rule,", k, ": bill", b, "solved", s[k] - s[BASE], "->", "goes on" if good[k] else "does not go on")
    out["rule"] = good; json.dump(out, open(W + "summary.json", "w"), indent=1)
