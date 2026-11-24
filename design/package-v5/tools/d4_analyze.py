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
OUT = "design/package-v5/inputs/d4"
PREFIX = os.environ.get("D4_PREFIX", "d4-glm")
P = G.PRICES["glm"]

def collect_scads(arm):
    rows, per, succ, evalerr = [], {}, {}, []
    for d in sorted(glob.glob(f"{SC}/{PREFIX}-{arm}-c*")):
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
        G.PASSES["s_" + a] = (1,)
        G.LABEL["s_" + a] = f"{G.LABEL[a]} (ScaDS)"
    for a in ("a1", "ps", "ca"):
        rows, per, succ, ee = collect_scads(a)
        if per:
            D[("s_" + a, 1)] = (rows, per, succ, G.bills(rows, P), ee)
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
    json.dump(res, open(f"{OUT}/d4-results.json", "w"), indent=1)
    print("written", f"{OUT}/d4-results.json")


if __name__ == "__main__":
    main()
