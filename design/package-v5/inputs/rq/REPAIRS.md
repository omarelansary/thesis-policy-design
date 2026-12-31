# All repairs and modules, in one list
## 0. Where every part stands after versions 3 and 4 (2026-12-26)
Verdicts agreed by the human on 2026-12-26 (INT-T-227); version 5 holds the kept and added parts and was tested on 60 practice tasks (WS20, `ws20/RESULTS-2026-12-26.md`): list and stop did their job, gain on gpt-oss only. Causes: `PROBLEMS.md` section 0.
| Verdict | Part | Why |
|---|---|---|
| **Keep** | Predict, Search, Recall, Check, Login names, Gather, Stop message | in version 3; no test spoke against them |
| **Keep** | 9 a refused id names the listing tool | runs with refused ids 17 to 4 on gpt-oss |
| **Keep** | 3, 4, 5, 6, 10 plain defects | code tests |
| **Keep, correct** | Refusing stop (version 3) | overlooked a change made in the same step: 8 wrong refusals in version 4, none in version 3's stored runs. **Corrected** in `tools/rq/policy_modules_next.py` |
| **Keep, clearer words** | 12 stop before an action that cannot be undone | new words tested on 37 stored steps: foreign items dealt with in 18 of 18 answers (old 15), correct orders repeated in 29 of 29 (old 28 of 32) (`ws19/RESULTS-2026-12-26.md`) |
| **Remove** | 2 fresh prediction joined to the remembered list | dearest part, no gain on DeepSeek and GLM |
| **Keep, shorter** | 1, 8, 11 names of other tools always in view, now without arguments | the texts that were to replace it failed; names work (31 of 58 first steps name a missing tool, old 12), without arguments as well (30) at half the length. More solved tasks not shown |
| **Dropped** | names only when needed | comes too late in most cases |
| **Add** | clock always loaded | in the list it was used in 38 of 38 runs, outside it in 7 of 31 (`ws18/OPEN-CAUSES-2026-12-26.md`) |
| **Dropped** | own texts for search and call | tested: gpt-oss searches in 2 of 57 last steps, no change in the first step |
| **Dropped** | no third search after two that found nothing new | 42 of 45 cases are one GLM run, which searched on all the same |
| **Add** | 13 many equal changes: a list (`for_each`) in `tools__call` | gpt-oss sends a list in 75 of 95 steps where it sent one call; no more wrong changes than one by one (9 against 11%). Server setting `required` failed (0 of 93). Still to write: running the list, first item alone, 50 at most, answer per item |

With the names stay: the full definition by exact name, and the sentence on how an unlisted tool is run.

Kept by the lead; one line per idea, updated whenever one is added, tested or dropped (INT-T-213). Last change 2026-12-26. Newest version: 5 (frozen, practice only); what each version is: `POLICY-VERSIONS-2026-12-24.md`.

## 1. In version 3 now
| Part | What it does | Since | Evidence |
|---|---|---|---|
| Predict | picks a short tool list at the start | v0 | WS7, held-out December |
| Search | finds tools outside the list | v0 | same |
| Recall | takes the list from an earlier task of the same kind | v1 | WS8 |
| Check of a wrong list | asks the predictor again after an early search | v1 | WS8 |
| Login names | short name instead of a long login code | v2 | WS10 |
| Gather | reads many pages in one step, returns only wanted fields | v2 | WS10 |
| Stop | message and shorter answers when nothing new comes | v2 | WS10, corrected |
| Refusing stop | an exact repeat of a read is not run | v3 | WS13, WS14: a safeguard, no gain shown |

## 2. Revised for version 4 on 2026-12-26 (built and tested the same day, WS18)
Ordered by cause. No repair is written for one model; the last column says where it helped at stored steps. How the parts were first described: `ws17/VERSION-4-PROPOSAL-2026-12-26.md`.

### 2a. Recommended
| No. | Repair | Cause it removes | Evidence so far | Source |
|---|---|---|---|---|
| 1 | **Reach:** the other tools of the apps in use are listed as text, names with arguments, with the sentence that they exist | the list looks complete: 85 of 194 failed runs lacked a needed tool that was never shown (an upper bound for the gain) | WS16; live test needed | Hermes; TSCG |
| 8 | **Reach:** a search gives up to 10 short lines, an exact name the full definition | wanted tool outside the first 3; three quarters of the definitions unused | WS16 | Hermes; Agent Skills |
| 11 | **Reach, new:** every refusal and every repeat says how a tool outside the list is run | GLM's loops | 7 of 14 steps reach the right tool, without 0; the tool itself in the list 11 of 14, but that breaks the cache | own test |
| 9 | After a wrong id, the answer names the tools that list this id | the error does not say where ids come from | gpt-oss 0 to 12, GLM 10 to 16, DeepSeek 17 to 19 of 19 steps | own test; 2609.35381, In-N-Out |
| 2 | Remembered list joined with a fresh prediction | memory copies the incomplete list of a failed session | WS16; live test needed | own logs |
| 12 | **State before an action that cannot be undone:** a changing tool that acts on stored items its arguments do not name is stopped once if these items were not looked at in this run; the answer shows them ("Not run yet ... shows now: ... Call it again to run it on exactly these"). Which tools: asked once from the descriptions, before any run; 15 of 200 changing tools, same answer from three models | ordered without looking at the cart | 16 of 16 wrong orders corrected (GLM 7, gpt-oss 9; one general sentence, no word about carts); of 22 correct calls 20 go through, 2 open, none lost, at one or two more steps. It would stop 39 of 194 failed and 28 of 643 solved runs. **Limit:** the part "cannot be undone" was added after a stop did harm when playing music (2 of 12 lost); not yet tested on new steps | own test; definition from 2611.02527; price of previews 2610.34167 |
| 3, 4, 5, 6, 10 | Plain defects: exact name finds its tool; a hidden tool called by its name is run; Gather reports unknown fields and keeps the page size; a failed read is repeated once; AppWorld's names move into an adapter | silent misses, dependence on AppWorld | code tests are enough | Hermes; 2611.11581; MCP |

