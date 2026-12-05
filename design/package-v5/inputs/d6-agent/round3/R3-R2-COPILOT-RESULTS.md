# R3-R2: results of study S2 (GitHub Copilot coding-agent traces: where the bill sits), confirmation days, against predictions S2-1 to S2-7

Estimation only. Protocol and predictions: `R3-P2-COPILOT-PROTOCOL.md` (commit bbf6b76, written after the weekend exploration and before the five weekdays were opened). Output: `s2-cp-confirmation-weekdays-output.txt` (one run; code hash in the protocol; exploration `s2-cp-exploration-weekend-output.txt`). Data: 2026-06-01 to 2026-06-05, **279,223 sessions, 8,579,148 LLM calls**, 561 shards (bootstrap clusters; no user ids, so sessions of one user may be correlated [U]). Labels [F] [I] [U]. No money, no API request.

## Results [F] (bill proxy at (r, w) = (0.1, 1.25), output weight 5; the first cached tokens of the prefix are allocated to segments in sequence order)
- **Shares of the pooled bill:** History 47.6% (47.3 to 48.0), tool results (FunctionCalls) 21.1% (20.9 to 21.3), output 12.5% (12.3 to 12.7), Context 4.7%, **System 4.4% (4.4 to 4.5)**, Instructions 1.9%, UserMessage 0.7%, IdeState 0.4%. The release has no tool-definition segment, so 4.4% is an **upper bound** on a definitions share in this harness (System median 4,091 tokens, p90 8,297).
- **Session shape:** median 11 calls per session (mean 30.7, p90 80); 56% of sessions have 1 to 15 calls, 29% 16 to 60, 14% 61 or more; **the 14% longest sessions carry 64% of the bill**, the 56% shortest 9%. 32% of sessions use no tool; median 9 tool calls, 4 distinct tool names (2,396 distinct names in all, mostly anonymised custom tools; top 5 names are 74% of calls).
- **By session length** (System | tool results | History): 1 to 15 calls 6.8% | 9.8% | 50.3%; 16 to 60: 4.9% | 22.9% | 41.7%; 61 or more: 3.9% | 22.0% | 49.7%.
- **Cache:** pooled cached share of prompt tokens 85.4% (85.2 to 85.6); mean cached share of a call after a gap of under 30 s 0.897, 30 to 300 s 0.766, **300 to 3,600 s 0.210** (58.5% of those calls have zero cached tokens), over 3,600 s 0.067. 86% of calls follow a predecessor within 30 s; 4% after more than 5 minutes.
- 1.3% of calls did not return Success (113,245 of 8.58 million).

## Predictions against results
| | prediction | result | verdict |
|---|---|---|---|
| S2-1 | System share below 8% | 4.4% (4.4 to 4.5) | held |
| S2-2 | History + FunctionCalls ≥ 50% | 68.7% | held |
| S2-3 | sessions of 61 or more calls carry ≥ 60% of the bill | 64% (exploration 71%) | held (nearer the edge than predicted) |
| S2-4 | cached share 0.80 to 0.93 | 0.854 | held |
| S2-5 | cached share at 300 to 3,600 s at most 0.45 and ≥ 0.35 below the under-30 s bin | 0.210; 0.69 below | held |
| S2-6 | weekday median calls per session within ±30% of the weekend median (10) | 11 | held |
| S2-7 | System share in 1 to 15 call sessions above that in 61 or more calls, non-overlapping intervals | 6.8% (6.7 to 6.9) against 3.9% (3.8 to 3.9) | held |
All seven held on the weekday data, which also shows the weekend-to-weekday shift does not move these quantities much.

## Reading [I]
1. **In the largest public log of one production coding agent the system block (and with it any tool definitions that sit inside it) is at most 4.4% of the bill**, in line with the 5.4% definitions share measured directly in FreeInference (R3-R1). Two independent sources, with different models, harnesses and populations, agree that the tool block is a single-digit share of the pooled bill.
2. **The carried conversation is the bill:** history plus tool results are 69% of it, output 12.5%. The ceiling of any lever on the history and the tool results (clearing, truncating, summarising, caching them better) is an order of magnitude larger than the ceiling of exposure policy (3.7% in R3-R1). This does not say such levers work or hurt accuracy; it says where the money is [I]. D4 (clearing old tool results cost ×2.06) is the only experiment of the project on such a lever. [Lead's correction, audit 4: this is P4, not D4 (`inputs/p4/RESULTS-P4.md`); short tasks; x2.06 is the ratio of totals (mean of ratios x2.12, median x1.52, x1.39 without the five largest tasks, which carry 73% of the excess); accuracy difference not detected; the long-run domain was not tested]
3. **Long sessions carry the bill (64% in 14% of sessions)** but not as extremely as in FreeInference (88% in 34%): Copilot sessions are shorter (median 11 against 34 calls); the regime variable "session length" varies by a factor of three between the two populations, as the closed-form map of G2 treats it.
4. **Idle gaps beyond about 5 minutes lose most of the cache (cached share 0.21)**, a small share of calls (4% follow a gap of over 5 minutes; FreeInference 2%, TraceLab's odd half 4%); this population behaves like a 5-minute lifetime, TraceLab's users like a mix of 5 minutes and 1 hour.

## Limits
One vendor and harness (Visual Studio family), non-enterprise, one week; anonymised models and tools; **no tool-definition segment**, so only an upper bound; no user ids (no recurrence, shard clusters approximate session sampling); no outcomes or accuracy; the composition of "History" (whether earlier tool results are inside it) is not documented [U]; the cache lifetime is the provider's own.
