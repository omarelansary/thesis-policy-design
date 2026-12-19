---
type: "results-note"
status: "initial answer, revised after the independent audit (AUTH-081); not reviewed by the human; nothing here is approved or final"
author: "lead"
date: "2026-12-18"
analysis: "freeze/PROTOCOL-ADDENDUM.md sections 3 and 4 (frozen 2026-12-13); PROTOCOL-DRAFT 5.3 bound"
---
# Phase B held-out results (AppWorld test_challenge, G = 139 scenarios, 417 tasks, one pass)

> **Corrections, 2026-12-19:** see `HELDOUT-ANALYSIS-2026-12-19.md`, section 8. The analysis of the runs found two measurement errors in this note. The pre-declared numbers below are left as computed.
> 1. **place_order flag.** The flag counted direct calls only. By any route, A1 attempts place_order as often as the exposure arms. Corrected E7 for DeepSeek pol/A1 is 0.897 [0.840, 0.959], resolved. The "not resolved under E7" caveat is withdrawn.
> 2. **33 ungraded task-passes.** These completed task-passes had never been graded. Graded offline, the DeepSeek pol/A1 accuracy difference is +0.022 [−0.012, 0.054]; gpt-oss +0.074 [0.012, 0.137]; GLM +0.432 [0.360, 0.504].

**Ground rules.**
- Estimation only. **No accuracy margin is adopted, and no non-inferiority claim is made.**
- Models are reported separately and never pooled.
- Bill = (prompt − cached) + r × cached + w × output, with r = 0.08 and w = 4. The ratio is a ratio of sums over matched task-passes; the numerator is the first arm.
- Intervals are 95% percentile bootstrap over scenarios (B = 2000, seed 20261213).
- Bill labels follow the addendum: "resolved cheaper" or "resolved dearer" only if the whole interval lies below or above 1.
- Accuracy is the paired success difference with its 95% interval. "Loss bounded at m" means the lower limit lies above −m. That is a description for a reader who holds that margin, not a verdict. "Resolved" is defined for the bill only; for accuracy this note says "interval excludes 0" (unadjusted).

