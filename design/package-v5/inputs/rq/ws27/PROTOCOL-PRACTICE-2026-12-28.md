# Smarter search in the search agent and in the policy: practice tasks
AUTH-120, INT-T-254, INT-T-255. Written before the first run. Loader `tools/v5_policy_ws27.py`, search `tools/rq/policy_modules_search.py`.

**The search:** keywords (unchanged) and meaning (Qwen3-Embedding-4B), joined by reciprocal rank as measured in `../ws26/`. All 469 tools.
| Agent | What it is | Runs |
|---|---|---|
| **strong search** (`a1_strong`) | the search agent; its search uses the joined order and answers with ten short lines, the exact name gives the full definition (version 5's form of answer) | 9 practice tasks of the first trial x 3 models = 27, **only to find faults** |
| **v5 + programs + smarter search** (`m6_join`) | the policy with a program tool, unchanged but for the order of its own search | the 30 tasks of WS24 x 3 models = 90 |

Strong search has three changes against normal search, not two as first said to the human: order, number of results, and short lines instead of full definitions. Ten full definitions would cost over three times the text of today's three and would make the competitor dearer; short lines make it stronger.

## What is looked at
- Faults; number of searches ranked by keywords only because the server did not answer.
- `m6_join` against `m6_tool` of the same day on the same tasks: solved, bill, bill per solved task, per model, with intervals. The embedding requests are counted apart (tokens); they are not in the bill and that is said.

## Prediction
The policy searches rarely (`m6_tool`: 51, 17 and 6 searches in 30 tasks). So **no difference that 30 tasks can show**: bill within 15% either way, solved within 3. A larger difference is first to be suspected as chance of single runs, because one run per task varies by more than that.

## Rule
The smarter search enters the next version of the policy if it has no fault and does not solve more than 3 fewer of 90. It is not claimed as an improvement unless a test shows one; the claim is "the stronger search is used, and its effect was measured".

## Prior art
Joining keyword and meaning search is common (SCOUT/PayPal, others in `../literature/`). No new idea.

## Comparable runs
`compare_check.py` for `m6_join` against `m6_tool` before any figure is read.
