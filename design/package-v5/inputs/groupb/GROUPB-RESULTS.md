# Group B results: the staged hybrid, the size sweep at scale and memory seeds on siblings (AUTH-047, INT-T-074, AUTH-058; written 2026-11-24)

**What this is:** decision D2 of the main-study report, run as `GROUPB-PROTOCOL.md` fixed it before any request: (a) **H**, the staged hybrid (the benchmark's predictor picks up to 20 tools, then A1's surface with the predicted tools declared next to the core tools; the array is constant within a task), two passes, both models; (b) the **size sweep** (KS: the oracle-complete tool set plus seeded distractors at 60 and 120 declared tools), one pass; (c) **memory seeds on siblings** (A1M: tasks 2 and 3 of each scenario, seeds from the same model's earlier siblings in its own A1 pass-1 run), one pass. Models and settings as in the main study (OpenRouter, GMICloud, MiniMax-M3 and GLM-5.3 at the main study's prices), the same 57 dev tasks. The comparison designs (A1, PS, CA, K0) are the main study's runs of 2026-11-13 to 17. **Estimation only; per model; no accuracy-equivalence claim.** Numbers: `groupb-results.json` (`tools/groupb_analyze.py`, whose generic comparison reproduces the main study's PS and CA numbers exactly); the audits are listed in section 6. Task text stays local.

## 1. How to read it [the main study's reading rules]
- A design's bill ratio to another is the ratio of totals over the same tasks (per-task means over the passes each design has); bootstrap over the 19 scenarios (2,000 resamples). **The code flags 296 of 296 intervals in the numbers file as unreliable** (few clusters: 19 scenarios for 57 tasks, 14 for the tasks outside the pilot and for the 28 sibling tasks outside it); read every interval as rough.
- **Two co-primary estimates:** all tasks compared and those outside the pilot. A design is said to differ from the other **only if both estimates lie on the same side of 1, the all-task interval excludes 1 and the difference exceeds both designs' pass-to-pass spread S**; otherwise "not resolved". A design with one pass (M, KS) has no S of its own: the rule then cannot be applied in full, and the note says so. A success difference is called distinguishable only if it exceeds the larger flip count F (tasks whose outcome changes between the passes); **distinguishable by this rule is not a statement of equivalence or of a mechanism.**
- Success is the evaluator's pass/fail. 'Successes per pass' are averages over the passes each design has.

## 2.1 MiniMax-M3

**Cells (the column 'Tasks' gives the coverage of each row: 57 for most, 38 sibling tasks for M, 42 or 39 for KS-120; M and KS have one pass; a bill is for the tasks of its own row, so rows with fewer tasks are not comparable in dollars)**

| Design | Pass | Tasks | Passed | Bill ($) | Requests per task | Cached share | Failed calls | Tasks at a cap | Searches per task | Declared non-core tools (mean, wrappers excluded) | Needed tools already in the array | Bill per passed task ($) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 (main study) | 1 | 57 | 50 | 1.332 | 11.6 | 0.83 | 0 | 0 | 4.00 | - | - | 0.0266 |
| A1 (main study) | 2 | 57 | 51 | 1.376 | 12.3 | 0.85 | 0 | 0 | 4.32 | - | - | 0.0270 |
| PS (main study) | 1 | 57 | 47 | 1.478 | 13.2 | 0.88 | 0 | 4 | - | 7.1 | 95% | 0.0315 |
| PS (main study) | 2 | 57 | 49 | 1.240 | 11.8 | 0.84 | 0 | 1 | - | 6.8 | 94% | 0.0253 |
| CA (main study) | 1 | 57 | 53 | 1.054 | 13.8 | 0.89 | 0 | 0 | - | - | - | 0.0199 |
| CA (main study) | 2 | 57 | 45 | 0.986 | 13.4 | 0.84 | 0 | 0 | - | - | - | 0.0219 |
| H | 1 | 57 | 42 | 1.494 | 13.2 | 0.91 | 2 | 1 | 0.88 | 7.0 | 94% | 0.0356 |
| H | 2 | 57 | 41 | 1.285 | 12.2 | 0.88 | 0 | 0 | 0.77 | 7.0 | 95% | 0.0313 |
| M (A1M) | 1 | 38 | 33 | 0.809 | 11.1 | 0.88 | 0 | 0 | 0.79 | 5.1 | 91% | 0.0245 |
| KS-60 | 1 | 57 | 38 | 1.426 | 10.4 | 0.89 | 0 | 0 | - | 45.0 | 100% | 0.0375 |
| KS-120 | 1 | 42 | 34 | 1.586 | 11.2 | 0.91 | 0 | 1 | - | 105.0 | 100% | 0.0466 |
| K0 (main study) | 1 | 57 | 49 | 3.629 | 11.1 | 0.96 | 0 | 0 | - | - | - | 0.0741 |

