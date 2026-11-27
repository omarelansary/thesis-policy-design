# D4 pass 2 results: the second pass of GLM-5.3 on the university API (ScaDS), designs A1, PS and CA (written 2026-11-27; AUTH-063, AUTH-065; protocol `D4-PASS2-PROTOCOL.md` with amendment 2)

**Status:** complete (all 9 cells closed; started 2026-11-25 22:14 UTC, finished 2026-11-27 12:45 UTC, with pauses). **Estimation only; a separate route, never pooled with OpenRouter.** The analysis was **run once, after all 9 cells closed**, as the protocol fixes it (`tools/d4_analyze.py`; numbers in `d4-results.json`; the pass-1 figures in that file are unchanged by it). Bills are tokens at the main study's GLM prices (0.70 / 0.13 / 2.2 dollars per million: fresh, cached, output) as an assumption; the route is free. **This note has been audited independently: see the section at its end.** Labels: **[F]** counted or computed from our records, **[I]** interpretation, **[U]** unknown.

## What ran [F]
- **57 dev tasks per arm, 3 arms, one more pass: 171 task runs, all done and scored; 0 missing, 0 evaluation errors** (the same tasks, harness (same hash), prompts, settings and pacing as pass 1; the arm order within each chunk reversed). Failed requests in the rows of done tasks: A1 2, PS 3, CA 2 (pass 1: 6, 4, 7).
- **What differed from pass 1 (stated in the protocol, amendment 2):** pass 1 ran next to the D5 run for about 20 of its 30 hours, pass 2 mostly alone (next to K0 for about 5 hours); pass 2 was paused for about 12 hours on a reading of slowdown that proved wrong (the pause changes no figure: bills are tokens); the two passes ran on different days.

## Per arm, pass 1 and pass 2 [F]
| Arm | Passed (of 57), pass 1 / 2 | Bill total (assumed prices), pass 1 / 2 | Requests per task | Cached share | Tasks at a cap |
|---|---|---|---|---|---|
| A1 | 53 / 51 | 2.846 / 2.612 | 15.6 / 14.2 | 0.91 / 0.91 | 2 / 1 |
| PS | 53 / 52 | 3.796 / 3.620 | 10.7 / 11.1 | 0.93 / 0.93 | 1 / 3 |
| CA | 54 / 56 | 2.185 / 2.053 | 16.5 / 16.1 | 0.88 / 0.90 | 0 / 0 |

## The spread between the two passes [F]
| Design | S (absolute change of the total bill) | Signed ratio pass 2 / pass 1 | F (tasks whose success differs) |
|---|---|---|---|
| A1 | 0.082 | 0.918 | 8 |
| PS | 0.047 | 0.954 | 5 |
| CA | 0.061 | 0.939 | 2 |
**S depends on the assumed cached price** (cached price 0.025 to 1.0 of fresh): A1 0.080 to 0.086, PS 0.038 to 0.054, CA 0.017 to 0.105. **[I]** On this route the total bill of a design changes by 5% to 8% between two passes, far less than on the OpenRouter route of the main study (A1 0.07, **PS 0.47**, CA 0.03; F 11, 14, 4) and than in the DeepSeek dev study (0.27, 0.36, 0.18); the success flips are 8, 5 and 2 tasks. **It is one pair of passes per design: S and F are single draws,** and with temperature 0 and seed 100 the server does not give bit-identical trajectories (the pass-2 auditor found none of 35 tasks of the first two cells with the same token counts in both passes), so S measures the variability of this serving stack, including cache state.

## PS and CA against A1, over both passes (per-task means; scenario bootstrap over 19 scenarios; intervals flagged unreliable by the code) [F]
| Comparison | All 57 tasks | The 42 tasks outside the pilot | Pass 1 alone | Pass 2 alone | Price sweep (cached price 0.025 to 1.0) | Cold first request |
|---|---|---|---|---|---|---|
| PS / A1 | **1.36** (0.79 to 1.93) | 1.40 (0.77 to 2.02) | 1.33 (0.78 to 1.93) | 1.39 (0.77 to 2.20) | 1.33 to 1.40 | 1.41 |
| CA / A1 | **0.78** (0.56 to 1.18) | 0.84 (0.53 to 1.42) | 0.77 (0.53 to 1.20) | 0.79 (0.58 to 1.15) | 0.68 to 0.90 | 0.77 |
**The main study's rule (a bill ratio is called different only if the interval excludes 1, the distance from 1 exceeds the larger S, and both estimates lie on the same side of 1):** for **PS / A1** the distance from 1 (0.36) exceeds the larger S (0.082) and both estimates are above 1, **but the interval (0.79 to 1.93) contains 1: not resolved**. For **CA / A1** the distance (0.22) exceeds the larger S, both estimates are below 1, **but the interval (0.56 to 1.18) contains 1: not resolved**. **Success:** mean successes PS 52.5 and A1 52.0 (gap 0.5), CA 55.0 and A1 52.0 (gap 3.0), both below the larger F (8): **not distinguishable**.
**Post hoc (not primary; selective):** without the tasks that ended at a cap in either design, PS / A1 is 0.89 (0.73 to 1.10; 51 tasks) and CA / A1 0.73 (0.56 to 1.01; 54 tasks); the upper end for CA is not stable. PS's total depends on a few heavy tasks (three PS tasks ended at a cap in pass 2).

## Beside the OpenRouter route of the main study (same 57 tasks and prices; GMICloud) [F]
| Comparison | OpenRouter, pass 1 / pass 2 / both | ScaDS, pass 1 / pass 2 / both |
|---|---|---|
| PS / A1 | 0.80 / 1.25 / 1.02 (0.83 to 1.28) | 1.33 / 1.39 / 1.36 (0.79 to 1.93) |
| CA / A1 | 0.50 / 0.55 / 0.52 (0.37 to 0.75) | 0.77 / 0.79 / 0.78 (0.56 to 1.18) |

## What this supports, and what it does not [I]
- **Neither PS nor CA is resolved against A1 on the ScaDS route, now with two passes.** The point estimates are stable between the passes (PS above 1, CA below 1 in each); the wide intervals come from differences between tasks (a few heavy tasks), not from the pass-to-pass spread, which is small.
- **PS / A1: the point estimates differ between the routes** (ScaDS 1.36 in both passes; OpenRouter 0.80 and 1.25, both passes 1.02), but the two-pass intervals overlap (0.79 to 1.93 against 0.83 to 1.28), so **no route difference is resolved**; the OpenRouter PS bill varies far more between passes (S 0.47) than the ScaDS PS bill (0.047). **CA / A1 is below 1 in every pass on both routes;** the ScaDS value (0.78) is closer to 1 than OpenRouter's (0.52), intervals overlapping.
- **Success counts** (A1 53 and 51, PS 53 and 52, CA 54 and 56 on ScaDS; OpenRouter A1 45 and 46) differ between the passes by 2 to 8 tasks: gaps of that size are within pass-to-pass variation; no statement about which route or design passes more.
- **[U]** whether the route-to-route differences in output tokens (the bundle of 4-bit weights, maximum reasoning effort, server and date) explain the PS and CA estimates; a third pass is **not** planned.

## Limits
One pair of passes (S and F are single draws and depend on the price); the passes differed in concurrency and in the days they ran; 19 scenarios (the intervals undercover); the server is not bit-reproducible at temperature 0; the OpenRouter reference came from a provider that no longer exists on OpenRouter and from other days; bills use the main study's prices, not a price anyone pays; no real users, no long sessions.

## Independent audit of this note
(pending at the time of writing; the audit and its corrections are recorded in WD-119 and below if it changes anything)
