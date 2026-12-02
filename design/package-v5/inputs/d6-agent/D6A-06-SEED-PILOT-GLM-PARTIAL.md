# D6A-06: P-A seed pilot, GLM-5.3, PARTIAL (protocol D6A-03 + Amendment 1; written 2026-11-30)

**Status:** the run **stopped before the end**: the university API answered HTTP 403 (PermissionDeniedError) from about 04:04 UTC on 2026-11-30 (after a spell of 503s from about 03:00) in every attempt of the loop until 12:25 UTC (28 failed calls over about 8 hours). The protocol stops each run on 403; the wrapper loop nevertheless retried 27 more times at 10 to 20-minute intervals (all 403, every retry a counted request) before I stopped it; the cause (model withdrawn, key or quota change) is not mine to fix (ASK A-3). **Results below are for the sessions done: 142 of 284 sessions (11 of 20 personas; the sessions are processed in persona order, so this is not a random half), 1,294 result rows, 1,348 requests logged.** Not pooled with DeepSeek (D6A-05); estimation only; 11 persona clusters, so the intervals are wide. The analysis was run **once**, on the partial data, because the stop is not caused by the results; if access returns I will finish the run and report the full run as superseding this note, disclosing the second analysis. Labels: [F] computed from our files, [I] interpretation. Outputs: `d6a-seedpilot-glm-partial-output.txt`, `-cost-ci.txt`, `-misses.txt` (the last two exploratory, as for DeepSeek).

## Results, non-core sessions (n = 118 to 120 per arm; replicate 1 only; no replicate 2)
| arm | final hit | search rate | tokens per session | prompt tokens |
|---|---|---|---|---|
| N | 0.475 (0.387 to 0.571) | 0.900 | 2,771 | 847 |
| O | 0.639 (0.566 to 0.713) | 0.849 | 2,529 | 896 |
| M | 0.733 (0.651 to 0.819) | 0.825 | 2,176 | 898 |
| X | 0.550 (0.455 to 0.645) | 0.850 | 2,643 | 907 |
| L | 0.534 (0.467 to 0.607) | 0.864 | 2,902 | 1,005 |

Paired hit differences: O−N +0.160 (+0.067 to +0.248), rescue/harm 27/8; **M−N +0.258 (+0.198 to +0.325), 35/4**; X−N +0.075 (−0.038 to +0.195), 23/14; L−N +0.059 (−0.008 to +0.131), 15/8; **O−X +0.084 (0.000 to +0.165)**, 18/8; **M−X +0.183 (+0.067 to +0.283)**, 28/6. Search rate: O−N −0.050 (−0.149 to +0.039), M−N −0.075 (−0.147 to +0.008). Core-gold sessions (22): all hit in every arm. Seed use h: O 0.338, M 0.417 (0.360 to 0.476), X 0.280, L 0.105; gold in M's seeds 66 of 120, named in 61.

## Predictions of D6A-03 against this partial result (GLM only)
| | verdict | observed |
|---|---|---|
| P1 rescue | **holds** | O +0.160 and M +0.258 (both above the predicted +0.05 to +0.15) |
| P2 search avoided (fall of 0.10 or more; falsifier below 0.05) | **not met, not resolved** | O −0.050, M −0.075; both intervals contain 0; the falsifier line is 0.05 (O sits on it, M above it) |
| P3 tokens | prediction wrong (same as DeepSeek) | tokens −594 per session (M); cost (r = 0.05) M−N −3,213 (−4,590 to −2,009); scaled to 250-token definitions −2,827 (−4,150 to −1,667); output part −3,228, input part +14 (−14 to +43); all of the saving is in completion tokens |
| P4 harm (below 5%; falsifier 8%) | **M holds (3.3%); O 6.7% is above 5% and below 8%** | O 8 of 119 (worse than DeepSeek's 3.7%), M 4 of 120 |
| P5 naive list and placebo | the ±0.03 clause is not met by X (+0.075) or L (+0.059), but their intervals include 0 and 0.03; falsifier (X or L at or above O or M) **does not fire**; **O−X +0.084 (0.000 to +0.165) on GLM, +0.020 on DeepSeek; with sessions truncated in either arm excluded, O−X on GLM is +0.045 (−0.035 to +0.153): not resolved on either model** | M−X +0.183 resolved |

## What differs from DeepSeek, and what does not [I]
- Same sign and similar size for the arms that matter (M−N +0.26 on both; M−X +0.18 here against +0.12; cost saving only in output tokens: −3.2k here against −2.6k).
- O against the placebo: +0.084 (lower bound 0.000) on GLM, which becomes +0.045 (−0.035 to +0.153) when truncated sessions are excluded; +0.020 on DeepSeek. With two models and partial data this is **not resolved**; the user-keyed own store is neither supported nor excluded as a small advantage over other users' same-domain history. This is the result that leaves the user axis open: it is small at most and ATRBench is the source where personal rules were built in.
- The non-specific gain seen on DeepSeek (placebo and naive list raise the hit even when the gold is absent) is **not seen here**: X with gold absent has 10 rescued and 14 harmed (net −4 of 82); L +3 net of 103. These nets are as small as the DeepSeek ones and about the size of run-to-run noise: "any extra tools help" is **not separable from noise on either model**.
- 75 of 1,259 stored answers (6%) ended at the 4,000-token cap and score as misses. **Counted per session, the final answer was truncated in N 19 of 120 non-core sessions (16%), X 21 (18%), L 15 (13%), O 14 (12%) and M 8 (7%)**, so the truncation is unequal across arms (auditor's recomputation). Excluding sessions truncated in either arm: M−N +0.198 (+0.144 to +0.256), O−N +0.121 (+0.038 to +0.205), X−N +0.082 (−0.036 to +0.195), O−X +0.045 (−0.035 to +0.153). The conclusions hold in sign; the effect sizes shrink, and M−N is about 0.06 smaller than the headline.
- Three cells have a SEARCH entry but no second answer (failed calls: N twice, M once) and are scored from the first list; this favours M−N by at most about 0.017 [auditor].
- Compared with DeepSeek: the search-rate drop is smaller (M −0.075 against −0.127) and O's harm is larger. The run covers **10 complete personas and one partial (6 of its 17 sessions)**.
- The 11 personas done are the first 11 in file order; whether the other 9 differ is [U].

## Limits
All the limits of D6A-05, plus: half the sessions, 11 clusters, one replicate, a stop caused by the API rather than by the design.
