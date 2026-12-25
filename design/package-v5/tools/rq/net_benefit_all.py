#!/usr/bin/env python3
"""Net benefit curve (metric, INT-T-205) for every version and variant in finished tests. Offline, after the fact; the running comparison (WS14) is not read.
Runs are matched on test label, pass and task; whole kinds of tasks are resampled. Held-out runs are the ones reported on 2026-12-18, only described with the new metric."""
import collections, glob, json, os, sys
import ws10_analyze as Z, net_benefit as NB
L = Z.PK / "inputs/pilot/local"; J = Z.J; NAME = {"ds": "DeepSeek", "gl": "GLM", "gp": "gpt-oss"}
SETS = [("runs-rq-heldout", None, [("pol_nocon", "a1"), ("pol", "a1")]), ("runs-ws8", "ws8/rescore.json", [(a, "pol_nocon") for a in ("pol_mtool", "pol_mproc", "pol_mnote", "pol_full")]), ("runs-ws10", "ws10/rescore.json", [(a, "pol_nocon") for a in ("m2_a", "m2_b", "m2_abc", "m2_rabc")])]
def load(runs, out):
    res = J(Z.PK / "inputs/rq" / out) if out else {}; T = collections.defaultdict(dict); skip = collections.Counter()
    for d in sorted(glob.glob(str(L / runs / "sc*"))):
        b = os.path.basename(d); p = b.split("-"); m, lab, arm, ps = b[2:4], p[1], p[2], p[3]; ev = {**J(d + "/evaluation.json").get("individual", {}), **res.get(b, {})}; bill = collections.Counter()
        if not os.path.exists(d + "/trace/calls.jsonl"): continue
        for r in map(json.loads, open(d + "/trace/calls.jsonl")):
            if r["status"] == "ok": bill[r["task"]] += r["prompt"] - .92 * (r["cached"] or 0) + 4 * r["completion"]
        for t, s in J(d + "/stats.json").get("tasks", {}).items():
            if s.get("exception") == "Stop": continue
            if t not in ev or ev[t].get("success") is None or not bill[t]: skip[m, arm] += 1; continue
            T[m][f"{t}|{lab}|{ps}", arm] = {"ok": bool(ev[t]["success"]), "bill": bill[t], "end": s.get("terminated")}
    return T, skip
if __name__ == "__main__":
    out = {}
    for runs, res, con in SETS:
        T, skip = load(runs, res); print(f"\n=== {runs}; not graded or empty, left out: {dict(skip)}")
        for m in NAME:
            for x, y in con:
                K = {k for k, a in T[m] if a == x} & {k for k, a in T[m] if a == y}; F = {k: {x: T[m][k, x], y: T[m][k, y]} for k in sorted(K)}
                if len({Z.scen(k) for k in K}) < 10: continue
                c = out[f"{runs}/{m}/{x}/{y}"] = NB.curve(F, x, y); g = dict((q[0], q) for q in c["curve"]); f = lambda q: f"{g[q][1]:+.2f} [{g[q][2]:+.2f}, {g[q][3]:+.2f}]"
                print(f"{NAME[m]:8s} {x:9s} vs {y:9s} n {c['tasks']:3d} | saved {c['saved']:+.1%} | failed {c['failed'][0]:3d} vs {c['failed'][1]:3d} (silent {c['silent'][0]:3d} vs {c['silent'][1]:3d}) | worth it {c['worth_it']} {c['break_even']:.1f} | L0 {f(0)} | L3 {f(3)} | L10 {f(10)} | L30 {f(30)} | L100 {f(100)}")
    if "write" in sys.argv: json.dump(out, open(Z.PK / "inputs/rq/net-benefit-2026-12-25.json", "w"), indent=1)
