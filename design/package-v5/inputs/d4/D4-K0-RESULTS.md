# D4 K0 results: the all-tools baseline on GLM-5.3 and the university API (ScaDS), one pass (written 2026-11-28; AUTH-067, INT-T-096; protocol `D4-K0-PROTOCOL.md`)

**Status:** complete (3 cells, 2026-11-27 19:30 to 2026-11-28 01:27 UTC, no interruption; 57 of 57 tasks done and scored; 0 evaluation errors). **Estimation only; a separate route, never pooled with OpenRouter. K0 was added after the A1, PS and CA results of D4 (both passes) were known; the order of events is stated for that reason.** The analysis was run once, after the 3 cells closed (`tools/d4_analyze.py`; figures in `d4-results.json`; the earlier figures in that file are unchanged). Bills are tokens at the main study's GLM prices (0.70 / 0.13 / 2.2 dollars per million: fresh, cached, output) as an assumption; the route is free. **Independent audit: pending at the time of writing; the section at the end is filled when it reports.** Labels: **[F]** counted or computed from our records, **[I]** interpretation, **[U]** unknown.

## What K0 did [F]
- **57 dev tasks, one pass: 53 passed;** 8.5 requests per task; **98% of input tokens cached;** about 82,000 prompt tokens per request (every request declares all 469 tool definitions) and 7,468 output tokens per task; bill total 6.469 reference units (A1 2.846 and 2.612, PS 3.796 and 3.620, CA 2.185 and 2.053 in the two passes). One task ended at the per-task cost stop (`task_cap`; its bill is censored), 56 completed; 4 failed request rows (billed 0 by convention); 2 outputs were cut at the output limit.
- **Concurrency:** K0 ran next to the D5 second pass and the D6 pilot (other models on the same API); no effect was looked for or seen on its cached share.

## Each design against K0, same 57 tasks (design: per-task mean of its two passes; K0: its one pass; scenario bootstrap over 19 scenarios; intervals flagged unreliable by the code) [F]
| Design / K0 | Ratio of bills, all 57 | The 42 tasks outside the pilot | Price sweep (cached price 0.025 to 1.0 of fresh) | Cold first request |
|---|---|---|---|---|
| A1 / K0 | **0.42** (0.34 to 0.52) | 0.44 (0.34 to 0.54) | 0.86, 0.70, 0.54, 0.41, 0.30, 0.26 | 0.32 |
| PS / K0 | **0.57** (0.31 to 0.95) | 0.61 (0.29 to 1.06) | 1.14, 0.94, 0.73, 0.56, 0.42, 0.36 | 0.45 |
| CA / K0 | **0.33** (0.23 to 0.49) | 0.37 (0.26 to 0.56) | 0.59, 0.49, 0.40, 0.32, 0.26, 0.23 | 0.25 |
Passed (of 57): K0 53; A1 52.0, PS 52.5, CA 55.0 (means of the two passes; counts only, not classified). Requests per task: K0 8.5; A1 14.9, PS 10.9, CA 16.3.
**Beside the other routes (never pooled):** OpenRouter, GLM-5.3, main study (designs over both passes against K0's one pass, same prices): **A1 0.31 (0.24 to 0.40), PS 0.32 (0.22 to 0.42), CA 0.16 (0.14 to 0.20)**; K0 passed 44 of 57 there against 45.5, 47.0 and 52.0. DeepSeek on the same API (D5, held out, assumed DeepSeek prices): A1 0.88 (0.65 to 1.13), PS 1.03 (0.62 to 1.55), CA 1.07 (0.80 to 1.38); at the DeepSeek list price 1.6, 2.0 and 2.6.

## What this supports, and what it does not [I]
- **On the GLM route of the university API every design costs less than K0 at the assumed prices** (point estimates 0.33 to 0.57; the intervals of A1 and CA exclude 1; PS's excludes it narrowly on all 57 tasks and contains it on the 42 outside the pilot). K0 has one pass and no spread, every interval is flagged unreliable, and the designs' own pass-to-pass spreads are small (S 0.05 to 0.08, `D4-PASS2-RESULTS.md`), so the direction is clear while the main study's rule for calling a difference cannot be applied in full (no S for K0).
- **The direction agrees with the OpenRouter main study** (every design well below K0) **and not with DeepSeek's held-out result** (designs near 1 at the assumed prices): the comparison with K0 depends on the model, the route and the price. The magnitude on this route (0.33 to 0.57) is weaker than on OpenRouter (0.16 to 0.32).
- **The comparison depends on the cached price, but less than on DeepSeek:** PS rises above 1 only when cached tokens cost about 0.05 of fresh ones or less (1.14 at 0.025; 0.94 at 0.05); A1 and CA stay below 1 at every price of the sweep. The assumed GLM cached price is 0.19 of the fresh one.
- **Success:** K0's count (53) is within the range of the designs' (52.0 to 55.0); no classification (one pass, no flip count).
- **[U]** K0's own pass-to-pass spread on this route (one pass: a second pass would measure it); whether K0's two cut outputs and one cost-stopped task move its bill (a censored task understates K0).

## Limits
One pass of K0 (S unknown); added after the other results were known; this route's 4-bit weights and maximum reasoning effort differ from OpenRouter's; K0's bill is almost all cached tokens, so it depends on the assumed cached price and on this server's cache behaviour; 19 scenarios (the intervals undercover); a censored K0 task and truncated outputs; bills use the main study's prices, not a price anyone pays; no real users, no long sessions.

## Independent audit of this note
(pending)
