# The real Executor on 30 practice tasks: results
AUTH-122. Executor 1.6.13 as released, with the examples that suit it best (`RESULTS-LESSONS-2026-12-30.md`). 90 runs (30 tasks of 10 kinds x 3 models), 30 December, 00:43 to 01:51, all finished; every request answered, no program paused, no run ended by an exception; frozen files unchanged. Protocol and predictions: `PROTOCOL-PRACTICE-2026-12-29.md`. Data: `summary-practice.json`; program `tools/rq/ws28_analyze.py`, written before the runs ended.

**Practice results are no result of the thesis.** Our agents were developed on tasks of this kind and have a history of such tasks (their own kind left out); Executor has not. That favours us in every figure below.

## Answer
**Executor is a strong competitor, much stronger than normal search, and is not better than v5 + programs on any model.** v5 + programs is cheaper on DeepSeek and gpt-oss; on GLM no difference is shown. Solved tasks: no difference shown. **Against v5 without programs, Executor is not shown to be worse on DeepSeek and GLM**; there v5 has the higher bill in this sample.

| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| **Solved of 30:** Executor | 28 | 27 | 19 |
| v5 + programs | 28 | 27 | 21 |
| v5 | 28 | 25 | 18 |
| code-only agent | 30 | 29 | 9 |
| normal search (25 December, context only) | 28 | 10 | 13 |
| **Bill per task, thousand units:** Executor | 59.4 | 41.4 | 38.3 |
| v5 + programs | 50.4 | 34.1 | 28.8 |
| v5 | 73.7 | 121.1 | 23.5 |
| code-only agent | 32.4 | 33.8 | 31.8 |
| normal search (context only) | 97.3 | 63.4 | 47.9 |
| **Bill per solved task:** Executor / v5 + programs | 64 / 54 | 46 / 38 | 60 / 41 |

| Executor against ..., bill in % [95% interval]; solved tasks | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| v5 + programs | **+18 [+4, +36]**; 0 | **+21 [-7, +69]**; 0 | **+33 [+14, +54]**; -2 [-7, 2] |
| v5 | -19 [-32, +1]; 0 | -66 [-83, +28]; +2 [-2, 6] | +63 [+31, +96]; +1 [-3, 5] |
| code-only agent | +83 [+31, +128]; -2 [-6, 0] | +23 [-1, +49]; -2 [-5, 0] | +21 [-6, +68]; +10 [2, 18] |

An interval 0 to 0 for solved tasks on DeepSeek means that the same tasks were solved, not that the two are equal. On GLM one very long v5 task makes the -66%; without it -1%.

## What weakens our side
- **The advantage appears on later tasks of a kind only**, where our agent can reuse the tools of an earlier similar task: Executor's bill there +27 [+7, +56], +51 [+16, +96], +51 [+15, +94]%. On the first task of each kind (10 tasks) no difference is shown: +6 [-7, +15], -10 [-49, +59], +4 [-13, +26]%. Ten tasks are few, and this split was not named in the protocol: description only.
- The code-only agent has the lowest bill of all on DeepSeek, below both.

## How Executor worked
About 3 programs with a search per task on DeepSeek, 2.5 on GLM, 4.5 on gpt-oss; the manual was read in 2 of 90 runs. Programs with an error: 2 of 449, 11 of 344, 29 of 527. Executor's own working time was 3 to 8 s per task. It needs about 2 to 4 more requests per task than v5 + programs, which repeats more text: that is most of its higher bill.

## Predictions: 6 of 6
Solved 25 to 30, 22 to 29, 8 to 20: got 28, 27, 19. Bill against v5 + programs -20 to +50, -10 to +80, 0 to +100%: got +18, +21, +33. The ranges were wide.

## By the meaning fixed before
"Executor better on a model" (as many solved and its interval wholly below v5 + programs): on none. GLM: no difference shown, not "equal". The lead asks the human for Executor's 504 runs on the 168 tasks, whatever this outcome.

## Comparable runs
`compare_check.py` before reading, nine pairs: NOT COMPARABLE AS IT IS, because of different days (Executor 30 December, the others 28 December, normal search 25 December) and different shares of start text in the server's cache. Remedy: bill with nothing carried over; with it the sets are COMPARABLE except for the days, which cannot be repaired here. With the server's cache as measured: +29, +31, +41% against v5 + programs.
