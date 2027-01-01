# Policy versions, frozen 2026-12-24 (approved by the human, INT-T-182)

> **Main policy since 1 January 2027: version 6** with the step rule and the recognition of similar tasks by words (agent `m7_word`; WD-276, WD-277). Lines below that call v0 or v5 the main policy are of their day.

| | v0: the main policy | v1: extension for repeated tasks |
|---|---|---|
| Steps | Predict, Search | Recall, Predict, Search, Check |
| Harness arm | `pol_nocon` (no execution control). The version first run held-out, `pol`, also had a control step on DeepSeek; the two are a tie, 0.973 [0.918, 1.037] | `pol_full` |
| Evidence | held-out, 417 tasks per model, against the default agent: DeepSeek 0.947 [0.899, 0.995] (with the control step 0.919 [0.868, 0.975]), gpt-oss 0.904 [0.817, 1.006], GLM 0.709 [0.634, 0.792] | development tasks only, against v0: 0.938 [0.784, 1.155] DeepSeek, 1.122 [0.868, 1.587] GLM; no saving and no harm shown on average |
| What may be claimed | a lower bill on DeepSeek and GLM, no loss of accuracy shown | Recall lowers the bill of returning tasks on DeepSeek; Check limits the damage of a wrong memory on GLM |

**v1 as frozen, the same for every model.**
1. *Recall:* the new task text is compared with stored ones (TF-IDF similarity). At 0.5 or more, the tools that task used are declared and the predictor is not asked. No steps or lessons are added as text.
2. *Predict:* otherwise the predictor names the tools; they are declared once at the start and the list never changes.
3. *Search:* always available for a missing tool.
4. *Check:* (a) 10 or more calls of one tool in a request with at least 80% empty or repeated: one message, at most 3 per task, and an output limit of 4,096 tokens afterwards; (b) a search within the first 5 requests after a Recall: the predictor is asked once and its additions are shown as text.

**Code** (first 16 characters of SHA-256): `v5_policy.py` 42a07a9a8d43bdce, `rq/run_hooks.py` 5649c0467330b315, `rq/policy_waste_guard.py` 46b9797fe9093a1e, `rq/policy_exposure.py` 94d21b58bf7bc858, `rq/policy_config.py` cc81b7d7defaa0e0, `rq/ws8_memory.py` 94b3958114d23a80.

**Departure from a frozen rule, by the human's choice.** Protocol section 10 keeps Recall for DeepSeek only. The human wants one policy for every model (INT-T-181, INT-T-182). The saving is still claimed on DeepSeek only.

**Frozen means** no further change under these names; a change makes a version 2. It does not mean validated: v1 has no held-out test and has not been compared with the default agent directly.

# Version 2, frozen 2026-12-25 (approved by the human, INT-T-192)

v2 is v1 plus three modules, **the same for every model**. v0 stays the main policy (the only one with held-out evidence); v1 stays as frozen above.

| Step | What it does |
|---|---|
| Recall, Predict, Search, Check | as in v1 |
| Login names | the agent sees a short name (`venmo_token`); the harness inserts the real token when a call runs |
| Gather | one extra tool, declared from the start: runs one reading tool over many items or pages and returns only the fields asked for |
| Stop | after 3 steps that bring nothing new: one message and an output limit of 4,096 tokens until something new arrives; at most 2 messages; the task is never ended. Only the first login to an app counts as something new |

**Outside v2:** saved programs (module D), by the rule set before its test (WD-195, WD-196).

**Harness arm:** `m2_rabc`. **Code** (first 16 characters of SHA-256): `v5_policy_v2.py` ec3b9fe6ae7be390, `rq/policy_modules_v2.py` 67b55b3a07941a25, on top of the v1 files above, unchanged (`v5_policy.py` 42a07a9a8d43bdce, `rq/run_hooks.py` 5649c0467330b315, `rq/ws8_memory.py` 94b3958114d23a80). Module checks at the freeze: 49 of 49.

**Evidence** (development tasks, one round, against v0 side by side; `ws10/RESULTS-2026-12-24.md`): bill 0.679 [0.591, 0.800] DeepSeek, 0.663 [0.581, 0.773] GLM; solved 79 of 80 (v0 79) and 76 of 80 (v0 77). gpt-oss had only the small test of login names, Gather and stop together, without Recall and Check.

**What must be said with it**
- No held-out test and no comparison with the default agent. Its saving must not be multiplied with v0's.
- GLM may solve fewer tasks because of login names: -0.049 [-0.092, -0.011] on 92 tasks, seen afterwards, partly unexplained.
- **The stop rule was corrected after the bill test.** The numbers above were measured with the earlier rule; the corrected one was replayed on 920 logged runs and has not been used in an agent run.
- The tasks were returning tasks (an earlier session of the same kind existed).

**Frozen means** no further change under this name; a change makes a version 3. It does not mean validated.

# Versions 3, 4 and 5 (added 2026-12-26; one place for all versions)

