---
type: "results-note"
status: "OBSERVATIONS of a second mechanism smoke (2 constructed users, 7 sessions each); nothing here is a finding about memory or an estimate of an effect; no effect reading is made; awaiting the evidence auditor's audit"
authorization: "AUTH-085 (smoke 2 only; INT-T-161)"
---
# Pilot P smoke 2, 2026-12-17: what was run and what it showed

**Run.** `mp_driver.py run`, live, `deepseek/deepseek-v4.1-flash-1214` pinned to Inferact vLLM, price 0.034 / 0.009 / 0.46, hard cap $3 (report-only level $2, never reached). Two constructed users (B2, beta 8, generator seed 18, manifest sha256 eac99089...), 7 sessions each: A1 on all 14 tasks, then **all 12 seeded arms** on the 12 measured sessions = 158 task-runs. **All 12 arms, not the 7 of the human's wish:** the driver's command line cannot plan an arm subset without a code change (the plan builder takes one, the CLI does not), and INT-T-161 allows the 12-arm fallback; the cost is $1.69 instead of about $0.80. Own prefix `smoke2-` (A1 `smoke2-a1-NNN`, arms `smoke2-<arm>-wK-NNN`), own plan (sha256 f8c0ad51...; made by calling `make_plan` with the steps, no code change), own go file `go-smoke2-2026-12-17.json` (AUTH-085), own backup. **State folder:** the live driver accepts only `~/r3-work/mp-pilot`, so the lead **moved smoke 1's folder to `~/r3-work/mp-pilot-smoke1`** (a move; nothing deleted; smoke 1's backup `mp-smoke-backup` unchanged) and ran smoke 2 in a fresh `~/r3-work/mp-pilot`. When the audit is done, smoke 2's folder should be moved to `mp-pilot-smoke2` so the full run starts in an empty `mp-pilot` (not done yet, so the auditor can read it in place). Started 18:14Z, ended 21:57Z; 107 harness processes one at a time; phase B ran throughout and was not touched.

## What the auditor asked for (section 4 of its message)
**1. Seeds offered per arm and session** (seed plan, 12 measured sessions; the requests carried exactly the planned number in every one of the 144 arm tasks):
| Arm | mean | max | zeros | by session (u00 k1-6, then u01 k1-6) |
|---|---|---|---|---|
| m_own | 2.92 | 3 | 0/12 | 3,2,3,3,3,3,3,3,3,3,3,3 |
| m_rand, m_orac | 3.00 | 3 | 0/12 | all 3 |
| m_gate | 2.92 | 3 | 0/12 | 3,2,3,3,3,3,3,3,3,3,3,3 |
| m_gate70c2 | 1.50 | 3 | **4/12** | 0,0,2,0,2,0,2,3,2,3,1,3 |
| m_task | 0.92 | 3 | **8/12** | 0,0,3,2,0,0,3,3,0,0,0,0 |
| m_all | 13.0 | 26 | 0/12 | 5,2,9,6,22,6,23,9,23,9,26,16 |
| **m_plc** | 2.92 | 3 | 0/12 | 2,3,3,3,3,3,3,3,3,3,3,3 |
| **m_plc_own** | 2.83 | 3 | 0/12 | 2,2,3,3,3,3,3,3,3,3,3,3 |
| **m_plc_gate** | 2.83 | 3 | 0/12 | 2,2,3,3,3,3,3,3,3,3,3,3 |
| **m_plc_task** | 0.92 | 3 | 8/12 | same as m_task (0,0,3,2,0,0,3,3,0,...) |
| **m_plc_all** | 8.0 | 16 | 0/12 | 2,2,6,6,6,6,9,9,9,9,16,16 |

Every placebo that has a nonzero match now offered seeds (S1 answered). Zero seeds in m_task / m_plc_task are the task-similarity rule's (cosine threshold 0.2) own zeros, the same sessions in both.
**Shortfall against the matched arm:** m_plc vs m_own, m_plc_own vs m_own, m_plc_gate vs m_gate: 1 session short by 1 tool each (u00 session 1: 2 against 3; one donor session only). m_plc_task: none. **m_plc_all vs m_all: 6 of 12 sessions short, 60 of 156 tools short (38%)**: the pool of the other user's earlier sessions has fewer distinct tools than the user's own record (u00 sessions 1 to 6: 2 vs 5, 6 vs 9, 6 vs 22, 9 vs 23, 9 vs 23, 16 vs 26). With 2 users the pool is one other user; the realised matching of the "all" pair is poor and the pair's count-match claim does not hold in this plan.

