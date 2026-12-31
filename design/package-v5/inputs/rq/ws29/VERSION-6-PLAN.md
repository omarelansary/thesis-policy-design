# Version 6 ("lean start"): what it adds, where, why, and what we expect
**State, 30 December 2026: built and tested on 30 practice tasks after this plan was written (AUTH-128, WD-270); results: `../ws31/RESULTS-2026-12-30.md`.** The text below is the plan as it stood before. Evidence behind it: `ANALYSIS-V6-2026-12-30.md`. Names: `../../../NAMES.md`.

**Words used here.** *Prediction request*: one small call to the model before the task that names the tools it will need. *Worked examples*: three solved example tasks that AppWorld puts in front of every task. *First task of a kind*: tasks come in threes that differ only in details; on the first one no earlier tool list can be reused. *v5 + programs*: our policy, in which the agent may write short programs.

## In one sentence
Version 6 is v5 + programs with a cheaper start: the tools it expects are shown as one short line each, and a full description is opened only when it is needed.

## Why it should exist
1. **The start is the largest waste we know.** 38, 40 and 52% of the bill of v5 + programs (DeepSeek, GLM, gpt-oss; 30 practice tasks) is paid for the prediction request, the worked examples and the tool descriptions. For the code-only agent it is 18%.
2. **Most of what we show is not used:** about 20 app tools are described in full, core tools included (22 to 24 tools with our own helpers), and 7 to 9 are used.
3. **The nearest rival is cheap exactly there.** Against code-only the bill of v5 + programs shows no clear difference on two models (second test: +3% [-20, +31], -6% [-20, +10]). On the first task of a kind on DeepSeek we are clearly dearer: +26% [+7, +51].
4. **A stored run already shows that it can work:** code-only with our early choice has a start about half as large as that of v5 + programs, with as many solved tasks on DeepSeek and GLM (27 of the 30 practice tasks; one kind, a bill that exists only as an unreadable PDF, was left out after seeing that it distorts the totals). On gpt-oss, working by code alone solves fewer tasks (11 against 19 of 27). Part of that is strict grading: many of its failures are wrong only in the final answer (on the 168 tasks 25 of 100). Even without them a gap of about 22 of 168 remains, so we borrow the start and not the whole way of working.

## What it adds, and where
| Moment | v5 + programs today | Version 6 | Taken from |
|---|---|---|---|
| Before the task: choosing | the prediction reads all 469 tools, about 7,500 tokens; not needed when a similar earlier task exists | a word search together with the history of training tasks, both without a model, first shortens the list to about 160 (all needed tools kept in 57 of 57 development tasks, an optimistic check, because the weights were set on such tasks; words alone: 66%) | ours |
| Before the task: showing | about 20 app tools with full descriptions | the same tools, one short line each | the code-only agent of AppWorld, as shipped |
| During the task: using a tool | call it directly, or write a program for many calls | the same; a full description is opened when needed | description on demand: AppWorld |
| During the task: planning a step | no rule | second variant only: do in one step all that needs no unseen result | ODFuse, its published rule |
| Backup and guards | search, reuse, refusal of exact repeats, one stop before what cannot be undone | unchanged | ours |

**What does not change:** early choice, reuse, programs, direct calls, search as backup, the same policy for every model. **What it does not promise:** more solved tasks; no common repairable cause was found.

## What we expect (written before anything is built; a judgement, no result)
| Against | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| v5 + programs, bill | -20 to -5% | -18 to -5% | -22 to -5% |
| v5 + programs, solved | no clear difference | no clear difference | no clear difference |
| code-only, bill | no clear difference | lower, perhaps clearly | clearly lower |
| Executor, bill | clearly lower | clearly lower | clearly lower |

Basis: if the start became as small as that of code-only with early choice and nothing else changed, the bill would fall by 23, 18 and 25% (27 practice tasks). Opening descriptions costs extra requests, so we expect less. Exact ranges are fixed in a protocol before the first run.

**What could go wrong:** the agent guesses arguments instead of opening a description; opening costs more steps than it saves; gpt-oss, which searches little, opens too little.

## How it would be tested
1. **ODFuse as shipped**, as a rival never run by us (90 practice runs: 30 tasks, three models).
2. **Version 6** on the same tasks (90).
3. **Version 6 with ODFuse's rule** (90).
4. The better variant against v5 + programs on all 138 practice tasks.
5. Only then, and only with a separate yes: frozen, with written predictions, **once** on the 168 tasks of the second test, saying openly that they were used before.

**A change stays only if the bill falls and solved tasks do not.** If none passes, v5 + programs stays the best candidate. Version 6 is the last version either way.

## What must be said in the thesis if it is used
The short display is AppWorld's, the step rule is ODFuse's. Choosing early in front of a code-writing agent has been tried by others (2611.19123, 2608.02650). Ours are this combination, reuse from similar tasks inside it, and the test. The direction was chosen after seeing the totals of the second test.

## Outcome (31 December 2026)
Step 5 is done: on the 168 used test tasks version 6 with the step rule costs 19, 15 and 16% less than v5 + programs and solves 422 against 427 of 504 (`../ws34/RESULTS-2026-12-31.md`, WD-273). It is the last version.
