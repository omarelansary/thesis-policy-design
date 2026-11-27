# D4 results: GLM-5.3 on the university API (ScaDS), designs A1, PS and CA, one pass (written 2026-11-25; corrected 2026-11-26 after an independent audit; AUTH-060, INT-T-089)

**Status:** complete (all 9 cells closed, 2026-11-24 11:50 UTC to 2026-11-25 17:45 UTC). **Estimation only; a separate route, never pooled with the OpenRouter runs.** Numbers come from `d4-results.json` (`tools/d4_analyze.py`, reproducible). **Independent audit (2026-11-26, one agent with fresh context, own code):** every recomputable number matched (bootstrap ends within 0.03); the audit found one wrong sentence, one overclaimed headline (the "route-dependent" reading of PS, contradicted by the OpenRouter route's own second pass) and several missing limitations: all are corrected below (WD-116). Labels: **[F]** counted or computed from our records, **[I]** interpretation, **[U]** unknown, **[V]** a vendor or prior-art claim, not measured here. Protocol: `D4-PROTOCOL.md` (no amendment). **A second pass was run afterwards (D4 pass 2, AUTH-063; `D4-PASS2-RESULTS.md`): it measured the spread this note lacks (S 0.05 to 0.08, F 2 to 8) and leaves PS and CA unresolved against A1 with both passes; this note describes pass 1 only.**

## What ran, and how clean it was [F]
- **57 dev tasks per arm, 3 arms, one pass: 171 task runs, all done and scored; 0 missing, 0 evaluation errors.**
- **Interruption:** from 2026-11-24 17:27 UTC the harness got connection errors (two failed rows, then a stop) and the connection stayed down until at least 19:17 UTC (about 1 h 50 min). The driver's log has a 93-minute gap (it logged the stop only at 19:00); a suspended laptop is the likely cause but **no log records it** (d4.stdout is empty). The driver then waited 300, 600 and 1,200 s; the second cell needed 4 attempts; the fourth completed the 14 remaining tasks. **Nothing was counted twice** (a request row counts only if its task is done in the first attempt that completed it); **15 rows of the abandoned in-flight task of PS (about 0.017 reference units) are excluded by that rule**; A1 and CA have no excluded rows.
- Failed requests in the rows of done tasks (the tasks were finished anyway): A1 6, PS 4, CA 7 of about 890, 610 and 940 request rows; **a failed request is billed 0 by convention; requests per task below include failed rows, cached share and token figures use successful rows only.** Seven requests ended with finish reason "length" at the 16,384-token output limit (A1 2, PS 5): their output was truncated.
- Settings: `zai-org/GLM-5.3` on ScaDS, temperature 0, step cap 50; **the arm code is the main study's, the harness is a copy with three changes** (own ledger and limits, per-task scoring, a stop file; `D4-PROTOCOL.md`). **[V] The server serves 4-bit weights (W4A8) and fixes reasoning effort at its maximum (stored vendor pages `SCADS-LIMITS` and the P2b results); not measured here;** the OpenRouter runs used fp8 (by OpenRouter's label) and medium effort (confirmed in the run meta). **Bills are tokens at the main study's GLM prices (0.70 / 0.13 / 2.2 dollars per million: fresh, cached, output) as an assumption; the route is free.**

