# Strong search on the second test: results
AUTH-120, AUTH-121. 504 runs (168 tasks x 3 models), all finished on 29 December, 23:28. Protocol, predictions and the meaning of each outcome were fixed before: `PROTOCOL-TEST-2026-12-28.md`. Read only after the last run. Data: `summary-test.json`; program `tools/rq/ws27_analyze.py`.

**Strong search** = the search agent with keywords and meaning joined and ten short lines instead of three full definitions. The other agents' runs are those of the second test (`../ws25/`); none was repeated.

## Answer
**The savings do not come from a weak search.** With v5 + programs the bill is clearly below that of strong search on all three models, with as many or more tasks solved. With v5 it is clear on DeepSeek and gpt-oss; **on GLM the lower bill of v5 is not shown**, only the 43 additional tasks solved.

| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| **Solved of 168:** normal search | 154 | 62 | 87 |
| strong search | 159 | 104 | 88 |
| v5 | 160 | 147 | 114 |
| v5 + programs | 159 | 153 | 115 |
| **Bill per task, thousand units:** normal search | 106.0 | 93.0 | 57.6 |
| strong search | 105.5 | 83.7 | 54.6 |
| v5 | 76.7 | 56.1 | 34.2 |
| v5 + programs | 60.1 | 36.0 | 34.4 |
| **Bill per solved task:** strong search | 111 | 135 | 104 |
| v5 | 81 | 64 | 50 |
| v5 + programs | 64 | 40 | 50 |

| Comparison, bill in % [95% interval]; solved tasks | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| v5 against strong search | **-27 [-34, -20]**; +1 [-5, 6] | **-33 [-61, +24]**; +43 [30, 57] | **-37 [-47, -25]**; +26 [13, 40] |
| v5 + programs against strong search | **-43 [-50, -36]**; 0 [-6, 5] | **-57 [-67, -44]**; +49 [35, 65] | **-37 [-45, -28]**; +27 [13, 42] |
| strong against normal search | 0 [-8, +7]; +5 [-3, 14] | -10 [-40, +35]; **+42 [25, 58]** | -5 [-14, +5]; +1 [-12, 15] |

## By the table fixed before
- DeepSeek and gpt-oss: "the saving does not depend on a weak search", for both versions.
- GLM, v5: not clearly cheaper than strong search (nor than normal search in this test). **The headline number of v5 for GLM is therefore the one against strong search: -33 [-61, +24].** One long session that the server refused is a large part of it; without the most different task it is -52%. For v5 + programs the saving is clear.
- What a better search is worth here: on GLM 42 more tasks solved (step limit reached in 48 instead of 95 tasks); on DeepSeek and gpt-oss no difference shown. A lower bill per task is not shown on any model; per solved task it is lower on GLM (-46 [-67, -11]%).
- **This corrects a possible reading of the second test:** of the 85 more tasks v5 solved than normal search on GLM, about half (42) are also gained by a better search alone.

## Predictions: 11 of 12
Wrong: strong against normal search on GLM, solved: expected -15 to +20, got +42. The better search helped GLM far more than I expected.

## Waiting time (description only; the agents did not run at the same time)
| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| waiting for the model per task, strong search | 43.0 s | 41.6 s | 40.0 s |
| ... v5 | 24.7 s | 20.3 s | 21.2 s |
| ... v5 + programs | 20.5 s | 16.2 s | 20.8 s |
| all searches of strong search, per task | 1.2 s | 0.5 s | 0.8 s |

One search took 0.17 s in the middle, the slowest tenth from 0.27 to 0.36 s. That is 1 to 3% of the waiting for the model; expected was about 1%. The meaning search needed 1,745 requests (44,472 tokens); they are **not in the bill**. All were answered: no search fell back to keywords only. (On DeepSeek 142 further searches repeated a query and needed no request.)

## Limits
- Strong search ran one day after the others; same model names. The laptop's connection broke twice; sessions broken off were started again from the beginning and only finished ones count.
- Three changes at once (order, number of results, short lines): their parts cannot be told apart.
- One run per task; 56 kinds of task; 469 tools; intervals are not corrected for the number of comparisons.
- No comparison here with the code-only agent, which equals v5 + programs on DeepSeek and GLM (`../ws25/`).

## Comparable runs
`compare_check.py` for the three pairs on each model, before reading. It says NOT COMPARABLE AS IT IS for the reasons known from the second test: different share of start text found in the server's cache, and sessions broken off and repeated (2 tasks on GLM, 3 on gpt-oss for strong search). Remedy as fixed: bill with nothing carried over, finished sessions only; after that the sets are COMPARABLE. As measured, with the server's cache: v5 -30, -39, -41%; v5 + programs -46, -61, -38%.
