# D5 pass 2 results: the second held-out pass of DeepSeek-V4.1-Flash on the university API (ScaDS), designs A1, PS and CA (written 2026-11-29; AUTH-067, INT-T-096; protocol `D5-PASS2-PROTOCOL.md`)

**Status:** complete (9 cells, 2026-11-27 19:28 to 2026-11-29 02:56 UTC, with one machine restart; 504 of 504 task runs done and scored, 168 tasks per design; 0 scoring errors). **Estimation only; same route, model and 168 test_normal tasks as pass 1; aggregate outcomes only (the benchmark's rule for test splits): no task text, per-task report or per-task outcome is stored or was read for this note, so success flips between the passes (F) cannot be computed.** The analysis was run once, after all 9 cells closed (`tools/d5_analyze.py` with `D5_PREFIX2=d5p2-ds`; figures in `d5-results.json`; the pass-1 figures in that file are unchanged by it). Bills are tokens at assumed DeepSeek prices (0.2 / 0.02 / 0.6 dollars per million: fresh, cached, output); the route is free. **Independent audit: pending at the time of writing.** Labels: **[F]** counted or computed from our records, **[I]** interpretation, **[U]** unknown.

## What ran [F]
- **Counting rule:** a request row counts only if its task is done in the first attempt that completed it. Tasks that were in flight when a per-run cap of 800 requests, or the machine restart, ended an attempt were completed in a later attempt (`-r2`, `-r3` folders); the interrupted attempts' rows are not counted.
- **A machine restart** (2026-11-28 about 16:04 UTC) stopped the run for about 55 minutes; the resume script restarted it; one in-flight task of the PS cell on chunk 1 was run again from the start. The same kind of task ended at the 50-step cap in the first attempt after over an hour and finished in 18 requests in the later one: **the server does not reproduce trajectories at temperature 0.**
- **Concurrency differed from pass 1:** pass 2 ran next to K0 on GLM (about 6 hours) and the D6 pilot (about 9.5 hours; other models on the same API), and alone for the rest; pass 1 ran next to the D4 passes for part of its time.
- **Diagnostic views:** during the run I printed task ids and termination classes of some held-out tasks (not scores, not task content, not outcomes) to see why a cell was slow; from that point I used aggregate counts only. That is more task-wise than the rule intends and is reported here for the human to judge.

## Per design, pass 1 and pass 2 [F]
| Design | Passed (of 168), pass 1 / 2 | Bill total (assumed prices), pass 1 / 2 | Requests per task | Cached share | Tasks ended at a cap |
|---|---|---|---|---|---|
| A1 | 143 / 145 | 3.152 / 3.034 | 15.5 / 15.0 | 0.938 / 0.934 | 14 / 12 |
| PS | 138 / 149 | 3.680 / 3.028 | 13.1 / 11.75 | 0.938 / 0.939 | 13 / 7 |
| CA | 153 / 157 | 3.823 / 3.112 | 15.7 / 15.55 | 0.924 / 0.932 | 1 / 0 |
K0 (pass 1 only; not repeated): passed 154, bill 3.579. Failed requests in done tasks, pass 2: A1 5, PS 2, CA 7 (pass 1: 6, 11, 4); a failed request is billed 0 by convention. The cap column counts step caps (50 steps) and per-task cost stops together; whether a capped task's bill is censored depends on which one it was, which I did not examine task by task.

## The spread between the two passes [F]
| Design | S (absolute change of the total bill) | Signed ratio pass 2 / pass 1 | Net change of the pass count |
|---|---|---|---|
| A1 | 0.038 | 0.962 | +2 |
| PS | **0.177** | 0.823 | **+11** |
| CA | **0.186** | 0.814 | +4 |
- **PS and CA changed much more between passes than A1** (S 0.18 and 0.19 against 0.04); the pass-2 totals are 18% and 19% lower for them. On the same tasks the PS pass count moved by 11, as much as the whole gap between designs in either pass; **the pass count of PS went from 5 below A1 to 4 above it** (A1 143 and 145; PS 138 and 149). Which tasks changed is not stored (aggregate-only), so F is unknown.
- **[F, from the D4 pass-2 note]** S on GLM (a different model and server on the same route) was 0.082, 0.047 and 0.061; here it is larger for PS and CA. Each is one pair of passes: no model effect is claimed.

## PS and CA against A1, over both passes (per-task means; scenario bootstrap over 56 clusters; intervals flagged reliable by the code but still wide) [F]
| Comparison | Two passes | Pass 1 alone | Pass 2 alone (ratio of totals only) | Price sweep (cached price 0.025 to 1.0 of fresh) | Cold first request |
|---|---|---|---|---|---|
| PS / A1 | **1.08 (0.61 to 1.75)** | 1.17 (0.67 to 1.91) | 1.00 | 1.03 to 1.11 | 1.12 |
| CA / A1 | **1.12 (0.78 to 1.56)** | 1.21 (0.78 to 1.80) | 1.03 | 0.59 to 1.35 | 1.10 |
**The reading rule fixed in the protocol** (a ratio is called different from 1 only if its interval excludes 1 and its distance from 1 exceeds the larger S): **PS / A1** distance 0.084 is below the larger S (0.177) and the interval contains 1: **not resolved**. **CA / A1** distance 0.121 is below the larger S (0.186) and the interval contains 1: **not resolved**. Success: the pass counts move between passes by 2 to 11 tasks, more than the gaps between designs (PS and A1 5 below and 4 above; CA and A1 10 and 12 above), and no flip count exists: **no success statement** beyond the counts shown.
- **The sign of CA against A1 depends on the cached price:** above 1 at cached prices up to 0.1 of fresh (1.12 at 0.1), below 1 from 0.2 (0.95 at 0.2, 0.72 at 0.5): the crossing lies between, about 0.17 by interpolation; the assumed DeepSeek cached price is 0.10 of the fresh one. PS stays at 1.03 to 1.11 over the whole sweep.

## Beside the earlier D5 and D4 results (never pooled across routes or models) [F]
| Study | PS / A1 | CA / A1 |
|---|---|---|
| D5 pass 1 (held out) | 1.17 (0.67 to 1.91) | 1.21 (0.78 to 1.80) |
| **D5 two passes (held out)** | **1.08 (0.61 to 1.75)** | **1.12 (0.78 to 1.56)** |
| D4, GLM-5.3 on the same route, two passes (dev) | 1.36 (0.79 to 1.93) | 0.78 (0.56 to 1.18) |
| OpenRouter, GLM-5.3, main study (dev) | 1.02 (0.83 to 1.28) | 0.52 (0.37 to 0.75) |
K0: pass 2 does not repeat it, so **K0's comparison with the designs stays as in `D5-RESULTS.md` (pass 1 of each design against K0's one pass; it depends on the cached-price ratio)**; a two-pass comparison with K0 was not in the pre-fixed analysis and was not run.