| | v3 | v4 | v5 |
|---|---|---|---|
| State | frozen 2026-12-25 (WD-205) | built and tested, **not adopted** (WD-220) | frozen 2026-12-26 (WD-227) |
| Is | v2 with a stop that refuses an exact repeat of a read | v3 plus five repairs | v3 plus the repairs that passed: tool names in view, clock always loaded, a list for many equal changes, stop before an action that cannot be undone, ids explained, corrected refusing stop |
| Harness arm | `m3_rabk` | `m4_rabk` | `m5_rabk` |
| Program (SHA-256, first 16) | `v5_policy_v3.py` 6ddaa3ab770f5a0f | `v5_policy_v4.py` 368688212beb3fe2 | `v5_policy_v5.py` 7db1602843a23ac0; all files: `ws20/FROZEN-V5.json` |
| Tested on | 138 practice tasks (WS14); held-out part 1, 141 tasks (WS15) | 60 practice tasks beside v3 (WS18) | 60 practice tasks beside v3 (WS20) |
| Result | against the default agent on part 1, nothing carried over in the cache: bill 15% [2, 26], 24% [9, 38], 24% [15, 33] lower (DeepSeek, GLM, gpt-oss) | solved 51, 56, 28 against 54, 55, 19; bill higher on DeepSeek and GLM | solved 47, 45, 36 against 47, 44, 29; bill +9% [-6, +31], +16% [-12, +47], -28% [-43, -7] |
| Must be said with it | the default agent's runs are from other days; part 1 now counts as practice | tasks partly picked for failing | same; one run per task |

**Candidate for the final test: version 5 as frozen** (the human, INT-T-237, WD-237), named before the test. v0 stays the version with held-out evidence of all parts (WD-185). 

**Final test, held-out parts 2 and 3, 276 tasks (28 December, `ws21/RESULTS-2026-12-28.md`):** version 5 against the default agent bill −29% [−35, −22], −44% [−52, −35], −37% [−43, −31], solved 246, 247, 177 against 231, 113, 90 of 276 (DeepSeek, GLM, gpt-oss). Against version 3: −2% [−8, +3], +11% [+1, +24], −16% [−23, −8]; solved +1, +17, +62.

**Correction to version 0's evidence (28 December, WD-242).** The ratios 0.947 and 0.904 in the first table were measured with the server's cache, which helped version 0. By token counts alone, on the same 417 tasks: −1% [−6, +4] DeepSeek, −15% [−23, −5] GLM, +1% [−7, +11] gpt-oss. So a lower bill from declaring alone may be claimed on GLM only. `ws21/ANSWERS-FOR-PAPER-2026-12-28.md`.

# v5 + programs, and the planned version 6 (added 2026-12-30)

| | v5 + programs | version 6 ("lean start") |
|---|---|---|
| State | frozen 2026-12-28 before its runs (WD-249, WD-257); best candidate until 31 December; the choice of the main policy is the human's | **built 2026-12-30, two variants; the one with the step rule passed on practice tasks twice and on the 168 test tasks; the main policy since 1 January 2027, chosen by the human** (WD-270, WD-272, WD-273, WD-277) |
| Is | v5, and the agent may write a short program in which every tool is a function; it replaces the reading of many pages in one step and the list for equal changes | v5 + programs, whose tools are first shown as one short line each; full description on demand; shorter list for the prediction |
| Harness arm | `m6_tool`; called "version 1" in the output of the analysis programs since 28 December, **not** the v1 at the top of this page | `m7_step` (with step rule, goes on), `m7_lean` (stops) |
| Tested on | 30 practice tasks (`ws24`); the 168 tasks of the second test (`ws25`, `ws27`, `ws28`). **Not** on the 276 of the final test | 30 practice tasks (`ws31`), the 108 others (`ws33`), then once the 168 used test tasks (`ws34`). **Not** on the 276 of the final test |
| Result, 168 tasks, bill (DeepSeek, GLM, gpt-oss) | against search on demand -43, -61, -40%; stronger search -43, -57, -37%; Executor -24, -22, -29%; code-only +3, -6, -29% (first two no clear difference); solved 159, 153, 115 | 30 practice tasks, with step rule, against v5 + programs: -4, -15, -16% (clear on gpt-oss only), solved 75 against 76 of 90; 108 others: -15, -18, -14% (GLM not clear), solved 285 against 291 of 324. **168 tasks:** -19, -15, -16%, solved 422 against 427 of 504; against search on demand -54, -67, -50% |
| Must be said with it | on practice tasks it failed the rule fixed for replacing v5 (gpt-oss +23%); in the second test it is as cheap as v5 there | plan and expectations: `ws29/VERSION-6-PLAN.md` |

Names for readers: `design/package-v5/NAMES.md`.

**Limit of the runs with reuse from version 2 on (found 31 December):** which earlier task is similar was given by the benchmark's task number, not recognised by the policy (`ws35/WHY-2026-12-31.md`). One run of version 1 (23 December, `ws8/RESULTS-2026-12-24.md` section 2) did compare the words. **Since the evening of 31 December version 6 compares the words itself** (`m7_word`, `ws36/RESULTS-2026-12-31.md`): 83 of 92 later practice tasks recognised, none wrong, bill over 138 practice tasks +1.3, +0.5, +1.9%, solved -2 of 414; not run on test tasks.
