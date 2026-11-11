# Pilot results (AUTH-038, INT-T-062; 2026-11-11)

**What this is:** a feasibility check of K0 (all 469 definitions declared) against the fixed-surface A1 (15 core tools + `tools__search` + `tools__call`) on AppWorld dev, five scenarios, 15 tasks, two models, one run per cell. It is not a confirmation of V5, not a test of memory, and not the main study. Counts and ratios only; task text stays local. Numbers: `pilot-results.json` (`tools/pilot_analyze.py`; run folders local and git-excluded). Protocol and amendments: `PILOT-PROTOCOL.md`.

## 1. Status: complete except three tasks, stopped by HTTP 402 [O]
- Complete: MiniMax-M3 K0 and A1 (15 tasks each), GLM-5.3 A1 (15). **GLM-5.3 K0 has 12 of 15** (scenario `6c2c621` missing).
- The last run (GLM K0, scenario `6c2c621`, task 1, request 11 after 10 good requests) was refused with **HTTP 402**, a stop condition (Amendment 4). Not retried. The partial task is excluded from the analysis (kept as evidence).
- **Cause [I]:** the account's own figures, read after the stop without a model request, are credits bought $55.00, used $54.57, so **$0.43 left**. The $60 "limit" on the key (which I had been quoting as "remaining") is a ceiling, not funds. The 402 text itself was not captured, so the cause is probable, not shown. Finishing the three tasks needs credit to be added; **adding funds is a purchase and is not mine to do** (`CLAUDE.md`).
- **Spend, pilot:** ledger $4.12 of the $9.50 cap (includes $0.0443 for the empty response and $0.2355 for the stopped run, both pessimistic); provider-side usage $3.985. Absolute maximum $10: not approached. Failed routing attempt (404): $0 billed.
- Two infrastructure stops, both recorded and not hidden: an empty provider response (rerun once, clean; Amendment 3) and the 402.

## 2. Results [O]
| | MiniMax-M3 (15 pairs, 5 scenarios) | GLM-5.3 (12 pairs, 4 scenarios; A1 also ran the 3 missing tasks) |
|---|---|---|
| Spend K0 / A1 (paired tasks) | $1.064 / $0.394 | $1.543 / $0.471 |
| **Bill ratio A1 / K0** (ratio of totals) | **0.37** (scenario bootstrap 0.28 to 0.46, 5 clusters, flagged unreliable) | **0.31** (0.24 to 0.39, 4 clusters, flagged unreliable) |
| Per-scenario ratio | 0.26 to 0.53 | 0.21 to 0.44 |
| Per-task ratio min / median / max | 0.17 / 0.37 / 0.65 | 0.14 / 0.33 / 0.54 |
| Tasks where A1 cost more | 0 of 15 | 0 of 12 |
| Cold-first-request ratio | 0.35 | 0.25 |
| Success K0 / A1 | 8 / 15, 8 / 15 | 8 / 12 (K0), 11 / 15 (A1; 9 of the 12 paired) |
| Paired outcomes (both pass, both fail, K0 only, A1 only) | 6, 5, 2, 2 | 7, 2, 1, 2 |
| Requests per task K0 / A1 | 10.7 / 13.6 | 7.8 / 12.3 |
| Cached share K0 / A1 | 0.90 / 0.88 | 0.86 / 0.67 |
| A1 friction (direct calls to discovered tools, bad names) | 8 of 744 calls (1.1%), 3 tasks | 18 of 622 (2.9%), 13 tasks |
| Needed APIs shown by search / called (of 63), K0 called | 61 / 58, K0 56 | 51 / 46, K0 43 of 54 |
| Capped tasks, HTTP errors, other providers | 0, 0, none (GMICloud only) | 0, 0, none |

(GLM A1 over all its 15 tasks cost $0.738; the 12 paired tasks cost $0.471.)

- **Repricing sweep** (the cache-read price as a share of the fresh price, paired tasks): MiniMax ratio 0.50 at 0.025 down to 0.28 at 1.0; GLM 0.44 down to 0.19. The ratio is below 0.5 at every price except the lowest on MiniMax. Direction does not depend on the cache discount.

## 3. What this supports and does not [I]
- **Supports:** the pilot is feasible and the harness is valid on this route (billing reconciles, tools array constant at 17 / 469, no capped tasks, friction 1 to 3%, search reaches 81 to 97% of needed APIs). A1 was cheaper on **every one of 27 paired tasks** (A1/K0 0.14 to 0.65). The mechanism is mostly size: K0 opens at 73,000 to 76,000 prompt tokens, A1 at 4,000 to 5,000, which is the DPR-0006 equation working as expected, not a new discovery. A1 pays with more requests (about 1.3 to 1.6 times).
- **Does not support:** any claim about accuracy. 8 / 8 on MiniMax and 8 / 12 against 11 / 15 on GLM are one run each, 15 tasks; small effects are not excluded and I make no equivalence claim. No interval is reliable with 4 or 5 clusters. The ratio is for one benchmark with large unused toolsets (469 definitions, 72 needed), the case most favourable to deferral; it does not test a small toolset, memory, or the full adaptive policy.
- **GLM caching:** A1's cached share (0.67) is below K0's (0.86) although A1's tools array is constant. Not diagnosed (the route's cache behaviour for short prefixes plus growing history is a candidate; [S]). It narrows the saving only slightly in the sweep.
- **A1 was not tuned on test_normal;** no test_normal outcome was read or used.

## 4. Next scientifically justified step (for the human; the decision boundary)
The pilot answers "can this be run and is it cheap on a large toolset". It does not answer the thesis's combined question. Evidence, in order of value per dollar (estimates from `COMPETING-ARCHITECTURES.md` and `MEMORY-EVALUATION-ANALYSIS.md`, not new quotes):
1. **Complete the pilot (about $0.3 to 0.6, credit needed):** the three GLM K0 tasks, so both models have 15 pairs. Low value on its own; do it only if credit is added anyway.
2. **Regime-size sweep (tool-set size 15, 50, 150, 469 with the same tasks; about $3 to 6):** the thing the thesis needs most, because the saving above is the best case. It tests where deferral stops paying (P5 found break-even between 10 and 30 tools on ScaDS).
3. **Predicted-subset agent (re-run of ranker top-k as the declared set; about $41 to 51 at full size, about $8 to 12 at pilot size):** the main competing architecture.
4. **Memory arm (about $30 to 40) with sibling-task recurrence:** a valid test of memory-informed access needs recurring tasks. Recurrence is 0.20 across scenarios but 0.96 among sibling tasks, and the ceiling is 14.9% of the bill. Not affordable before items 2 and 3; justify the order to the human.
5. **Code-agent pilot (about $0.5 to 1.5):** cheapest way to learn whether a second agent style changes the result.
**Recommendation:** add credit for items 1 and 2 only ($4 to 7 in all), then reconsider 3 with the sweep in hand. **Alternative:** stop here and write the thesis around the large-toolset case plus P1 to P5; that is a defensible but narrower contribution (a negative or conditional result is still a thesis, per the standing decisions). **Decision for the human:** credit to the OpenRouter account (and the amount), and an AUTH for the next paid step. The main study is not authorized and was not started.
