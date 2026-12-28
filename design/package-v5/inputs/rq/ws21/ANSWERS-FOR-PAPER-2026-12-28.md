# Answers to the writing agent's open points (28 December 2026)
Lead. No new run: all from stored runs, computed **after** the final results were seen, so exploratory. Scripts `tools/rq/ws21_{isolate,startlist,slots}.py`; numbers `isolate.json`, `startlist.json`, `slots.json`. Bill: server-free, percent difference; brackets: 95% interval, 4,000 resamples of whole kinds, seed 20. Order everywhere DeepSeek / GLM / gpt-oss.

## 1. "No arm isolates declaring up front": closed, the arm exists
December's version 0 without control (DeepSeek `pol_nocon`; GLM and gpt-oss `pol`, control off) ran beside the default on all 417 held-out tasks, which include the 276 of the final test. In 516 checked task pairs the messages and all settings of the first agent request are the same; only the tool list differs. The predictor's request is in the bill.

| Declaring alone against the default | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| 417 held-out tasks: bill | −1% [−6, +4] | −15% [−23, −5] | +1% [−7, +11] |
| solved, default then declaring | 334, 341 of 414 | 149, 329 | 136, 167 |
| difference in solved | +7 [−9, 23] | +180 [152, 208] | +31 [5, 57] |
| the 276 tasks: bill | −5% [−10, +1] | −25% [−32, −16] | −7% [−15, +2] |
| difference in solved | +2 [−12, 15] | +109 [85, 133] | +16 [−4, 36] |

**What the later repairs add** (138 practice tasks, all versions on one day): version 3 against declaring alone: bill −31% [−43, −18], −34% [−41, −26], −27% [−35, −17]; solved +5 [0, 11], 0 [−7, 7], +21 [9, 34]. On the 276 tasks version 5 (27 December) against declaring alone (mid-December): −22%, −19%, −31%; solved +18, +33, +67. **Other days, so an orientation, not a result**; the default itself moved by +5%, +9%, +2% between these days (all three intervals include 0).

**What the paper may say.** Declaring alone lowers the bill clearly on GLM only, and solves more on GLM and gpt-oss. On DeepSeek and gpt-oss no saving is shown once the server's cache is taken out. Most of the saving comes from the repairs together. No run separates the single repairs on held-out tasks.

**Correction of our own earlier claim.** December's 0.947 and 0.904 were measured with the server's cache; these scripts reproduce them (−5.3%, −9.6%, GLM −29.1%). Version 0's start text was found in the cache more often (68% against 65%, 55% against 43%, 53% against 25%), which helped it. The paper must not quote 0.947 or 0.904 as savings of declaring without this sentence.

## 2. "The predictor's quality is only a proxy": true recall exists on practice tasks
Train and dev tasks carry the benchmark's own `required_apis.json`. Held-out tasks do not, so a proxy stays necessary there.

| Recall of needed tools (all needed tools in the list, % of tasks) | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| **true labels**, 138 practice tasks, predictor alone | 94.5 [92, 97] (80) | 94.9 [92, 98] (83) | 87.2 [83, 91] (59) |
| **true labels**, predictor plus the clock, as in version 5 | 97 (88) | 96 (86) | 93 (73) |
| final test, version 5, proxy sized like the reference solution | 92 [90, 94] (75) | 89 [86, 92] (60) | 73 [69, 77] (33) |
| final test, version 5, proxy "used in half of the solved runs" | 85 (51) | 77 (33) | 62 (17) |

- Precision against true labels, predictor alone: 56, 62, 62%; 5 to 7 tools named, 3.8 needed.
- Final test: 255 of 276 tasks have a proxy (at least two solved runs in December). Both proxies come from December's runs only. More than half of those runs had a predicted list, which can favour the predictor. On practice tasks both came within 1 to 4 points of the true value (`ws6/policy-internals/REPORT.md`).
- The writing agent's own proxy (74, 80, 73%) uses solved default runs of the same model; it is a third definition. Use one in the paper, name it, and put the true-label row first.
- **Weak spot worth a sentence:** on gpt-oss lists taken from an earlier task are worse than fresh predictions (68% against 83%, size proxy).

## 3. The four open slots
- **Without Recall.** Tasks whose list came from the predictor (104, 100, 98 tasks): version 5 against the default −23% [−34, −13], −32% [−46, −16], −34% [−41, −25]; solved +11, +50, +35. So the result does not depend on Recall. This is a split of tasks, not a run with Recall switched off.
- **Predictor settings.** The agent's own model; AppWorld's predictor prompt with its three demonstrations; at most 20 names; temperature 0, seed 100, at most 16,384 output tokens, no reasoning setting sent; one request, no tools, about 7,400 to 7,900 input and 1,560 / 620 / 540 output tokens. Not asked when an earlier task of the same kind supplies the list, except by the check step.
- **Estimator.** Ratio of summed bills over the same tasks; percentile interval from 4,000 resamples of the 92 kinds (three tasks each stay together), seed 20; solved: paired difference in counts, same resamples. No correction for several comparisons, no margin.
- **Side effects** (failed tasks that break a check an agent doing nothing would pass, the grader's `no_op_pass`): default 2, 0, 8; version 3 3, 0, 8; version 5 2, 2, 7 of 276. Version 5 minus default 0 [−3, 3], +2 [0, 6], −1 [−4, 2]: rare everywhere, no difference shown.

## 4. What stays open
Which single repair carries the saving on held-out tasks; how good the list is on held-out tasks against true labels; other benchmarks and routes. The bibliography check belongs to the writing agent.

## Comparable runs
December, declaring against default: same days, tasks, model and settings; the start text was found in the cache unequally, so the server-free bill is used: COMPARABLE with that bill. Practice test (WS14): same day, same remedy: COMPARABLE. Version 5 against declaring alone: other days, NOT COMPARABLE as a result; marked as an orientation.
