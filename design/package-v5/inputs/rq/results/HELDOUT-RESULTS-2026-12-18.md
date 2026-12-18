---
type: "results-note"
status: "draft for the independent audit (AUTH-081); not reviewed by the human; nothing here is approved or final"
author: "lead"
date: "2026-12-18"
analysis: "freeze/PROTOCOL-ADDENDUM.md sections 3 and 4 (frozen 2026-12-13); PROTOCOL-DRAFT 5.3 bound"
---
# Phase B held-out results (AppWorld test_challenge, G = 139 scenarios, 417 tasks, one pass)

Estimation only. **No accuracy margin is adopted and no non-inferiority claim is made.** Models are reported separately and never pooled. Bill = (prompt - cached) + r x cached + w x output, r = 0.08, w = 4; ratio of sums over matched task-passes, numerator = the first arm; 95% percentile bootstrap over scenarios (B = 2000, seed 20261213). Labels follow the addendum: "resolved cheaper/dearer" only if the whole interval lies below/above 1. Accuracy: paired success difference with its 95% interval; "loss bounded at m" = the lower limit lies above -m (a description for a reader with that margin, not a verdict).

Sources (all regenerable offline, no model request):
- `heldout-dsflash.json`, `heldout-gptoss.json`, `heldout-glmflash.json`: the addendum's frozen commands verbatim (`tools/rq/eval_analyze.py`, hash identical to the freeze manifest).
- `missing-bound-*.json`: `tools/rq/missing_bound.py` (new, written after the runs ended, reuses `eval_analyze.py` functions unchanged): the 5.3 bound and the two readings of the rerun rule. Its implemented complete-case rows reproduce the frozen files exactly (a consistency check).

## 1. Primary contrasts (addendum section 3; bold = primary)
| Model | Contrast | Matched (scen.) | Bill ratio [95%] | Label | Accuracy A vs B | Diff [95% boot] | Loss bounded at 0.05 / 0.075 / 0.10 |
|---|---|---|---|---|---|---|---|
| DeepSeek | **pol / a1** | 411 (139) | 0.919 [0.868, 0.975] | resolved cheaper | 0.830 vs 0.800 | +0.029 [-0.005, 0.063] | yes / yes / yes |
| DeepSeek | **pol / pol_nocon (H)** | 411 (139) | 0.973 [0.918, 1.037] | not resolved | 0.830 vs 0.818 | +0.012 [-0.024, 0.047] | yes / yes / yes |
| gpt-oss | **pol / a1** | 417 (139) | 0.904 [0.817, 1.006] | not resolved | 0.393 vs 0.317 | +0.077 [0.014, 0.139] | yes / yes / yes |
| GLM-5.3-Flash | **pol / a1** (generality) | 417 (139) | 0.709 [0.634, 0.792] | resolved cheaper | 0.782 vs 0.355 | +0.427 [0.357, 0.496] | yes / yes / yes |

Secondary and exploratory contrasts (addendum section 3):
| Model | Contrast | Matched (scen.) | Bill ratio [95%] | Label | Diff [95%] | Bounded 0.05 / 0.075 / 0.10 |
|---|---|---|---|---|---|---|
| DeepSeek | pol_nocon / a1 (exposure alone) | 414 (139) | 0.947 [0.899, 0.995] | resolved cheaper | +0.019 [-0.017, 0.056] | yes / yes / yes |
| DeepSeek | pol_noexp / a1 (control alone, first 20 scen.) | 60 (20) | 0.922 [0.831, 1.041] | not resolved | -0.067 [-0.150, 0.000] | no / no / no |
| gpt-oss | forced control / pol (first 20 scen.) | 60 (20) | 0.931 [0.751, 1.144] | not resolved | -0.133 [-0.283, 0.017] | no / no / no |
| GLM | forced control / pol (first 20 scen.) | 60 (20) | 0.954 [0.860, 1.060] | not resolved | +0.033 [-0.050, 0.133] | no / yes / yes |

