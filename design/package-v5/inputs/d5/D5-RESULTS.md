# D5 results: the held-out run on AppWorld test_normal, DeepSeek-V4.1-Flash on the university API, A1, PS and CA, one pass (written 2026-11-26; AUTH-062, INT-T-091)

**Status:** complete (all 9 cells closed, 2026-11-24 21:40 UTC to 2026-11-26 10:58 UTC). **Estimation only; a separate route and a separate set of tasks, never pooled with dev results or other routes; aggregate outcomes only, as the benchmark requires for test splits.** Numbers come from `d5-results.json` (`tools/d5_analyze.py`, reproducible; its output holds no task id and no per-task value). **No independent audit of this note was run.** Labels: **[F]** counted or computed from our records, **[I]** interpretation, **[U]** unknown. Protocol: `D5-PROTOCOL-DRAFT.md` (with amendment 1).

## How the benchmark's rule was kept [F]
AppWorld's rule for test splits: "use it only for testing your agent and getting the aggregate score; do not look into these tasks or their task-wise evaluation reports; no tuning." What was done: every setting, prompt and arm was fixed on dev before the first test request and none changed after a result (amendment 1 changed only bookkeeping: a stop at the per-run call cap now resumes, and tasks that never ran are no longer scored); no task text, tool-name list, query log or per-task outcome was stored by us; no task-wise report was written; the run folders (`runs-d5/`, AppWorld's own output) were never opened and no script of ours reads them; I read only aggregate counters (scored, passed, errors, exception class names, request statuses, token totals). **One interim aggregate look** (task counts passed per arm over the finished cells of chunk 0) was taken to debug the analysis script; it was not reported to the human, and no setting was changed after it. The human was told only progress counts (task runs and cells done) during the run. **[U/open for the human and the supervisor]:** whether per-task token bills (our own logs: no task text, no outcome) may feed the scenario bootstrap; the benchmark's own aggregate scores (task and scenario goal completion) were not computed.

## What ran, and how clean it was [F]
- **168 test_normal tasks (56 scenarios) per arm, 3 arms, one pass: 504 task runs, all done and scored; 0 missing, 0 scoring errors.** Chunks of 57, 57 and 54 tasks.
- **The 800-request per-run cap was reached 5 times** (it is a per-process safety cap; the driver resumed each time within 20 seconds, nothing lost or double counted). **PS: 4 tasks ended with an `AttributeError`** in their first attempt and succeeded on the driver's rerun; the cause was not examined (the trace could carry task text); no other exception class occurred.
- **Interference:** while D4 pass 2 ran next to D5 (22:14 to 22:47 UTC on 2026-11-25), D5's request latency rose from a median of about 3 s to about 127 s; pass 2 was stopped and D5 recovered (D4 pass 2 protocol, amendment 1). Time does not enter any number here (bills are tokens).
- **sqlmodel issue 229 (accepted, not mitigated):** our sqlmodel 0.0.48 breaks every `place_order` of the amazon app; how many test_normal tasks place an order is unknown to us. Affected tasks fail for every design alike; success rates may be biased down, the comparison between designs less so. No software was installed.
- Settings: `deepseek-ai/DeepSeek-V4.1-Flash`, temperature 0, step cap 50, the DeepSeek study's code and pacing unchanged. **Bills are tokens at the DeepSeek study's assumed prices (0.2 / 0.02 / 0.6 dollars per million: fresh, cached, output); the route is free.**

## Per arm [F]
| Arm | Tasks passed (of 168) | Share | Requests per task | Steps per task | Cached share | Output tokens per task | Tasks at a cap | Failed calls |
|---|---|---|---|---|---|---|---|---|
| A1 | 143 | 85.1% | 15.5 | 16.5 | 0.94 | 14,035 | 14 | 6 |
| PS | 138 | 82.1% | 13.1 | 13.1 | 0.94 | 18,739 | 13 | 11 |
| CA | 153 | 91.1% | 15.7 | 15.7 | 0.92 | 30,169 | 1 | 4 |
Bill per task (assumed prices): A1 0.0188, PS 0.0219, CA 0.0228.

## PS and CA against A1, held out, one pass [F; scenario bootstrap over 56 scenarios; one pass, so no spread S and no flip count; the main study's rule cannot be applied in full]
| Comparison | Ratio of bills, all 168 tasks | Price sweep (cached price 0.025 to 1.0 of fresh) | Cold first request |
|---|---|---|---|
| PS / A1 | **1.17** (0.67 to 1.91) | 1.21, 1.19, 1.17, 1.13, 1.09, 1.07 | 1.20 |
| CA / A1 | **1.21** (0.78 to 1.80) | 1.48, 1.37, 1.21, 1.01, 0.76, 0.61 | 1.19 |

## Beside the dev results (same model and route, dev pass 1, 57 tasks; `../deepseek/DEEPSEEK-RESULTS.md`) [F]
| Comparison | Dev (57 tasks, pass 1) | Held out (168 tasks) |
|---|---|---|
| PS / A1 | 0.83 (0.57 to 1.01) | 1.17 (0.67 to 1.91) |
| CA / A1 | 0.78 (0.51 to 1.24) | 1.21 (0.78 to 1.80) |
| Passed, A1 / PS / CA | 47 / 52 / 55 of 57 (82% / 91% / 96%) | 143 / 138 / 153 of 168 (85% / 82% / 91%) |
The dev study's own pass-to-pass spread was large (S: A1 0.27, PS 0.36, CA 0.18), larger than the distance of either ratio from 1.

## What this supports, and what it does not [I]
- **[I] Held out, neither PS nor CA is resolved against A1:** both point estimates are above 1 (1.17 and 1.21) with intervals that contain 1 and are wide; one pass, so the spread is unknown (on dev it was larger than the effects). **The dev point estimates (below 1) did not carry over to the held-out tasks**, and the sign of the point estimate differs between dev and held out for both designs; since the dev intervals also contained 1, this is consistent with there being no difference to find, and it does not show that dev findings were wrong.
- **[I] CA's bill ratio depends on the cached price:** from 1.48 (cached price almost free) to 0.61 (cached at the fresh price); at the assumed price it is 1.21. A statement about CA's bill needs a price, as in the main study.
- **[I] Task success:** CA passed the most tasks (153), A1 143, PS 138; the success differences are not classified (no flip count, one pass); on dev PS and CA passed more than A1, held out PS passed fewer than A1.
- **[I] Held-out generalisation of one route and model only;** it says nothing about MiniMax-M3 or GLM-5.3, whose OpenRouter provider no longer exists (D4 pass 2 will measure the spread on the GLM route).
- **[U]** the pass-to-pass spread on these tasks (a second pass would measure it: about 1.5 days when it has the API to itself, free; only on the human's word); how many tasks the sqlmodel issue affected; the cause of the PS `AttributeError`.

## Limits
One benchmark split (test_normal; not test_challenge), one model, one free route, one pass, aggregate outcomes only; the sqlmodel caveat; bills at an assumed price table (not a price anyone pays); no real users, no long sessions; per-task bills in the bootstrap are an open decision; no independent audit of this note.
