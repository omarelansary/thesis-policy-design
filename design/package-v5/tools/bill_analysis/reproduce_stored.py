"""Reproduce stored MiniMax-M3 R3 numbers with the package and validate it on every stored per-request log.

Reads the git-excluded logs in ~/r3-work/runs and design/package-v5/inputs/*/local (numbers only; AppWorld text is not printed).
No model request. Run: python3 -I design/package-v5/tools/bill_analysis/reproduce_stored.py

What this does and does not show: the expected values come from earlier work (the audit, the checker, ASSESSMENT 7.2 and 9.6, the
statistical reviewer), computed by other code on the SAME logs with the same prices, so it shows that this package does the same
arithmetic, not that the design or the benchmark is valid. Check 1 (formula against the cost the endpoint logged) is the one fully
independent check of the price convention. Check 8 validates the input conventions on all stored logs, error rows included.
"""
import glob
import os
import sys
import warnings

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import accounting as A  # noqa: E402
import estimators as E  # noqa: E402
import loaders as L  # noqa: E402

RUNS = os.path.expanduser("~/r3-work/runs")
PRICES = A.PriceTable("MiniMax-M3 on GMICloud (recorded)", input=0.24, cache_read=0.048, output=0.96)
checks = []


def check(name, got, want, tol):
    ok = abs(got - want) <= tol
    checks.append(ok)
    print(f"{'PASS' if ok else 'DIFF'}  {name}: got {got:.4f}, expected {want:.4f} (tol {tol})")


b1 = L.load_calls(f"{RUNS}/mm3-b1r-repeat/trace/calls.jsonl")   # all 469 definitions, reasoning on, repeat arm
b2 = L.load_calls(f"{RUNS}/mm3-b2r-repeat/trace/calls.jsonl")   # predicted subset, reasoning on, repeat arm (predictor calls included)

# 1. the formula reproduces the cost the endpoint logged, request by request (independent of every earlier analysis)
ok_rows = [r for r in b1 + b2 if r.get("status") in (None, "ok")]
resid = max(abs(A.request_bill(r, PRICES) - r["cost"]) for r in ok_rows)
print(f"1. largest |formula - logged cost| over {len(ok_rows)} billed requests: {resid:.2e} dollars")
checks.append(resid < 1e-9)

# 2. totals and the ratio (earlier figures: R3-B repeat arms, audit, checker)
bill1, bill2 = A.bill_by_task(b1, PRICES), A.bill_by_task(b2, PRICES)
check("2. all-tools total", sum(bill1.values()), 3.0406, 5e-4)
check("   subset total", sum(bill2.values()), 1.3856, 5e-4)
tasks = E.paired_tasks(bill1, bill2)
print(f"   tasks in both arms: {len(tasks)}; scenarios: {len({E.cluster_of(t) for t in tasks})}")
check("   ratio of totals (all/subset)", E.ratio_of_totals(bill1, bill2, tasks), 2.194, 2e-3)

# 3. step-capped runs and the two capped-run sensitivities
cap1, cap2 = A.capped_tasks(b1), A.capped_tasks(b2)
print(f"3. capped runs: all-tools {len(cap1)}, subset {len(cap2)}; subset share of its bill "
      f"{sum(bill2[t] for t in cap2) / sum(bill2.values()):.1%}")
check("   share of subset bill (audit 18%)", sum(bill2[t] for t in cap2) / sum(bill2.values()), 0.18, 0.005)
check("   (d) mean bill per uncapped run, each arm's own capped runs removed (audit 2.59)",
      E.ratio_of_means_uncapped(bill1, bill2, cap1, cap2), 2.59, 0.01)
kept = E.drop_capped_pairs(tasks, cap1, cap2)
print(f"   (a) pairs capped in either arm dropped from both: {E.ratio_of_totals(bill1, bill2, kept):.3f} "
      "(a different estimand from (d), not an error)")

# 4. cold-start bound (checker and audit: +22.66%, +0.13% agent requests only, +5.66% if the predictor call counts)
c1 = sum(A.request_bill(r, PRICES) for r in A.cold_first_request(b1)) / sum(bill1.values()) - 1
c2 = sum(A.request_bill(r, PRICES) for r in A.cold_first_request(b2)) / sum(bill2.values()) - 1
c2p = sum(A.request_bill(r, PRICES) for r in A.cold_first_request(b2, agent_only=False)) / sum(bill2.values()) - 1
check("4. cold bound, all-tools bill rise", c1, 0.2266, 2e-3)
check("   cold bound, subset, agent requests only", c2, 0.0013, 5e-4)
check("   cold bound, subset, predictor call counted (checker 5.66%)", c2p, 0.0566, 2e-3)

# 5. r-sweep against the published figures (ASSESSMENT 7.2 row 4: 1.16, 1.36, 1.70, 2.19, about 3.5 on the earlier arms)
sweep = A.reprice_sweep({"all": b1, "subset": b2}, PRICES)
ratio = {r: sweep["all"][r] / sweep["subset"][r] for r in sweep["all"]}
print("5. all/subset ratio by cache-read ratio (token mix fixed): " + ", ".join(f"r={r}: {v:.2f}" for r, v in ratio.items()))
for r, want in ((0.025, 1.16), (0.05, 1.36), (0.1, 1.70), (0.2, 2.19), (1.0, 3.5)):
    check(f"   published value at r={r}", ratio[r], want, 0.05)

# 6. winsorising and geometric mean (sensitivities b and c)
w1 = E.winsorise(bill1, bill2, k=5.0)
print(f"6. all-tools bills winsorised at 5x the subset median: ratio {E.ratio_of_totals(w1, bill2, tasks):.2f}; "
      f"geometric mean of per-task ratios (all/subset): {E.geomean_ratio(bill1, bill2, tasks):.2f}")

# 7. interval (statistical reviewer, repeat arm alone: +30% / -23% around the ratio, i.e. about 1.69 to 2.85)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")  # 19 clusters: reliable=False, stated below
    iv = E.bill_ratio_ci(bill1, bill2, tasks, B=5000, seed=0)
print(f"7. all/subset ratio {iv.point:.2f}, 95% cluster-bootstrap interval {iv.low:.2f} to {iv.high:.2f} over {iv.n_clusters} "
      f"scenarios, {iv.n_tasks} tasks, dropped draws {iv.dropped_draws}, reliable={iv.reliable}")
check("   lower end (reviewer about 1.69)", iv.low, 1.69, 0.08)
check("   upper end (reviewer about 2.85)", iv.high, 2.85, 0.10)

# 8. input conventions on EVERY stored per-request log, error rows included: closed status vocabulary, prompt >= cached + write,
#    non-negative integers. A violation raises inside components().
files = sorted(glob.glob(f"{RUNS}/*/trace/calls.jsonl") + glob.glob("design/package-v5/inputs/*/local/runs/*/trace/calls.jsonl"))
n_rows = n_err = 0
for f in files:
    rows = L.load_calls(f)
    A.components(rows, PRICES)
    n_rows += len(rows)
    n_err += sum(1 for r in rows if r.get("status") == "error")
print(f"8. {len(files)} logs, {n_rows:,} requests ({n_err} error rows) validated: statuses closed, usage consistent")
checks.append(len(files) > 0 and n_rows > 0)

print("\nALL CHECKS PASS" if all(checks) else "\nSOME CHECKS DIFFER: read the DIFF lines")
sys.exit(0 if all(checks) else 1)