## 2. Secondary views of the primary contrasts (E4, E5, E7)
| Model, contrast | Never-capped stratum | Cap-prone stratum | Price sweep (r) | Cold-first | Excluding place_order tasks (E7) |
|---|---|---|---|---|---|
| DeepSeek pol/a1 | 360 tasks: 0.903 [0.858, 0.951] cheaper | 51: 0.960 [0.821, 1.119] | cheaper for r >= 0.05; not resolved at 0.025 (0.958 [0.908, 1.017]) | 0.961 [0.909, 1.017] not resolved | 92 tasks excluded: 0.944 [0.883, 1.016] **not resolved**; acc +0.025 [-0.016, 0.064] |
| DeepSeek pol/pol_nocon | 371: 0.955 [0.907, 1.003] | 40: 1.027 [0.843, 1.249] | not resolved at every r | 0.975 [0.929, 1.031] | 106 excluded: 0.963 [0.911, 1.026] |
| gpt-oss pol/a1 | 343: 0.880 [0.809, 0.958] cheaper | 74: 0.962 [0.737, 1.281] | cheaper for r >= 0.1; not resolved at r <= 0.08 | 0.978 [0.892, 1.080] | 129 excluded: 0.914 [0.782, 1.071]; acc +0.111 [0.046, 0.184] |
| GLM pol/a1 | 172: 0.769 [0.694, 0.848] cheaper | 245: 0.681 [0.583, 0.800] cheaper | cheaper at every r | 0.764 [0.691, 0.852] cheaper | 113 excluded: 0.692 [0.592, 0.797]; acc +0.415 [0.343, 0.484] |

Two-part view (cap rate; policy-stop rate; mean bill of completed task-passes, in bill units): DeepSeek a1 0.085 cap, pol 0 cap and 0.085 policy stops, completed bill 134,513 vs 120,295; pol_nocon cap 0.049. gpt-oss a1 cap 0.127, pol 0.070; completed 60,127 vs 54,568. GLM a1 cap 0.566 (A1 loops on this model, as in the pilot), pol 0.046; completed 77,864 vs 65,150.

## 3. Missing cells and the two readings of the rerun rule (PROTOCOL-DRAFT 5.3)
**Missing cells (driver rule, DeepSeek only; INT-T-152, 155, 160):** 8 cells in 7 task-passes, unevenly spread: pol 5 (36705ae_3, a676f2a_1, f3a6713_2, 5800354_1, 988af8e_1), pol_nocon 2 (5800354_1, 5800354_3), a1 1 (66b7899_2). gpt-oss and GLM ran without the driver's missing-cell limit and have none.
**Strict 5.3 reading** (attempts after the third counted provider failure disregarded; counted failure = two consecutive timeouts, INT-T-160): further task-passes that finished only after three counted failures become missing: DeepSeek 3 (a1 82d2e01_3; pol e52623a_3, e0fe09c_1); gpt-oss 7 (a1 20c1328_2, 4ac4a8d_3, d9987f6_1, e7f15ba_3; pol 9ef034e_1, 6d59d90_3, e52623a_3), 8 if any "two failed model calls" or 429 stop counts (adds a1 f37e804_3); GLM 1 (a1 9a16324_3). The choice between the readings is for the human with the auditor (INT-T-152 entry).

| Model, contrast | Implemented, complete case | Implemented, bound (missing = failure at accrued bill) | Strict, complete case | Strict, bound |
|---|---|---|---|---|
| DeepSeek pol/a1 | 0.919 [0.868, 0.975]; +0.029 [-0.005, 0.063] | 0.937 [0.879, 0.998]; +0.024 [-0.012, 0.060] | 0.919 [0.867, 0.976]; +0.027 [-0.007, 0.060] | 0.938 [0.880, 0.999]; +0.019 [-0.014, 0.055] |
| DeepSeek pol/pol_nocon | 0.973 [0.918, 1.037]; +0.012 [-0.024, 0.047] | 0.995 [0.935, 1.061]; +0.005 [-0.034, 0.043] | 0.975 [0.918, 1.041]; +0.010 [-0.025, 0.044] | 0.994 [0.935, 1.061]; 0.000 [-0.038, 0.036] |
| DeepSeek pol_nocon/a1 | 0.947 [0.899, 0.995]; +0.019 [-0.017, 0.056] | 0.942 [0.894, 0.991]; +0.019 [-0.017, 0.055] | 0.948 [0.899, 0.996]; +0.017 [-0.020, 0.053] | 0.944 [0.895, 0.992]; +0.019 [-0.017, 0.055] |
| gpt-oss pol/a1 | 0.904 [0.817, 1.006]; +0.077 [0.014, 0.139] | (no missing cells) | 0.904 [0.815, 1.005]; +0.078 [0.015, 0.142] | 0.902 [0.813, 1.005]; +0.077 [0.014, 0.139] |
| GLM pol/a1 | 0.709 [0.634, 0.792]; +0.427 [0.357, 0.496] | (no missing cells) | 0.710 [0.635, 0.794]; +0.426 [0.356, 0.496] | 0.707 [0.633, 0.789]; +0.427 [0.357, 0.496] |

No label changes between readings: DeepSeek pol/a1 stays "resolved cheaper" (upper limit 0.998 and 0.999 under the bounds, close to 1), pol/pol_nocon and gpt-oss stay "not resolved", GLM stays "resolved cheaper"; every accuracy interval keeps its lower limit above -0.05. The missing-cell bound counts the missing cells against the arm that has them, so it is conservative for the policy arm, which has most of them.

