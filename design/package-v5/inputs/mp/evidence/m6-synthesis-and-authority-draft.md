# Memory phase: synthesis after M1-M5 and draft authority request (MP lead, 2026-12-16)

Status: proposal for the human. Nothing here is authorised, approved or run. Sources: m1-inventory.md, m2-recurrence.md, m3-design.md, m4-power-population.md, m5-challenge.md (all in this folder). M5 checked 57 claims; the substance of M1-M4 stands, with the corrections in section 2.

## 1. What is established (offline, stored evidence)
| Finding | Evidence | Label |
|---|---|---|
| All earlier memory tests put seeds in the tools array, which loses the cache; the group B 0.91 is not a clean test of the intended mechanism (G39) | v5_policy.py:678,695; p1_memory.py:194-195; 04-design.md:35; Stage A | [F] |
| AppWorld has no per-user signal: same user's other tasks predict needs at 0.25 vs 0.27 random; template siblings 0.97 but they are other people (G36). Every AppWorld memory result so far is template memory | D6-APPWORLD-CHECK:15-18 | [F] |
| No rule exists for "fairly shown negative" and P1 had 33 of 64 planned sessions (G37) | RESULTS-P1; GROUPB | [F] |
| Real recurrence data: only SWE-chat (developers) and FreeInference. Net seeding effect on SWE-chat about 0 +/- 0.5% for every rule | M2 sec.0, H5 | [F] exploratory |
| A seeding rule's plausible bill effect on AppWorld-like short tasks is -11% to +3%, typically -2% to -4% | M4 (model, factor 2-3 per input) | [I] |
| With M3's constructed users, own-minus-placebo is worth about +3% to +5% of the A1 bill even under the upper-bound credit | M5 sec.2(b) | [I] |
| No AppWorld pool can rule out an effect below about 12% (147 tasks) or 7-12% (417 tasks); 5% and 3% are out of reach | M4 table (e), reproduced by M5 | [I] |
| A text block after the instruction keeps A1's shared prefix by construction; that the block is cache-read across a user's sessions is unsupported, and each AppWorld task has its own persona in the system message | M5 4(v) | [I]/[U] |

## 1b. Corrected feasibility (M3b, re-checked by M5b; mp/m3b-feasibility-corrected.md)
- A pool-wide earlier-sessions popularity placebo hits h 0.29-0.34 in every scheme (the old one-donor placebo: 0.14-0.21). Own seeds equal it at habit strength beta 4 (0.31 vs 0.32), are below it at weak settings, and above it only at beta 8 (+0.07) and scheme A eps 0 (+0.06). Scheme A cannot separate user from role (pooled family beats own at every setting).
- Break-even at the measured prompt (14.5k): client 0.09-0.22, server 0.18-0.48. Own seeds and popularity both clear every client cell, so break-even does not tell memory of this user from popularity.
- Net bill, own minus placebo: -3% to +2% of the A1 bill (calculator credit), about +4% at best (non-template rules); against no seeds +1% to +7%. Oracle +19% to +21% (calculator credit); the measured-credit oracle (+25% to +42%) overstates Stage C's 15%/26% ceilings by about 1.65x.
- Smallest resolvable effect: 13.8% / 21.5% / 29.0% (low/mid/high variance) at 20 users x 7 sessions; about 11-12% at best on 147 tasks. Every simulated effect is below it, so a pilot of this size can only report "unresolved". Only a pilot measurement of the own-vs-placebo variance could change this (it would need to be 14-50x below the profile used).
- Checked: no look-ahead or leakage; the simulation reproduces from an independent brute-force implementation. P3 and P4 not re-checked.

