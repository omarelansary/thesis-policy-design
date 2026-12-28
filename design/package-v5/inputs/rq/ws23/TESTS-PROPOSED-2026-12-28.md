# Which tests would make our position stronger? (proposal, nothing is authorized or run)
Lead, 2026-12-28 (AUTH-115, INT-T-243). From the six papers read whole (`../ws22/notes/R12.md` to `R14.md`) and our own records.

## Correction first [F]
"No untouched tasks are left" was wrong. The benchmark has a second test set, test_normal: 168 tasks of 56 kinds, no kind shared with any task we built on or tested on. A count over all run folders shows only DeepSeek there, in November, with search on demand, the benchmark's predicted list, the code-writing agent (two rounds each) and all tools (one round); only totals were read (`../../d5/`). **No version of our policy ever ran there, and GLM and gpt-oss never did.** What November showed on DeepSeek, solved of 168:
| | round 1 / 2 | bill against search on demand |
|---|---|---|
| search on demand | 143 / 145 | |
| code-writing agent | 153 / 157 | 1.12 [0.78, 1.56], unclear |
| all tools | 154 / - | search costs 0.86 [0.66, 1.08] of it, unclear, depends on the price of repeated text |
So two statements were wrong as well: that the code-writing agent and loading all tools were seen on practice tasks only, and that loading all tools was dearest in every earlier comparison.

31 December is the end date of our own authorization, not one given by the university; whether the access ends is unknown.

## Done today without a run [F]
The saving of the final test at 27 pairs of prices (repeated text 0 to 1, output 1 to 8 times new text): the policy is cheaper on all three models in every one, every interval below 0. Least favourable (repeated text free, output 1): −17% [−23, −11], −15% [−25, −5], −8% [−15, −1]. After the result was known, so exploratory. `prices.json`, `tools/rq/ws23_prices.py`.

## The test I recommend: one run, five agents side by side, 168 tasks, three models
| Agent | What it answers |
|---|---|
| search on demand | the baseline, again on new tasks |
| **final policy, unchanged** | does the main result hold a second time |
| **search plus our repairs, no early choice** | is choosing early needed at all; never run |
| **code-writing agent** | the largest gap of the claim |
| all tools loaded | the supervisors' question, fewer tools against accuracy; never run beside the policy on test tasks |

- 2,520 runs. The final test did 2,484 in about 16 hours of running; code-writing agents write long outputs, so it may take longer. The switch for "no early choice" and the code-writing agent exist; both need a short trial on practice tasks with GLM and gpt-oss.
- Before the first run, fixed and committed: predictions, the reading of every outcome, the bill. The policy is not changed whatever comes out.
- 56 kinds instead of 92: intervals about 1.3 times wider [I]. Same benchmark, so it does not show that the result holds elsewhere.
- DeepSeek: other agents have been on these tasks, the policy has not. GLM and gpt-oss: untouched.

**What each outcome would mean**
| Outcome | Consequence |
|---|---|
| policy again cheaper and more solved | the main claim rests on two separate test sets |
| repairs alone as good as the policy | early choice is not needed; the claim becomes "remove repeated steps"; the thesis must say so |
| repairs alone clearly worse | early choice is shown to be necessary; second claim becomes a tested one |
| code-writing agent cheaper or better | the claim is limited to agents that work through tool calls, now with numbers |
| all tools cheaper or better on a model | the claim names the prices and models where a small list pays |

## Later, only if wanted
| Test | Why not first |
|---|---|
| catalogue of thousands of tools | would let us say "thousands" from our own data; needs building (the ToolRet collection has 43,215 tools, as descriptions that cannot be run, some overlapping our apps) |
| a second benchmark | the strongest evidence that it holds elsewhere; most work (new connection, new practice tasks) |
| a trained classifier instead of the predictor (TabAgent) | the predictor's own cost is 6 to 7% of the first version's bill, so little to gain |
| open models in the setting of General Agent Evaluation | explains 3 to 13% against 33 to 84% solved; the all-tools agent above answers part of it |
