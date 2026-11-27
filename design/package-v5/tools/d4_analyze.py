"""D4 analysis (AUTH-060; design/package-v5/inputs/d4/D4-PROTOCOL.md, "Analysis"): GLM-5.3 on the university API (ScaDS) against itself and against the main study's OpenRouter GLM-5.3 runs (pass 1).
Run: python3 -I design/package-v5/tools/d4_analyze.py  ->  design/package-v5/inputs/d4/d4-results.json   (env D4_PREFIX overrides the tag prefix, default d4-glm; used to test the code on other ScaDS data)
Counting rule (resumability): a request row counts ONLY if its task is DONE: recorded in that attempt's stats.json without an exception (or the per-task cost stop) AND scored in its evaluation.json, and counted once
(the first attempt that completed it). Rows of a task that was in flight when a run was killed are never counted. Bills use the main study's GLM prices as a stated assumption (the route is free)."""
import collections
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "bill_analysis"))
import groupb_analyze as G  # noqa: E402

SC = "design/package-v5/inputs/pilot/local/runs-scads"
OUT = os.environ.get("D4_OUT", "design/package-v5/inputs/d4")
PREFIX = os.environ.get("D4_PREFIX", "d4-glm")
PREFIX2 = os.environ.get("D4_PREFIX2", "d4p2-glm")      # AUTH-063: the second pass
PREFIXK = os.environ.get("D4_PREFIXK", "d4k0-glm")      # AUTH-067: K0, the all-tools baseline (one pass; tags <prefix>-k0-c<chunk>)
P = G.PRICES["glm"]

def collect_scads(arm, prefix=None):
    rows, per, succ, evalerr = [], {}, {}, []
    for d in sorted(glob.glob(f"{SC}/{prefix or PREFIX}-{arm}-c*")):
        try:
            st = json.load(open(f"{d}/stats.json"))["tasks"]
            evj = json.load(open(f"{d}/evaluation.json"))
        except Exception:  # noqa: BLE001
            continue
        mine = {t for t, r in st.items() if r.get("exception") in (None, "TaskCap") and t in evj["individual"] and t not in per}
        for t in mine:
            per[t] = st[t]
            succ[t] = bool(evj["individual"][t].get("success"))
        try:
            rows += [dict(r, run=os.path.basename(d)) for r in map(json.loads, open(f"{d}/trace/calls.jsonl")) if r.get("task") in mine]
        except Exception:  # noqa: BLE001
            pass
        evalerr += [f"{os.path.basename(d)}:{t}" for t in evj.get("per_task_errors", {}) if t in mine]
    return rows, per, succ, evalerr


def tokens(rows, tasks):
    ok = [r for r in rows if r.get("status") == "ok" and r["task"] in tasks]
    n = max(len(tasks), 1)
    pr, ca, co = sum(r["prompt"] for r in ok), sum(r["cached"] for r in ok), sum(r["completion"] for r in ok)
    return dict(requests_per_task=round(len(ok) / n, 2), prompt_per_task=round(pr / n), cached_share=round(ca / pr, 4) if pr else None, output_per_task=round(co / n))


