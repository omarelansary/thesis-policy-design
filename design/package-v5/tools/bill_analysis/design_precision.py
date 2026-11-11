"""Plug-in simulation of the precision of a paired two-arm study, from stored per-task data (no model request).

Takes the MiniMax-M3 R3 arms (all 469 definitions against AppWorld's predicted subset, reasoning on; 57 dev tasks in 19 scenarios,
two runs per arm) as the 'population': a simulated study draws m scenarios with replacement, r runs per arm, computes the success
difference and the bill ratio, and the cluster-bootstrap interval of each; the median half-width over simulated studies is
reported. Caveats, all of them real: resampling 19 scenarios cannot add variance the 19 do not contain; the arms are the R3 pair
(a different contrast from K0 against A1), so this bounds the precision a pair of this kind gives and does not predict A1; train and
test scenarios are assumed to vary like dev; the interval is percentile and undercovers below about 30 clusters.
Run: python3 -I design/package-v5/tools/bill_analysis/design_precision.py
"""
import json
import math
import os
import random
import statistics
import sys
import warnings

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import accounting as A  # noqa: E402
import estimators as E  # noqa: E402
import loaders as L  # noqa: E402

RUNS = os.path.expanduser("~/r3-work/runs")
PRICES = A.PriceTable("MiniMax-M3 on GMICloud (recorded)", 0.24, 0.048, 0.96)
rep = json.load(open(f"{RUNS}/r3-b-repeat-stats.json"))["per_task"]
first = json.load(open(f"{RUNS}/r3-b-reasoning-stats.json"))["per_task"]
b1r = A.bill_by_task(L.load_calls(f"{RUNS}/mm3-b1r-repeat/trace/calls.jsonl"), PRICES)
b2r = A.bill_by_task(L.load_calls(f"{RUNS}/mm3-b2r-repeat/trace/calls.jsonl"), PRICES)
tasks = sorted(rep)
# runs per arm: success and bill per task (first run: stats file; repeat run: per-request logs)
succ = {"A": [{t: rep[t]["B1_first"] for t in tasks}, {t: rep[t]["B1_repeat"] for t in tasks}],
        "B": [{t: rep[t]["B2_first"] for t in tasks}, {t: rep[t]["B2_repeat"] for t in tasks}]}
bill = {"A": [{t: first[t]["B1r_cost"] for t in tasks}, {t: b1r[t] for t in tasks}],
        "B": [{t: first[t]["B2r_cost"] for t in tasks}, {t: b2r[t] for t in tasks}]}
scen = {}
for t in tasks:
    scen.setdefault(E.cluster_of(t), []).append(t)
names = sorted(scen)


def one_study(rng, m, runs, B):
    pick = {a: rng.sample(range(2), runs) if runs < 2 else [0, 1] for a in "AB"}
    ts, sa, sb, ba, bb = [], {}, {}, {}, {}
    for k in range(m):
        s = names[rng.randrange(len(names))]
        for t in scen[s]:
            tid = f"{s}#{k}_{t.rsplit('_', 1)[1]}"
            ts.append(tid)
            sa[tid] = sum(succ["A"][i][t] for i in pick["A"]) / runs
            sb[tid] = sum(succ["B"][i][t] for i in pick["B"]) / runs
            ba[tid] = sum(bill["A"][i][t] for i in pick["A"]) / runs
            bb[tid] = sum(bill["B"][i][t] for i in pick["B"]) / runs
    d = E.success_difference_ci(sa, sb, tasks=ts, B=B, seed=rng.randrange(10**6), min_B=B)
    r = E.bill_ratio_ci(ba, bb, tasks=ts, B=B, seed=rng.randrange(10**6), min_B=B)
    return (d.high - d.low) / 2, (math.log(r.high) - math.log(r.low)) / 2


if __name__ == "__main__":
    S, B = 120, 500
    print(f"plug-in simulation from the R3 MiniMax-M3 pair (reasoning on), {S} simulated studies per cell, bootstrap B={B}")
    print(f"{'scenarios':>9} {'tasks':>6} {'runs':>4} | success diff half-width (points) | bill ratio half-width (+% / -%)")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for m in (19, 30, 44, 49, 56):
            for runs in (1, 2):
                rng = random.Random(1000 * m + runs)
                res = [one_study(rng, m, runs, B) for _ in range(S)]
                hs = statistics.median(x[0] for x in res) * 100
                hr = statistics.median(x[1] for x in res)
                print(f"{m:9d} {3 * m:6d} {runs:4d} | {hs:32.1f} | +{(math.exp(hr) - 1) * 100:.0f}% / -{(1 - math.exp(-hr)) * 100:.0f}%")
