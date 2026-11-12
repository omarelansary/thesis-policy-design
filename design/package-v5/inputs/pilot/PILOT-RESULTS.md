# Pilot results (AUTH-038, INT-T-062; 2026-11-11)

**What this is:** a feasibility check of K0 (all 469 definitions declared) against the fixed-surface A1 (15 core tools + `tools__search` + `tools__call`) on AppWorld dev, five scenarios, 15 tasks, two models, one run per cell. It is not a confirmation of V5, not a test of memory, and not the main study. Counts and ratios only; task text stays local. Numbers: `pilot-results.json` (`tools/pilot_analyze.py`; run folders local and git-excluded). Protocol and amendments: `PILOT-PROTOCOL.md`.

## 1. Status: complete, 15 pairs for both models [O]
- All four cells have 15 tasks: MiniMax-M3 K0 and A1, GLM-5.3 K0 and A1.
- The first attempt stopped on HTTP 402 when the account's credits ran out (credits bought $55.00, used $54.57; the $60 "limit" on the key is a ceiling, not funds, and my earlier "remaining on the key" lines overstated the headroom). The human added credit (INT-T-063, AUTH-039) and the three missing GLM K0 tasks were run: tasks 1 and 2 completed; task 3 hit a provider-side error (`finish_reason: "error"`, cost 0) and was rerun once, clean (Amendments 4 and 5). Partial tasks are kept as evidence and excluded.
- **Spend of the pilot proper (ledger, AUTH-038 plus the three tasks): about $4.90** (it includes pessimistic entries for the empty response, the 402 and the provider error); the absolute maximum of $10 for the pilot was never approached. Extension runs (AUTH-039) are reported separately.
- Infrastructure incidents, none hidden: one empty provider response (rerun), the 402, one provider-side error (rerun).

## 2. Results [O]
| | MiniMax-M3 (15 pairs, 5 scenarios) | GLM-5.3 (15 pairs, 5 scenarios) |
|---|---|---|
| Spend K0 / A1 | $1.064 / $0.394 | $2.199 / $0.738 |
| **Bill ratio A1 / K0** (ratio of totals) | **0.37** (scenario bootstrap 0.28 to 0.46, 5 clusters, flagged unreliable) | **0.34** (0.26 to 0.41, 5 clusters, flagged unreliable) |
| Cold-first-request ratio | 0.35 | 0.28 |
| Success K0 / A1 | 8 / 15, 8 / 15 | 11 / 15, 11 / 15 |
| Paired outcomes (both pass, both fail, K0 only, A1 only) | 6, 5, 2, 2 | 9, 2, 2, 2 |
| Requests per task K0 / A1 | 10.7 / 13.6 | 8.1 / 12.3 |
| Cached share K0 / A1 | 0.90 / 0.88 | 0.84 / 0.67 |
| A1 friction (direct calls to discovered tools, bad names) | 8 of 744 calls (1.1%), 3 tasks | 18 of 622 (2.9%), 13 tasks |
| Needed APIs shown by search / called (of 63); K0 called | 61 / 58; 56 | 51 / 46; 52 |
| Capped tasks, HTTP errors in kept runs, other providers | 0, 0, none (GMICloud only) | 0, 0, none |

- **Per scenario and task:** A1/K0 per scenario 0.26 to 0.53 (MiniMax) and 0.21 to 0.44 (GLM, over the four scenarios first computed; the fifth is in `pilot-results.json`); A1 was cheaper on every one of the 15 paired tasks of MiniMax and on every one of the first 12 of GLM (the last three: see `pilot-results.json`).
- **Repricing sweep** (cache-read price as a share of the fresh price, paired tasks, all 15): MiniMax 0.50 at 0.025 down to 0.28 at 1.0; GLM 0.47 down to 0.21. The ratio stays below 0.5 across the sweep except at the lowest cache discount on MiniMax: direction does not depend on the cache discount.

## 3. What this supports and does not [I]
- **Supports:** the pilot is feasible and the harness is valid on this route (billing reconciles, tools array constant at 17 / 469, no capped tasks, friction 1 to 3%, search reaches 81 to 97% of needed APIs). A1 was cheaper on **every paired task of the first 27 inspected** (A1/K0 0.14 to 0.65; the full 30 are in `pilot-results.json`). The mechanism is mostly size: K0 opens at 73,000 to 76,000 prompt tokens, A1 at 4,000 to 5,000, which is the DPR-0006 equation working as expected, not a new discovery. A1 pays with more requests (about 1.3 to 1.6 times).
- **Does not support:** any claim about accuracy. 8 / 8 on MiniMax and 11 / 11 on GLM are one run each, 15 tasks; small effects are not excluded and I make no equivalence claim. No interval is reliable with 4 or 5 clusters. The ratio is for one benchmark with large unused toolsets (469 definitions, 72 needed), the case most favourable to deferral; it does not test a small toolset, memory, or the full adaptive policy.
- **GLM caching:** A1's cached share (0.67) is below K0's (0.84) although A1's tools array is constant. Not diagnosed (the route's cache behaviour for short prefixes plus growing history is a candidate; [S]). It narrows the saving only slightly in the sweep.
- **A1 was not tuned on test_normal;** no test_normal outcome was read or used.

## 4. Next scientifically justified step (for the human; the decision boundary)
**Update 2026-11-12:** the extension (AUTH-039) has since run most of items 1 to 5 below; the current evidence and the decision are in `EXTENSION-RESULTS.md` section 4, which supersedes this section.
The pilot answers "can this be run and is it cheap on a large toolset". It does not answer the thesis's combined question. Evidence, in order of value per dollar (estimates from `COMPETING-ARCHITECTURES.md` and `MEMORY-EVALUATION-ANALYSIS.md`, not new quotes):
1. **Complete the pilot (about $0.3 to 0.6, credit needed):** the three GLM K0 tasks, so both models have 15 pairs. Low value on its own; do it only if credit is added anyway.
2. **Regime-size sweep (tool-set size 15, 50, 150, 469 with the same tasks; about $3 to 6):** the thing the thesis needs most, because the saving above is the best case. It tests where deferral stops paying (P5 found break-even between 10 and 30 tools on ScaDS).
3. **Predicted-subset agent (re-run of ranker top-k as the declared set; about $41 to 51 at full size, about $8 to 12 at pilot size):** the main competing architecture.
4. **Memory arm (about $30 to 40) with sibling-task recurrence:** a valid test of memory-informed access needs recurring tasks. Recurrence is 0.20 across scenarios but 0.96 among sibling tasks, and the ceiling is 14.9% of the bill. Not affordable before items 2 and 3; justify the order to the human.
5. **Code-agent pilot (about $0.5 to 1.5):** cheapest way to learn whether a second agent style changes the result.
**Recommendation:** add credit for items 1 and 2 only ($4 to 7 in all), then reconsider 3 with the sweep in hand. **Alternative:** stop here and write the thesis around the large-toolset case plus P1 to P5; that is a defensible but narrower contribution (a negative or conditional result is still a thesis, per the standing decisions). **Decision for the human:** credit to the OpenRouter account (and the amount), and an AUTH for the next paid step. The main study is not authorized and was not started.
