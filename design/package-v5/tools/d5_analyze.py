"""D5 analysis (DRAFT; AUTH-061; design/package-v5/inputs/d5/D5-PROTOCOL-DRAFT.md, "Analysis"): the held-out run, AGGREGATE ONLY.
Run: python3 -I design/package-v5/tools/d5_analyze.py  ->  design/package-v5/inputs/d5/d5-results.json   (env D5_PREFIX, D5_RUNS, D5_OUT, D5_ARMS override the tag prefix, runs folder, output folder and arms: tests only)
Rules this script keeps (the benchmark's rule for test splits: "use it only for testing your agent and getting the aggregate score; do not look into these tasks or their task-wise evaluation reports"):
  - it reads our own logs only (the request trace and the per-task step records of the harness copy, which hold counts, token numbers and tool-call counts; no task text, no tool-name lists, no outcome of any task);
  - the only outcome it reads is the RUNNING AGGREGATE of each run folder (`evaluation.json`: the ids scored and the number passed); it never prints or writes a per-task outcome (none is stored);
  - its output holds totals, ratios of totals and intervals only: no per-task value, no breakdown by app or by tools needed, no list of tasks at a cap;
  - a request row counts only if its task is DONE (recorded without an exception, or the per-task cost stop, AND scored); the first attempt that completed a task counts it.
Bills are tokens x a fixed price table (DeepSeek-V4.1-Flash 0.2 / 0.02 / 0.6 dollars per million: fresh, cached, output; a stated assumption, the route is free). One pass: no pass-to-pass spread S; the intervals carry the shared code's reliability flag (true with 56 clusters);
statements are descriptive; the shared code's reliability flag (a cluster-count rule) is printed with each interval and is true with 56 clusters, but the intervals stay wide and one pass has no spread S. NOTHING here is a leaderboard score: the benchmark's task and scenario goal completion are not computed (see the protocol, open decision)."""
import collections
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "bill_analysis"))
import groupb_analyze as G  # noqa: E402
import accounting as A  # noqa: E402

RUNS = os.environ.get("D5_RUNS", "design/package-v5/inputs/pilot/local/runs-d5")
OUT = os.environ.get("D5_OUT", "design/package-v5/inputs/d5")
PREFIX = os.environ.get("D5_PREFIX", "d5-ds")
PREFIX2 = os.environ.get("D5_PREFIX2", "d5p2-ds")      # AUTH-067: the second pass (aggregate only: no per-task success is stored, so no flip count)
ARMS = os.environ.get("D5_ARMS", "a1 ps ca k0").split()      # amendment 2: K0 (the all-tools baseline) was added on the human's word
P = A.PriceTable("DeepSeek-V4.1-Flash", 0.2, 0.02, 0.6)


def collect(arm, prefix=None):
    rows, per, passed, scored_n, errors = [], {}, 0, 0, 0
    for d in sorted(glob.glob(f"{RUNS}/{prefix or PREFIX}-{arm}-c*")):
        try:
            st = json.load(open(f"{d}/stats.json"))["tasks"]
            ev = json.load(open(f"{d}/evaluation.json"))
        except Exception:  # noqa: BLE001
            continue
        scored = set(ev.get("scored", []))
        mine = {t for t, r in st.items() if r.get("exception") in (None, "TaskCap") and t in scored and t not in per}
        for t in mine:
            per[t] = st[t]
        # the running aggregate of a folder counts every task that was scored in it and passed; a passed task is always recorded and scored in that folder (a done task is never rerun)
        # amendment 1: before the fix of the end-of-run block, tasks that never ran were "scored" and counted as scoring errors: those entries are scored ids that are not recorded
        phantom = len(scored - set(st))
        passed += int(ev.get("n_pass", 0))
        scored_n += len(scored) - phantom
        errors += max(0, int(ev.get("n_score_errors", 0)) - phantom)
        try:
            rows += [r for r in map(json.loads, open(f"{d}/trace/calls.jsonl")) if r.get("task") in mine]
        except Exception:  # noqa: BLE001
            pass
    return rows, per, passed, scored_n, errors


def totals(rows, per):
    ok = [r for r in rows if r.get("status") == "ok"]
    n = max(len(per), 1)
    pr, ca, co = sum(r["prompt"] for r in ok), sum(r["cached"] for r in ok), sum(r["completion"] for r in ok)
    b = G.bills(rows, P)
    return dict(tasks=len(per), requests=len(ok), requests_per_task=round(len(ok) / n, 2), prompt_per_task=round(pr / n), cached_share=round(ca / pr, 4) if pr else None,
                output_per_task=round(co / n), bill_total=round(sum(b.values()), 4), bill_per_task=round(sum(b.values()) / n, 5),
                tasks_at_a_cap=sum(1 for r in per.values() if r.get("terminated") in ("task_cap", "step_cap")),
                failed_calls=sum(1 for r in rows if r.get("status") == "error"),
                steps_per_task=round(sum(r.get("steps", 0) for r in per.values()) / n, 2))


