# Final review: what we have, what it is worth, and why testing stops here
Lead, 31 December 2026 (INT-T-273, AUTH-133). Written after the last test (`ws34/RESULTS-2026-12-31.md`) and the competitor check made before its results were read (`literature/CHECK-2026-12-31.md`). Not an independent review: the lead reviews its own work here.

> **1 January 2027:** the human chose version 6 as the main policy (WD-277). The text below is of the day before.

## Verdict
1. **The main claim is supported:** a complete tool-access policy lowers the average bill clearly against an agent that searches for tools, and never solves clearly fewer tasks, on three open models.
2. **Recommended main policy: version 6** (chosen early or reused tools, shown as short lines; direct calls or programs; search as backup; guards). It met the rule fixed before the test. The choice is the human's.
3. **"The cheapest agent" must not be said.** On DeepSeek neither ODFuse nor the code-only agent is shown to cost more than version 6 (list price of the thesis), and ODFuse solves more tasks on GLM.
4. **No further test of our own variants is worth doing.** What is missing now is of another kind: another benchmark, a repeat, an outside check.

## The evidence, by strength
| Claim | Evidence | Strength |
|---|---|---|
| Policy against normal search | **276 untouched tasks, version 5, rules fixed before:** bill -29, -44, -37%; solved 246, 247, 177 against 231, 113, 90 | strongest |
| the same, other tasks | 168 tasks: version 5 -28, -40 (not clear), -41%; v5 + programs -43, -61, -40%; version 6 -54, -67, -50% | strong; version 6 was planned after the totals of these tasks were known |
| Not owed to a weak search | version 6 against strong search -54, -64, -47% | strong, same reservation |
| Cheaper than a released product of the kind | version 6 against Executor -38, -34, -40%; solved +4, 0, +49 | strong, same reservation |
| Version 6 better than v5 + programs | bill lower in three sets of tasks: 30 practice (-4, -15, -16), 108 practice (-15, -18 not clear, -14), 168 test (-19, -15, -16) | good: three independent sets of tasks, same sign on every model; a loss of a few solved tasks is not excluded (-5 of 504 [-18, +8]) |
| Early choice protects solved tasks | with it 23 of 324 more solved (practice), 26 of 168 on GLM (test) | clear on GLM, not elsewhere; **no lower bill from it** |
| Why it is cheaper | fewer steps and, in version 6, a shorter start | partly analysed after the results |

## Did we test blindly? An honest account
Since 28 December every run set had a written question, a rule and predictions before the first request, and a competitor or prior-art note.
| Test | Question | What it changed |
|---|---|---|
| Second test, six agents (3,024 runs) | does it hold on other tasks, and against agents that write code? | yes; and it showed that code-only equals us on two models. **"Cheapest" was dropped** |
| Strong search (504) | is our saving owed to a weak search? | no |
| Executor (90 + 504) | can a released product do it as well? | no; much of our lead comes from reuse |
| Version 6 and ODFuse (270 + 648 + 1,008) | is the known waste at the start removable, and does the strongest published rival beat us? | version 6 recommended; ODFuse named as better where it is |
| Early choice off, or switched (648) | does it earn its place? | it stays always on, for solved tasks and not for the bill |
**What was less well done:** ODFuse, a published rival, was run only on 30 December though its paper was known earlier; the spending stop was a side test with little hope; two loaders started with faults of ours (written down, no result touched). The same 168 tasks have now been used for ten agents, so small differences among our own versions there are no longer strong evidence.

## Competitors: where each one stands
| Rival | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| normal search, strong search, Executor | clearly dearer than version 6 | clearly dearer | clearly dearer |
| code-only agent | no clear difference (cheaper for us at 19 of 28 real offers) | clearly dearer | clearly dearer, 48 fewer solved |
| **ODFuse** | **no clear difference; cheaper in this sample** | **9 more solved, clear; more than twice the bill** | clearly dearer at our price, unclear at 17 of 18 real offers; 24 fewer solved |

**On first tasks of a kind (added the same day):** against ODFuse on DeepSeek version 6 is clearly dearer (+24% [+1, +54]); against Executor clearly cheaper on all three models (-31, -31, -30%). Table: `ws34/RESULTS-2026-12-31.md`.

**Not run, and to be said:** 2612.08291 (stored notes and self-made tools before each task, same 168 tasks, one closed model; the nearest new paper for "help from earlier tasks"); HyperAgent 2608.02650; agents with a free shell (2609.11999 reports them clearly better than typed tools on office tasks).
**Not found in the searches:** the whole comparison (complete policy, fixed before, search and strong rivals, bill and solved tasks together, several open models).

## What a critic will say, and the answer
1. *"Version 6 was made after you had seen the test totals."* True, and said beside every number. The design was judged on practice tasks; the only untouched test is version 5's, and it already shows 29 to 44%.
2. *"The step rule is ODFuse's."* True. Ours are the combination, the reuse and the test.
3. *"One benchmark."* True; the largest gap. All statements are about AppWorld with 469 tools.
4. *"Different days."* Version 6 ran two to three days after v5 + programs. On practice tasks, same day, the picture was the same.
5. *"Prices."* Against search, strong search, Executor and v5 + programs version 6 is clearly cheaper at all 91 real offers; against code-only at 76, against ODFuse at 46.
6. *"How does it know that a task is similar?"* In our runs it was told, by the benchmark's task number (found on 31 December, `ws35/WHY-2026-12-31.md`). Results on first tasks are not touched. A word comparison finds 83 of 92 on practice tasks, none wrong.

## What is left
1. **The human:** confirm version 6 as the main policy, or keep v5 + programs.
2. **The supervisors:** the four questions on the slides.
3. **An outside check** of the analysis; the lead has checked only itself.
4. The numbers of 2612.08291 and 2609.37590 checked in the PDFs before they are quoted.
5. The chapters, when the human says so.