## What this supports, and what it does not [I]
- **Neither PS nor CA is resolved against A1 on the held-out tasks with two passes** (estimates 1.08 and 1.12, intervals 0.6 to 1.8 and 0.8 to 1.6, distances smaller than S). The point estimates moved toward 1 between pass 1 and the pooled value (PS 1.17 to 1.08; CA 1.21 to 1.12), driven by pass 2 alone being near 1 (1.00 and 1.03): **the single-pass estimates of D5 were partly pass-to-pass variation** [I].
- **The spread is large for the two designs that reason more:** PS and CA's bills changed by about 18% and 19% in the second pass with no change of setting. A comparison of these designs from one pass would therefore carry a variation of that size. **[U]** whether the cause is the server (batching, cache state, concurrency), the models' long reasoning loops, or the arm order.
- **PS's pass count rose by 11 tasks** with no change of setting; this is the size of the variation to keep in mind for any success comparison on this model and route.
- **No claim about K0 beyond `D5-RESULTS.md`, none about real users, none about other routes.**

## Limits
One pair of passes (S is a single draw and depends on the assumed price and on cache state); the server is not reproducible at temperature 0; concurrency and the machine restart differ between the passes; the intervals have 56 clusters and are wide; **capped tasks are not analysed** (per-task bills and termination classes are what a cap sensitivity needs, and the human has not answered whether they may feed analyses under the benchmark's rule); the sqlmodel caveat of D5 stands; bills use assumed prices, not a price anyone pays; no real users, no long sessions; the second pass reuses the same test tasks (a measurement of variability, not tuning: no setting was changed after any result).

## Independent audit of this note
(pending)