**Run-to-run spread (S: bill of pass 2 against pass 1; F: tasks whose outcome flipped)**

| Design | S | F |
|---|---|---|
| A1 | 3.3% | 7 of 57 |
| PS | 16.1% | 10 of 57 |
| CA | 6.4% | 16 of 57 |
| H | 14.0% | 17 of 57 |

**(a) H against A1, PS and CA (both passes pooled)**

| Comparison | All 57 tasks | Other 42 | Pilot 15 (exploratory) | Pass 1 / pass 2 | Successes per pass (H / other) | Success gap beyond the larger F | Searches per task (H / other) | Said to differ (bill rule) |
|---|---|---|---|---|---|---|---|---|
| H / A1 | 1.03 (0.89 to 1.21) | 0.94 (0.88 to 1.03) | 1.23 (0.83 to 1.67) | 1.12 / 0.93 | 41.5 / 50.5 of 57 | gap 9.0 against F 17: no | 0.82 / 4.16 | **not resolved** |
| H / PS | 1.02 (0.79 to 1.30) | 0.95 (0.73 to 1.18) | 1.19 (0.66 to 1.77) | 1.01 / 1.04 | 41.5 / 48.0 of 57 | gap 6.5 against F 17: no | 0.82 / n/a | **not resolved** |
| H / CA | 1.36 (0.77 to 2.28) | 1.16 (0.61 to 2.26) | 2.04 (0.96 to 3.87) | 1.42 / 1.30 | 41.5 / 49.0 of 57 | gap 7.5 against F 17: no | 0.82 / n/a | **not resolved** |

**Price sensitivity of H's ratio to A1 and the cold-start bound**

| Ratio | r=0.025 | r=0.05 | r=0.1 | r=0.2 | r=0.5 | r=1.0 | Cold first request |
|---|---|---|---|---|---|---|---|
| H / A1 | 0.95 | 0.97 | 0.99 | 1.03 | 1.09 | 1.13 | 1.08 |
| H / PS | 0.98 | 0.99 | 1.00 | 1.02 | 1.05 | 1.07 | 1.02 |
| H / CA | 1.56 | 1.51 | 1.45 | 1.36 | 1.25 | 1.18 | 1.43 |

*H against A1 without the tasks that hit a cap in either design (6c2c621_1): 0.95 (0.88 to 1.02).* Sensitivity only; the primary estimate is in the table above.