**Independence.** All runs ended at 2026-12-18 21:21:56Z (the DeepSeek driver's last write). The first outcome file, `heldout-dsflash.json`, dates from 21:27Z. The audit found no analysis output on the held-out runs dated earlier. During the run the lead saw operational signals only, but these included requests per task-pass by arm. That is a cost proxy ordered by arm: on DeepSeek, about 21 to 24 for A1 against about 15 to 17 for H and the policy.

**Sources.** Everything can be regenerated offline, with no model request.
- `heldout-dsflash.json`, `heldout-gptoss.json`, `heldout-glmflash.json` come from the addendum's frozen commands, run verbatim. `tools/rq/eval_analyze.py` has the same hash as in the freeze manifest, and the audit's reruns were byte-identical.
- `missing-bound-*.json` come from `tools/rq/missing_bound.py`. This tool was written after the runs ended and after the frozen outputs existed. It is not in the manifest, but its readings were defined on 2026-12-16 (INT-T-152). It reuses `eval_analyze.py` functions unchanged. Its implemented complete-case rows reproduce the frozen files exactly, and the audit found no defect in it.
- Audit: an independent fresh agent ran it on 2026-12-18; findings F1 to F8 are listed in section 7. The guard's single-writer rule blocked its own audit file; its report is summarised in section 7.

## 1. Primary contrasts (addendum section 3; bold = primary)
| Model | Contrast | Matched (scen.) | Bill ratio [95%] | Label | Accuracy A vs B | Diff [95% boot] | Loss bounded at 0.05 / 0.075 / 0.10 |
|---|---|---|---|---|---|---|---|
| DeepSeek | **pol / a1** | 411 (139) | 0.919 [0.868, 0.975] | resolved cheaper | 0.830 vs 0.800 | +0.029 [−0.005, 0.063] | yes / yes / yes |
| DeepSeek | **pol / pol_nocon (H)** | 411 (139) | 0.973 [0.918, 1.037] | not resolved | 0.830 vs 0.818 | +0.012 [−0.024, 0.047] | yes / yes / yes |
| gpt-oss | **pol / a1** | 417 (139) | 0.904 [0.817, 1.006] | not resolved | 0.393 vs 0.317 | +0.077 [0.014, 0.139] | yes / yes / yes |
| GLM-5.3-Flash | **pol / a1** (generality) | 417 (139) | 0.709 [0.634, 0.792] | resolved cheaper | 0.782 vs 0.355 | +0.427 [0.357, 0.496] | yes / yes / yes |

Secondary and exploratory contrasts (addendum section 3):
| Model | Contrast | Matched (scen.) | Bill ratio [95%] | Label | Diff [95%] | Bounded 0.05 / 0.075 / 0.10 |
|---|---|---|---|---|---|---|
| DeepSeek | pol_nocon / a1 (exposure alone) | 414 (139) | 0.947 [0.899, 0.995] | resolved cheaper | +0.019 [−0.017, 0.056] | yes / yes / yes |
| DeepSeek | pol_noexp / a1 (control alone, first 20 scen.) | 60 (20) | 0.922 [0.831, 1.041] | not resolved | −0.067 [−0.150, 0.000] | no / no / no |
| gpt-oss | forced control / pol (first 20 scen.) | 60 (20) | 0.931 [0.751, 1.144] | not resolved | −0.133 [−0.283, 0.017] | no / no / no |
| GLM | forced control / pol (first 20 scen.) | 60 (20) | 0.954 [0.860, 1.060] | not resolved | +0.033 [−0.050, 0.133] | no / yes / yes |

## 2. Secondary views of the primary contrasts (E4, E5, E7)
| Model, contrast | Never-capped stratum | Cap-prone stratum | Price sweep (r) | Cold-first | Excluding place_order tasks (E7, pre-declared) |
|---|---|---|---|---|---|
| DeepSeek pol/a1 | 360 tasks: 0.903 [0.858, 0.951] cheaper | 51: 0.960 [0.821, 1.119] | cheaper for r ≥ 0.05; not resolved at 0.025 (0.958 [0.908, 1.017]) | 0.961 [0.909, 1.017] not resolved | 92 tasks excluded: 0.944 [0.883, 1.016] **not resolved**; acc +0.025 [−0.016, 0.064] |
| DeepSeek pol/pol_nocon | 371: 0.955 [0.907, 1.003] | 40: 1.027 [0.843, 1.249] | not resolved at every r | 0.975 [0.929, 1.031] | 106 excluded: 0.963 [0.911, 1.026] |
| gpt-oss pol/a1 | 343: 0.880 [0.809, 0.958] cheaper | 74: 0.962 [0.737, 1.281] | cheaper for r ≥ 0.1 (upper 0.996 at 0.1); not resolved at r ≤ 0.08 | 0.978 [0.892, 1.080] | 129 excluded: 0.914 [0.782, 1.071]; acc +0.111 [0.046, 0.184] |
| GLM pol/a1 | 172: 0.769 [0.694, 0.848] cheaper | 245: 0.681 [0.583, 0.800] cheaper | cheaper at every r | 0.764 [0.691, 0.852] cheaper | 113 excluded: 0.692 [0.592, 0.797]; acc +0.415 [0.343, 0.484] |

**place_order attempts per arm** (task-passes in which `amazon__place_order` was attempted):

| Model | A1 | H (`pol_nocon`) | Policy (`pol`) | Control alone (`pol_noexp`) |
|---|---|---|---|---|
| DeepSeek | 0 of 416 | 96 of 415 | 92 of 412 | 0 of 60 |
| gpt-oss | 20 of 417 | n/a | 128 of 417 | n/a |
| GLM | 0 of 417 | n/a | 113 of 417 | n/a |

The behaviour comes with the exposure module (its demonstrations), not with the control. The cause has not been isolated.

The audit split the DeepSeek pol/a1 sample by this behaviour (exploratory; not reproduced by the lead):
- **DeepSeek:** on the 92 place_order tasks the ratio is 0.822 [0.742, 0.909]; on the other 319 it is 0.944 [0.882, 1.012].
- **gpt-oss:** on the place_order tasks the accuracy difference is 0.000 [−0.109, 0.101]; on the others it is +0.111 [0.038, 0.185].

**Two-part view** (cap rate; policy-stop rate; mean bill of completed task-passes, in bill units):

| Model | Cap rate | Policy-stop rate | Mean bill, completed task-passes |
|---|---|---|---|
| DeepSeek | A1 0.085; H (`pol_nocon`) 0.049; policy 0 | policy 0.085 | A1 134,513; policy 120,295 |
| gpt-oss | A1 0.127; policy 0.070 | n/a | A1 60,127; policy 54,568 |
| GLM | A1 0.566 (A1 loops on this model, as in the pilot); policy 0.046 | n/a | A1 77,864; policy 65,150 |

On DeepSeek the policy stopped 35 of the 411 matched task-passes. On those same tasks A1 succeeded 12 times and capped 19 times; H has no such stops (exploratory, from the audit).

## 3. Missing cells and the two readings of the rerun rule (PROTOCOL-DRAFT 5.3)
**Missing cells under the driver rule** (DeepSeek only; INT-T-152, 155 and 160): 8 cells in 7 task-passes, spread unevenly across arms.
- Policy (`pol`), 5: 36705ae_3, a676f2a_1, f3a6713_2, 5800354_1, 988af8e_1.
- H (`pol_nocon`), 2: 5800354_1, 5800354_3.
- A1, 1: 66b7899_2.

gpt-oss and GLM ran without the driver's missing-cell limit (up to 29 reruns), so they have none.

**Strict 5.3 reading.** Attempts after the third counted provider failure are disregarded, so a task-pass that finished only after three counted failures also becomes missing. With timeouts as the counted failure (INT-T-160), the extra cells are:
- DeepSeek, 3: A1 82d2e01_3; policy e52623a_3 and e0fe09c_1.
- gpt-oss, 7: A1 20c1328_2, 4ac4a8d_3, d9987f6_1 and e7f15ba_3; policy 9ef034e_1, 6d59d90_3 and e52623a_3.
- GLM, 1: A1 9a16324_3.

**Any-failure variant.** This counts every "two failed model calls" stop and every 429 stop, including the stops from the 2026-12-18 server outage, so it is an upper range. The extra cells are:
- DeepSeek: A1 6, H 7, policy 11.
- gpt-oss: 8 in total.
- GLM: 1.

The choice between the readings is for the human with the auditor (see the INT-T-152 entry).

| Model, contrast | Implemented, complete case | Implemented, bound (missing = failure at accrued bill) | Strict (timeouts), complete case | Strict (timeouts), bound | Strict (any failure), complete case | Strict (any failure), bound |
|---|---|---|---|---|---|---|
| DeepSeek pol/a1 | 0.919 [0.868, 0.975]; +0.029 [−0.005, 0.063] | 0.937 [0.879, 0.998]; +0.024 [−0.012, 0.060] | 0.919 [0.867, 0.976]; +0.027 [−0.007, 0.060] | 0.938 [0.880, 0.999]; +0.019 [−0.014, 0.055] | 0.919 [0.865, 0.978]; +0.025 [−0.008, 0.058] | 0.915 [0.859, 0.974]; +0.012 [−0.024, 0.048] |
| DeepSeek pol/pol_nocon | 0.973 [0.918, 1.037]; +0.012 [−0.024, 0.047] | 0.995 [0.935, 1.061]; +0.005 [−0.034, 0.043] | 0.975 [0.918, 1.041]; +0.010 [−0.025, 0.044] | 0.994 [0.935, 1.061]; 0.000 [−0.038, 0.036] | 0.986 [0.926, 1.050]; +0.010 [−0.026, 0.048] | 0.979 [0.917, 1.048]; −0.005 [−0.043, 0.034] |
| DeepSeek pol_nocon/a1 | 0.947 [0.899, 0.995]; +0.019 [−0.017, 0.056] | 0.942 [0.894, 0.991]; +0.019 [−0.017, 0.055] | 0.948 [0.899, 0.996]; +0.017 [−0.020, 0.053] | 0.944 [0.895, 0.992]; +0.019 [−0.017, 0.055] | 0.939 [0.888, 0.992]; +0.015 [−0.023, 0.052] | 0.935 [0.883, 0.987]; +0.017 [−0.022, 0.055] |
| gpt-oss pol/a1 | 0.904 [0.817, 1.006]; +0.077 [0.014, 0.139] | (no missing cells) | 0.904 [0.815, 1.005]; +0.078 [0.015, 0.142] | 0.902 [0.813, 1.005]; +0.077 [0.014, 0.139] | 0.919 [0.833, 1.020]; +0.078 [0.015, 0.142] | 0.918 [0.831, 1.017]; +0.077 [0.014, 0.139] |
| GLM pol/a1 | 0.709 [0.634, 0.792]; +0.427 [0.357, 0.496] | (no missing cells) | 0.710 [0.635, 0.794]; +0.426 [0.356, 0.496] | 0.707 [0.633, 0.789]; +0.427 [0.357, 0.496] | 0.710 [0.635, 0.794]; +0.426 [0.356, 0.496] | 0.708 [0.633, 0.790]; +0.427 [0.357, 0.496] |

**No label changes under any reading.** Every accuracy lower limit stays above −0.05. The DeepSeek pol/a1 bound upper limits (0.998 and 0.999) are at the edge of 1.

The bound counts missing cells as failures against the arm that holds them, so it is conservative **for accuracy**. The policy arm holds most of the missing cells. For the bill, the accrued bill of a never-finished cell is only a lower bound on what it would have cost.

The audit also ran an exploratory check that adds the spend of abandoned attempts to every matched task-pass. No label changes:

| Contrast | Ratio, frozen | Ratio, with abandoned-attempt spend [95%] |
|---|---|---|
| DeepSeek pol/a1 | 0.919 | 0.913 [0.858, 0.973] |
| DeepSeek pol/pol_nocon | 0.973 | 0.961 [0.890, 1.040] |
| gpt-oss pol/a1 | 0.904 | 0.911 [0.819, 1.016] |
| GLM pol/a1 | 0.709 | 0.686 [0.590, 0.778] |

## 4. Initial answer: the RQ statement under the frozen rule (addendum section 4)
**(a) Is the policy cheaper than the default?**
- **DeepSeek:** yes, resolved: 0.919 [0.868, 0.975] at the reference price, a saving of about 6 to 8% across the readings in section 3. Accuracy +0.029 [−0.005, 0.063], so the loss is bounded at every candidate margin; no margin is adopted. Three caveats:
  - The saving is **not resolved** in the pre-declared E7 sensitivity that excludes place_order tasks: 0.944 [0.883, 1.016]. The exposure arms attempt place_order far more often than A1 (section 2).
  - It is not resolved at r = 0.025 or under the cold-first bound.
  - Under the missing-cell bounds the upper limit sits at the edge of 1 (0.998 and 0.999).
- **gpt-oss:** **not resolved** at the reference price: 0.904 [0.817, 1.006]. The upper limit is within about 0.005 of 1, and the audit found the label stable to bootstrap noise: upper limits of 1.001 to 1.013 across 12 seeds, and 1.005 at B = 20,000. The saving is resolved for r ≥ 0.1. Accuracy +0.077 [0.014, 0.139]: the interval excludes 0 (unadjusted).

**(b) DeepSeek: is the policy cheaper than the best fixed mechanism H (exposure alone)?** Not resolved: 0.973 [0.918, 1.037]. The interval rules out neither a saving of about 8% nor a cost of about 4%. Accuracy +0.012 [−0.024, 0.047], loss bounded at every margin. The control shows no resolved saving over H.

**(c) What would forcing the rejected control have done?**
- **gpt-oss:** bill 0.931 [0.751, 1.144], not resolved. Accuracy −0.133 [−0.283, 0.017]: the interval includes 0, but it does not bound the loss at any candidate margin. This is no evidence either way (20 scenarios), not evidence of no loss.
- **GLM:** bill 0.954 [0.860, 1.060], not resolved. Accuracy +0.033 [−0.050, 0.133]: the loss is bounded at 0.075 and 0.10 but not at 0.05.

**Assembled statement.** The claim "Selection according to strengths is supported for a margin m" needs two conditions to hold together:
1. (a) holds with the loss bounded, on both design models;
2. either (b) holds on DeepSeek, or (c) shows the rejected component to be dearer or to lose accuracy on gpt-oss.

**Neither condition is met**: (a) is not resolved on gpt-oss, (b) is not resolved, and (c) shows neither. So **the frozen rule does not support the statement at any candidate margin.** That means the rule's conditions are unmet; it does not mean the policy has been shown to be ineffective.

What holds is the following:
- On DeepSeek the policy is resolved cheaper than the default by about 6 to 8% at the reference price, with accuracy difference +0.029 [−0.005, 0.063]. This saving does not survive the E7 sensitivity.
- On gpt-oss it is about 10% cheaper as a point estimate, which is not resolved (upper limit 1.006). Its accuracy interval lies above 0.
- The per-model choice of control is not shown to matter in either direction.
- Exposure alone (H) is resolved cheaper than the default on DeepSeek: 0.947 [0.899, 0.995].

**Generality check, GLM-5.3-Flash** (reported separately, not pooled). The policy was not developed on this model, although A1's looping on it was known from the pre-freeze pilot, and GLM was included by the approved outcome-blind rule. The policy is resolved cheaper, 0.709 [0.634, 0.792], and its accuracy difference is +0.427 [0.357, 0.496], an interval that excludes 0. The effect is present in both strata: never-capped 0.769 [0.694, 0.848] and cap-prone 0.681 [0.583, 0.800]. A1 caps on 57% of task-passes against 5% for the policy.

## 5. Threats and robustness (reported; none changes the statement)
- **place_order asymmetry (E7):** see sections 2 and 4. Part of the DeepSeek saving is tied to tasks on which the exposure arms attempt an action that A1 never attempts.
- **Price dependence:** see section 2.
- **Contemporaneity:** arms ran interleaved by scenario (a Latin square). Median gap between arms per task-pass:
  - DeepSeek 0.26 h (maximum 33 h, because of reruns across outages and holds);
  - gpt-oss 0.57 h;
  - GLM 0.44 h.

  For the ablation contrasts (audit): DeepSeek control-only against a1 0.4 h; GLM forced against pol 0.5 h; gpt-oss forced against pol **5.8 h** (maximum 8.3 h), during a period when the route alternated between daily tiers.
- **Network change (eduVPN from 2026-12-18 08:41Z):** model ids were unchanged; the traces record `provider: null`, so provider identity cannot be verified. Descriptively (audit, exploratory, untested):
  - After the switch, the DeepSeek cached share fell in every arm (A1 0.929 to 0.904; H 0.923 to 0.891; policy 0.917 to 0.889), and gpt-oss's rose (A1 0.929 to 0.946; policy 0.920 to 0.940).
  - DeepSeek pol/a1 point ratio: 0.959 before the switch (n = 235) and 0.878 after (n = 169).
  - gpt-oss: 0.901 (368) before and 0.916 (43) after.
  - GLM finished before the switch.
- **Single pass.** The four primary intervals are at 95% and unadjusted, as declared.
- **Population:** test_challenge only. The policy and H were developed on train and dev (POLICY-V0, WS3). Nothing of test_challenge was read before the freeze except the id list.
- **Error rows:** gpt-oss A1 563 and policy 522 (failed requests that were retried; not billed). No harness exceptions. One context refusal (gpt-oss A1, counted as a capped failure).

## 6. Deviations from the frozen set (full record: `ops/DESIGN-DECISIONS.md` WD-162 entries; hashes: `inputs/rq/live/DEVIATION-MANIFEST-2026-12-18.json`)
**Frozen driver changed.** `tools/rq/run_drive.py` was changed in five commits during the run:

| Commit | Change | Decided by |
|---|---|---|
| 7a780f9 | Missing-cell limit (`max_provider_attempts`) | human, INT-T-152 |
| 6a6a9e9 | Counted reasons narrowed to "two failed model calls" | human, INT-T-155 |
| 2c35622 | Timeout requeue | lead, 2026-12-17 |
| f187e2b | Requeue after one round | lead, 2026-12-18 00:17Z |
| 93604b7 | Counted reasons: true timeouts only | human, INT-T-160 |

- PHASE-B-REQUEST section 6 asks for a new manifest for each deviation and allows only changes that affect all arms equally. **No manifest was written during the run**; the deviation manifest above was written afterwards.
- The rule-bearing changes apply to **DeepSeek only**. AUTH-081 does not allow changing reading rules after the freeze, so INT-T-152, 155 and 160 are **human-approved deviations**, recorded as AUTH-081 amendment 6.
- They were decided from stop reasons only, before any outcome was read, but **not arm-blind**: the questions named the arms holding the cells, and each change reduced the missing cells, mostly in the policy arm. Section 3 shows that no label depends on them.

**Other operational changes** (all outcome-blind):
- A kill and restart on 2026-12-13 at 22:11Z, before any request.
- Request spacing for gpt-oss and GLM changed to 16 s, then 32 s.
- DeepSeek ran with 5, then 3, 4 and 5 processes (INT-T-156).
- Ceilings raised: INT-T-144, 145 and 153.
- Watchdog rules for 429s: INT-T-143 and 149, and for gpt-oss by the lead on 2026-12-18. The watchdog's hold-and-retry also applies to server errors (INT-T-160).
- A planned stop at 10:45Z on 2026-12-18 (INT-T-157), lifted when the runs moved to eduVPN (INT-T-159).
- A DeepSeek server outage from 15:19 to 15:23Z on 2026-12-18, followed by a pause from 15:23 to 16:57Z.

## 7. Independent audit (2026-12-18; fresh general-purpose agent, offline)
**What it reproduced:**
- the frozen outputs and all missing-bound outputs, byte for byte;
- every number in sections 1 to 3;
- the DeepSeek missing-cell lists, recomputed independently from the STOP lines;
- every hash in the manifest. Only `run_drive.py` differs.

It found no defect in `missing_bound.py` and no sign of an outcome look before the end of the runs. Verdict: the numbers, the labels and the derivation "not supported at any candidate margin" are correct.

**Findings and how each was handled** (none changes a label):

| Finding | Severity | Issue | Handled |
|---|---|---|---|
| F1 | consequential | The E7 caveat was missing from the statement. | Added to section 4. |
| F2 | consequential | The statement gave one failing condition when two fail, and the near-miss was not stated. | Section 4 now names both and the near-miss. |
| F3 | consequential | The deviation record was incomplete and no manifest existed. | Section 6, the deviation manifest and AUTH-081 amendment 6. |
| F4 | minor | The bound is conservative for accuracy only. | Section 3. |
| F5 | minor | The any-failure reading was missing. | Section 3; the lead reproduced it (`missing-bound-*-anyfail.json`). |
| F6 | minor | The network change was described too thinly. | Section 5. |
| F7 | minor | GLM's part (c) was missing, as were the ablation contemporaneity and the policy stops. | Sections 1, 2, 4 and 5. |
| F8 | minor | "Resolved" was used for accuracy, and the GLM mechanism was overstated. | Wording fixed. |

The auditor's exploratory figures that the lead did not reproduce are marked "audit" where they are used. Its scratch files are in `/tmp/claude-1000/s/323883559803/scratchpad/audit/`, which is not durable.

## 8. Request use
| Model | Main runs, attempts (ceiling) | Ablation, attempts |
|---|---|---|
| DeepSeek | 31,762 (45,000) | 938 |
| gpt-oss | 25,384 (40,960) | 1,364 |
| GLM | 22,989 (44,310) | 929 |

University route only; no commercial expenditure.