## 2. Corrections to apply (from M5; now applied as ERRATA sections in the notes; M3's numbers superseded by M3b)
M3: bill percentages must use the measured prompt (H=14.5k, not 5k): oracle +21% (not +29%), placebo +1.3% (not -0.1%), break-even 0.14-0.16 for K=3 (not 0.20); add a pool-wide popularity placebo (earlier sessions only; the one-donor placebo understates the floor, popularity top-3 h about 0.31 in M5's look-ahead version); fix mean 3.8 not 3.9, own_task 0.43/0.47/0.54, placebo range down to -2.5%, "every non-oracle negative at server K=1,T=30" is false (task rule positive), "K=1 cleared only at beta 8" is false (beta 4 gives 0.31), SWE-chat gated-range calibration holds only at beta 8 and A eps 0; U=20, n=7 is pilot grade.
M4: S spans 0.03-0.48 (not 0.07-0.27); pop6 row does not bracket P1's -16%/+16%; "0.52 vs 0.22" not found; DEFF for 6 measured sessions per user is 2.25 (N(10%) = 260 / 694 / 1,389); the 14.9% figure is from MEMORY-EVALUATION-ANALYSIS.md:9 (one route, now gone); the decision rule's gates are unreachable at feasible N.
M2: H5 rounding (-0.11/-0.38); cache lifetime bracket is 2 h and DeepSeek was never probed; rho 0.8 / h 0.5 are not reachable by user-habit schemes on AppWorld.
M1: several line numbers off by 1-2; "94-96% wasted" is 92-94%.

## 3. What this means for the question
1. A clean "fairly shown negative" or "seeds help" verdict is not reachable on AppWorld at the effect sizes expected. Any memory result in this workspace will be an **estimate with its smallest resolvable effect stated**, not a verdict. The rule's gates (2 x delta, delta/2, 30 clusters) are M4's proposals; thresholds are the human's to set.
2. A constructed workload with a stipulated habit tests a mechanism only (E9, `21-controlled-experiments:73`). Own-vs-placebo there is partly set by the generator's dial.
3. The cheapest informative uncertainty is the cache question: does a seed block in the first user message of a later session get any cache hit, given the per-task persona in the system message? That is one small measurement and decides whether the cache-safe layout has any advantage over seeds in the array in this harness.

## 4. Options for the human (recommendation first)
| Option | What it is | Cost | Gives |
|---|---|---|---|
| **P (recommended)**: offline completion, then a labelled mechanism pilot | (a) finish offline: recompute at H=14.5k, add the pool-wide placebo, fix notes; (b) build the harness files and the mock byte-stability test (no model); (c) ask approval for a small live pilot: cache-reuse probe first, then U=20 x n=7 on DeepSeek-V4.1-Flash, arms a1, m_own, m_plc, m_rand, m_orac | (a),(b): no spend. (c): about 32,000 requests for five arms at N=463 per M4; the pilot at N about 120 is roughly a quarter of that, to be priced by the lead | an estimate, the smallest resolvable delta, the cache fact, and a tested harness; labelled pilot and mechanism-level |
| S: stop after offline | Memory stays untested live; the initial answer states it with the offline evidence (SWE-chat about 0 +/- 0.5%, D6 pilots unresolved, break-even yardstick) | none | honest "untested", weakest on REQ-J22-01 |
| L: larger design | N of 460 to 2,000 sessions to reach a 10% to 5% region; needs a population beyond train+dev | large; needs a new pool (human decision) | can rule out only effects well above those expected; M5 doubts it is worth it |

## 5. Decisions only the human can take
1. Record my role and scope (draft in section 6) or give it to the other lead; without a recorded AUTH nothing beyond offline notes continues (CLAUDE.md).
2. Accept or refuse a constructed returning-user workload for the memory claim (DC-11, E9), with the wording "conditional on a stipulated recurrence, realised recurrence reported".
3. The population: train+dev is development and designer-seen; test_normal was used once; test_challenge is in use by phase B. M3's design uses 140 of 147 train+dev tasks, leaving no confirmation pool.
4. Whether any live run (even the cache probe) may start while phase B runs, and the quota and route to use.
5. The bill region delta and the accuracy margin (undecided; estimation only) and A versus B(ii).
6. Record that primary reporting conditions on sessions needing non-core tools (a deliberate narrowing under principle 3).
7. Whether a new literature search for a memory-benchmark standard is allowed (needs an AUTH).

## 6. Draft authority request (for the human to copy into the intake, not an AUTH)
"Appoint a second lead session as Memory-Phase Lead for Workstream M on branch v5-memory-phase (worktree thesis-memory, from v5-roadmap e6a7055), local only. Scope: offline analysis of stored runs, delegation to fresh agents, offline implementation of new files (assignment generator, store builder, seed rules, a seeded-surface subclass, mock byte-stability test, analysis wrapper), evaluation design, protocol and live-authorisation-request drafts. Not authorised: any model request, spend, push or merge; use of test_challenge or test_normal content or outcomes; reading phase B results before the other lead reports it finished; edits to ops/, requirements/, config/, frozen files, or the main folder. The other lead keeps RQ phase B and owns ops/, requirements/ and config/. Decisions in section 5 remain with the human."
Gap: the guard blocks writes outside the session's folder, so implementation inside the worktree needs a session started in `/home/omar/Documents/thesis-memory`.

## 7. Next steps I can take now without approval (offline, scratchpad)
1. Apply the corrections in section 2 to the notes and re-run M3's feasibility at H=14.5k with a pool-wide earlier-sessions placebo (fresh agent; M5 re-checks).
2. Draft the protocol text (hashed-before-run structure, tautology report, reporting as estimate with smallest resolvable delta) for the human.
3. Write the live-authorisation request for the cache probe and the pilot, with request counts and quota.
