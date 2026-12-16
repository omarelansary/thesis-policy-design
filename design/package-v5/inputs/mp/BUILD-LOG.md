# Pilot P (seeded memory on A1): build log

Authority: **AUTH-082** (INT-T-152 plan, INT-T-153 human's confirmation, 2026-12-16): build only, mock agent only; no model request, no network call to a model API, no spend. This session: components 1 to 3, then stop at checkpoint 1. Owner of every file below: the lead session (one writer). Branch `v5-memory-phase`.
Status: **proposal code with offline tests; nothing here is validated by an independent reader yet; nothing has been run against any model.** Not read: phase B outputs, test_normal, test_challenge, `~/r3-work/aw-root-tn/`, any run log (the store tests use synthetic run directories only). The train+dev ground truth (`~/r3-work/aw-root`, 147 tasks) was read for the feasibility test, as M3 and M3b did; the test prints counts only.

## Files
| File | Component | Test | Result 2026-12-16 |
|---|---|---|---|
| `tools/mp/mp_data.py` | shared: train+dev loader (refuses test splits), name forms, canonical JSON and hashing | used by all tests; `test_loader_rejects_test_splits` | pass |
| `tools/mp/mp_assign.py` | 1: assignment generator (B2, A, null), task-disjoint solver with seeded restarts, manifest + `manifest_sha256`, validator, realised recurrence | `tools/mp/tests/test_mp_assign.py` (9 tests) | 9/9 pass |
| `tools/mp/mp_store.py` | 2: per-user stores from A1 `events.jsonl` (`type == "call"`, `route == "run"`, non-core inner), open loop, gates `any` / `success`, `store_sha256` | `tools/mp/tests/test_mp_store.py` (8 tests, synthetic run dirs) | 8/8 pass |
| `tools/mp/mp_seed_rules.py` | 3: own_naive, own_gate, own_task, plc_pool (P2), plc_matched (P2@, per session), plc_family (P3, scheme A), rand_same_apps, oracle; donor-store assertion; `plan_seeds` + `seeds_sha256`; offline `score` | `tools/mp/tests/test_mp_seed_rules.py` (11 tests) | 11/11 pass |
| `tools/mp/tests/fixture_aw.py` | synthetic AppWorld root (15 scenarios x 3 tasks, 4 apps), reference-simulator loader, synthetic run-dir writer | (fixture) | n/a |
| `inputs/mp/ref/{m3-design.md, m3b-feasibility-corrected.md, m1-inventory.md, sim_b.py}` + `SHA256SUMS` | byte copies of the design sources and the reference simulator from the auditor session's scratchpad (`/tmp/claude-1000/s/917952554576/scratchpad/mp/`), kept because a scratchpad can be cleared; unaudited proposals by agents | sha256 in `SHA256SUMS` | n/a |
| `inputs/mp/BUILD-LOG.md` | this file | | |

Total 28 tests, all pass (after the audit fixes below). Run (single process, about 3 s in all): `cd design/package-v5/tools/mp/tests && for t in test_mp_assign test_mp_store test_mp_seed_rules; do python3 -I $t.py; done`

## Acceptance tests of the plan, as met
1. **Same seed, same manifest hash:** two generations with seed 123 give byte-identical files and equal `manifest_sha256`; seed 124 differs; a tampered manifest fails `check_hashed`. The hash covers the generator's own file SHA-256 and the pool digest, so a code or pool change also changes it.
2. **U=20, n=7 feasible on the 147 train+dev tasks:** 10/10 seeds, first attempt, for B2 beta 0/4/8, A eps 0.25 and null; every manifest passes the validator (no scenario twice for a user; task-disjoint; n sessions; pool digest). Realised recurrence rho (ground truth, reporting only), mean of 10 seeds: B2 b0 0.292, b4 0.380, b8 0.439; A e.25 0.324; null 0.284 (m3b task-disjoint: b4 0.39, b8 0.46).
3. **B2 draw order = M3's `pop_B2_disjoint`:** same random state gives the same population (30 seeds x beta 0/4/8 on the fixture, infeasible draws included).
4. **Stores rebuild identically:** run dirs given in either order give byte-identical store files and equal `store_sha256`. Record rule, stopped-record exclusion with rerun, refusal of non-A1 run directories (`meta.arm`; audit S1), gates, history strictly earlier, duplicate valid records refused, missing records refused (or flagged with `allow_missing`), optional schema hash: all tested.
5. **Seed rules = simulator `sim_b.py` on a fixed fixture:** (a) function level, 900 checks: own_naive, own_gate (theta 0.35/0.5/0.7, minc 1/2), own_task (same df), oracle give the simulator's lists; (b) aggregate level: a driver mirroring `sim_b.run_users` (same calendar and random streams) reproduces every counter (sessions, offered, hits, need, seeded, any, full, coverage) for own_naive, the six gates, own_task, oracle, P2, all P2@ and P4, at m 1/3/5, on B2 with task reuse (3 seeds), B2 task-disjoint (2 seeds) and null. **Mutation check:** first as a scratch script (own_naive tie-break by name, gate `>` for `>=`, own_task tau 0.25, placebo keeping the target scenario, reversed oracle: each detected), then kept as `test_mutations_are_detected` (three mutations). (c) **`plan_seeds` itself** (audit S3) reproduces the simulator's counters for m_own, m_gate, m_task, m_plc, m_orac and the matched placebos m_plc_gate/m_plc_task/m_plc_own (P2@), 3 seeds x 3 task-disjoint B2 populations; m_plc_fam equals the simulator's P3 on scheme A.
6. **Donor store never holds the target scenario:** `donors()` asserts it, plus no own-user and no later (k >= target) donor; tested both ways. `plan_seeds` checks it for every session.

## Points for the checkpoint-1 auditor and the human (choices made in the build; none tuned on outcomes)
1. **Gate: decided by the human 2026-12-16 (INT-T-154, WD-164).** M3b showed theta 0.35 and 0.5 seed 61-99% of sessions and are not gates (m3b section 1). The gate is no longer a primary arm: `ARMS` = m_own, m_plc, m_rand, m_orac (m_own has no threshold, only the cap m); m_gate (theta 0.35) and m_gate70c2 (theta 0.7, at least 2 uses) are optional arms; `gate_sweep()` reports own_gate over theta 0.35/0.5/0.7 x minc 1/2 offline, reporting only (tested in `test_plan_seeds_is_deterministic_and_disjoint`).
2. **rand_same_apps draws from the live catalogue of the store's apps**, whereas `sim_b` drew from the 64 gold-needed APIs only (`ALLAPIS`); live P4 precision will therefore be lower than M3b's 0.06-0.13. The equality test passes the simulator's list as the catalogue.
3. **Gate denominator:** own_gate's share is over the user's *included* earlier sessions (gated-out sessions count neither in the numerator nor the denominator). In `sim_b` every session is included, so the two agree on the fixture.
4. **own_task's idf** is fitted on the instructions of every session with calendar index < k (all users, gated or not), as in `sim_b`; votes come only from the user's included entries.
5. **m_plc is P2 top-m, not count-matched**; per-session count-matched arms m_plc_own, m_plc_gate, m_plc_task (P2@) exist as optional arms (audit S2).
6. **Scheme A at U=20 task-disjoint is weak:** only two app families have >= 7 scenarios (spotify 22, phone+venmo 12); at eps 0 a third of sessions (0.326) fall back outside the home family, at eps 0.25 0.168 (10 seeds). The realised home share (0.67, 0.59) must be reported instead of the nominal eps. B2 is unaffected.
7. **Open loop removes the ordering constraint:** the stores come from A1 runs only, so every A1 session can run first and every seeded arm afterwards (no per-user sequential scheduling across arms). Relevant to component 5.
8. **Not fixed yet (pre-registration, before any live run):** the official generator seed(s), scheme and dials, gate, m sweep, and the hash of the manifests and the seed plan. No official manifest was generated in this session.
9. **Oracle order:** first m required non-core tools by AppWorld name (as `sim_b`), not by first use.

## Checkpoint 1: independent audit (2026-12-16)
Reviewer: design-challenger, fresh context, read only, did not run code: `reviews/pilot-p-checkpoint1-audit-2026-12-16.md` (RV-0029; the lead added the record header fields the verifier requires). **0 blocking, 6 should-fix, 9 notes.** Confirmed: B2 draw order equals `pop_B2_disjoint`; nothing non-deterministic in the manifest hash; `mp_store` field names match what `v5_policy.py` writes; no look-ahead in the seed rules; gold need enters only oracle and scoring. Builder choices 2, 3, 4, 7, 8, 9 agreed; 1 needs the human; 5 fine for m_own/m_plc only; 6 right.
| Item | Disposition |
|---|---|
| S1 store accepts any run dir | **Fixed:** `read_run_dir` refuses `meta.arm != "a1"`; sources record arm, tag, model; test added. |
| S2 no per-session count-matched placebo | **Fixed:** rule `plc_matched` (arms m_plc_own, m_plc_gate, m_plc_task), checked against the simulator's P2@. Which arms run live is the human's choice. |
| S3 `plan_seeds` not checked against the simulator | **Fixed:** `test_plan_seeds_equals_simulator`. |
| S4 gate: theta 0.35 passes every tool at k = 1 (n = 1), seeds 71-99%; "any" gate implemented as "terminated normally" | **Theta part decided by the human** (INT-T-154, WD-164): no gate among the primary arms; m_gate optional; offline `gate_sweep()`. **Still for the human:** the store gate definition ("any" normal end or "success"). |
| S5 no same-family placebo for scheme A | **Fixed:** rule `plc_family` (arm m_plc_fam), equal to the simulator's P3. |
| S6 pre-registration cannot be single-stage | **For the human, proposed:** stage 1 before any A1 request: manifests, rules, arms, catalogue hash, commit id and Python version; stage 2 after A1 and before any seeded request: store and seed-plan hashes. Order enforcement belongs in the run driver (component 5). |
| Notes (9) | Carried to later components: the donor assertion is partly tautological (filter and assert test one condition; the look-ahead part is a real check); the success gate uses the benchmark's evaluation; errored calls are recorded; reruns inside one run directory would merge tool lists (the driver must write one directory per attempt); hash checks only in the CLIs; the manifest holds gold-derived habit fields; no timestamp in the store; `is_core` to be asserted against the FixedSurface core set at component 4. |

## Not done (later checkpoints)
Components 4 to 8 (SeededSurface, run-driver copy, OpenRouter transport with the budget guard, tautology report, analysis wrapper), the mock end-to-end dry run and the cost estimate. The live run needs phase B finished, the human's written go and a new AUTH.
