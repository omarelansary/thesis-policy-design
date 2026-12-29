# The real Executor on practice tasks
AUTH-122 (INT-T-258, INT-T-259). Written before the first request to a model. Setup and fairness rules: `SETUP-2026-12-29.md`. Loader `tools/v5_policy_ws28.py`, connection `tools/rq/executor_link.py`, Executor **1.6.13** as released.

| Part | Tasks | Runs | Purpose |
|---|---|---|---|
| fault check | the 9 development tasks of the earlier fault checks | 9 x 3 models = 27 | faults only |
| practice | the 30 practice tasks on which v5, v5 + programs and the code-only agent already ran (WS24) | 30 x 3 = 90 | first comparison |

One run per task and model. GLM only when no other GLM run is going. No test task is used.

## Checked before, without a model
- 469 tools listed. AppWorld's own solutions of 13 kinds of practice tasks, replayed directly and through Executor (`tools/rq/ws28_equal.py`): **same grading on all 13**, same answers on 576 calls; the one difference listed is a refused call, refused in both.
- The whole agent with a scripted model: manual, search, login, reading, writing, refused call, broken program, long output, loop, unreadable arguments.

## Two decisions added after seeing the prompt
1. **AppWorld's three worked examples are translated for Executor.** They call tools directly (`supervisor__show_profile`), which Executor does not list; unchanged they would teach calls that fail. Each step became the program that makes the same calls, each answer has Executor's form; done by a fixed rule, nothing added. This shows the model Executor's way of addressing tools at once, which is in Executor's favour. All other text of the prompt is the same as for normal search.
2. Unreadable arguments are read as leniently as for v5 + programs. A call of a tool that is not offered gets the words normal search uses.

## What is looked at
Solved tasks, average bill (new input + 0.08 repeated + 4 output, nothing carried over between sessions), bill per solved task; per model, never averaged; intervals by resampling whole task kinds. Against v5 + programs first, then v5 and the code-only agent. Also: how often the manual is read, searches, programs, errors, pauses.

## Prediction (30 tasks; earlier results on the same tasks were known to me)
| Model | Executor solved | v5 + programs (known) | Bill of Executor against v5 + programs |
|---|---|---|---|
| DeepSeek | 25 to 30 | 28 | -20 to +50% |
| GLM | 22 to 29 | 27 | -10 to +80% |
| gpt-oss | 8 to 20 | 21 | 0 to +100% |

Reasons: it is close to a code-only agent with a search, so near it on DeepSeek and GLM; more requests at the start (manual, search, descriptions) and wordy descriptions (every answer carries a wrapper) cost more; gpt-oss is weak at writing code (code-only agent: 68 of 168 on the second test).

## What each outcome means, fixed now
- **Executor solves at least as many and its bill interval lies wholly below that of v5 + programs on a model:** it is better there on practice tasks. This is reported in the first sentence, and no text says that our policy is the cheapest.
- **Intervals include zero:** no difference shown; not "equal".
- Practice results are no result of the thesis. Our agents were developed on tasks of this kind and chose their tools with a history of such tasks (their own kind left out), Executor was not; that favours us and is said beside every figure.
- If it runs without faults of our making, the lead asks the human for its 504 runs on the 168 tasks, **whatever the outcome**. A competitor is not left out because it is good or because it is bad.
- Executor's settings are not tuned on the results. Only a fault of the connection is repaired, and that is written down.

## Prior art
Agents that write programs to call tools are known (code-only agent of AppWorld; arXiv 2607.10569; Pydantic's comparison; the notes in `../literature/`). Search of 29 December: makers of such gateways report 58 to 93% fewer input tokens at 96 to 508 tools with equal success, all by their own tests; **no independent test of Executor and none on AppWorld was found** (two web searches, not a full search). arXiv 2611.19123 compares code mode with plain tool servers; not read yet.

## Comparable runs
`compare_check.py` for Executor against v5 + programs, v5 and the code-only agent before any figure is read. The runs are one day apart; that is named.
