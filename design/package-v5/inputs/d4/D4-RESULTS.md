# D4 results: GLM-5.3 on the university API (ScaDS), designs A1, PS and CA, one pass (written 2026-11-25; AUTH-060, INT-T-089)

**Status:** complete (all 9 cells closed, 2026-11-24 11:50 UTC to 2026-11-25 17:46 UTC). **Estimation only; a separate route, never pooled with the OpenRouter runs.** Numbers come from `d4-results.json` (`tools/d4_analyze.py`, reproducible). **No independent audit of this note was run** (AUTH-060 allowed up to two launches; none was started): the figures are the script's, the wording is mine.
Labels: **[F]** counted or computed from our records, **[I]** interpretation, **[U]** unknown. Protocol: `D4-PROTOCOL.md` (written before the first request, no amendment).

## What ran, and how clean it was [F]
- **57 dev tasks per arm, 3 arms, one pass: 171 task runs, all done and scored; 0 missing, 0 evaluation errors.** One network outage and one laptop sleep (about 1.5 hours) interrupted the second cell: the driver waited, resumed and finished it; the cell needed 4 attempts, nothing was counted twice (the analysis counts a request row only for a task that is done).
- Failed requests in the rows of the done tasks (the tasks were finished anyway): A1 6, PS 4, CA 7 of about 890, 610 and 940 requests.
- Settings: `zai-org/GLM-5.3` on ScaDS, **4-bit weights and reasoning effort fixed at its maximum by the server** (the OpenRouter runs were fp8 and medium), temperature 0, step cap 50, the main study's code unchanged. **Bills are tokens at the main study's GLM prices (0.70 / 0.13 / 2.2 dollars per million: fresh, cached, output) as an assumption; the route is free.**

## Per arm [F]
| Arm | Tasks passed (of 57) | Requests per task | Cached share | Output tokens per task | Tasks at a cap |
|---|---|---|---|---|---|
| A1 | 53 | 15.6 | 0.91 | 9,282 | 2 |
| PS | 53 | 10.7 | 0.93 | 12,940 | 1 |
| CA | 54 | 16.5 | 0.88 | 3,443 | 0 |

## PS and CA against A1 on this route [F; one pass, so no spread S and no flip count: the main study's rule for calling a difference cannot be applied in full; every interval is flagged unreliable by the code]
| Comparison | All 57 tasks | The 42 tasks outside the pilot | Price sweep (cached price 0.025 to 1.0 of fresh) | Cold first request |
|---|---|---|---|---|
| PS / A1, ratio of bills | **1.33** (0.78 to 1.93) | 1.27 (0.70 to 1.77) | 1.31 to 1.36 | 1.39 |
| CA / A1, ratio of bills | **0.77** (0.53 to 1.20) | 0.85 (0.51 to 1.48) | 0.69 to 0.86 | 0.76 |
Successes: PS 53 and A1 53; CA 54 and A1 53 (shown, not classified). Excluding the tasks that ended at a cap (a post-hoc variant, not the primary): PS / A1 1.18 (0.74 to 1.86; 3 tasks excluded), CA / A1 **0.70 (0.52 to 0.98)** (2 excluded).
**Reading [I]:** on this route PS cost more than A1 in point estimate (above 1 at every cached price) and CA less (below 1 at every cached price), but all intervals contain 1 except the post-hoc capped-excluded CA variant, whose interval barely excludes it. The statements are descriptive: nothing is called cheaper or equivalent.

## The same designs on OpenRouter (main study, pass 1, same 57 tasks; GMICloud) [F]
| Comparison | OpenRouter, pass 1 | ScaDS (D4) |
|---|---|---|
| PS / A1 | 0.80 (0.73 to 0.87) | 1.33 (0.78 to 1.93) |
| CA / A1 | 0.50 (0.34 to 0.73) | 0.77 (0.53 to 1.20) |
Successes (of 57): OpenRouter A1 45, PS 49, CA 53; ScaDS A1 53, PS 53, CA 54.
**Route effect on each design's own bill (ScaDS / OpenRouter, same tasks and prices): A1 1.52 (1.32 to 1.89), PS 2.55 (1.53 to 3.76), CA 2.35 (1.78 to 3.45)** [F; flagged unreliable]. Tokens explain it: output tokens per task were 9,282 against 3,989 (A1), 12,940 against 4,129 (PS) and 3,443 against 816 (CA); prompt tokens per task were also higher for A1 and PS (164,000 against 128,000; 223,000 against 71,000) and similar for CA (156,000 against 73,000).

## What this supports, and what it does not [I]
- **[I] The ordering of PS against A1 is route-dependent in these two single passes:** below 1 on OpenRouter pass 1 (0.80, narrow interval), above 1 on ScaDS (1.33, interval spanning 1). The main study's own conclusion on OpenRouter (PS against A1 not resolved over two passes with a pass-to-pass spread) is not contradicted by this; D4 shows that a route change of this kind can move the point estimate to the other side of 1.
- **[I] CA below A1 is the only comparison that keeps its side on both routes** (0.50 and 0.77), with a weaker difference on ScaDS. One pass each; not resolved on ScaDS.
- **[I] Success counts are higher on ScaDS for A1 (53 against 45) and PS (53 against 49):** the routes differ in quantization, reasoning effort, serving and time, and these are not separable here; no statement about which route is better.
- **[U]** whether the larger output tokens on ScaDS come from the server's maximum reasoning effort (the likely cause, not tested), the 4-bit weights, or both.
- **[U]** the pass-to-pass spread on ScaDS (one pass only): a second pass would measure it (about 1.5 days at this run's pace; free; only on the human's word).

## Limits
One benchmark and one model on one free route; quantization, reasoning effort, caching and serving differ from the OpenRouter route and are not separable; one pass; 19 scenarios; the OpenRouter reference (2026-11-13 to 17) came from a provider that no longer exists on OpenRouter; bills use the main study's prices, not a price anyone pays; no real users, no long sessions; no independent audit of this note.
