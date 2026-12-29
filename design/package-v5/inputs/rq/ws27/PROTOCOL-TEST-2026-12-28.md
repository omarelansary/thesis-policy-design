# Strong search on the 168 tasks of the second test
AUTH-120, INT-T-254. Written on 28 December while the second test (`../ws25/`) was running, before any of its results was read and before the first request of this part. Everything of that protocol stays valid (tasks, bill, three measures, intervals, reading, rules during the test) except what is written here.

## What runs
**Strong search (`a1_strong`)**: the search agent whose search joins keywords and meaning (Qwen3-Embedding-4B, reciprocal rank) and answers with ten short lines; an exact name gives the full definition. Nothing else differs from normal search. The fault check on 9 practice tasks found nothing (`RESULTS-TRIAL-2026-12-28.md`). 168 tasks x 3 models = **504 runs**, with the same task files, prices and speed limits.

**Why:** normal search shows three results. The replay of stored searches (`../ws26/`) showed that this hides needed tools, mostly from gpt-oss. A gain against a weak competitor would be worth little.

## Order
Only after all 3,024 runs of the second test are finished; the runner refuses before. **The second test's results may be read before these runs end. They cannot change anything here: agent, tasks, predictions and reading are fixed now.**

## Comparisons, for each model apart
1. **policy (v5) against strong search**: the question that matters most here;
2. v5 + programs against strong search;
3. strong search against normal search: what the better search is worth.

These come in addition to the eight comparisons of the second test and are not corrected for their number. Main comparison of that test (policy against normal search) stays as written.

## What the outcomes would mean, decided now
| Outcome, per model | Then the thesis says |
|---|---|
| policy cheaper than strong search (interval below 0), no clear loss of solved tasks | the saving does not depend on a weak search |
| policy cheaper than normal search, but not clearly cheaper than strong search | **part or all of the saving came from the weak search; the headline number for this model is the one against strong search** |
| strong search solves clearly more than the policy | said in the same sentence as the bill |
| strong search not better than normal search | a better search does not repair this agent; said for these 469 tools only |

In every text the comparison with strong search stands beside the one with normal search, whatever it shows.

## Predictions
| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| strong against normal search, bill | -20 to +5% | -25 to +15% | -20 to +10% |
| strong against normal search, solved of 168 | -5 to +6 | -15 to +20 | 0 to +25 |
| policy against strong search, bill | -30 to -5% | -55 to -20% | -40 to -10% |
| policy against strong search, solved of 168 | -4 to +12 | +30 to +90 | +10 to +65 |

Reasons: short lines carry less text than three full definitions, but the full definition may cost one more step. The practice sessions of strong search still show GLM repeating a login until the step limit, and this is what costs normal search most of its tasks there. I have seen the number of solved tasks in those 9 practice tasks and nothing of the second test.

**Added before freezing.** After the predictions were written, the self-check of the analysis program showed the bills of the same 9 practice tasks: strong against normal search +3% (DeepSeek), 0% (GLM), +4% (gpt-oss), so not cheaper there; policy against strong search -41, -33 and -26%. Three kinds of task say little, and the predictions are left as they were.

## Weak points, known now
- **Not side by side.** These runs come after the others, on a server that may answer differently. Bills are counted from tokens, so speed does not enter them; a change of the served model would. If the server names another model version than during the second test, this is reported beside the numbers.
- **Three changes at once** (order, number of results, short lines). Their parts cannot be told apart here; the replay speaks to the first two only.
- The requests for meaning are not in the bill (about 25 tokens each); their number and tokens are reported.
- A search that had to fall back to keywords only is counted and reported. If it is more than 5% of searches on a model, the result is given as that of a mixed search.

## Added on 29 December, before the first request: waiting time (INT-T-256, AUTH-121)
The human pointed out that a request for meaning costs time. That was missing here. Now every search of these runs is timed (`tools/v5_policy_ws27t.py`: the same loader with a clock; all requests of a scripted session are the same with and without it). Reported per model: time of the embedding request, time of the whole ranking, and the time spent waiting for the model per task for each agent. **Description, no test:** the agents did not run at the same time, and the server's speed changes. Expected from `LATENCY-2026-12-29.md`: about 0.2 s per search, about 1% of the time spent waiting for the model.

## Correction before the first request, 29 December
The first start refused itself: the gate file named the agent only `a1_strong`, while the program runs it under the name `a1`. Both names are now listed, as in the practice runs. No request had been sent. **At this moment the second test's results had been read** (`../ws25/`); agent, tasks, predictions and reading are the ones frozen on 28 December, only the list of names changed.

**Second correction, a few minutes later.** The clock around the search showed 0.0 s, because AppWorld freezes the usual clock inside a task. The six sessions that had just started were stopped after about two minutes; they are kept, unread and unused (`runs-ws27-test-stopped-clock`). The clock now used is the main program's own (steps of 0.01 s), tested inside AppWorld. All 504 runs start afresh.

## Prior art
As in `PROTOCOL-PRACTICE-2026-12-28.md`: joining both kinds of search is common practice. No claim of novelty.

## Comparable runs
`compare_check.py` for the three pairs before any figure is read. Differences in date are expected and named.