def main():
    _, D = G.load("glm")
    for a in ("a1", "ps", "ca"):                  # after the OpenRouter data is loaded (G.load iterates the registered designs)
        G.PASSES["s_" + a] = (1, 2)
        G.LABEL["s_" + a] = f"{G.LABEL[a]} (ScaDS)"
    for a in ("a1", "ps", "ca"):
        rows, per, succ, ee = collect_scads(a)
        if per:
            D[("s_" + a, 1)] = (rows, per, succ, G.bills(rows, P), ee)
        rows2, per2, succ2, ee2 = collect_scads(a, PREFIX2)
        if per2:
            D[("s_" + a, 2)] = (rows2, per2, succ2, G.bills(rows2, P), ee2)
    res = {"note": "GLM-5.3 on the university API (separate route; never pooled with OpenRouter); bills at the main study's GLM prices as an assumption"}
    res["coverage"] = {a: dict(tasks=len(D[("s_" + a, 1)][1]) if ("s_" + a, 1) in D else 0, of=57) for a in ("a1", "ps", "ca")}
    cells = G.cells({k: v for k, v in D.items() if k[0] in ("s_a1", "s_ps", "s_ca", "a1", "ps", "ca") and k[1] == 1}, P)
    res["cells"] = {k: v for k, v in cells.items()}
    res["on_scads"] = {}
    for X in ("ps", "ca"):
        c = G.compare(D, P, "s_" + X, "s_a1", (1,), (1,))
        if c:
            c["rule"] = "not applicable: one pass on this route, no pass-to-pass spread S and no flip count"
            res["on_scads"][f"{X}_vs_a1"] = c
    res["route_comparison"] = {}
    for a in ("a1", "ps", "ca"):
        c = G.compare(D, P, "s_" + a, a, (1,), (1,))
        if c:
            tasks = set(D[("s_" + a, 1)][1]) & set(D[(a, 1)][1])
            c["tokens_per_task_scads"] = tokens(D[("s_" + a, 1)][0], tasks)
            c["tokens_per_task_openrouter_pass1"] = tokens(D[(a, 1)][0], tasks)
            res["route_comparison"][a] = c
    # AUTH-063: the second pass, if it exists: S and F per design (over the tasks both passes completed) and the main study's rule over the two passes
    have2 = {a: (("s_" + a, 2) in D) for a in ("a1", "ps", "ca")}
    if any(have2.values()):
        res["pass2_coverage"] = {a: dict(tasks=len(D[("s_" + a, 2)][1]) if have2[a] else 0, of=57) for a in ("a1", "ps", "ca")}
        spread = {}
        for a in ("a1", "ps", "ca"):
            if ("s_" + a, 1) in D and have2[a]:
                both = sorted(set(D[("s_" + a, 1)][1]) & set(D[("s_" + a, 2)][1]))
                b1, b2 = sum(D[("s_" + a, 1)][3][t] for t in both), sum(D[("s_" + a, 2)][3][t] for t in both)
                spread["s_" + a] = dict(tasks=len(both), S=round(abs(b2 / b1 - 1), 4), F=sum(D[("s_" + a, 1)][2][t] != D[("s_" + a, 2)][2][t] for t in both),
                                        passed_pass1=sum(D[("s_" + a, 1)][2][t] for t in both), passed_pass2=sum(D[("s_" + a, 2)][2][t] for t in both))
        res["spread_S_and_flips_F"] = spread
        # amendment 2 of the pass-2 protocol: pass-2 descriptives, the signed pass2/pass1 bill ratio and the main study's success rule
        res["cells_pass2"] = G.cells({k: v for k, v in D.items() if k[0] in ("s_a1", "s_ps", "s_ca") and k[1] == 2}, P)
        for k_, v_ in spread.items():
            both_ = sorted(set(D[(k_, 1)][1]) & set(D[(k_, 2)][1]))
            b1_, b2_ = sum(D[(k_, 1)][3][t] for t in both_), sum(D[(k_, 2)][3][t] for t in both_)
            v_["bill_ratio_pass2_over_pass1"] = round(b2_ / b1_, 3)
        res["pass2_note"] = "complete passes only: the analysis is run once, after all 9 cells of pass 2 are closed; if a cell has missing tasks every two-pass figure uses the tasks both passes completed and says so (coverage above)"
        res["on_scads_two_passes"] = {}
        for X in ("ps", "ca"):
            c = G.compare(D, P, "s_" + X, "s_a1", (1, 2), (1, 2))
            if c:
                c["rule"] = G.rule(c, spread, "s_" + X, "s_a1")
                sx, sy = c["successes_per_pass"]["x"], c["successes_per_pass"]["y"]
                fmax = max(spread.get("s_" + X, {}).get("F", 0), spread.get("s_a1", {}).get("F", 0))
                c["success_rule"] = dict(mean_successes_x=sx, mean_successes_a1=sy, gap=round(sx - sy, 2), larger_F=fmax, success_gap_distinguishable=bool(abs(sx - sy) > fmax))
                res["on_scads_two_passes"][f"{X}_vs_a1"] = c
    # AUTH-067: K0 on this route (D4-K0-PROTOCOL.md): each design against K0 over the same tasks; K0 has one pass: no spread and no verdict, descriptive only
    rowsk, perk, succk, eek = collect_scads("k0", PREFIXK)
    if perk:
        G.PASSES["s_k0"] = (1,)
        G.LABEL["s_k0"] = "K0 (ScaDS)"
        D[("s_k0", 1)] = (rowsk, perk, succk, G.bills(rowsk, P), eek)
        res["k0_coverage"] = dict(tasks=len(perk), of=57)
        res["cells_k0"] = G.cells({("s_k0", 1): D[("s_k0", 1)]}, P)
        res["k0_on_scads"] = {}
        for X in ("a1", "ps", "ca"):
            px = tuple(p_ for p_ in (1, 2) if ("s_" + X, p_) in D)
            c = G.compare(D, P, "s_" + X, "s_k0", px, (1,))
            if c:
                c["reading"] = "descriptive: K0 has one pass (no spread S, no flip count), every interval is flagged unreliable; the design's own passes are averaged per task"
                res["k0_on_scads"][f"{X}_vs_k0"] = c
    json.dump(res, open(f"{OUT}/d4-results.json", "w"), indent=1)
    print("written", f"{OUT}/d4-results.json")


if __name__ == "__main__":
    main()
