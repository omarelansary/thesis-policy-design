# The real Executor on the 168 tasks of the second test: results
AUTH-123. Executor 1.6.13 as released (sha256 begins 2195e562), with the examples that suited it best on practice tasks. 504 runs, one per task and model, 30 December, 10:14 to 11:57. Protocol, predictions and meanings fixed before the first request: `PROTOCOL-TEST-2026-12-30.md`. Program `tools/rq/ws28_test_analyze.py`, frozen; data `summary-test.json`. Aggregates only. The other agents' runs are those of the second test (28 and 29 December) and of the strong search (29 December).

## Answer
**v5 + programs has a lower bill than Executor on all three models and does not solve clearly fewer tasks on any; on gpt-oss it solves 48 more, on DeepSeek 7 more.** v5 without programs is better than Executor on gpt-oss only; on DeepSeek its bill is not shown to differ (8 more solved), on GLM no difference is shown and its bill is the higher one in this sample. **Executor is clearly cheaper than normal search on every model**, so it is a serious competitor and not a weak one.

| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| **Solved of 168:** Executor | 152 | 150 | 67 |
| v5 + programs | 159 | 153 | 115 |
| v5 | 160 | 147 | 114 |
| code-only agent | 159 | 153 | 68 |
| strong search | 159 | 104 | 88 |
| normal search | 154 | 62 | 87 |
| **Bill per task, thousand units:** Executor | 78.8 | 45.9 | 48.3 |
| v5 + programs | 60.1 | 36.0 | 34.4 |
| v5 | 76.7 | 56.1 | 34.2 |
| code-only agent | 58.2 | 38.5 | 48.6 |
| strong search | 105.5 | 83.7 | 54.6 |
| normal search | 106.0 | 93.0 | 57.6 |
| **Bill per solved task:** Executor | 87 | 51 | 121 |
| v5 + programs | 64 | 40 | 50 |

| Bill in % [95% interval]; solved tasks [95% interval] | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| **1. v5 + programs against Executor** | **-24 [-31, -16]**; +7 [2, 13] | **-22 [-31, -12]**; +3 [-4, 10] | **-29 [-37, -20]**; +48 [32, 64] |
| 2. v5 against Executor | -3 [-10, +5]; +8 [1, 17] | +22 [-22, +109]; -3 [-12, 6] | -29 [-41, -13]; +47 [31, 63] |
| 3. Executor against strong search | -25 [-33, -17]; -7 [-15, 0] | -45 [-60, -28]; +46 [33, 60] | -12 [-21, 0]; -21 [-35, -8] |
| 4. Executor against normal search | -26 [-33, -18]; -2 [-11, 6] | -51 [-62, -39]; +88 [73, 103] | -16 [-25, -5]; -20 [-35, -5] |
| 5. Executor against the code-only agent | +35 [-1, +81]; -7 [-17, 2] | +19 [0, +40]; -3 [-12, 6] | -1 [-16, +18]; -1 [-19, 17] |

Without the task that differs most, comparison 1 is -23, -24, -30%. On GLM one task makes most of v5's higher bill: without it -13% instead of +22%.

## First and later tasks of a kind (named before the runs)
| v5 + programs against Executor, bill in % | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| first task of each kind (56) | **-17 [-27, -6]** | -5 [-22, +18] | -10 [-24, +8] |
| later tasks (112) | -27 [-36, -18] | -29 [-38, -20] | -37 [-46, -28] |

**The advantage in the bill comes mostly from reuse of an earlier similar task.** Without reuse a lower bill is shown on DeepSeek only. On gpt-oss the solved tasks differ already on first tasks: +17 of 56 [8, 26].

## Meaning, by the table fixed before
"Cheaper than a released product of this kind on these tasks" holds for v5 + programs on all three models. For v5 alone it holds on gpt-oss only; elsewhere: no difference shown, never "equal". Beside the number it is said that the advantage on GLM and gpt-oss is shown on later tasks of a kind only.

**What must not be said:** that our agent is the cheapest. The code-only agent, published with the benchmark, has about the same bill as v5 + programs on DeepSeek and GLM (`../ws25/RESULTS-2026-12-29.md`); it fails on gpt-oss, as Executor does (68 and 67 solved against 115).

## Predictions: 11 of 12, and the statement on first tasks failed on DeepSeek
Solved 150 to 163, 138 to 157, 70 to 115: got 152, 150, **67 (below the range)**. v5 + programs against Executor: got -24, -22, -29, all inside. v5 against Executor: -3, +22, -29, inside. Executor against strong search: -25, -45, -12, inside. "First tasks: no difference shown on any model" is **wrong on DeepSeek**. The ranges were wide.

## Faults and what was done
- Two earlier starts of this day (10:04, 10:07) are described in the protocol; nothing of them was read.
- **One gpt-oss run stopped before the model was asked:** our link read Executor's login file before Executor had written it. The fault is ours. By the protocol such a run is no result. Its folder (two tasks, the second one valid) was set aside, its figures not read (`runs-ws28-test-late-login-file`), and both tasks were run again with nothing changed. This can move the solved count of gpt-oss by 2 at most.
- **A slip against "no test task is looked at":** while looking for the cause the lead's screen showed the text of that one task and two task ids. Nothing was changed after it.
- No other run ended by an exception; no request failed; no copy was missing. Programs that ended with an error: 19 of 2,977, 79 of 1,967, 96 of 3,553.

## Weak points
- Not side by side: Executor ran one to two days after the others.
- Our agents were developed on practice tasks and use a history of them; Executor has none.
- Executor's search is by keywords only, as released; its worked examples are ours, chosen among three forms on nine practice tasks. An Executor tuned for as long as our agents could do better.
- One benchmark, three open models, one run per task. No correction for the number of comparisons.

## Comparable runs
`compare_check.py` for all fifteen pairs before the figures were read: NOT COMPARABLE AS IT IS, because no pair shares a day, and the server's cache held different shares of the start text and lost different shares of sent text (up to 7.5 points on gpt-oss). A few GLM and gpt-oss tasks of the older sets were started twice; the analysis takes the finished one. Remedy: bill with nothing carried over, as in every result of the second test; with it the sets are COMPARABLE except for the days, which cannot be repaired. With the cache as measured comparison 1 is -26, -23, -26%; with no cache at all -32, -35, -44%.