## Per arm [F]
| Arm | Tasks passed (of 57) | Requests per task | Cached share | Output tokens per task | Tasks at a cap |
|---|---|---|---|---|---|
| A1 | 53 | 15.6 | 0.91 | 9,282 | 2 (step cap) |
| PS | 53 | 10.7 | 0.93 | 12,940 | 1 (the per-task cost stop at 0.72 of 0.75 reference units: **that task's bill is censored, PS is understated for it**) |
| CA | 54 | 16.5 | 0.88 | 3,443 | 0 |

## PS and CA against A1 on this route [F; one pass, so no spread S and no flip count: the main study's rule for calling a difference cannot be applied in full; every interval is flagged unreliable by the code (19 clusters undercover in simulation, about 0.89 to 0.92)]
| Comparison | All 57 tasks | The 42 tasks outside the pilot | Price sweep (cached price 0.025 to 1.0 of fresh) | Cold first request |
|---|---|---|---|---|
| PS / A1, ratio of bills | 1.33 (0.78 to 1.93) | 1.27 (0.70 to 1.77) | 1.31 to 1.36 | 1.39 |
| CA / A1, ratio of bills | 0.77 (0.53 to 1.20) | 0.85 (0.51 to 1.48) | 0.69 to 0.86 | 0.76 |
Successes: PS 53 and A1 53; CA 54 and A1 53 (shown, not classified). Post-hoc variant without the tasks that ended at a cap (not primary, selective): PS / A1 1.18 (0.74 to 1.86; 3 tasks excluded), CA / A1 0.70 (0.52 to 0.98; 2 excluded; the upper end moves between 0.96 and 0.98 across bootstrap seeds).
**Task-level heterogeneity [F, lead and auditor]:** PS was cheaper than A1 on 47 of 57 tasks (median per-task ratio 0.73); its total ratio of 1.33 is carried by two tasks that make up 36% of PS's bill (one of them the cost-stopped task): **without them PS / A1 is 0.92**. CA was cheaper than A1 on 41 of 57 tasks (median 0.79).
**Reading [I]:** the point estimate of PS / A1 is above 1 and that of CA / A1 below 1 at every cached price, but every interval contains 1 (except the post-hoc CA variant, whose upper end is not stable), and PS's total depends on two tasks. The statements are descriptive: nothing is called cheaper, better or equivalent.

## The same designs on OpenRouter (main study, same 57 tasks; GMICloud) [F]
| Comparison | OpenRouter pass 1 | OpenRouter pass 2 | OpenRouter both passes | ScaDS (D4, one pass) |
|---|---|---|---|---|
| PS / A1 | 0.80 (0.73 to 0.87) | **1.25 (0.87 to 1.75)** | 1.02 (0.83 to 1.28) | 1.33 (0.78 to 1.93) |
| CA / A1 | 0.50 (0.34 to 0.73) | 0.55 (0.39 to 0.79) | 0.52 (0.37 to 0.75) | 0.77 (0.53 to 1.20) |
The OpenRouter route's own pass-to-pass spread is large for PS: **S = 0.47 and F = 14 flipped tasks** (A1: S 0.07, F 11; CA: S 0.03, F 4). Successes (of 57) on OpenRouter: A1 45 and 46 in its two passes, PS 49, CA 53 (pass 1); on ScaDS 53, 53, 54.
**Reading [I]:** (1) **the PS / A1 ratio is not stable even within the OpenRouter route** (0.80 in pass 1, 1.25 in pass 2); the ScaDS value 1.33 lies in the range of that within-route swing, so **these data do not show that the ordering of PS against A1 depends on the route**; one pass cannot separate a route effect from pass-to-pass variation. (2) CA / A1 was below 1 in every pass observed so far on both routes (0.50 and 0.55 on OpenRouter, 0.77 on ScaDS); the ScaDS interval overlaps the OpenRouter ones. (3) The success gaps (A1 53 against 45 or 46; PS 53 against 49) are of the size of the flips seen between two passes of the same route (F = 11 and 14), so they are not distinguishable from pass-to-pass variation; no statement about which route is better.

## The route bundle: ScaDS / OpenRouter bill of each design (same tasks and prices) [F; flagged unreliable]
A1 1.52 (1.32 to 1.89), PS 2.55 (1.53 to 3.76), CA 2.35 (1.78 to 3.45). **This ratio bundles everything that differs** (weights, reasoning effort, server, date, cache); the components are not separable here. What the logs show: output tokens per task 9,282 against 3,989 (A1), 12,940 against 4,129 (PS), 3,443 against 816 (CA); prompt tokens per task 164,000 against 128,000 (A1), 223,000 against 71,000 (PS) and **156,000 against 73,000 (CA: also 2.1 times higher, as are its requests per task, 16.4 against 11.0)**. By dollars (auditor's recomputation, 57 tasks, ScaDS against OpenRouter): output explains about 67% of the gap for A1 and about 26% for CA, where fresh and cached input explain the rest. The auditor also found reasoning tokens 5 to 25 times higher per task on ScaDS in the logs (consistent with the maximum reasoning effort, **not a test of it**).

## What this supports, and what it does not [I]
- Neither PS nor CA is resolved against A1 on this route (one pass); PS's total rests on two tasks; CA's point estimate is below 1.
- **No claim that the route changes the result:** the OpenRouter route alone moves PS / A1 from 0.80 to 1.25 between its two passes.
- **[U]** the pass-to-pass spread on the ScaDS route (measured later: `D4-PASS2-RESULTS.md`); whether the larger token use on ScaDS comes from the maximum reasoning effort, the 4-bit weights or both.

## Limits
**Pass 1 shared the university API with the D5 run for about 20 of its 30 hours** (the second pass ran mostly alone; whether this matters is unknown, see `D4-PASS2-PROTOCOL.md` amendment 2). One benchmark and one model on one free route; quantization, reasoning effort, caching and serving differ from the OpenRouter route and are not separable; one pass; 19 scenarios (the intervals undercover); the OpenRouter reference (2026-11-13 to 17) came from a provider that no longer exists on OpenRouter and a different date; bills use the main study's prices, not a price anyone pays; truncated outputs, a censored PS task and zero-billed failed requests bias bills slightly down; no real users, no long sessions.
