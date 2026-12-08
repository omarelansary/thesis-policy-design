# 2026-12-08 ~17:35 UTC: liveness probe ordered by the human ("go make a probe and test them", INT-T-128)
- One request per model through `tools/stagec_probe.py` (outside the harness; key file and phase file only; ledgers `phase-*/ledger-probe-*.jsonl`, counted against the ceilings: 2 attempts). **No stop flag was cleared; the driver was not restarted.**
- DeepSeek-V4.1-Flash: HTTP 200, reply "OK", 0.32 s. gpt-oss-120b: HTTP 200, reply "OK", 0.37 s. Both models are served.
- Observed limits [O]: **DeepSeek 2 requests/min, 1 parallel, 20,000 tokens/min** (it was 6, 2, 40,000 at 22:57 yesterday and 2, 1, 20,000 at the first minute: the limit moves). gpt-oss 10 requests/min, 2 parallel, 4,000 tokens/min.
- [I] At 2 requests/min and one process, the remaining DeepSeek base (about 6,600 requests) takes about 55 h against about 78 h to the end of 2026-12-11 (margin 23 h minus 6 h required, if the limit does not fall again); the limiter already follows the observed limit. gpt-oss about 26 to 30 h at 5 to 6 requests/min.

## 2026-12-08 17:30 UTC: DeepSeek resumed on the human's word ("resume deepseek first", INT-T-129)
- Stop flag removed; driver restarted (`run dsflash --c1`), spacing x2 kept, limiter following the observed 2 requests/min and 1 parallel. gpt-oss stays held.

## 2026-12-08 21:01 UTC: third HTTP 429 on DeepSeek (second since the resume); DeepSeek HELD again
- Run 17:30 to 21:01 (3.5 h, about 450 attempts, 4.2 requests/min): chunk 1 pass 1 of A1, TA and A1-S finished; X0 chunk 1 and TA and A1-S chunk 2 in progress. Stopped at 21:01:48 on `scds-c1-x0-p1-c1-92`, `retry-after` **5 s**. Processes ended rc 3, driver halted, flag `STOP-deepseek-ai-DeepSeek-V4-1-Flash` in place (not cleared).
- [O] Observed limits at the stop: 6 requests/min, 2 parallel, 40,000 tokens/min; our sends in the 60 s before: about 5 (limiter allows about 5.7). [I] Both 429s since the 22:57 one carry `retry-after` 5, the first-minute one 60: these look like a concurrency or burst limit on the shared key rather than the per-minute count; other users' load is invisible from here [U].
- Tightening made (AUTH-076 allows tightening only; tests pass: limiter, gate, harness, driver): the limiter keeps 70% of the observed request limit when it is at least 4/min and one fewer than the observed parallel limit (at least 1). At 6 and 2: 4.2/min, 1 in flight. Remaining about 6,150 requests: about 24 to 29 h against about 69 h to the end of 2026-12-11.
- Attempts so far 1,320 of 10,700; projection and unplanned rules ok (48 of 900).
