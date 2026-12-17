---
type: "results-note"
status: "OBSERVATIONS of a mechanism smoke (1 constructed user, 7 sessions); nothing here is a finding about memory, an estimate of an effect or a decision; awaiting the evidence auditor's audit"
authorization: "AUTH-084 (smoke only; INT-T-160)"
---
# Pilot P smoke, 2026-12-17: what was run and what it showed

**Run.** `mp_driver.py run` (the build's driver), live on OpenRouter, model `deepseek/deepseek-v4.1-flash-1214`, provider pinned to Inferact vLLM (no fallbacks), price 0.034 / 0.009 / 0.46 $ per million, hard cap $3 (report-only level $2, never reached). One constructed user (B2, beta 8, smoke-only generator seed 17, manifest sha256 2fecf483...), 7 sessions: A1 on all 7 tasks, then 12 seeded arms on the 6 measured sessions = 79 task-runs. No control step (not authorised). Started 15:59Z, ended 17:44Z (the Ctrl-C check included); the harness ran 62 processes, one at a time. Phase B ran throughout and was not touched. Seed-plan sha256 9522281...; plan sha256 c43bbd73...; go file `go-smoke-2026-12-17.json` (AUTH-084). Run folders: `~/r3-work/mp-pilot/runs/` (62 directories), ledger `~/r3-work/mp-pilot/ledger.jsonl` (sha256 in `ledger.sha256`), backup `~/r3-work/mp-smoke-backup/`, driver log `~/r3-work/mp-smoke-driver.log` (copy: `driver.log`), generation lookup log `~/r3-work/mp-smoke-genlookup.log`, reading `reading.json`.

## Numbers [O] (the reading script `mp_smoke_report.py`; no threshold applied)
| Item | Observed |
|---|---|
| Requests, ok / failed | 2,007 ok, 3 failed (all HTTP 503 "Provider returned error"; 0 HTTP 429); 79 task-runs, 25.4 requests per task-run (A1 29.9; the DeepSeek study's 13.6 was used in the estimate) |
| Cost | ledger $0.6387 (billed on ok rows $0.6121 + 3 failed requests at the pessimistic estimate $0.0266); provider-side usage since the baseline $0.6049 at the last run's end; the estimate for the smoke was $0.70 (17 Dec list), cap $3 |
| Billed against computed at the list price | 1.000 in every arm (the 16 Dec over-billing is not present) |
| OpenRouter's own record per request (`mp_genlookup.py`, GET only) | 2,007 of 2,007 found; provider Inferact vLLM in all; their `total_cost` sums to $0.6121 = our billed sum |
| Cached share of prompt tokens | 0.926 to 0.943 in every arm; later requests 0.926 to 0.948 |
| Request-1 cached share | A1 0.267 (first tasks of the day); seeded arms 0.68 (m_all) to 0.985 (arms that offered no seed, so their request 1 equals A1's and was cached by an earlier arm of the same user). Rule R1 prices request 1 as uncached in every arm, so the bill ratios do not depend on this; the raw measured figures do (run order) |
| Latency per request | mean 2.3 s, median 1.5, 90th percentile 4.2, maximum 25.4 s (the estimate assumed 11 s) |
| Wall time | 101 minutes of harness time for 79 task-runs: 77 s per task-run, 3.0 s per request including process start |
| Retry waits | 3 transient failures (503), 2 tasks with a wait (`waits_before` set), 245 s waited in total; none waited out as a hold; no memory pause (0), no HOLD file, no spend report |
| Peak RSS of one harness process | 737 to 761 MB (median 754) |
| Tools array | one `tools_sha` (9c9544714de2) in all 2,007 requests of all arms; provider Inferact vLLM in all |
| Seed blocks (real prompt tokens, request 1 of the arm minus request 1 of A1 on the same task) | m_own 781 mean (max 1,254) at 3.0 seeds; m_all 2,558 mean (max 5,107) at 10.7 seeds (max 22); m_rand 610; m_gate 622; m_orac 467; characters per token 3.8 to 3.9 (the build assumed 3.5, so its token estimates of the m_all block are about 8% high) |
| Seeds that could not be placed | 0 |
| Search log | 409 rows in `trace/searches.jsonl` = 409 search events, 13 arms including A1, with query, ranked results with scores, request index |
| Tasks | every task settled in every arm; no task with two valid records; one killed run (below) |

## The two resume checks [O]
1. **Ctrl-C** (SIGINT to the driver's own pid 2876310, during the first seeded wave): the harness finished its task in hand (`smoke-m_plc-w0-001`, exit 0, 40 requests), the driver ended with exit code 7 ("signal"); restarted, it ran only the tasks without a valid record.
2. **kill -9** (to the harness child pid 2877420 of the new driver, by pid, while it was running `smoke-m_rand-w0-001` with 2 tasks): the driver recorded exit -9, ran the same 2 tasks again as `smoke-m_rand-w0-002`, and went on. The killed directory has no `evaluation.json`; the final set has no task with two valid records and no task missing. The request in flight at the kill may have been billed without a ledger line; the provider-side usage (0.6049) is within 1.2% of the billed sum (0.6121), below it.
Backups: after the A1 step 252 files, after the arms step 2,242 files, key files identical.

## Things the smoke showed that the build did not expect [O] / [I]
- **One user has no donors**: the pool placebos (m_plc, m_plc_own, m_plc_gate, m_plc_task, m_plc_all) and m_gate70c2 offered 0 seeds in all 6 sessions, so those arms ran like A1 and their blocks were not exercised in a live request. The smoke cannot test them with U = 1; a smoke with U = 2 or 3 would (a decision for the human and the auditor, not taken here). m_task offered 0 seeds in 3 of 6 sessions.
- **Requests per task are about 1.9 times the estimate** (25.4 against 13.6), but dollars per task-run ($0.0081 in the ledger) are in line with the estimate ($0.0089): the extra requests are cheap cached ones. Seconds per request are about a quarter of the assumed 11 s. [I] Re-pricing the whole plan on the smoke's per-task-run cost and time gives about $25 and 2.8 days at one process for 3,107 task-runs (one user, placebos without blocks: not a forecast).
- **A 503 outage is handled** by the retry (3 times here); a 429 was never seen.
- The provider-side usage of the key was $110.18 at the baseline (limit $130): the key is shared with other work, and the harness's cross-check of the key's usage against the ledger would stop a run if another process spent on the key during it. The auditor's earlier $0.0012 was before the baseline.

Not done, by the limits of AUTH-084: the drift controls, the full run, any change to phase B. Nothing else was started after the smoke ended.
