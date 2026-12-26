# When should searching stop, and what of the V5 design is running
Lead, 2026-12-26 (INT-T-225, AUTH-101). Stored runs only; nothing built, no model asked. Scripts: `tools/rq/ws18_searchmuch.py`, `ws18_searchstop.py`.

## 1. Does it happen? Version 3, 279 runs per model [O]
| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| searches per run, mean | 2.1 | 0.6 | 0.5 |
| runs with 10 or more searches | 16 | 3 | 0 |
| runs near the step limit (48 or more steps) | 7 | 5 | 17 |
| of these with 10 or more searches | 6 | 3 | 0 |

- gpt-oss searches too little, not too much. The new description pushes towards more searching, so it needs a stop beside it.
- One GLM run made 46 searches (5238afc_1), but it repeated a whole block of calls; the search was one of them. Version 3's stop message did not end it, and a search stop alone would not either.

## 2. Which stop rule? Replayed on the stored runs
Harm = a refused search had shown a tool that the run used later. Assumption: the run goes on as it did.
| Rule, version 3, three models together | Search steps refused | Of these useful |
|---|---|---|
| after 1 search with nothing new | 70 | 7 |
| **after 2 in a row with nothing new** | **45** | **0** |
| after 3 in a row whose finds were not used before the next search | 126 | 25 |
| after 5 of these | 72 | 10 |

- 42 of the 45 are the one GLM run above: **a safeguard, no saving to expect.** In v0 and the default agent the same rule refuses 244 steps, 20 useful; those agents search more, so 0 is not a promise.
- **No maximum number of searches:** rules against "greedy" searching refuse useful searches (DeepSeek 19 of 64, 16 of the 23 runs touched were solved). About a quarter of the newly shown tools is used later (24 to 29%).

## 3. The design already had a stop: V5-R17 (`04-design.md`, tests P3, November)
- Rule there: a search with nothing new returns `no_match`, search is withdrawn, and one sentence in the system text says: do not try other tools for that need, say that it cannot be done, do the rest. Result: sessions at the limit of 12 requests fell from 13-15, 2-8, 15-17 to 3, 0, 1 of 40 (MiniMax, DeepSeek, GLM); both-tools tasks unharmed.
- **It is not in versions 0 to 3**, and no note in `inputs/rq` says why. The general stop of version 2 covers part of it.
- **Why it cannot be copied as it is [I]:** (a) P3 tested tools that do not exist; here the needed tool nearly always exists, and gpt-oss already gives up too early, which that sentence would encourage; (b) withdrawing the search changes the tool list and breaks the cache (V5-R02); (c) in P3 a note in the search result alone hardly stopped the models (10 of 50 sessions).

## 4. Proposal: three parts, no number of searches fixed
1. **Search description** (`DESCRIPTIONS-DRAFT-2026-12-26.md`): when to search.
2. **Nothing new:** the answer says so instead of showing the same definitions again: "Nothing new. The best matches are tools you already have: <names>. Use one of them, or search once more with other words."
3. **Two in a row with nothing new:** the next search is not run: "Not run: the last two searches found nothing new. Go on with the tools you have; if a part cannot be done with them, say so and finish the rest." Search opens again as soon as another call brings something new. The tool list never changes, so the cache stays.

The sentence "cannot be done" thus comes only after two empty searches, never at the start.

## 5. The V5 design against version 3
| Part of the design | In version 3? |
|---|---|
| small core, search, call (S2, D) | yes |
| tool list never changes in a run; finds are appended (V5-R02) | yes |
| tools from memory for a repeated task (M2) | yes, as Recall by task similarity, not by user |
| predicted start list | yes; not in the original design, added in December |
| stop for a tool that is not found (V5-R17) | **no**, only a general stop |
| short entries first, full definition on request (V5-R10) | no; tried in version 4 |
| allow-list per deployment (S1) | no; AppWorld has no such restriction |
| written summary as memory (W, V5-R05) | no; memory branch |

## Prior art
Stop rules: `inputs/p3/STOP-RULE-RESEARCH-20261108.md` (no published deterministic stop for tool-search loops found then; not searched again today).