**(c) Memory seeds (M, A1M) against A1 on the same sibling tasks (one pass of M against A1's two)**

| Tasks | All | Other (outside the pilot) | Successes per pass (M / A1) | Searches per task (M / A1) | Requests per task (M / A1) | Seeds declared / called / needed (counts) | Rule |
|---|---|---|---|---|---|---|---|
| 38 tasks | 0.91 (0.80 to 1.02) | 0.84 (0.75 to 0.95) | 33.0 / 34.5 of 38 | 0.79 / 4.12 | 11.08 / 11.82 | 194 / 163 / 128 | cannot be applied in full (M has one pass, no S); both estimates on the same side of 1: yes |

Price sweep of M / A1: r=0.025 0.86, r=0.05 0.87, r=0.1 0.89, r=0.2 0.91, r=0.5 0.96, r=1.0 0.99; cold first request 0.91.

**(b) Size sweep: the bill against the number of declared tools (KS declares the oracle-complete set directly; A1 and H call through the wrapper; K0 declares all: the points mix designs)**

| Design | Declared tools | Tasks | Ratio to A1 pass 1 (all its tasks) | Ratio to A1 pass 1 on the tasks common to all points | Ratio to the mean of A1's two passes |
|---|---|---|---|---|---|
| KS-60 | 60 | 57 | 1.07 | 1.10 | 1.05 |
| KS-120 | 120 | 42 | 1.55 | 1.55 | 1.55 |
| K0 | 469 | 57 | 2.72 | 2.75 | 2.68 |

Interpolated crossing of 1, a convenience that is **not** the pre-registered statement (that is KS-60 against A1 with its interval and its range over r, below): none measured (below the smallest measured size); on the common tasks none measured (linear interpolation between measured sizes; KS is the oracle-complete best case for declaring; KS declares its tools directly, A1 calls through the wrapper). The common tasks number 42.

- KS-60 against A1 (pooled over A1's two passes), **57 tasks**: 1.05 (0.88 to 1.27); outside the pilot 1.08 (0.87 to 1.39); no task at a cap in either design; price sweep r=0.025 0.93, r=0.05 0.95, r=0.1 0.99, r=0.2 1.05, r=0.5 1.16, r=1.0 1.23; cold first request 1.05; successes per pass 38.0 (design) / 50.5 (A1) of 57. These are one-pass designs: no spread S and no flip count of their own, so the protocol's rule cannot be applied in full.

- KS-120 against A1 (pooled over A1's two passes), **42 tasks**: 1.55 (1.11 to 2.44); outside the pilot 1.61 (1.10 to 2.65); without the tasks at a cap in either design (fac291d_2) 1.26 (1.09 to 1.49); price sweep r=0.025 1.25, r=0.05 1.30, r=0.1 1.40, r=0.2 1.55, r=0.5 1.81, r=1.0 2.00; cold first request 1.55; successes per pass 34.0 (design) / 38.5 (A1) of 42. These are one-pass designs: no spread S and no flip count of their own, so the protocol's rule cannot be applied in full.

**KS-120 covers 42 of 57 tasks (15 missing; see section 5). Bounds on the missing tasks (pre-registered sensitivity, never a result): KS-120 against A1 (pass 1) over all 57 tasks would be at least 1.19 if the missing tasks cost nothing, 1.42 if they cost what KS-60 cost on them, and 1.50 to 1.52 if they cost KS-60 times the smallest and the largest KS-120/KS-60 ratio of the fully covered chunks (1.45, 1.39); on the covered tasks alone it is 1.55.**

**Success beside cost, on the 42 tasks common to KS-60, KS-120 and K0:** A1 38 and 39 passed (its two passes; flip count 5 on these tasks, 7 over all 57), KS-60 31, KS-120 34, K0 38. KS and K0 have one pass and no flip count, so the protocol's rule for a success gap cannot be applied to them: the gaps are shown, not classified.

| Chunk | Tasks | KS-120 tasks covered | KS-60 / A1 | KS-120 / A1 | K0 / A1 |
|---|---|---|---|---|---|
| 0 | 21 | 21 | 1.47 | 2.13 | 3.55 |
| 1 | 18 | 18 | 0.82 | 1.14 | 2.12 |
| 2 | 18 | 3 | 0.88 | n/a | 2.39 |

(per-chunk ratios to A1 pass 1, descriptive context only)
## 2.2 GLM-5.3

**Cells (the column 'Tasks' gives the coverage of each row: 57 for most, 38 sibling tasks for M, 42 or 39 for KS-120; M and KS have one pass; a bill is for the tasks of its own row, so rows with fewer tasks are not comparable in dollars)**

| Design | Pass | Tasks | Passed | Bill ($) | Requests per task | Cached share | Failed calls | Tasks at a cap | Searches per task | Declared non-core tools (mean, wrappers excluded) | Needed tools already in the array | Bill per passed task ($) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 (main study) | 1 | 57 | 45 | 1.868 | 13.0 | 0.90 | 0 | 3 | 3.23 | - | - | 0.0415 |
| A1 (main study) | 2 | 57 | 46 | 1.743 | 11.5 | 0.89 | 0 | 0 | 2.77 | - | - | 0.0379 |
| PS (main study) | 1 | 57 | 49 | 1.486 | 8.3 | 0.81 | 0 | 0 | - | 5.0 | 91% | 0.0303 |
| PS (main study) | 2 | 57 | 45 | 2.183 | 11.1 | 0.90 | 0 | 3 | - | 4.8 | 92% | 0.0485 |
| CA (main study) | 1 | 57 | 53 | 0.930 | 11.0 | 0.88 | 3 | 0 | - | - | - | 0.0176 |
| CA (main study) | 2 | 57 | 51 | 0.955 | 11.5 | 0.90 | 0 | 0 | - | - | - | 0.0187 |
| H | 1 | 57 | 46 | 1.695 | 10.3 | 0.90 | 0 | 3 | 0.58 | 4.8 | 91% | 0.0368 |
| H | 2 | 57 | 46 | 1.897 | 11.0 | 0.91 | 0 | 4 | 0.70 | 4.8 | 91% | 0.0412 |
| M (A1M) | 1 | 38 | 31 | 1.114 | 8.4 | 0.85 | 0 | 1 | 0.58 | 3.8 | 74% | 0.0359 |
| KS-60 | 1 | 57 | 45 | 2.515 | 7.6 | 0.71 | 0 | 0 | - | 45.0 | 100% | 0.0559 |
| KS-120 | 1 | 39 | 29 | 2.546 | 7.4 | 0.82 | 0 | 1 | - | 105.0 | 100% | 0.0878 |
| K0 (main study) | 1 | 57 | 44 | 5.733 | 6.8 | 0.92 | 1 | 0 | - | - | - | 0.1303 |

**Run-to-run spread (S: bill of pass 2 against pass 1; F: tasks whose outcome flipped)**

| Design | S | F |
|---|---|---|
| A1 | 6.7% | 11 of 57 |
| PS | 46.9% | 14 of 57 |
| CA | 2.6% | 4 of 57 |
| H | 11.9% | 10 of 57 |

**(a) H against A1, PS and CA (both passes pooled)**

| Comparison | All 57 tasks | Other 42 | Pilot 15 (exploratory) | Pass 1 / pass 2 | Successes per pass (H / other) | Success gap beyond the larger F | Searches per task (H / other) | Said to differ (bill rule) |
|---|---|---|---|---|---|---|---|---|
| H / A1 | 0.99 (0.79 to 1.23) | 0.87 (0.74 to 0.95) | 1.28 (0.77 to 1.78) | 0.91 / 1.09 | 46.0 / 45.5 of 57 | gap 0.5 against F 11: no | 0.64 / 3.00 | **not resolved** |
| H / PS | 0.98 (0.74 to 1.15) | 1.03 (0.90 to 1.11) | 0.90 (0.42 to 1.28) | 1.14 / 0.87 | 46.0 / 47.0 of 57 | gap 1.0 against F 14: no | 0.64 / n/a | **not resolved** |
| H / CA | 1.91 (1.07 to 3.00) | 1.69 (0.93 to 2.90) | 2.38 (0.99 to 5.14) | 1.82 / 1.99 | 46.0 / 52.0 of 57 | gap 6.0 against F 10: no | 0.64 / n/a | **yes** |

**Price sensitivity of H's ratio to A1 and the cold-start bound**

| Ratio | r=0.025 | r=0.05 | r=0.1 | r=0.2 | r=0.5 | r=1.0 | Cold first request |
|---|---|---|---|---|---|---|---|
| H / A1 | 0.93 | 0.94 | 0.97 | 1.00 | 1.04 | 1.07 | 1.10 |
| H / PS | 0.85 | 0.87 | 0.92 | 0.99 | 1.09 | 1.15 | 0.99 |
| H / CA | 2.06 | 2.02 | 1.97 | 1.90 | 1.82 | 1.77 | 2.12 |

*H against A1 without the tasks that hit a cap in either design (68ee2c9_1, 68ee2c9_2, 68ee2c9_3, 6c2c621_1, 6c2c621_2, 6c2c621_3): 0.82 (0.74 to 0.89).* Sensitivity only; the primary estimate is in the table above.

**(c) Memory seeds (M, A1M) against A1 on the same sibling tasks (one pass of M against A1's two)**

| Tasks | All | Other (outside the pilot) | Successes per pass (M / A1) | Searches per task (M / A1) | Requests per task (M / A1) | Seeds declared / called / needed (counts) | Rule |
|---|---|---|---|---|---|---|---|
| 38 tasks | 0.91 (0.76 to 1.06) | 0.83 (0.71 to 0.91) | 31.0 / 29.5 of 38 | 0.58 / 2.97 | 8.39 / 12.26 | 143 / 114 / 103 | cannot be applied in full (M has one pass, no S); both estimates on the same side of 1: yes |

Price sweep of M / A1: r=0.025 1.00, r=0.05 0.98, r=0.1 0.95, r=0.2 0.91, r=0.5 0.85, r=1.0 0.82; cold first request 0.90.

**(b) Size sweep: the bill against the number of declared tools (KS declares the oracle-complete set directly; A1 and H call through the wrapper; K0 declares all: the points mix designs)**

| Design | Declared tools | Tasks | Ratio to A1 pass 1 (all its tasks) | Ratio to A1 pass 1 on the tasks common to all points | Ratio to the mean of A1's two passes |
|---|---|---|---|---|---|
| KS-60 | 60 | 57 | 1.35 | 1.20 | 1.39 |
| KS-120 | 120 | 39 | 2.10 | 2.10 | 2.19 |
| K0 | 469 | 57 | 3.07 | 3.27 | 3.18 |

Interpolated crossing of 1, a convenience that is **not** the pre-registered statement (that is KS-60 against A1 with its interval and its range over r, below): none measured (below the smallest measured size); on the common tasks none measured (linear interpolation between measured sizes; KS is the oracle-complete best case for declaring; KS declares its tools directly, A1 calls through the wrapper). The common tasks number 39.

- KS-60 against A1 (pooled over A1's two passes), **57 tasks**: 1.39 (1.15 to 1.74); outside the pilot 1.36 (1.07 to 1.88); without the tasks at a cap in either design (68ee2c9_1, 68ee2c9_2, 68ee2c9_3) 1.55 (1.37 to 1.82); price sweep r=0.025 1.75, r=0.05 1.67, r=0.1 1.54, r=0.2 1.37, r=0.5 1.14, r=1.0 1.00; cold first request 1.37; successes per pass 45.0 (design) / 45.5 (A1) of 57. These are one-pass designs: no spread S and no flip count of their own, so the protocol's rule cannot be applied in full.

- KS-120 against A1 (pooled over A1's two passes), **39 tasks**: 2.19 (1.94 to 2.40); outside the pilot 2.22 (1.93 to 2.45); without the tasks at a cap in either design (68ee2c9_1, 68ee2c9_2, 68ee2c9_3) 2.11 (1.89 to 2.43); price sweep r=0.025 2.42, r=0.05 2.37, r=0.1 2.28, r=0.2 2.17, r=0.5 2.03, r=1.0 1.96; cold first request 2.15; successes per pass 29.0 (design) / 32.0 (A1) of 39. These are one-pass designs: no spread S and no flip count of their own, so the protocol's rule cannot be applied in full.

**KS-120 covers 39 of 57 tasks (18 missing; see section 5). Bounds on the missing tasks (pre-registered sensitivity, never a result): KS-120 against A1 (pass 1) over all 57 tasks would be at least 1.36 if the missing tasks cost nothing, 1.93 if they cost what KS-60 cost on them, and 2.12 to 2.55 if they cost KS-60 times the smallest and the largest KS-120/KS-60 ratio of the fully covered chunks (2.08, 1.33); on the covered tasks alone it is 2.10.**

**Success beside cost, on the 39 tasks common to KS-60, KS-120 and K0:** A1 31 and 33 passed (its two passes; flip count 10 on these tasks, 11 over all 57), KS-60 32, KS-120 29, K0 29. KS and K0 have one pass and no flip count, so the protocol's rule for a success gap cannot be applied to them: the gaps are shown, not classified.

| Chunk | Tasks | KS-120 tasks covered | KS-60 / A1 | KS-120 / A1 | K0 / A1 |
|---|---|---|---|---|---|
| 0 | 21 | 21 | 1.03 | 2.14 | 2.86 |
| 1 | 18 | 18 | 1.52 | 2.03 | 4.03 |
| 2 | 18 | 0 | 1.62 | n/a | 2.71 |

(per-chunk ratios to A1 pass 1, descriptive context only)

## 3. What the data support [I]

- **H, the staged hybrid, shows no resolved bill advantage over A1 on either model.** H against A1: MiniMax 1.03 (0.89 to 1.21), GLM 0.99 (0.79 to 1.23); on the tasks outside the pilot 0.94 (0.88 to 1.03) and 0.87 (0.74 to 0.95); by pass 1.12 and 0.93 (MiniMax), 0.91 and 1.09 (GLM). The all-task intervals include 1 and the gaps are within the designs' pass-to-pass spreads (S of H 14% and 12%, of A1 3% and 7%): not resolved. Without the tasks at a cap the GLM figure is 0.82 (0.74 to 0.89), an interval that excludes 1 on a sensitivity only. Against PS: 1.02 (0.79 to 1.30) and 0.98 (0.74 to 1.15), not resolved. By the protocol's advance statement, the finding for H against A1 is that the hybrid shows no resolved advantage at this scale.
- **H against CA.** MiniMax 1.36 (0.77 to 2.28): not resolved. GLM 1.91 (1.07 to 3.00): the protocol's bill rule calls it different (both estimates on the same side of 1, the interval excludes 1, the gap exceeds both spreads), but it is a rough reading: the estimate outside the pilot is 1.69 (0.93 to 2.90), which includes 1, and without the tasks at a cap it is 1.23 (0.99 to 1.53). CA passed 52 of 57 against H's 46 on GLM.
- **What H did change is the number of searches, not the bill.** On the same tasks A1 made 4.16 searches per task (MiniMax) and 3.00 (GLM); H made 0.82 and 0.64, with the predictor's list already holding 94% (MiniMax) and 91% (GLM) of the needed tools. Fewer searches did not by themselves lower the bill by a resolved amount; per passed task H cost $0.0335 against A1's $0.0268 on MiniMax and $0.0390 against $0.0397 on GLM. This describes what happened; it does not explain why.
- **Success of H:** H passed 41.5 of 57 per pass against A1's 50.5 on MiniMax and 46.0 against 45.5 on GLM. The MiniMax gap is not beyond H's own flip count (17 tasks), so the protocol's rule does not call it distinguishable; it is not evidence of equivalence either.
- **Memory seeds on siblings: below 1 at the real prices, not resolved, and it depends on r.** M against A1 on the same 38 sibling tasks: MiniMax 0.91 (0.80 to 1.02) and GLM 0.91 (0.76 to 1.06); outside the pilot (28 tasks) 0.84 (0.75 to 0.95) and 0.83 (0.71 to 0.91). Over the cached/fresh price ratio r = 0.025 to 1.0 the all-task ratio runs from 0.86 to 0.99 (MiniMax) and from 1.00 to 0.82 (GLM). M has one pass, so no spread S exists for it and the rule cannot be applied in full. It made 0.79 and 0.58 searches per task against A1's 4.12 and 2.97; the agent called 163 of 194 (MiniMax) and 114 of 143 (GLM) of the seeds it was given; M passed 33.0 of 38 against A1's 34.5 (MiniMax) and 31.0 against 29.5 (GLM).
- **Size sweep (the best case for declaring: every needed tool is in the array), closed as a complete-case result.** KS-120 costs more than A1 on both models on the tasks it covers: MiniMax 1.55 (1.11 to 2.44) on 42 tasks and GLM 2.19 (1.94 to 2.40) on 39 tasks; the ratio stays above 1 at every cached/fresh price ratio on those tasks (r = 0.025, 0.05, 0.1, 0.2, 0.5, 1.0: 1.25, 1.30, 1.40, 1.55, 1.81, 2.00 for MiniMax; 2.42, 2.37, 2.28, 2.17, 2.03, 1.96 for GLM). **The bounds on the missing tasks (section 2) are stated at the real prices only**; over all 57 tasks they keep the ratio above 1 (1.19 and 1.36 even if the missing tasks cost nothing). The MiniMax figure leans on one task at a cap: without it 1.26 (1.09 to 1.49); the GLM figure without its capped tasks is 2.11 (1.89 to 2.43). **The pre-registered break-even statement is KS-60 against A1:** MiniMax 1.05 (0.88 to 1.27), not resolved, with a range over r of 0.93 to 1.23; GLM 1.39 (1.15 to 1.74) at the real prices, with a range over r of 1.75 to 1.00. So for MiniMax the data do not separate KS-60 from A1, and for GLM KS-60 is above A1 at the real prices and level with it only at a cached price equal to the fresh price; the location of the break-even is **conditional on the cached-read price** and is not a single number. The chunks differ (KS-60 / A1 per chunk: MiniMax 1.47, 0.82, 0.88; GLM 1.03, 1.52, 1.62), which is the heterogeneity the intervals reflect. **Success beside cost:** on the tasks common to KS-60, KS-120 and K0, MiniMax A1 passed 38 and 39 of 42, KS-60 31, KS-120 34; GLM A1 31 and 33 of 39, KS-60 32, KS-120 29. On MiniMax, KS-60 passed 7 to 8 tasks fewer than A1 in its two passes and KS-120 4 to 5 fewer, against A1's own flip count of 5 on those tasks; on GLM, KS-60 passed 1 and -1 more than A1 (pass 1, pass 2) and KS-120 2 and 4 fewer, against A1's flip count of 10. The rule cannot classify a one-pass design, so these gaps are shown, not called distinguishable or equal; a statement about cost **at nearly equal accuracy** is **not** supported for the KS designs.
- **What this does not show:** any ranking of the designs, any statement that a design is cheaper than another beyond the rule above, any behaviour independent of the provider, or that the sweep would look the same on another provider.

## 4. Limits stated in advance and kept
One benchmark and two models on **one provider that no longer serves them on OpenRouter** (section 5), so the conditions cannot be re-run as they were; the endpoint's quantization label (fp8) is OpenRouter's and was not verified by us, and the serving stack and cache regime of that provider are not recoverable; the comparison designs (A1, PS, CA, K0) are the main study's runs of 2026-11-13 to 17 and are **not time-matched** to group B (A1's own two passes differ in bill by 3% on MiniMax and 7% on GLM, H's by 14% and 12%, PS's by 16% and 47%: the spread is a difference between two passes, not a bound); H's predictor is the benchmark's own, not tuned, and in an H record the field `seeds` means the predicted non-core tools; the array of H is constant within a task, so cross-task prefix sharing of A1 is lost; the predicted tools are removed from the searchable catalogue, so a search for a missed tool ranks against a slightly different index than in A1; KS is the oracle-complete best case, declares its tools directly where A1 and H call through the wrapper, and the size axis therefore mixes designs; memory seeds come from the same model's own A1 run, not from other users; M and KS have one pass and no spread S; every interval is flagged unreliable (few scenarios); cached share drifts by 10 to 25 points between arms and chunks inside the data; no real users or long sessions; no test_normal; the by-app and by-tools breakdowns of the numbers file are post hoc and are not interpreted here.

## 5. Incidents (none hidden)
**The provider disappeared mid-sweep.** The last successful requests were at 19:41 (GLM) and 19:51 (MiniMax) on 2026-11-20. The MiniMax cell then failed with HTTP 404 `No endpoints found` for the pinned provider (GMICloud, no fallback); the GLM failure was observed when its cell was started on 2026-11-21, so that **both models were unavailable from about the same time is an inference** (the endpoint lists show no GMICloud endpoint for either model, on 2026-11-23 and again on 2026-11-24, and the provider page reads 'No active models'). OpenRouter's post of 2026-11-22 describes data-handling incidents, the off-boarding of three unnamed providers and says nothing about output integrity; it does not name GMICloud, so the link to the incident is an inference, not a fact. **The validity of the earlier GMICloud outputs is supported only by our own checks** (every successful request, 5,198 of them in group B counted from the trace files, names GMICloud and the requested model; billed cost matched the list formula in earlier validation), **not by the post**, which is silent on it. **Consequence:** 28 of 30 cells are complete; **KS-120 chunk 2 is incomplete for MiniMax (3 of 18 tasks) and was not run for GLM (0 of 18): 33 tasks**, closed as a complete-case result by the pre-registered amendment of 2026-11-24 (`GROUPB-PROTOCOL.md`); the tasks stay resumable as an addendum if GMICloud returns, and no other provider was used. Six task attempts ended by the provider's 404 and are excluded from every count; they are not results about a design. Apart from this outage no cell needed a rerun and no task ended by an exception (checked from the run records); single failed calls that did not stop a task are in the 'Failed calls' column of the cell tables. A failed predictor call stops the run instead of ending a task quietly (audit AU5), and the group B helper classes an HTTP 404 pair as a provider-side outage; both are in the protocol amendments. Evaluator errors on counted tasks: none.

## 6. Audits
All three launches of AUTH-047 were used. **AU5** (before any request): the hybrid arm's design and harness diff; its findings were applied before the first request. **Recomputation** (an independent script from the raw traces, written before reading the study's code): every ratio, success, spread, searches-per-task value, bound on the missing tasks and common-task success of this note matched at four decimals; it found one labelling error (the A1 flip count beside the common-task successes was the 57-task count), now fixed (5 and 10 on the common tasks; 7 and 11 over all 57). **Claims audit** of an earlier version of this note: its findings were applied: the break-even is stated as KS-60 against A1 with its range over r and not as 'near 60 tools'; H against CA is stated with its qualifications; the outage timing is separated from inference; KS-120 coverage is marked in every table and the size table shows the common-task view; success is beside the size-sweep costs; the no-cap KS figures, the GLM detail for H, the cost per passed task, the dependence of the memory result on r, the unverified quantization label, the silence of the post on integrity and the failed-call counts were added; the cluster count, the section references and the date were corrected. The final text was not audited again.

## 7. Decisions for the human
- **Closed:** D2's size sweep as a complete-case result (INT-T-087). **Left open, by design:** resuming the 33 KS-120 tasks (only if GMICloud serves both models again, as an addendum, on the human's word), and an anchored provider bridge with a new pinned provider (a later decision tied to the next OpenRouter experiment; about $5 to 7).
- **Still open from the main-study report:** D4 (GLM on the university API), D5 (held-out tasks: needs a new provider pin and therefore the bridge), D6 (per-user memory over time) and the thesis framing. The group B result (no resolved advantage of the hybrid; seeds below 1 at the real prices but not resolved; declaring everything is above A1 at 120 declared tools in the best case, with the break-even conditional on the cached-read price) bears on the framing question "when does deferring tool definitions pay".
