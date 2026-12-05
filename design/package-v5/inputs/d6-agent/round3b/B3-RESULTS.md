# B3 results: observational look at the behavioural channel (T3, T4), confirmation half B against predictions B3-1 to B3-6

Estimation only; **non-causal**. Protocol and predictions: `B3-PROTOCOL.md` (commit 2443bad, before half B). Output: `b3-confirmation-B-output.txt` (one run; code hash in the protocol); exploration `b3-exploration-A-output.txt`. Half B: 5,205 session records, 432 clean events from 41 accounts (half A: 700 events, 69 accounts); only 37 definition-increase events from 11 accounts and 62 decreases from 12 accounts in B. Bootstrap over accounts. Labels [F] [I] [U].

## Predictions against results
| | prediction | half B | verdict |
|---|---|---|---|
| B3-1 | increase minus small-change placebo, ln(1+completion) and tool calls per request: \|point\| < 0.10 and intervals include 0 | −0.100 (−0.586 to +0.229); +0.063 (−0.287 to +0.455) | **narrowly missed** (point −0.1004); falsifier (interval excludes 0) did not fire |
| B3-2 | same contrast, tool-error share and end-within-20: both points negative | −0.033 (−0.088 to +0.004); −0.072 (−0.217 to +0.060) | held (intervals include 0) |
| B3-3 | decrease minus placebo: at least 3 of 4 points positive | +0.365; −0.116; +0.050; +0.348 (all intervals include 0) | held (3 of 4) |
| B3-4 | within account × harness slope of ln(requests) on ln D ≥ +0.05, interval above 0 | −0.022 (−0.153 to +0.137) | **falsified** (half A +0.142 (+0.042 to +0.439) did not replicate) |
| B3-5 | slope of mean ln(1+completion) negative | +0.208 (−0.070 to +0.437) | **falsified** (A −0.055) |
| B3-6 | slope of tool-error rate: \|point\| < 0.01, interval includes 0 | +0.009 (+0.001 to +0.018); with first-model groups +0.011 (+0.000 to +0.021) | not met; falsifier fires in the first-model variant (A −0.002) |

## Reading [I]
1. **The logs do not identify the sign of T3 or T4 at the scale that matters.** Two halves of accounts give opposite signs for the dose-response of requests (+0.14, −0.02), completion tokens (−0.06, +0.21) and tool errors (−0.002, +0.009). The event-study contrasts against the placebo have intervals that cross 0 in nearly every cell and are tens of points wide.
2. **Minimum detectable scale.** The reviewer asked what would show the behavioural channel is flat "at the ceiling's scale" (|eps| below about 2% over D from 2k to 20k). Half B's interval for the slope of ln(requests) is ±0.15 per unit ln D, i.e. about ±35% in requests over a tenfold change of D (ln 10 = 2.3); half A's is wider. **The data cannot show flatness at 2%; they exclude only very large effects (roughly more than 30 to 40% of requests per tenfold of D) and only non-causally.** The reviewer's condition for changing its mind is therefore not met, and neither is it refuted.
3. The placebo (small size change) itself shows more tool calls and more endings within 20 requests after a change (A: +0.17, +0.15; B: +0.25, +0.10), so tool-set changes coincide with phase changes of the work; the contrast with the placebo removes part of that but not the selection of which sessions change.
4. What the round does **not** support after this: "the behavioural channel is small" (not shown) and "repricing is sufficient" (not shown). What it does support: the channel cannot be read from this log; the only sign evidence available is the structural-arm contrast of the AppWorld studies (PS: 10.6 requests against 15.5 but 222k prompt tokens against 164k and 12.9k output against 9.3k per task [F, B7 output]: T3 and T4 of opposite sign inside one arm).
5. Not tested: success, abandonment, accuracy; sessions that fail before a request leave no trace; harnesses here rewrite or re-prefix (B2), so no append architecture was observed.
