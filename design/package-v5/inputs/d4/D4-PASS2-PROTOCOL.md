# D4 pass 2: the second pass of GLM-5.3 on the university API (protocol; AUTH-063, INT-T-092; written 2026-11-25 before any request of pass 2)

**Status:** an addition to D4 (`D4-PROTOCOL.md`, `D4-RESULTS.md`), chosen by the lead under the human's delegation "if there is sth we can do till D5 is done in parallel go ahead and do it". **Estimation only; a separate route, never pooled with OpenRouter; no new price (free).** D5 keeps priority: pass 2 is stopped first if it harms D5.

## Question
D4 had **one pass**, so it had no pass-to-pass spread S and no flip count F, and the main study's rule for calling a bill ratio different could not be applied in full (`D4-RESULTS.md`: PS against A1 changed side of 1 between routes, CA stayed below 1, all unresolved). **A second identical pass on the same route measures S and F** and lets the same rule be applied to the university-API route.

## Design (nothing changes except the tag and the order of the arms)
- **Same tasks (the 57 dev tasks of `../main/MAIN-TASKS.json`, three chunks), arms A1, PS and CA, same model, harness copy (`v5_pilot_scads_glm.py`, pinned, unchanged), prompts, step cap, pacing, price assumption and stop rules as pass 1.** Tags `d4p2-glm-<arm>-c<chunk>`; further attempts of a cell `-r2`, `-r3`. 9 cells.
- **Order:** within each chunk the arms run in the order **reversed** relative to pass 1 (chunk 0: CA, PS, A1; chunk 1: A1, CA, PS; chunk 2: PS, A1, CA), so that time of day and server load are not confounded with the arm in the same way twice.
- **Resumable as pass 1:** own driver copy `run_scripts/d4p2_plan.sh` (pass 1's pinned driver unchanged), commands `d4p2_resume.sh`, `d4p2_stop.sh`, `d4p2_status.sh`, progress `local/d4p2.progress`, stop file `local/D4P2-STOP`, done markers `local/d4p2-done`; the state helper `d4_state.py` is the pinned pass-1 one; its own gate `inputs/d4p2/G0.json` and pins `inputs/d4p2/PINS.json`; offline tests `tools/tests/test_d4p2_plan.py` (18 checks, pass).
- **Limits:** the same key, so the ledger of pass 1 continues (at most 6,000 requests and 100 reference units in all; pass 1 used about 2,300 requests and 16.6 units, so pass 2 fits); one request in flight, at least 35 s between requests, output tokens under 2,400 per minute.
- **Expected duration:** pass 1 took about 30 hours of wall time with interruptions: **about 1.5 days**.

## Analysis (fixed now; `tools/d4_analyze.py`, extended)
The pass-1 analysis stays. Added once pass 2 exists: **S** (the absolute change of a design's total bill between the two passes over the tasks both passes completed), **F** (the number of tasks whose success differs between the passes; allowed: dev tasks), and the main study's rule (`groupb_analyze.rule`) for PS and CA against A1 over both passes (means of the two passes per task), with the scenario bootstrap, the price sweep and the cold bound. **Reading rules as in the main study:** a bill ratio is called different only if its interval excludes 1, the distance from 1 exceeds the larger S and both estimates (57 and 42 tasks) lie on the same side of 1; otherwise "not resolved". Never pooled with OpenRouter; the OpenRouter result is shown beside it.

## Limits stated in advance
As D4 (one benchmark, one model, one free route; 4-bit weights and maximum reasoning effort fixed by the server; the OpenRouter reference came from a provider that no longer exists on OpenRouter; bills at assumed prices); two passes measure the spread only roughly; the second pass runs while D5 uses the same university API with another model: if the API's limits are per key, either run could be slowed (watched).

## Verified before the first request (2026-11-25)
(a) The driver copy passes the 18 offline checks of pass 1's driver (first cell of chunk 0 is now CA). (b) Gate and pins: the shared pinned files (harness, task file, state helper, runner, preflight, fixed surface) have the same hashes as pass 1's. (c) **The extended analysis was tested on the earlier DeepSeek study's two passes** (`D4_PREFIX=d1-ds D4_PREFIX2=d2-ds`): the flip counts F equal the stored ones (A1 4, PS 1, CA 0); S differs by less than 0.01 because the test used GLM prices and the stored values DeepSeek's.

## Amendments
(none yet)