**2. Unplaceable seeds: 0** (no task with exception `SeedUnplaceable`; no task exception of any kind). **Own tools: the auditor's expectation "a placebo never offers a tool of the user's own" does not hold, and the rule never promised it** [O]. The pool placebo (`plc_pool`) excludes the user's own *entries* (other users only, other scenario, earlier sessions; asserted in the code), not the user's own *tools*. I checked both: **all 210 placebo seeds came from the other user's earlier sessions (0 exceptions)**, and **27 of 35 m_plc seeds, 27 of 34 m_plc_gate, 10 of 11 m_plc_task and 44 of 96 m_plc_all seeds are tools the user had also executed in an earlier session** (the most common tools are common to all users). Whether the placebo should avoid the user's own tools is a design question for the human and the auditor; it changes what the placebo contrast measures. Not decided here.

**3. Block sizes** (request-1 prompt tokens minus A1's on the same task; characters per token 3.94 to 4.02): m_own 448 mean (max 703); m_plc 412 (681); m_rand 517 (814); m_orac 576 (886); m_gate 448; m_plc_gate and m_plc_own 405 (681); m_gate70c2 204 (362); m_task 156 (681); m_plc_task 119 (418); **m_all 3,009 mean (max 6,151) at 13.0 seeds; m_plc_all 1,668 (max 4,086) at 8.0 seeds**.

**4. Errors, waits, holds.** 4,306 requests: 4,300 ok; 5 HTTP 503 ("workers overloaded"; 3 in one gate70c2 task, 1 in m_plc, 1 in m_plc_gate), **1 HTTP 400**, 0 HTTP 429. Retry waits: 5 of 70 s, each recovered at the first retry. No hold, no spend report. **Memory:** the harness refused to start or paused for memory below the floor 5 times (attempts with exit 6; driver log "memory below the floor; waiting"), always during the phase B and test load; each time the driver waited and ran the tasks later; no task lost, no phase B process touched. **The 400** (m_plc_task, task 60d0b5b_3, request 2): AppWorld logged "Language model returned an invalid function name. Skipping." and the next request then carried an assistant tool call without its tool message; the provider refused it, the task ended `ended_without_complete`, exception None (a valid record). It is the model's malformed call plus the agent's skip rule, not a seed-block effect [I]; it occurred once in 4,306 requests, and in smoke 1 never. **One harness start failure:** `smoke2-m_all-w0-001` exited 1 after 20 s with an empty console log and no request (no spend); cause not found [U]; the driver ran the same two tasks again as `-002` with no loss (it was the first arm launch after the seed-plan hash was added to the go file).

**5. Cost.** Ledger **$1.6925** (billed on ok rows $1.6506 + $0.0419 pessimistic estimates for the 5 + 1 failed requests); billed = computed (largest per-request difference 4e-9); OpenRouter's own record: 4,300 of 4,300 found, provider Inferact vLLM in all, `total_cost` sums to $1.6506 = our billed sum; provider-side usage since the baseline $1.6474 at the last run's end. Per task-run $0.0107 (smoke 1 $0.0081: A1 on 14 tasks costs $0.0120 per task, the seeded arms differ little). The estimate for this run was about $1.3.
**6. tools_sha:** one value, 9c9544714de2 (the same as smoke 1), in all 4,300 requests; provider the pinned one throughout.
**7. Paths and checksums.** Run folders `~/r3-work/mp-pilot/runs/smoke2-*` (107 directories; only `smoke2-m_all-w0-001`, the failed start, has no evaluation), ledger `~/r3-work/mp-pilot/ledger.jsonl` (8,613 rows; sha256 9de081d7ad3af84621061fa754be0fdb23030a6a11d64440acfe8f0de3f44d38, also `ledger.sha256`), backup `~/r3-work/mp-smoke2-backup` (after A1 467 files, after the arms 4,319 files, key files identical), driver log `~/r3-work/mp-smoke2-driver.log` (copy `driver.log`), generation log `~/r3-work/mp-smoke2-genlookup.log`, reading `reading.json`, analysis text `analysis-seeds-blocks.txt`, peak RSS of a harness process 751 to 785 MB (median 765).

## Other observations [O]
- Latency per request: mean 2.5 s, median 1.6, p90 4.8, max 37.4 s. 158 task-runs in 213 minutes of harness time (81 s per task-run); requests per task-run 27.2 (smoke 1: 25.4).
- Cached share of prompt tokens 0.924 to 0.941 in every arm (smoke 1: 0.926 to 0.943). Request-1 cached share is a run-order artefact (rule R1 prices request 1 uncached).
- Driver change: none. The resume checks were not repeated (INT-T-161).
- No effect reading: with 2 users and 6 sessions each the per-arm numbers say nothing about whether memory helps.

Not done, by the limits of AUTH-085: the drift controls, the full run, any change to phase B. Nothing else was started after the smoke ended.
