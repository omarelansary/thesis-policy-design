# bill_analysis: benchmark-agnostic bill accounting and pre-specified estimators (AUTH-037, Stage 0)

Pure Python, stdlib only. It knows nothing about AppWorld, a model or a provider: it takes per-request usage rows and a price table.
- `accounting.py`: `PriceTable`, `request_bill`, `components`, `bill_by_task`, `reprice_sweep` (cache-read ratio r varied, token counts fixed),
  `cold_first_request` (every task's first agent request priced as uncached).
- `estimators.py`: `ratio_of_totals` (primary), sensitivities `drop_capped_pairs` (a), `winsorise` (b), `geomean_ratio` (c),
  `ratio_of_means_uncapped` (d, the ASSESSMENT 9.6 figure); `cluster_bootstrap`, `bill_ratio_ci`, `success_difference_ci` (percentile
  intervals over clusters, e.g. scenarios); `adjusted_level`, `discordant_tasks`.
- `loaders.py`: the only file that knows an on-disk layout (the harnesses' `trace/calls.jsonl`).
- `test_bill_analysis.py`: 28 tests with hand-computed answers, including edge cases, the refusal paths and a synthetic coverage test. `python3 -I design/package-v5/tools/bill_analysis/test_bill_analysis.py`
- `reproduce_stored.py`: reproduces MiniMax-M3 R3 numbers from `~/r3-work/runs` (git-excluded logs; numbers only): formula = logged cost on
  1,266 requests (residual below 1e-17), totals $3.0406 and $1.3856, ratio 2.194, capped share 18.3%, sensitivity (d) 2.591 (audit 2.59),
  cold bound +22.66% and +0.13%, r-sweep 1.16 / 1.36 / 1.70 / 2.19 / 2.97 / 3.49, interval 1.70 to 2.87 over 19 scenarios.
Refusals instead of guesses (after an independent code review): closed status vocabulary (`ok`, `error`, `timeout`; the stored logs hold only `ok` and `error`), usage with prompt < cached + write, negative or missing fields, rows of several runs in one call, tasks present in only one arm, fewer than two clusters, every task its own cluster under the default key, B < 1,000, a non-finite point estimate, more than 1% non-finite resamples. Intervals return an `Interval(point, low, high, n_clusters, n_tasks, dropped_draws, reliable)`. Every ratio is first arm over second. A failed request costs 0 by convention (a provider may bill a timed-out request, so spend can be understated).
No model request is made by anything here. Reviewer scripts for the same numbers are in `../../inputs/e2e-readiness/`.
Limits: bootstrap intervals undercover below about 30 clusters (reliable=False); the reproduction shows the same arithmetic as earlier work on the same logs, not that a design or benchmark is valid; nothing here validates a benchmark or a policy.
`design_precision.py`: reproducible plug-in simulation of interval half-widths from the stored R3 per-task data (results in `inputs/e2e-readiness/STAGE0-OFFLINE-RESULTS.md` section 7). `loaders.row_from_usage` turns an OpenAI-style usage dict into a row.
