# D4 K0: the all-tools baseline on GLM-5.3 and the university API (protocol written 2026-11-27 before any request of this run; AUTH-067, INT-T-096)

**Status:** an addition to D4 (`D4-PROTOCOL.md`, `D4-RESULTS.md`, `D4-PASS2-RESULTS.md`), run by the lead under the human's delegation of the free items. **K0 is added after the results of A1, PS and CA on this route were known (both passes); the order of events is stated for that reason.** Estimation only; a separate route, never pooled with OpenRouter; no new price (free).

## Question
D4 compared A1, PS and CA against each other on the university API, but **not against K0** (all 469 tool definitions declared on every request), the reference every design is meant to beat. The main study had K0 on OpenRouter; D5 had it on DeepSeek, where the comparison with K0 depended on the cached-input price. **Does the same hold for GLM-5.3 on the university API?**

## Design
- **Same 57 dev tasks** (`../main/MAIN-TASKS.json`, chunks of 21, 18 and 18), **arm K0**, one pass, the same model (`zai-org/GLM-5.3`), harness copy (`v5_pilot_scads_glm.py`, pinned, unchanged), prompts, settings, price assumption (0.70 / 0.13 / 2.2 dollars per million) and pacing as D4. Tags `d4k0-glm-k0-c<chunk>`; further attempts `-r2`, `-r3`. 3 cells.
- **Resumable as D4:** own driver copy `run_scripts/d4k0_plan.sh`, commands `d4k0_resume.sh`, `d4k0_stop.sh`, `d4k0_status.sh`, progress `local/d4k0.progress`, stop file `local/D4K0-STOP`, done markers `local/d4k0-done`, gate and pins in `inputs/d4k0/`, offline tests `tools/tests/test_d4k0_plan.py`.
- **Limits:** the same key, so the D4 ledger continues (cumulative: 4,819 requests and about 25 reference units used of 6,000 and 100); K0 needs roughly 500 to 700 requests. If the cap stops it, the lead reports and does not change the cap without a recorded amendment.
- **Expected duration:** the GLM route allows one request every 35 seconds; K0 needs about 10 requests per task: **about 6 to 12 hours**.

## Analysis (fixed now; `tools/d4_analyze.py`, extended; run once after the 3 cells close)
K0 per arm statistics as for the other arms; **each design (A1, PS, CA) divided by K0 over the same 57 tasks, using both passes of the design (per-task means) against K0's one pass**, with the scenario bootstrap, the price sweep and the cold bound; K0's success count beside the others'. One pass of K0: **no spread S for K0 and no flip count**, so no "different from K0" verdict; statements are descriptive. Reported beside the OpenRouter main study's K0 comparison on GLM and D5's K0 comparison on DeepSeek, never pooled.

## Limits stated in advance
One pass of K0; added after the other results were known; the route's 4-bit weights, maximum reasoning effort and cache behaviour differ from OpenRouter's; K0's bill depends on the assumed cached price (K0's prompt is almost all cached); intervals with 19 clusters undercover; runaway generations and per-task cost stops can censor bills; bills use the main study's prices.

## Amendments
(none yet)