def main():
    D = {}
    res = {"note": "D5 held-out run on AppWorld test_normal (DRAFT); aggregate only; bills at an assumed price table (route is free); one pass; never pooled with other routes or studies"}
    cov = {}
    for a in ARMS:
        rows, per, passed, scored_n, errors = collect(a)
        if per:
            D[a] = (rows, per, G.bills(rows, P))
            cov[a] = dict(tasks_done=len(per), passed=passed, of_scored=scored_n, scoring_errors=errors)
    res["coverage_and_aggregate_success"] = cov
    res["totals"] = {a: totals(D[a][0], D[a][1]) for a in D}
    res["vs_a1"] = {}
    for x in [a for a in D if a != "a1"]:
        if "a1" not in D:
            break
        tasks = sorted(set(D[x][1]) & set(D["a1"][1]))
        if not tasks:
            continue
        num = {t: D[x][2].get(t, 0.0) for t in tasks}
        den = {t: D["a1"][2].get(t, 0.0) for t in tasks}
        rx = [r for r in D[x][0] if r["task"] in set(tasks)]
        ry = [r for r in D["a1"][0] if r["task"] in set(tasks)]
        sw = A.reprice_sweep({"x": rx, "y": ry}, P)
        res["vs_a1"][x] = dict(tasks_in_both=len(tasks), ratio_of_totals=G.ratio(num, den, tasks),
                               repricing_sweep_ratio={str(r_): round(sw["x"][r_] / sw["y"][r_], 4) for r_ in sw["x"]},
                               cold_first_request_ratio=round(sum(G.bills(rx, P, True).values()) / sum(G.bills(ry, P, True).values()), 4),
                               reading="descriptive: same side of 1 or not; the reliability flag of the shared code is in each interval (true with 56 clusters; the intervals are still wide); one pass, so no spread S and no flip count; a success difference is not classified")
    res["vs_k0"] = {}
    for x in [a for a in D if a != "k0"]:      # amendment 2: each design against the all-tools baseline over the tasks both completed
        if "k0" not in D:
            break
        tasks = sorted(set(D[x][1]) & set(D["k0"][1]))
        if not tasks:
            continue
        num = {t: D[x][2].get(t, 0.0) for t in tasks}
        den = {t: D["k0"][2].get(t, 0.0) for t in tasks}
        rx = [r for r in D[x][0] if r["task"] in set(tasks)]
        ry = [r for r in D["k0"][0] if r["task"] in set(tasks)]
        sw = A.reprice_sweep({"x": rx, "y": ry}, P)
        res["vs_k0"][x] = dict(tasks_in_both=len(tasks), ratio_of_totals=G.ratio(num, den, tasks),
                               repricing_sweep_ratio={str(r_): round(sw["x"][r_] / sw["y"][r_], 4) for r_ in sw["x"]},
                               cold_first_request_ratio=round(sum(G.bills(rx, P, True).values()) / sum(G.bills(ry, P, True).values()), 4))
    # ---- the second pass, if it exists (D5-PASS2-PROTOCOL.md): S per design and the two-pass ratios against A1; no success flips (aggregate-only rule)
    D2 = {}
    for a in [x for x in ARMS if x != "k0"]:
        rows2, per2, passed2, sc2, err2 = collect(a, PREFIX2)
        if per2:
            D2[a] = (rows2, per2, G.bills(rows2, P), passed2, err2)
    if D2:
        res["pass2_coverage"] = {a: dict(tasks_done=len(D2[a][1]), passed_pass2=D2[a][3], scoring_errors=D2[a][4]) for a in D2}
        spread = {}
        for a in D2:
            if a in D:
                both = sorted(set(D[a][1]) & set(D2[a][1]))
                b1, b2 = sum(D[a][2][t] for t in both), sum(D2[a][2][t] for t in both)
                spread[a] = dict(tasks=len(both), S=round(abs(b2 / b1 - 1), 4), bill_ratio_pass2_over_pass1=round(b2 / b1, 3), passed_pass1=cov[a]["passed"], passed_pass2=D2[a][3])
        res["spread_S"] = spread
        res["totals_pass2"] = {a: totals(D2[a][0], D2[a][1]) for a in D2}
        res["two_pass_vs_a1"] = {}
        if "a1" in D2 and "a1" in D:
            for x in [a for a in D2 if a != "a1" and a in D]:
                tasks = sorted(set(D[x][1]) & set(D2[x][1]) & set(D["a1"][1]) & set(D2["a1"][1]))
                mean = lambda arm, t: (D[arm][2][t] + D2[arm][2][t]) / 2
                num = {t: mean(x, t) for t in tasks}; den = {t: mean("a1", t) for t in tasks}
                r = G.ratio(num, den, tasks)
                rows_x = [r_ for r_ in D[x][0] + D2[x][0] if r_["task"] in set(tasks)]; rows_y = [r_ for r_ in D["a1"][0] + D2["a1"][0] if r_["task"] in set(tasks)]
                sw = A.reprice_sweep({"x": rows_x, "y": rows_y}, P)
                Smax = max(spread[x]["S"], spread["a1"]["S"])
                excl = r is not None and not (r["low"] <= 1 <= r["high"])
                res["two_pass_vs_a1"][x] = dict(tasks=len(tasks), ratio_of_totals=r, repricing_sweep_ratio={str(k): round(sw["x"][k] / sw["y"][k], 4) for k in sw["x"]},
                                                  cold_first_request_ratio=round(sum(G.bills(rows_x, P, True).values()) / sum(G.bills(rows_y, P, True).values()), 4),
                                                  rule=dict(distance_from_1=round(abs(r["point"] - 1), 4), larger_S=Smax, interval_excludes_1=bool(excl), stated_as_different=bool(excl and abs(r["point"] - 1) > Smax),
                                                            note="the third condition of the main study's rule (estimates on 57 and 42 tasks agree) does not apply to test tasks; no success flips are stored"))
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(f"{OUT}/d5-results.json", "w"), indent=1)
    print("written", f"{OUT}/d5-results.json")


if __name__ == "__main__":
    main()
