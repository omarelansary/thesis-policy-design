# One objective, and an audit of what we chose (2026-12-25, INT-T-196)

Draft by the lead, not audited. **The human did not approve the objective of section 1 (INT-T-197: too simple, needs more search).** It stays here as a reporting aid only. No new measurement; numbers from the records named.

## 1. The objective
For a policy p, over a stated mix of tasks (new and returning, short and long):

**J(p) = average bill(p) + L x share of tasks not solved(p)**

- The bill counts everything the policy causes: predictor, checks, building of memories or programs.
- L is what one failed task costs, in units of the average task bill. **We do not choose L.** For two policies we report the break-even L*: extra bill divided by extra tasks solved. Below L* the cheaper policy is better, above it the more accurate one.
- Accuracy stays the first condition (REQ-U1206-19): "cheaper at nearly the same accuracy" is said only with the difference in solved tasks and its interval beside it. L* is an aid for choosing, not a proof of maintained accuracy.
- Silent wrong actions are counted separately: a wrong payment costs more than an unfinished task, so one L for both would hide it.

**History.** The human asked on 2026-12-05 to investigate constrained optimisation, Pareto and other formulations. The review of that day listed this form ("net value") and a break-even; it was then used for reporting only, never for choosing modules. That was the lead's omission.

## 2. What the objective says about past choices (point values; small samples)
| Choice | Bill | Solved | Break-even L* |
|---|---|---|---|
| version 2 against v0, DeepSeek | -32% | 79 and 79 of 80 | cheaper, no difference in solved |
| version 2 against v0, GLM | -34% | 76 and 77 of 80 | 27 |
| login names alone, GLM | -23% | 73 and 77 of 80 | **4.5** |
| saved programs on version 2, DeepSeek (estimate, building counted) | -30% | 88 and 90 of 92, both losses silent wrong payments | 14 |
| published check (BlackSwan) on GLM, normal / challenge | +730% / +790% | +7.2 / +6.0 points | 101 / 132 |

[I] Login names on GLM are the weakest choice: worth it only if a failed task costs less than about five average tasks. The bill alone hid this.

## 3. Was published work used before each module was built? (first appearance in the git history; reading may be earlier)
| Module | Built | Decisive work in the records | Verdict |
|---|---|---|---|
| Predict | from AppWorld's own predictor | tool-set completeness 2610.41905: 8 November | before |
| Recall | 22 December | harm of wrong memories 2505.16067: 20 October; conditions of use 2608.22339: 25 December | partly |
| Gather | 24 December 14:53 | HyperTool: 16 October | before |
| Login names | 24 December 14:53, test rules 16:34 | SlotGuard (bare labels lower success): 24 December 22:22 | **after the test** |
| Stop | 24 December 14:53 | published loop guards: 24 December 22:22 | **after the test** |
| Saved programs | 24 December 16:41 | 2611.36322, PACE: 13:20 the same day; that three examples are needed: 25 December | **known, read too shallowly** |
| Condition check | proposed 25 December | BlackSwan 2611.02950: found after the proposal | **after the proposal** |

**Why.** Ideas came from our own logs, and the search then used the words of the solution, which finds support, not rivals. Rule 11 already required the search but nothing checked it.

## 4. Working hypotheses
| Hypothesis | Standing | Tasks |
|---|---|---|
| Declaring predicted tools at the start beats search on demand | supported on DeepSeek and GLM, unresolved on gpt-oss | held-out |
| A control step adds to it | not shown | held-out |
| Remembering the tools of a repeated task saves | supported on DeepSeek alone; on both models on top of the modules | development |
| General lessons as text save | no saving shown on three models | development |
| A user's own history helps | unresolved | simulation |
| Gather saves | supported on DeepSeek and GLM | development |
| Login names save without loss | saving on GLM, a loss is likely; DeepSeek saving unclear | development |
| The corrected stop rule helps | open, replayed only | logs |
| A program from one example can be trusted | refuted | development |
| Missing tools cause the silent failures | holds for gpt-oss, not confirmed for GLM | development |
| A slim refuting check pays | running (WS12) | development |
| **Version 2 beats the default agent, also on new tasks and held-out tasks** | **not tested** | none |

The 21 formal hypotheses in `hypotheses/` still read "proposed"; they were not kept up to date with this work.

## 5. Was the choice of modules greedy?
Partly. Modules were tested alone and together (the whole was as cheap as the parts suggest on DeepSeek, less on GLM), so clashes were looked for. But each was chosen for the bill, designed and tested on the same tasks, on returning tasks only, and failures were only watched, not aimed at. gpt-oss, which solves less than half of the tasks, was left out of the version 2 bill test.
