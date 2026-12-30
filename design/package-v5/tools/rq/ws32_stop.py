#!/usr/bin/env python3
"""A spending stop, tested on stored runs (protocol inputs/rq/ws32/PROTOCOL-2026-12-30.md, part B), offline.  ws32_stop.py limit | test
limit: five times the median bill of v5 + programs on the 30 practice tasks of WS24, per model.  test: what this limit would have done in the 648 runs of WS32."""
import collections, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws23_analyze as A
W = A.R + "inputs/rq/ws32/"


def bills(root, m, arm):
    R = {}
    for d in glob.glob(f"{A.L}{root}/sc{m}-*-{arm}-p1*"):
        if not os.path.exists(d + "/evaluation.json"): continue
        S, E, q = json.load(open(d + "/stats.json"))["tasks"], json.load(open(d + "/evaluation.json"))["individual"], collections.defaultdict(list)
        for l in open(d + "/trace/calls.jsonl"):
            x = json.loads(l)
            if x.get("status") == "ok": q[x["task"]].append((x.get("prompt") or 0, x.get("completion") or 0))
        for t, x in S.items():
            if x.get("exception") == "Stop": continue
            p0 = b = 0; c = []
            for p, o in q[t]: b += (max(0, p - p0) + .08 * min(p, p0) + 4 * o) / 1e3; p0 = p; c.append(b)
            R[t] = (c, bool(E[t]["success"]))
    return R


if sys.argv[1:] == ["limit"]:
    lim = {}
    for m in ("ds", "gl", "gp"): v = sorted(c[-1] for c, _ in bills("runs-ws24", m, "m6_tool").values()); assert len(v) == 30; lim[m] = round(5 * (v[14] + v[15]) / 2, 1)
    json.dump(lim, open(W + "stop-limit.json", "w")); print(lim)
elif sys.argv[1:] == ["test"]:
    lim = json.load(open(W + "stop-limit.json")); out = {}
    for m in lim:
        for a in ("m6_tool", "m6_noexp"):
            R = bills("runs-ws32", m, a); assert len(R) == 108, (m, a, len(R)); cut = lambda c: next((x for x in c if x > lim[m]), c[-1]); hit = [s for c, s in R.values() if c[-1] > lim[m]]; full = sum(c[-1] for c, _ in R.values())
            out[f"{m} {a}"] = {"limit": lim[m], "stopped": len(hit), "of them solved": sum(hit), "bill %": round(100 * (sum(cut(c) for c, _ in R.values()) / full - 1), 1)}; print(m, a, out[f"{m} {a}"])
    json.dump(out, open(W + "stop-summary.json", "w"), indent=1)
else: sys.exit(__doc__)
