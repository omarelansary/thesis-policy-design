# All repairs and modules, in one list
**Causes and problems: `PROBLEMS.md`. Version 4 is on hold until they are closed (INT-T-216).** What the causes now say about repairs (WD-215): a helper for counting is no longer supported; a refused id that names the right tool helps in 13 of 21 replayed steps (0 without); a cart must be shown at the moment of ordering (10 of 16), not before (3 of 16); search answers should say that they are ranked. The list below is not yet revised.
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

## 2. Open: proposed for version 4 (nothing built)
What, why and how: `ws17/VERSION-4-PROPOSAL-2026-12-26.md`.

| No. | Repair | Problem it answers | Needs | Source |
|---|---|---|---|---|
| 1 | List the other tools of the apps in use, names with arguments, with Hermes' sentence | the model believes its list is complete and never searches | live test, on against off | Hermes; TSCG |
| 2 | Remembered list joined with a fresh prediction | memory copies the incomplete list of a failed session | live test | own logs; dropped on 25 December for DeepSeek and GLM, new reason: gpt-oss |
| 3 | An exact name always finds its tool | 9 of 364 names are not in the top 3 | code test | plain defect |
| 4 | A tool called directly by its name is run | error, then the same call again: 1 to 2% of the steps | code test | Hermes |
| 5 | Gather reports unknown fields | wrong count without a word, one lost task | code test | plain defect |
| 6 | A failed read is repeated once by the harness; after a change with unclear outcome: look first | server hiccup | code test with a faked fault | 2611.11581 |
| 7 | GLM: does the server force listed names? **Done:** strongly supported (20 requests) | GLM's loops | no. 4 cannot work on GLM; no. 1 must point to `tools__call`; the default agent on GLM is partly held back by the server | ws17 section 4 |
| 8 | Search answers in two levels: words give up to 10 short lines, exact names give full definitions | three quarters of the returned definitions are never used; wanted tool outside the first 3 | live test, together with 1 | Hermes; Agent Skills |
| 9 | After a wrong id the executor names the tool that lists this id | gpt-oss guesses ids: 105 calls in 20 runs | live test. Searched: no effect for strong models with any message (97 to 98% recover) | own logs; 2609.35381, In-N-Out |
| 10 | AppWorld's names (`show_`, `__login`, `access_token`, `page_index`) moved into an adapter | the policy must work on other servers | code test, same behaviour | MCP `readOnlyHint` |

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
| Refusing stop also for the clock and identical changes | the answer to no. 7 |
| Runaway guard (v0's control step) | function not shown on held-out tasks |
| Lessons from failed runs; new list at every step | scope decision; price of the lost cache |
