# All problems, their root causes and their state (phase 3.5)
Kept by the lead; one place, updated whenever a cause is found, refuted or closed (INT-T-216, AUTH-097). Last change 2026-12-26. Repairs: `REPAIRS.md`. **No version 4 is built before the human closes this list.**

## 1. How this is done
- **Material:** all 194 failed runs of version 3 (practice 65, held-out part 1 129) of 837; solved runs are the control. Other versions where stated. Scripts: `tools/rq/ws17_*.py`; data: `ws17/live-*.json` (not committed).
- **A behaviour counts as a cause only if** runs with it fail more often than runs without it in the SAME task, in both halves of the tasks, and there is a mechanism. A share alone is not evidence: 58% of the failed runs left a list unfinished, and 58% of the solved ones too.
- **No rule for one model.** A cause is stated as something the harness, the tools or the server do, so that a repair serves any model with that weakness.
- **Limits:** the halves were cut before counting, but the check half was read soon after the discovery half, so they are not strictly separate. One run per task and version. All tasks are now practice; parts 2 and 3 are closed.

## 2. The problems
Counts: failed runs of version 3 (DeepSeek 26, GLM 42, gpt-oss 126). A run can have several.
| No. | Problem | DS / GLM / gpt | Root cause | State |
|---|---|---|---|---|
| 1 | A needed tool was never shown | 3 / 7 / 75 | nothing says that the list is a selection; most were never searched for | **cause found**, WS16 |
| 2 | Memory copies incomplete lists | part of 1 | a failed session is remembered like a good one | **cause found**, WS16 |
| 3 | Made-up ids | 0 / 1 / 23 runs (13 failed) | in 10 of 24 the listing tool of that app was not in view and the agent had read a same-named list of ANOTHER app without ids (`supervisor__show_payment_cards`); in 9 it was in view and not used | **half open**: why not used when in view |
| 4 | Ordered without looking at the cart | 0 / 6 / 12 | `place_order` acts on a cart that no result mentions; adding a product answers only "added". Same model, same task: solved in 7% and 0% of tasks with it, 75% and 60% without | **cause found**; why some look and others not: open |
| 5 | Left a file behind | 13 / 4 / 0 | "download" sounds like reading but changes the user's files, and the answer is the only sign. In 8 runs this is the ONLY fault. Same model, same task: 4% and 9% against 36% and 82% | **cause found**; partly strictness of the benchmark |
| 6 | Step limit with one call per step | 0 / 0 / 16 | gpt-oss sends one call per step in 100% of its steps, also when told to send three (9 test requests; DeepSeek and GLM send three). Its reasoning says "we'll do three calls". `<\|call\|>` is a documented stop sign, and since August 2025 it ends the generation in the model's published settings | **cause found, likely**: server side not seen |
| 7 | Loops | 0 / 7 / 0 | the server most likely sends a listed name instead of the wanted one (ws17 proposal, section 4); once in a loop, the right tool ends it in 1 of 3 | **likely**; why a loop goes on: open |
| 8 | Counting and comparing in the head | mostly gpt-oss | lists of 50 to 280 entries counted in the reasoning; numbers as answers: right in 86% with small lists, 61% with large ones (GLM 100 and 97%, DeepSeek 91 and 94%) | **likely**; no test inside the same task yet |
| 9 | A silent miss: the tool ignores what it does not know | few | Gather ignores an unknown field; text like `in:outbox is:unread` is taken as plain words; page size changed between two pages skips rows (5 of 2,909 runs of all versions; the 2 of version 3 failed) | **cause found**, plain defects |
| 10 | Condition of the request read wrongly | about 25 | "last", "played so far", "older than 30 days", one item of a set missing; also in runs with everything in view | **open**: to be read one by one |
| 11 | Needed tool in view, not used | 3 / 10 / 33 | mostly follows from 1, 6 and 7 (the run stopped before) | **to be split** |
| 12 | Tasks no run ever solved | 9 / 10 / 10 | 10 tasks; two examples: the repeat day of a one-time alarm, threads outside the default view | **open**: too hard, or our setting |
| 13 | "Done" although wrong | 20 / 36 / 104 | a consequence of 1 to 10, not a cause of its own; end checks failed (WS12, WS16) | **closed as a consequence** |
| 14 | No saving on the first task of a kind | bill | saving comes from Recall; no saving shown without it on held-out part 1 | **open** |
| 15 | Server hiccup | none seen | cannot occur in AppWorld | **closed**: code test only |

41 of the 194 runs show none of the counted behaviours (DeepSeek 2, GLM 14, gpt-oss 25): numbers 8, 9 and 10, and three carts that were looked at but not emptied.

## 3. What they have in common [I]
| General cause | Problems | Consequence for any repair |
|---|---|---|
| **A. Nobody tells the agent what it does not see** | 1, 2, 3, 9 | tools and harness must say when something is missing or ignored |
| **B. The call does not show what it acts on or changes** | 4, 5 | state and side effects must be visible before the change |
| **C. No means to do many things at once or to calculate** | 6, 8 | the harness needs a helper for many equal changes, and for counting |
| **D. The server limits the model** | 6, 7 | to be reported; the comparison between models is also one between servers |
| **E. The model's own reading of the request** | 10 | the part a policy may not be able to repair |

## 4. Refuted on the way
| Idea | Result |
|---|---|
| Agents stop at the first page and miss the rest | same share in solved and failed runs (58%); per tool: 0.78 against 0.67 solved in one half, 0.55 against 0.74 in the other |
| A text search is taken for a complete list | solved with it 60 and 61%, without it 72 and 55%: no steady direction |
| gpt-oss does not want to send several calls | it says it will, and one arrives |
| The agent guesses ids although it had read the right list | my first count mixed two apps; right in 4 of 24 |

## Prior art
Read in full unless marked; (s) = partly as a summary, (r) = search result only.
- **4, 5:** side effects are known: 15.2% of runs of 11 models write something not allowed; asking first cuts that by 52 to 71% and costs 13 to 17 points of success; a list of planned changes costs 2 to 7 points (2610.34167). Checks before an action: 2609.11957 (code, no agent test), JevAct 2610.38620 (s) (+16 points on one benchmark, mixed on another), 2612.05236 (s) (reading the state again helps large models and harms small ones). **None shows the agent the state an action will act on.** AppWorld's tests miss some side effects (2610.09142 (s)); nothing found on leftover carts or downloads.
- **6:** OpenAI's harmony guide (stop sign), change of the published settings on 13 August 2025, users' reports of one call only; no word from the makers. Many calls from one program: 2608.06370 (r) as good or better in 11 of 14 models, 2609.11999 (r) fewer tokens.
- **8:** adding up over many items stays hard even when each item is right, 2603.22608 (r).
- **9:** the same page fault is reported for another AppWorld-type agent (cuga-agent issue 750) (r); no study with numbers found.
- **1, 2, 3, 7:** WS16 and the ws17 proposal.

## 5. What is still to be done before the list can be closed
1. Read the runs of number 10 and the 10 tasks of number 12 one by one, with a solved run beside each.
2. Number 3: why a listing tool in view is not used. Number 4: what makes an agent look into the cart.
3. Number 8: same task, large lists, counted in the head or not.
4. Number 14: where the first task of a kind spends its bill.
5. For each open cause a small prediction first, then a few requests at the critical step of a stored run, no full test.