## 4. The RQ statement under the frozen rule (addendum section 4)
- **(a) Policy cheaper than the default.** DeepSeek: yes, resolved (0.919 [0.868, 0.975]), accuracy +0.029 [-0.005, 0.063], loss bounded at every candidate margin; holds under both readings and both bounds. gpt-oss: **not resolved** at the reference price (0.904 [0.817, 1.006]; upper limit just above 1), while accuracy is higher with an interval excluding 0 (+0.077 [0.014, 0.139]).
- **(b) DeepSeek: policy cheaper than the best fixed mechanism H (exposure alone).** Not resolved (0.973 [0.918, 1.037]); accuracy +0.012 [-0.024, 0.047], loss bounded at every margin. The control adds no resolved saving over H.
- **(c) gpt-oss: forcing the rejected control.** Bill 0.931 [0.751, 1.144], not resolved; accuracy -0.133 [-0.283, 0.017], an interval that includes 0 but does not bound the loss at any candidate margin (20 scenarios). Neither "dearer" nor "loses accuracy" is shown.
- **Assembled statement.** "Selection according to strengths is supported for a margin m" requires (a) on both design models; (a) does not hold on gpt-oss (bill not resolved), so **the frozen rule does not support the statement at any candidate margin.** What holds: on DeepSeek the policy is resolved cheaper than the default by about 8% at the reference price with no resolved accuracy loss; on gpt-oss it is about 10% cheaper as a point estimate (not resolved) and more accurate (resolved); the per-model control does not show a resolved benefit over H on DeepSeek, and forcing it on gpt-oss shows no resolved effect either way.
- **Generality (GLM-5.3-Flash, not pooled):** the policy, designed without this model, is resolved cheaper (0.709 [0.634, 0.792]) and far more accurate (+0.427 [0.357, 0.496]); most of the effect comes from A1's looping on this model (cap rate 0.57 vs 0.05).

## 5. Robustness notes and threats (for the auditor; not post hoc changes to the statement)
- **E7 sensitivity:** excluding tasks where any compared arm attempted `amazon__place_order`, DeepSeek pol/a1 is no longer resolved (0.944 [0.883, 1.016]). The policy arms attempt place_order far more often than A1 (DeepSeek 92 and 96 task-passes vs 0; gpt-oss 128 vs 20; GLM 113 vs 0), so this exclusion removes a large, policy-related subset (92 of the 411 matched tasks on DeepSeek); it is a pre-declared sensitivity, reported, not a replacement.
- **Price dependence:** the DeepSeek saving is resolved for r >= 0.05 and the gpt-oss saving for r >= 0.1; at very cheap cache prices (r = 0.025) neither is resolved. Cold-first (first request counted fully fresh) leaves neither resolved.
- **Contemporaneity:** arms ran interleaved by scenario (Latin square), median spread between arms 0.26 h (DeepSeek), 0.57 h (gpt-oss), 0.44 h (GLM); maximum 33 h on DeepSeek because of reruns across outages and holds.
- **Single pass; four primary intervals at 95%, unadjusted** (as declared).
- **Operational deviations from the frozen driver** (all outcome-blind, recorded in `ops/DESIGN-DECISIONS.md`; the run_drive.py hash differs from the manifest; no new manifest was written): missing-cell limit for DeepSeek (INT-T-152) with counted reasons narrowed (INT-T-155, then true timeouts only, INT-T-160); DeepSeek 5 processes (INT-T-156); ceilings raised (INT-T-144, 145, 153); timeout requeue (lead, 2026-12-17); watchdog 429 rules (INT-T-143, 149; gpt-oss by the lead, 2026-12-18); API reached through eduVPN from 2026-12-18 08:41Z (INT-T-159; same endpoint and model ids; no route, provider or price change observed). The INT-T-160 change was made after a server outage had pushed 10 extra cells to "missing"; it was decided from stop reasons only, before any outcome was read.
- **Population:** test_challenge only; statements do not transfer to dev or test_normal. The policy and H were developed on train/dev (POLICY-V0, WS3); nothing of test_challenge was read before the freeze except the id list.
- **Error rows:** gpt-oss a1 563, pol 522 (retried failures, not billed); no harness exceptions; one context refusal (gpt-oss a1, counted as capped failure).

## 6. Request use
DeepSeek 31,762 attempts (ceiling 45,000) + ablation 938; gpt-oss 25,384 (40,960) + 1,364; GLM 22,989 (44,310) + 929. University route only; no commercial expenditure.