### 2b. Promising, not ready
| No. | Repair | Why not yet |
|---|---|---|
| 13 | **One call for many equal changes** (Gather for changes) | saves steps for any model, most for one call per step (16 runs of gpt-oss at the limit). One mistake would be repeated many times; needs its own search |

### 2c. Dropped or parked by the causes
- **The leftover file (was part of 12), dropped as a repair:** told that the call saves a file that stays, DeepSeek downloads again in 6 of 11 steps, without the sentence in 9 of 11; deleting the file afterwards does not help either, because the attachment's record and a folder have changed. The default agent does it too (8 of 14 runs, version 3 11 of 15), GLM and gpt-oss hardly ever. It is a habit of one model and partly strictness of the benchmark; reported as a limit.
- **Parked, not dropped (corrected the same day):** a helper for counting. The first test stopped at 40 rows; from 90 entries on GLM (11 of 20) and gpt-oss (16 of 20) do fail. It would serve 3 of 194 failed runs, so it waits.
- No. 7 (does the university's server force names?): answered. GLM sends only listed names on 8 servers.
- A note "this search is ranked, not sorted by date": a peculiarity of AppWorld's search, 4 failed runs. Reported as a property of the benchmark, not built into the policy.

## 3. Tried or examined, and dropped
| Idea | Why |
|---|---|
| Login value that looks real | won 3 tasks, lost 9 (WS13) |
| One slim check by the same model before the first change (as text: expects, doubts, reading calls) | +1.1, +0.5, -1.2 tasks per 100 for 35 to 92% more bill (WS12) |
| Saved programs for repeated tasks | two wrong without an error; needs a case it was not built from (WS11) |
| General lessons as text | no effect shown (WS8) |
| Tuning the size of the start list | -1.0 to +0.3% of the bill (WD-202) |
| Fixed number of repeats, gate on the wording | not supported by the logs (WS11) |
| Not remembering failed sessions | the policy does not know which failed; no harm shown on the solved tasks. No. 2 answers it better |
| Harness searches with the agent's own sentence | reaches 7 of 50 runs (WS16) |
| Add tools that supply a required id | completes 5 of 61 lists (WS16) |
| Ignore singular and plural in the search | makes it worse (WS16) |
| More full definitions per search, instead of a listing (short lines: no. 8) | wanted tool in the first 10 instead of 3: 40 against 36 of 71 (WS16) |
| Check of facts at the end | flags 5 of 33 (DeepSeek), 9 of 51 (GLM), 60 of 139 (gpt-oss) wrong runs, and right ones too (WS16) |
| Early choice only where a similar earlier task left a list | 14 of 324 fewer solved, bill lower on two models only (WS32, 30 December) |
| Spending stop at five times the usual bill | ended 5 runs, all solved (WS32) |

**Tested as a whole version, not repair by repair (31 December):** the lean start with the step rule (version 6): bill -19, -15, -16% against v5 + programs on the 168 used test tasks, solved 422 against 427 of 504 (`ws34/RESULTS-2026-12-31.md`).

## 4. Parked, not refuted
| Idea | Waits for |
|---|---|
| Condition check before the first change ("liked", "last", "friends") | a design that differs from WS12, where a general self-check at this same point did not pay (gpt-oss confirmed doubts as often in right runs as in wrong ones); a check of single words of the request was not tried |
| **Fill in the largest page size** when a list tool is called without one, and say when the page came back full (9b) | a yes for a test on stored steps. Upper bound on gpt-oss about 2 more solved tasks per 100, none expected on the others; not a general cause (`ws20/PROBLEM-10-2026-12-26.md`) |
| Refusing stop also for the clock and identical changes | the effect of no. 11 |
| Runaway guard (v0's control step) | function not shown on held-out tasks |
| Lessons from failed runs; new list at every step | scope decision; price of the lost cache |
| **Found 31 December (`ws36/RESULTS-2026-12-31.md`):** let a program sent through `tools__call` run instead of answering "unknown tool" | a yes of the human. A fault of our interface: 3 of 147 practice runs of version 6 on gpt-oss, none on the other models; 1 of the 3 solved |
| Name returned fields, page limits and optional arguments in the short tool line | a yes of the human; makes the start longer for all. Known losses from it on gpt-oss: 5 practice tasks (`ws35`), 1 more in `ws36` |
