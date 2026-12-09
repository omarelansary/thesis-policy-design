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

## 2026-12-08 21:27 UTC: DeepSeek resumed again on the human's word ("can you resume ... continue deepseek")
- Flag removed; driver restarted with the new headroom (70% of observed requests/min, parallel minus one). gpt-oss stays held.

## 2026-12-09 05:52 UTC: A1-S process timed out in the limiter (operational defect, not a quota event); driver restarted
- 21:27 to 05:47: 984 attempts (2,304 counted), no 429, no stop flag. At 02:41 `scds-c1-a1s-p1-c3` stopped at task 10 ("the limiter could not admit a request within 30 minutes"): with one request in flight (observed parallel limit 2 minus one) the other two arm processes were served first for 30 minutes. The driver halted only when the others finished (05:47). Chunk 2 pass 1 of A1, TA, A1-S, X0 done; A1-S chunk 3 has 9 of 18 tasks.
- Fix: the admission wait limit is 6 hours (was 30 minutes); limiter tests ALL OK. Driver restarted 05:53 (A1-S 9 remaining tasks, A1 and X0 chunk 3). Throughput was 2.0 requests/min (latency-bound at one in flight): about 5,750 requests remain, about 48 h at 2/min against about 66 h to the end of 2026-12-11 (margin 18 h, 6 h required). If it falls under 6 h the lead reports (options then: parallel 2 again, or a narrower pass 2; the decision would be the human's).

## 2026-12-09 06:00 UTC: fourth HTTP 429 on DeepSeek (third since the first resume); DeepSeek HELD; decision brought to the human
- Driver restarted 05:53; stopped 06:00:47 on `scds-c1-a1s-p1-c3-r2-6`, **`retry-after` 60 s**, flag in place (not cleared). Our counted sends in that 7 minutes: about 22 pending rows (about 3/min; the harness writes the pending row before waiting for the limiter, so the true send rate was lower). Observed limits at the time 6 requests/min, 2 parallel, 40,000 tokens/min; our rate was below 70% of them.
- [O] The `x-ratelimit-model_per_key-remaining-requests` header jumps between 2 and 5 of 6 across consecutive responses of one process while we sent about 2 per minute (05:53 to 05:55; and 21:28 to 21:31 yesterday). [I] The per-key counter includes other users of the shared key (or several proxy replicas with separate counters); our own rate does not control whether a 429 happens. [U] not verifiable from here.
- Pattern of DeepSeek stops: 19:25 (first minute), 22:57, 21:01 (+22 h), 06:00 (+9 h); every one was followed by a restart on the human's word. Attempts 2,323 of 10,700 (unplanned 72 of 900); projection and unplanned rules ok. Remaining about 5,790 requests: about 48 to 58 h at the observed 1.7 to 2.0 requests/min against about 66 h to the end of 2026-12-11: **the margin is 8 to 18 h before counting further stops.**
- Decision for the human (changes a stop rule of AUTH-076 or the programme, so not the lead's): see the report of the same time.

## 2026-12-09 ~06:30 UTC: the human's hypothesis, limits lower by night or in working hours
- Limits seen in the sparse header samples (first 3 responses per process) [O], UTC: DeepSeek 2 requests/min, 1 parallel, 20,000 tokens: 12-07 19:25 to 19:33 and 12-08 17:30 (probe 17:35); 6, 2, 40,000: 12-07 20:22, 12-08 20:08 and the nightly runs to 12-09 05:55. gpt-oss 10, 2, 4,000 at 12-07 19:25 (only sample). [I] If anything the limits are higher in the evening and at night than in the afternoon: the opposite of "reduced by night", and a few samples cannot establish a schedule. The four 429s came at 19:25 (low limit), 22:57, 21:01 and 06:00 (all in the high-limit period), so a higher night limit did not prevent them.
- Added: every response now appends a line to `limits-series.jsonl` (time, status, limits, remaining counters, retry-after) so that a daily pattern can be tested with data. Tests ok.

## 2026-12-09 11:15 UTC: DeepSeek resumed on the human's word ("can you try again deepseek")
- The human reports that ScaDS has said limits are reduced in general until 2026-12-11 (reported by the human; not verified by the lead). The lead keeps the stop rule as is (option 2; no backoff added without the human's choice), so every 429 still stops the model. Driver restarted; gpt-oss held.

## 2026-12-09 11:15 UTC: fifth HTTP 429 on DeepSeek, on the first request after the restart; DeepSeek HELD
- The restart at 11:15:39 UTC (12:15 in the human's working hours, after 5 hours idle) was refused at 11:15:52 on the first request (`retry-after` 60; the 429 response carries no per-key limit headers: `limits-series.jsonl`, first line). Three processes ended rc 3, driver halted, flag in place (not cleared), no new attempt completed (counted attempts 2,323 plus the refused ones).
- [I] Fits the human's report that ScaDS has reduced limits until 2026-12-11 and a working-hours pattern: every long successful stretch so far lay between about 17:30 and 06:00 UTC (12-07 20:22 to 22:57; 12-08 17:30 to 21:01 and 21:27 to 06:00), every immediate refusal in 06:00 to 11:15 UTC. Not established: five 429s, one model, two days.
- Proposal to the human: no restarts in the working-day hours; restart about 17:00 to 18:00 UTC (18:00 to 19:00 in the human's time) and run through the night; or authorise a probe-gated start (one 8-token request every 30 minutes, 2 attempts counted per hour at most, start the driver when one returns 200).

## 2026-12-09 16:32 and 16:35 UTC: two single-request probes of DeepSeek, both HTTP 429 (human: "we may try now")
- Probe 1 at 16:32, probe 2 at 16:34 (after the 60 s `retry-after`): both `Rate limit exceeded for model_per_key ... Limit type: requests`, no limit headers. Ledgers `phase-dsflash/ledger-probe-dsflash-*.jsonl` (2 attempts counted). Nothing else of ours had been sent for 5 hours. [I] The key's DeepSeek request window is exhausted by other traffic, or the limit is currently very low; not under our control. Driver not restarted (three processes would only add refused attempts); stop flag still in place.

## 2026-12-09 18:11 UTC: gpt-oss probe (human: "check gpt oss"): HTTP 200
- One request, reply "OK", 0.39 s; limits 10 requests/min, 2 parallel, 4,000 tokens/min (unchanged since 12-07). Ledger `phase-gptoss/ledger-probe-gptoss-*.jsonl` (1 attempt). gpt-oss stop flag still in place; not restarted (needs "resume gpt-oss").
