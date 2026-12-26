# Version 4: what would be built, why and how (proposal; NOT approved, nothing built)
**On hold (INT-T-216):** the human wants all causes closed first. Problems and causes: `../PROBLEMS.md`.
Lead, 2026-12-26 (INT-T-215, AUTH-096). Causes: `../ws16/ANALYSIS-2026-12-26.md`. All repairs: `../REPAIRS.md`.

## 1. The idea
Version 3 gives a short tool list and assumes that the agent will search when something is missing. gpt-oss mostly does not. Version 4 adds one module, **Reach**: the way from "I need something" to "I have the right tool". Detail grows with need. The rest of version 3 stays.

## 2. The parts
| Part | What the agent sees or what happens | Why (stored runs) | How |
|---|---|---|---|
| **R1 Listing** | the description of `tools__search` also lists the other tools of the apps in its list, names with arguments, optional ones with `?`; other apps as one line each (name, number of tools); above it Hermes' sentence with our helper's name | 142 needed tools were missing from gpt-oss's lists, 70 never searched for; a listing shows the missing tool in 35 of 50 such failed runs (GLM 5 of 6) | text made from the registry at the start; fixed for the session, so it stays in the cached part; about 1,160 tokens |
| **R2 Search in two levels** | words: up to 10 short lines (name, arguments, first sentence of the tool's own description); exact names: full definitions | 22 to 27% of returned definitions are used; 9 of 364 exact names were not found | change in `tools__search` only |
| **R3 Direct call** | an unlisted tool called by its name is run | 178 (DeepSeek) and 70 (gpt-oss) refused calls under version 3 | harness forwards it to `tools__call`; an unknown name still gives an error |
| **R4 Wrong id** | the error names the tool that lists this id, for example "`amazon__show_payment_cards` lists payment_card_id" | gpt-oss: 105 calls in 20 runs, 13 of them failed | rule on names, section 3; at most two tools; only after the server has refused an id |
| **M1 Joined memory** | remembered list plus a fresh prediction | 102 of 142 missing tools came from remembered lists; joined: 100 to 37 missing tools, about 5 more tools in the list | Recall no longer replaces the predictor |
| **Faults** | Gather reports unknown fields; a failed read is repeated once after a server fault; after a change with unclear outcome: a note to look first | one lost task; the other two never occur in AppWorld | code |
| **Adapter** | nothing visible | reading tools, logins, login code and pages are recognised by AppWorld's names | one small file per server; for MCP `readOnlyHint`; unknown means "may change something" |

Not included: any check of the result, conditions before the first change, a new stop. The model's own mistakes stay.

## 3. Rule for a wrong id (R4), checked on stored results
Same app, `show_` or `search_`, the word of the argument in the name, does not need that id itself. It finds a tool for 39 of 42 kinds of id (not for `email_thread_id`, `email_id`, `attachment_id` in Gmail). Of 53 such tools with at least 3 stored results, 46 really return the id; the 7 others have longer names (`show_product_question_answers`). Therefore: names that end with the word come first. If nothing is found, nothing is added.
The rule reads `show_`, `search_` and `_id` through the adapter. On a server with other naming it may find nothing; it then stays silent.

## 4. GLM: does the server force listed names?
20 requests, `tools/rq/ws16/glm_names.py`, `glm_names2.py`.
- **By the rule fixed before: open.** Told to call an unlisted tool, GLM declined 12 of 12 times, also where nothing could force it.
- **Follow-up, chosen after that result, one pair:** the history shows the unlisted tool working for page 0. Same thought in both ("Continue to page 1"). List as text: GLM writes `spotify__show_song_library`. List in the `tools` field: `spotify__show_song_reviews` is sent, the listed name with the longest common beginning, with that tool's own argument `song_id`.
- With 0 unlisted names in 972 runs, the server's own mark `vllm-0.35.0` and the vLLM manual (names constrained by default for `glm47`), forcing is **strongly supported**; the clean pair is a single case.
- **Three stuck steps repeated:** the same wrong logins again. With the wanted tool added to the list: right in 1 of 3, in 2 of 3 the logins again. A loop, once running, mostly goes on even with the right tool in the list.
- **Consequences:** R3 cannot work on GLM; it must use `tools__call`, so the sentence names it. The tool has to be right before the loop starts. **GLM's default agent (43 of 138 solved) is partly a result of the server; version 3 against the default on GLM must always be reported with this note.**

## Prior art
- **R1 to R3** are Hermes' design (MIT licence, no published numbers); sources in WS16 sections 11, 12, 14. No novelty is claimed for them.
- **R4.** 2609.35381 (read in full, 15,120 trials, five OpenAI models): naming the right tool in the error raised recovery from 45 to 84% for expired logins, 6 to 88% for rate limits. **For a wrong id it changed nothing: 97 to 98% with every message**; no message named a tool that lists ids. gpt-oss is weaker, so R4 may help it; for strong models no effect is expected. In-N-Out 2509.01560 (partly as summary): the supplying tool written into the documentation before the call, +1.7 to +10 points on another benchmark; its AppWorld links are made by hand, models without training reach 42 to 52%. HyperAgent 2608.02650: adds supplying tools before the call, from that hand-made graph. REST-ler 1806.09739: supplier and consumer of ids read from the API description, for testing software. **Not found:** naming the supplying tool only after a refused id, from the registry alone. Small and close to the above; not a contribution by itself.
- **M1:** not searched as a separate method.
- **What can be ours:** what these parts are worth together, per model, on long tasks and a cached bill.

## 5. The test (draft; to be fixed before the first request)
- **Before any request:** code tests for every part, faked server faults, version 3's requests unchanged through the new loader.
- **Arms on all 138 practice tasks, three models, side by side:** version 3 again; version 3 with Reach (R1 to R4); version 4 (Reach and joined memory). Faults and adapter are in the last two. 1,242 runs. The four arms of WS14 (1,656 runs) took 7 to 11 hours.
- **Reported per model:** bill and solved tasks apart, with intervals; searches, missing tools, wrong ids; every firing of R4 and every lost task read.
- **What would speak against a part:** the listing raises the bill and gpt-oss does not reach more missing tools; R4 fires and the next call is wrong again; the joined list costs more and completes no more lists.
- **Expected:** gain on gpt-oss, a little on GLM, near nothing on DeepSeek, where a missing tool was rarely the cause.
- **Limits:** the parts were found on practice tasks and held-out part 1, so a gain there can be flattering. Parts 2 and 3 stay closed. For the final comparison the default agent should get the same sentence, otherwise a reviewer can say that the sentence did it.

**Correction, 2026-12-26 (WD-216):** GLM sends only listed names on 7 other servers too, its maker's included. The restriction is real, but it is no peculiarity of the university's server; see `PROBLEMS.md` number 7.
