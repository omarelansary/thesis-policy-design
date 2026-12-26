# Final test: version 5, version 3 and the default agent on untouched tasks (DRAFT, not authorized)
Lead, 2026-12-26 (AUTH-110). A plan only. **Running it uses up held-out parts 2 and 3 and needs a new yes of the human.**

## Questions
1. Does the candidate, version 5, cost less than the default agent on tasks nobody has tuned on, and how many tasks does each solve?
2. Is version 5 a general policy or a repair for gpt-oss? (version 5 against version 3, `ws20/WHY-DEARER-2026-12-26.md`)

## Design
- **Tasks:** parts 2 and 3, 92 kinds with three tasks each, 276 tasks. The files are not opened before the start.
- **Arms:** default agent `a1`, version 3 `m3_rabk`, version 5 `m5_rabk`, all frozen; files checked by hash before the start.
- **Models:** DeepSeek-V4.1-Flash, GLM-5.3-Flash, gpt-oss-120b on the university's route. One run per task: 2,484 runs.
- **Same days:** the three arms of a task directly after one another, their order changing from task to task.
- **Memory:** as in WS15 (tools of the stored version 0 session of the kind's first task, no grade used), the same file for versions 3 and 5.
- **Time:** WS15 did 423 runs in 2.2 hours, WS20 360 runs in 2.7; so about 13 to 19 hours. The default agent may take longer. The access to the route ends on 31 December.

## The server's cache (added after the human's question)
The server keeps text it has seen; reading it again costs 0.08 instead of 1. Three ways this can mislead:
| Way | Seen before | Here |
|---|---|---|
| An older run of the same task left its start text in the cache | WS20: version 3 found 82% of its first request (DeepSeek), version 5 36% | versions 3 and 5 never ran on these tasks; no trial or practice run uses them |
| One arm warms the cache for the next: versions 3 and 5 send the same predictor request (about 7,400 to 7,900 tokens, 94 to 99% from the cache) | yes | order of the arms changes from task to task; a repeated attempt after a fault is marked |
| The server forgets more on some days or for some arms | cache loss 3 to 10% on gpt-oss and GLM | all arms side by side; `compare_check.py` before any result is read |

**The main bill does not use anything the server says about its cache** (changed after the human's doubt, before any run; `tools/rq/ws21_serverfree.py`). It needs only the token counts of the requests: a task's first request, and the predictor's, count as all new; every later request counts the text of the request before it as cached. That holds because each request begins with the whole request before it.

Tried on stored runs (total change of the bill, `serverfree.json`):
| Same runs, billed | v5 against v3 (WS20): DeepSeek / GLM / gpt-oss | v3 against default (WS14, same days): DeepSeek / GLM / gpt-oss |
|---|---|---|
| **server-free (main)** | +9% / +15% / -28% | -38% / -56% / -29% |
| as measured | +13% / +22% / -30% | -44% / -67% / -40% |
| no cache at all | +15% / +37% / -47% | -47% / -79% / -42% |
| server-free, start text cached | +9% / +18% / -36% | -44% / -64% / -40% |

The cache changes the size, not the direction, in all six comparisons; of the four ways the main one gives the smallest differences. WS14 are practice tasks, mostly repeated kinds; the savings on new tasks were smaller (WS15). The other three ways are reported beside the main one; if one points the other way, the result is called unclear.

**What this cannot remove:** a server that answers differently (load, refusals, another model version). Against it only running side by side helps, and the repeated round of version 3 (WS20: 6 to 14% apart) shows how large ordinary variation is.

## What is reported, for each model apart
1. Solved tasks and bill side by side, with 95% intervals from resampling kinds. No sum of both, no average over models, no margin.
2. Version 5 against the default (main comparison), version 5 against version 3, version 3 against the default.
3. If one version solves more and costs more: the break-even cost of a failed task.
4. **The worst model is named first.** The words "for all models" are used only if version 5 costs less than the default on each, interval below 0.
5. Fixed cuts: tasks where list or stop took part and the others; short and long tasks by the default's bill; steps with several calls. They test the reading "an insurance that pays for models with one call per step".
6. All tasks, and beside it without tasks whose grading contradicts the request; that rule is written before the start.
7. The server-free bill is the main figure; the other three ways of billing beside it. Extreme runs stay in; the result without the dearest task is given as well.

## Predictions, written before
| Bill | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| version 5 against version 3 | +2 to +10% | 0 to +15% | -15 to -30% |
| version 5 against the default | -15 to 0% | -25 to -5% | -45 to -25% |

Solved, version 5 against version 3: within 3 points on DeepSeek and GLM, 3 to 12 points more on gpt-oss.

## What the outcomes would mean
| Outcome | Then the thesis says |
|---|---|
| version 5 cheaper than the default on all three, no clear loss of solved tasks | version 5 is a general policy, with its toll stated |
| version 5 clearly dearer than version 3 on DeepSeek or GLM without more solved tasks | the list pays only for models with one call per step; version 3 is the general core, version 5 its extension |
| version 5 not cheaper than the default on some model | reported as such; no change and no second try on these tasks |

Nothing is changed after the start except a fault of the code, written down.

## Prior art
No new mechanism is proposed. Judging several results without adding them up: `OTHER-FIELDS-2026-12-25.md`, `AREA-CLOSING-AND-OBJECTIVE-2026-12-25.md`. Results beside those without faulty tasks: 2605.26079 (`ws20/PROBLEM-10-2026-12-26.md`).

## Comparable runs
To be checked with `compare_check.py` after the run, for each pair of arms, before any figure is read.

## Limits known beforehand
One benchmark, one route, one run per task (version 3 moved by 6 to 14% between two rounds of 60 tasks). December's results of the default and version 0 on these tasks were analysed in December; versions 2 and later have never seen them.

## Before the start
Write the rule of point 6; a loader that opens parts 2 and 3 for these three arms only; a trial with a mock model.
