# Interim look 1 of the full run of pilot P - evidence auditor, 2026-12-20 (read-only; labelled INTERIM)
State at the look: 1,412 of 3,107 task-runs valid (45%), ledger $20.42 (58% of the $35 cap), driver running, 0 holds. Steps done: a1, primary-b8, primary-b0, ctl1, optall-b8. optall-b0 is 45 of 240. Plan 7f0a9c20 unchanged. Nothing was written in ~/r3-work/mp-pilot; outputs are in scratchpad/mp/interim-2026-12-20/ (smoke-report, controls.json, analysis-b8, analysis-b0). Commands: mp_smoke_report.py, mp_driver.py status and controls, mp_analysis.py (B = 4000, seed 0, r = 0.08 cold start). Plan, arms and analysis code were not touched. Exploratory arms are partial or not started: only the primary pair is complete.

## Health [F]
- 36,390 requests recorded; 0 failed requests in any arm; 1 tools_sha; provider name pinned on all; no task with two valid records; 0 provider 400s; 0 retry waits; memory fine (6.5 GB available).
- 27 requests (0.07%) in 2 task-runs (a1-014 task 60d0b5b_3; b8-m_plc-w3-004 task b119b1f_1) were billed 6 to 24 times their computed cost: extra $0.079. All 27 match the price of the second Inferact endpoint `inferact-vllm/fast` (0.9 / 0.085 / 3.65 per million) with relative error 0.000. The pinned name "Inferact vLLM" covers both endpoints. Bill ratios use tokens at r = 0.08, so they are unaffected; the dollar ratios are.
- CORRECTION of my own earlier statement (price messages of 19 Dec): I wrote that the harness stops on any billed-versus-computed difference. It does not. `mp_budget.settle` flags only an unusable billed cost (missing, zero, negative) and ledgers max(computed, billed). A wrong price would have been ledgered, not stopped. The ledger is conservative, so the cap is safe; the run would not have stopped on a price rise.
- Forecast: $0.0145 per task-run so far; $14.6 left to the cap is about 1,000 task-runs: the cap will bind in opt2-b0; optgate-b8, optgate-b0, ctl3 and ctl4 will not run. Drift controls available: ctl1, ctl2 only.

## Primary pair (m_own against m_plc, interleaved, same conditions), bill ratio of totals at r = 0.08 [F], interval = user bootstrap
| Population | Bill ratio | 95% interval | Geometric mean | Dollar ratio | Success difference |
|---|---|---|---|---|---|
| b8 (strong habits) | 0.922 | 0.817 to 1.039 | 0.978 | 0.899 | +0.042 (-0.008 to 0.092) |
| b0 (no habits; honesty check) | 1.069 | 0.978 to 1.157 | 1.077 | 1.084 | +0.008 (-0.025 to 0.042) |
Both intervals contain 1: unresolved. Smallest resolvable effect on this data: 16.0% (b8), 11.4% (b0); design values 13.8 / 21.5 / 29.0%. Leave-one-scenario-out: b8 0.907 to 0.972; b0 1.043 to 1.114.

## Context numbers [F]
- Against A1 (not interleaved with A1): m_own 0.954 (0.885 to 1.025) b8, 1.025 (0.945 to 1.108) b0; m_plc 1.035 b8, 0.959 b0; m_rand 1.053 / 0.975; m_orac (the exact needed tools) 1.021 (0.878 to 1.188) b8, 0.950 (0.867 to 1.043) b0; m_all (12.65 seeds) 1.039, success -0.058 (-0.117 to 0.000).
- Drift control ctl1 (A1 re-run later on the same 20 tasks) / original A1 = 1.214 (0.956 to 1.624). Same arm, different time. With the WS7 finding (same configuration 1.399 across two days) this says contrasts against the early A1 mix drift with effect; the clean contrast is the interleaved one.
- Placebo overlap: in b8, 45% of the placebo's seeds are tools the user also used earlier (162 of 360).
- Mechanism: tools found by search per session b8: m_own 11.26, m_plc 11.22; tools used 4.55 versus 4.74. No visible saving in searching.
- Same arm type (m_plc against A1) differs by 7.6 points between the two populations (1.035, 0.959): noise level of the same order as the effect.

## Reading [I]
Direction fits "memory helps with strong habits and not without" (0.92 against 1.07), but neither interval excludes 1 and the difference of the two was not given an interval here. The oracle seeding gives about 0.95 to 1.02, so the room above any memory rule on this task set is small. This is what the pre-registration expected (pilot can only report unresolved unless the effect is large). Do not state it as a finding until the run ends and the analysis is audited.

## Not checked
Success definition (from the tool); Phase B files (not read); the full-run end state.

## Addendum 2026-12-20: why the oracle arm saves so little (read-only, from the run records; matched tasks against the early A1, so drift applies)
[F] A1 per task: about 110,900 bill units; request mix: search requests 637 of 4,171 (15%) = 13.1% of the bill; output tokens (x4) 38%, fresh prompt 32%, cached (x0.08) 30%. No task reaches 50 requests (max 49): no runaway tail in this set.
[F] Oracle (b8, 120 matched tasks): search requests per task 4.33 -> 2.25 (-48%); units of search requests -31% (14.7k -> 10.2k per task, about -4% of the bill); units of all other requests +7% (95.4k -> 102.2k); seed block about 576 extra prompt tokens in request 1 (about 1.4% of the bill with 23 later cached reads at 0.08). Total ratio 1.021. b0: search units -29%, other -1%, total 0.950.
[F] Remaining oracle searches: 322 (b8) and 342 (b0). Only 5 and 8 returned seeded tools alone; 82 and 88 returned at least one seeded tool. The model uses the seeds; what it still searches for are tools that were not seeded.
[I] Ceiling: removing every search request saves at most about 13% of the bill; the oracle with 3 seeds gets about a third of that, minus about 1.4% for the seed block: about -2% to -4% net expected, observed 1.021 and 0.950. The non-search part moves +7% and -1% for the same arm type: run-to-run noise of 5 to 7 points exceeds the prize. Consistent with M4 (-2% to -4% expected).
[U] How many tools each task needs beyond the 3 seeds in this run (earlier measurement: about 3.7 per solved task); which of the remaining searches were for needed tools and which for documentation.
