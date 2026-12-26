# All repairs and modules, in one list
**Causes and problems: `PROBLEMS.md`. All causes are found or closed; version 4 waits for the human's yes (INT-T-216).**
Kept by the lead; one line per idea, updated whenever one is added, tested or dropped (INT-T-213). Last change 2026-12-26. Newest version: 3.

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

## 2. Revised for version 4 on 2026-12-26 (nothing built)
Ordered by cause. No repair is written for one model; the last column says where it helped at stored steps. How the parts were first described: `ws17/VERSION-4-PROPOSAL-2026-12-26.md`.

### 2a. Recommended
| No. | Repair | Cause it removes | Evidence so far | Source |
|---|---|---|---|---|
| 1 | **Reach:** the other tools of the apps in use are listed as text, names with arguments, with the sentence that they exist | the list looks complete: 85 of 194 failed runs lacked a needed tool that was never shown (an upper bound for the gain) | WS16; live test needed | Hermes; TSCG |
| 8 | **Reach:** a search gives up to 10 short lines, an exact name the full definition | wanted tool outside the first 3; three quarters of the definitions unused | WS16 | Hermes; Agent Skills |
| 11 | **Reach, new:** every refusal and every repeat says how a tool outside the list is run | GLM's loops | 7 of 14 steps reach the right tool, without 0; the tool itself in the list 11 of 14, but that breaks the cache | own test |
| 9 | After a wrong id, the answer names the tools that list this id | the error does not say where ids come from | gpt-oss 0 to 12, GLM 10 to 16, DeepSeek 17 to 19 of 19 steps | own test; 2609.35381, In-N-Out |
| 2 | Remembered list joined with a fresh prediction | memory copies the incomplete list of a failed session | WS16; live test needed | own logs |
| 3, 4, 5, 6, 10 | Plain defects: exact name finds its tool; a hidden tool called by its name is run; Gather reports unknown fields and keeps the page size; a failed read is repeated once; AppWorld's names move into an adapter | silent misses, dependence on AppWorld | code tests are enough | Hermes; 2611.11581; MCP |

### 2b. Promising, not ready
| No. | Repair | Why not yet |
|---|---|---|
| 12 | **State at the action:** before a call that acts on something stored (a cart) or leaves something behind (a file), the answer first says what it will act on or change | cart: GLM 6 of 7, gpt-oss 4 of 9, DeepSeek 15 of 16 steps correct it. But a general way to know such calls is missing, and a preview costs 2 to 7 points of success elsewhere (2610.34167). Written for the cart alone it would be fitted to AppWorld |
| 13 | **One call for many equal changes** (Gather for changes) | saves steps for any model, most for one call per step (16 runs of gpt-oss at the limit). One mistake would be repeated many times; needs its own search |

### 2c. Dropped or parked by the causes
- **Parked, not dropped (corrected the same day):** a helper for counting. The first test stopped at 40 rows; from 90 entries on GLM (11 of 20) and gpt-oss (16 of 20) do fail. It would serve 3 of 194 failed runs, so it waits.
- No. 7 (does the university's server force names?): answered. GLM sends only listed names on 8 servers.
- A note "this search is ranked, not sorted by date": a peculiarity of AppWorld's search, 4 failed runs. Reported as a property of the benchmark, not built into the policy.

## 3. Tried or examined, and dropped
| Idea | Why |
|---|---|
| Login value that looks real | won 3 tasks, lost 9 (WS13) |
| One slim check of the result by the same model | +1.1, +0.5, -1.2 tasks per 100 for 35 to 92% more bill (WS12) |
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

## 4. Parked, not refuted
| Idea | Waits for |
|---|---|
| Condition check before the first change ("liked", "last", "friends") | a design that costs little; the likeliest answer to the model's own mistakes, such as ordering without looking at the cart |
| Refusing stop also for the clock and identical changes | the effect of no. 11 |
| Runaway guard (v0's control step) | function not shown on held-out tasks |
| Lessons from failed runs; new list at every step | scope decision; price of the lost cache |
