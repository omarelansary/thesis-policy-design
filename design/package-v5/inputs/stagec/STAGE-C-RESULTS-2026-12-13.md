# Stage C results: E4 layout, E1b information and size, E2 endpoints, staged hybrid (2026-12-13)

**Amended 2026-12-13 by `STAGE-C-CLOSURE-2026-12-13.md` (AUTH-077; independently audited). Where the two differ the closure note holds; its section 8 lists every change. In short: DeepSeek's whole-bill ratios are driven by 12 cap-prone tasks; on never-capped tasks TA costs more than A1 at r = 0.08 (as P1 predicted) and less at equal prices, H is not resolved against A1, A1-S and X0 are cheaper; the "deployable" selector check used oracle arms; attempt and offline-evaluation counts are corrected. Read this note only with the closure note.**

Status: **exploratory** (57 AppWorld dev tasks, 19 scenarios, one route per model, two passes; no confirmatory claim, no accuracy margin chosen, models never pooled). Plan and predictions: `22-stage-c-translation-and-behaviour.md`. Authority: AUTH-076 with amendments 1 and 2 (INT-T-126, 127, 130, 131; WD-151 to 155). Data: `phase-dsflash/`, `phase-gptoss/` (ledgers), run folders under `inputs/pilot/local/runs-scads/` (local, not tracked), analysis outputs `c1-dsflash-final.json` and `c1-gptoss-final.json` (this note's numbers; produced by `tools/stagec_analysis.py c1`, 2026-12-13). Labels: [F] measured and stated in the outputs, [O] observation, [I] interpretation, [U] unknown.

## 1. What was run [F]
Both models completed the whole C1 plan: pass 1 and pass 2 of A1, TA, A1-S, A1-SP, X0 and H (114 task-passes each, 57 tasks x 2), K0 pass 1 only (57), as designed. Attempts: DeepSeek 8,870 (plan 8,924), gpt-oss 20,156 (plan 8,924; gpt-oss uses 24 to 29 requests per task-pass against the 8.5 to 13.5 estimated). Aggregate 29,026 attempts against 21,900 first approved, raised by the human's grants (INT-T-130, INT-T-131). Spend on the route: none (the university API). The unplanned-attempt and projection rules held. Interruptions (429 stops, route timeouts and 503 outages, a window close, a cap change) cost reruns of whole tasks; interrupted tasks were rerun from scratch and are counted as attempts. Details: `INCIDENTS-2026-12-07.md`, `INCIDENTS-2026-12-08.md`.

## 2. Two measurement errors found and corrected before these numbers [O]
1. `stagec_analysis.py` read only the rerun tags r2 to r6, so DeepSeek chunk 3 runs under r7 and r8 were missing (counts 96, 105 instead of 114). Fixed to r2 to r30.
2. The harness evaluates only at the end of a process, so tasks finished in processes that were stopped early had no evaluation and were counted as failures (108 task-passes in 9 run folders; DeepSeek A1 looked like 0.57 instead of 0.84). `tools/stagec_eval_missing.py` ran the same AppWorld evaluator offline on the saved outputs (no model request); on 12 tasks with stored results it reproduced the stored success in every case, failures included. The earlier c1 outputs and the 12-11 snapshot are superseded and must not be cited.

## 3. DeepSeek-V4.1-Flash [F]
| arm | task-passes | success | requests/pass | searches/pass | friction/pass | cached share | bill/pass (ref, tokens) | capped or refused | out tokens/pass |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 114 | 96/114 (0.842) | 14.68 | 3.61 | 0.2 | 0.904 | 118821 | 9 | 16963 |
| TA | 114 | 103/114 (0.904) | 11.18 | 3.28 | 0.71 | 0.709 | 96454 | 2 | 9555 |
| A1S | 114 | 101/114 (0.886) | 10.65 | 0.8 | 0.04 | 0.878 | 87301 | 6 | 11436 |
| A1SP | 114 | 101/114 (0.886) | 10.51 | 0.64 | 0.04 | 0.865 | 95405 | 6 | 12600 |
| X0 | 114 | 105/114 (0.921) | 8.98 | 0.0 | 0.0 | 0.868 | 93249 | 3 | 13727 |
| K0 | 57 | 51/57 (0.895) | 9.12 | 0.0 | 0.0 | 0.957 | 132319 | 1 | 9354 |
| H | 114 | 103/114 (0.904) | 11.25 | 0.46 | 0.01 | 0.836 | 80463 | 5 | 9698 |

Pairs of passes: A1 8 flips of 57, S(bill) 0.141; TA 5 flips of 57, S(bill) 0.011; A1S 5 flips of 57, S(bill) 0.139; A1SP 3 flips of 57, S(bill) 0.221; X0 3 flips of 57, S(bill) 0.356; H 3 flips of 57, S(bill) 0.171.

| contrast (A against B) | n | bill A/B, r=0.08 (95%) | r=0.025 | r=1.0 | accuracy A, B | difference (95%) |
|---|---|---|---|---|---|---|
| ta vs a1: layout only (QC1, QC2) | 114 | 0.812 (0.627 to 1.114) | 0.866 | 0.556 | 0.904, 0.842 | +0.061 (+0.000 to +0.132) |
| a1s vs a1: information: needed tools declared, discovery unnecessary, search present | 114 | 0.735 (0.429 to 1.126) | 0.74 | 0.709 | 0.886, 0.842 | +0.044 (-0.035 to +0.140) |
| a1sp vs a1s: SURFACE SIZE at fixed information (the only size contrast) | 114 | 1.093 (0.757 to 1.534) | 1.105 | 1.034 | 0.886, 0.886 | +0.000 (-0.035 to +0.035) |
| a1sp vs a1: discovery plus definitions declared from request 1 (size equal to A1's end of session) | 114 | 0.803 (0.472 to 1.133) | 0.818 | 0.733 | 0.886, 0.842 | +0.044 (-0.018 to +0.132) |
| x0 vs a1sp: MIXED: search and wrapper presence, 20 vs about 26 declared, native calling | 114 | 0.977 (0.64 to 1.296) | 0.991 | 0.904 | 0.921, 0.886 | +0.035 (-0.009 to +0.079) |
| x0 vs a1: CEILING REFERENCE (oracle-informed small surface; mixed; not a size contrast, not a target) | 114 | 0.785 (0.35 to 1.363) | 0.811 | 0.662 | 0.921, 0.842 | +0.079 (-0.009 to +0.175) |
| k0 vs a1: price-region contrast (size, information and discovery together; pass 1 only) | 57 | 1.04 (0.648 to 1.881) | 0.831 | 1.92 | 0.895, 0.825 | +0.070 (-0.035 to +0.193) |
| k0 vs x0: MIXED (size and information) | 57 | 1.726 (0.962 to 3.381) | 1.305 | 4.164 | 0.895, 0.947 | -0.053 (-0.123 to +0.018) |
| h vs a1: staged hybrid against A1 (QC5) | 114 | 0.677 (0.455 to 0.985) | 0.695 | 0.593 | 0.904, 0.842 | +0.061 (-0.018 to +0.149) |

Bill is tokens at reference weights (fresh 1, cached r, output 4) per matched task-pass, scenario-clustered bootstrap, ratio of A to B; r = 0.08 is the reference, 0.025 and 1.0 show the price sweep. Accuracy differences carry no margin; the output's "above margin" labels are a reading grid, not a verdict.

## 4. gpt-oss-120b [F]
| arm | task-passes | success | requests/pass | searches/pass | friction/pass | cached share | bill/pass (ref, tokens) | capped or refused | out tokens/pass |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 114 | 48/114 (0.421) | 28.57 | 4.47 | 0.28 | 0.939 | 61394 | 22 | 4705 |
| TA | 114 | 37/114 (0.325) | 25.56 | 4.02 | 0.61 | 0.877 | 71905 | 23 | 4524 |
| A1S | 114 | 54/114 (0.474) | 24.11 | 0.15 | 0.01 | 0.942 | 52378 | 22 | 4233 |
| A1SP | 114 | 58/114 (0.509) | 24.62 | 0.21 | 0.02 | 0.944 | 56203 | 24 | 4712 |
| X0 | 114 | 53/114 (0.465) | 24.86 | 0.0 | 0.0 | 0.942 | 54832 | 25 | 4674 |
| K0 | 57 | 24/57 (0.421) | 25.12 | 0.0 | 0.0 | 0.972 | 154336 | 11 | 4945 |
| H | 114 | 48/114 (0.421) | 26.41 | 0.25 | 0.0 | 0.942 | 58312 | 25 | 4816 |

Pairs of passes: A1 12 flips of 57, S(bill) 0.115; TA 3 flips of 57, S(bill) 0.162; A1S 8 flips of 57, S(bill) 0.087; A1SP 10 flips of 57, S(bill) 0.066; X0 11 flips of 57, S(bill) 0.055; H 10 flips of 57, S(bill) 0.015.

| contrast (A against B) | n | bill A/B, r=0.08 (95%) | r=0.025 | r=1.0 | accuracy A, B | difference (95%) |
|---|---|---|---|---|---|---|
| ta vs a1: layout only (QC1, QC2) | 114 | 1.171 (1.0 to 1.357) | 1.294 | 0.893 | 0.325, 0.421 | -0.096 (-0.184 to -0.009) |
| a1s vs a1: information: needed tools declared, discovery unnecessary, search present | 114 | 0.853 (0.739 to 0.957) | 0.854 | 0.851 | 0.474, 0.421 | +0.053 (-0.035 to +0.140) |
| a1sp vs a1s: SURFACE SIZE at fixed information (the only size contrast) | 114 | 1.073 (0.937 to 1.223) | 1.075 | 1.068 | 0.509, 0.474 | +0.035 (-0.053 to +0.123) |
| a1sp vs a1: discovery plus definitions declared from request 1 (size equal to A1's end of session) | 114 | 0.915 (0.794 to 1.032) | 0.918 | 0.909 | 0.509, 0.421 | +0.088 (+0.018 to +0.175) |
| x0 vs a1sp: MIXED: search and wrapper presence, 20 vs about 26 declared, native calling | 114 | 0.976 (0.846 to 1.108) | 0.983 | 0.958 | 0.465, 0.509 | -0.044 (-0.140 to +0.044) |
| x0 vs a1: CEILING REFERENCE (oracle-informed small surface; mixed; not a size contrast, not a target) | 114 | 0.893 (0.783 to 0.994) | 0.903 | 0.871 | 0.465, 0.421 | +0.044 (-0.009 to +0.096) |
| k0 vs a1: price-region contrast (size, information and discovery together; pass 1 only) | 57 | 2.377 (2.043 to 2.729) | 1.779 | 3.81 | 0.421, 0.404 | +0.018 (-0.123 to +0.158) |
| k0 vs x0: MIXED (size and information) | 57 | 2.739 (2.402 to 3.198) | 2.074 | 4.276 | 0.421, 0.474 | -0.053 (-0.228 to +0.123) |
| h vs a1: staged hybrid against A1 (QC5) | 114 | 0.95 (0.833 to 1.06) | 0.954 | 0.94 | 0.421, 0.421 | +0.000 (-0.114 to +0.123) |

Absolute success is low on this model (A1 0.42) and 19 to 22 percent of task-passes in every arm end at the step cap or a refusal; these count as failures. K0 had no context refusals on this model (131k context, prompts about 71k).

## 5. Predictions P1 to P4 (fixed before any Stage C request) [F]
- **P1 (DeepSeek, TA/A1 1.19 to 1.22 at reference weights from cache loss alone; 1.00 at equal prices): not met.** Measured 0.812 (0.627 to 1.114); at equal prices 0.556. The mechanical part is present: replaying TA's own trajectories in the message layout against the array layout gives 1.207, and the P1 definition on this run's matched tasks gives 1.14 (the stored-run prediction was 1.19 to 1.22). What the prediction did not hold fixed is the trajectory: TA tasks are shorter (11.2 against 14.7 requests per pass, 9,555 against 16,963 output tokens), a factor of 0.675 to 0.715 in the two-way decomposition; prediction misfit is 0.996. TA's cached share fell to 0.709 (A1 0.904). Event level: 289 append events, median cached share of the previous prompt 0.30, none below 0.05 (observed cached median 2,368 tokens against the rule's 4,416). [I] The cache loss is real and about as large as predicted; it is outweighed by shorter trajectories on this route, which the design said it could not predict (method note M2).
- **P2 (gpt-oss: after an append event the cached share is below 0.05, A1 stays at or above 0.9): not met in its first half, met in its second.** Of 409 append events only 4.2 percent fell below 0.05; the median cached share of the previous prompt was 0.198 (observed cached median 960 tokens against 80 under the rule). A1's cached share is 0.939. The mechanical part at A1's trajectories is 1.341 (hypothetical earlier value 1.33); measured TA/A1 is 1.171 (1.000 to 1.357) with a trajectory factor of 0.913 to 0.931. [I] gpt-oss retains more of the prefix after an array change than the Stage A rule assumed, but still loses enough for TA to cost more than A1 here.
- **P3 (A1 minus A1-S per avoided search at least about one request bill): not formally scored; proxy only [U].** The analysis script has no P3 output. By requests: DeepSeek saves 4.03 requests per pass for 2.81 avoided searches (1.43 per avoided search); gpt-oss 4.46 for 4.32 (1.03). Bill ratios A1-S/A1 at equal prices: 0.709 and 0.851. The proxy does not separate mechanical from behavioural parts (M2).
- **P4 (A1 cached share at least 0.9 on both models): met.** DeepSeek 0.904 (a narrow margin), gpt-oss 0.939.

## 6. Reading against the decision map (section 4.6 of the plan) [I]
- **DeepSeek:** every modified arm has a lower bill point estimate than A1 at the reference price (TA 0.81, A1-S 0.74, A1-SP 0.80, X0 0.79, H 0.68) with accuracy equal or higher in point (0.00 to +0.08) and no interval excluding zero on the wrong side. H is the one whose bill interval excludes 1 (0.455 to 0.985; 0.593 at equal prices, 0.695 at r = 0.025). TA is cheaper than A1 here although the layout loses cache; the saving comes from shorter trajectories, not from the layout (section 5). A1-SP against A1-S shows no accuracy effect and a bill ratio near 1.09 (0.757 to 1.534): size at fixed information did not show a difference. K0 against A1 is price dependent: 0.83 at r = 0.025, 1.04 at the reference, 1.92 at equal prices; against X0 it is 1.73 (0.96 to 3.38).
- **gpt-oss:** TA is worse than A1 in both bill (1.171, 1.000 to 1.357) and accuracy (-0.096, -0.184 to -0.009). A1-S (0.853, 0.739 to 0.957) and X0 (0.893, 0.783 to 0.994) are cheaper with accuracy not lower in point; A1-SP is about equal in bill (0.915, 0.794 to 1.032) with higher accuracy (+0.088, +0.018 to +0.175); H is not cheaper (0.950, 0.833 to 1.060) and equal in accuracy. K0 costs 2.38 times A1 (2.04 to 2.73) with no accuracy gain shown.
- [I] The two models disagree on TA and on H, so the thesis cannot assume one layout or one hybrid result transfers; the shared pattern is that declaring the needed tools (A1-S, A1-SP, X0) lowers the bill without a visible accuracy cost, and that the full catalogue (K0) does not pay. Neither is a confirmed claim.
- Selector checks (hypothesis generation only; no policy, threshold or margin chosen): the deployable one-feature selector did not beat the best single arm on either model (DeepSeek bill 6.54M against 5.32M for X0, successes 50.0 against 52.5; gpt-oss 3.15M against 3.20M for A1-SP, successes 26.0 against 29.0). The oracle upper bounds are not achievable and use outcomes.

## 7. Unmet evidence requirements and limits (reported separately) [U]
1. P3 has no formal score (section 5).
2. **VC4** (A1 pass-to-pass drift per chunk against the earlier studies' range of S): not computed here; A1's pass-to-pass S(bill) is 0.141 (DeepSeek) and 0.115 (gpt-oss), flips 8 and 12 of 57. **VC1 and VC2** are enforced by the harness (a violation stops a run) and were not re-audited in this note.
3. No accuracy margin exists, so no non-inferiority statement is made; "not shown to differ" is not "equal".
4. K0 has pass 1 only (by design), so its contrasts have 57 matched pairs and no pass-to-pass check.
5. One route per model, one benchmark split (57 dev tasks, 19 scenario clusters; wide intervals at that size), exploratory; the shared university key meant route latency and outages varied by time of day, which is confounded with arm order only through the interleaving by chunk.
6. gpt-oss's high capped or refused share (22 to 25 of 114 per arm, 19 to 22 percent) limits what its accuracy can show.
7. The two measurement errors in section 2 were found by the lead, not by an independent check; the offline evaluation was validated on 12 tasks only.
8. One harness exception (DeepSeek H) is counted inside the headline; VC3 (at least 90 percent of runs without a harness exception) holds.

## 8. Next steps (proposals, none authorized)
Audit of this note and of the two corrections by an agent that did not run the study; a formal P3 score with the bill difference per avoided search; decide whether H on DeepSeek and A1-S / X0 on gpt-oss justify any confirmatory design (needs the human's decision on an accuracy margin).
