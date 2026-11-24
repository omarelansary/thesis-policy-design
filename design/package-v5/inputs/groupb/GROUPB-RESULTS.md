# Group B results: the staged hybrid, the size sweep at scale and memory seeds on siblings (AUTH-047, INT-T-074; written 2026-11-20)

**What this is:** decision D2 of the main-study report, run as `GROUPB-PROTOCOL.md` fixed it before any request: (a) **H**, the staged hybrid (the benchmark's predictor picks up to 20 tools, then A1's surface with the predicted tools declared next to the core tools; the array is constant within a task), two passes, both models; (b) the **size sweep** (KS: the oracle-complete tool set plus seeded distractors at 60 and 120 declared tools), one pass; (c) **memory seeds on siblings** (A1M: tasks 2 and 3 of each scenario, seeds from the same model's earlier siblings in its own A1 pass-1 run), one pass. Models and settings as in the main study (OpenRouter, GMICloud, MiniMax-M3 and GLM-5.3 at the main study's prices), the same 57 dev tasks. The comparison designs (A1, PS, CA, K0) are the main study's runs of 2026-11-13 to 17. **Estimation only; per model; no accuracy-equivalence claim.** Numbers: `groupb-results.json` (`tools/groupb_analyze.py`, whose generic comparison reproduces the main study's PS and CA numbers exactly); audits are listed in section 7. Task text stays local.

## 1. How to read it [the main study's reading rules]
- A design's bill ratio to another is the ratio of totals over the same tasks (per-task means over the passes each design has); bootstrap over the 19 scenarios (2,000 resamples). **The code flags 296 of 296 intervals in the numbers file as unreliable** (few clusters; 14 outside the pilot's 15 tasks; 9 for the 28 sibling tasks outside it); read every interval as rough.
- **Two co-primary estimates:** all tasks compared and those outside the pilot. A design is said to differ from the other **only if both estimates lie on the same side of 1, the all-task interval excludes 1 and the difference exceeds both designs' pass-to-pass spread S**; otherwise "not resolved". A design with one pass (M, KS) has no S of its own: the rule then cannot be applied in full, and the note says so. A success difference is called distinguishable only if it exceeds the larger flip count F (tasks whose outcome changes between the passes); **distinguishable by this rule is not a statement of equivalence or of a mechanism.**
- Success is the evaluator's pass/fail. 'Successes per pass' are averages over the passes each design has.

## 2.1 MiniMax-M3

**Cells (each pass: 57 tasks; M: 38 sibling tasks; KS and M one pass)**

| Design | Pass | Passed | Bill ($) | Requests per task | Cached share | Tasks at a cap | Searches per task | Declared non-core tools (mean, wrappers excluded) | Needed tools already in the array | Bill per passed task ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 (main study) | 1 | 50 / 57 | 1.332 | 11.6 | 0.83 | 0 | 4.00 | - | - | 0.0266 |
| A1 (main study) | 2 | 51 / 57 | 1.376 | 12.3 | 0.85 | 0 | 4.32 | - | - | 0.0270 |
| PS (main study) | 1 | 47 / 57 | 1.478 | 13.2 | 0.88 | 4 | - | 7.1 | 95% | 0.0315 |
| PS (main study) | 2 | 49 / 57 | 1.240 | 11.8 | 0.84 | 1 | - | 6.8 | 94% | 0.0253 |
| CA (main study) | 1 | 53 / 57 | 1.054 | 13.8 | 0.89 | 0 | - | - | - | 0.0199 |
| CA (main study) | 2 | 45 / 57 | 0.986 | 13.4 | 0.84 | 0 | - | - | - | 0.0219 |
| H | 1 | 42 / 57 | 1.494 | 13.2 | 0.91 | 1 | 0.88 | 7.0 | 94% | 0.0356 |
| H | 2 | 41 / 57 | 1.285 | 12.2 | 0.88 | 0 | 0.77 | 7.0 | 95% | 0.0313 |
| M (A1M) | 1 | 33 / 38 | 0.809 | 11.1 | 0.88 | 0 | 0.79 | 5.1 | 91% | 0.0245 |
| KS-60 | 1 | 38 / 57 | 1.426 | 10.4 | 0.89 | 0 | - | 45.0 | 100% | 0.0375 |
| KS-120 | 1 | 34 / 42 | 1.586 | 11.2 | 0.91 | 1 | - | 105.0 | 100% | 0.0466 |
| K0 (main study) | 1 | 49 / 57 | 3.629 | 11.1 | 0.96 | 0 | - | - | - | 0.0741 |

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

| Design | Declared tools | Ratio to A1 pass 1 | Ratio to the mean of A1's two passes |
|---|---|---|---|
| KS-60 | 60 | 1.07 | 1.05 |
| KS-120 | 120 | 1.55 | 1.55 |
| K0 | 469 | 2.72 | 2.68 |

Interpolated crossing of 1: none measured (below the smallest measured size) declared tools (linear interpolation between measured sizes; KS is the oracle-complete best case for declaring; KS declares its tools directly, A1 calls through the wrapper).

- KS-60 against A1 (pooled over A1's two passes): 1.05 (0.88 to 1.27); outside the pilot 1.08 (0.87 to 1.39); price sweep r=0.025 0.93, r=0.05 0.95, r=0.1 0.99, r=0.2 1.05, r=0.5 1.16, r=1.0 1.23; successes per pass 38.0 / 50.5 of 57.

- KS-120 against A1 (pooled over A1's two passes): 1.55 (1.11 to 2.44); outside the pilot 1.61 (1.10 to 2.65); price sweep r=0.025 1.25, r=0.05 1.30, r=0.1 1.40, r=0.2 1.55, r=0.5 1.81, r=1.0 2.00; successes per pass 34.0 / 38.5 of 42.

**KS-120 covers 42 of 57 tasks (15 missing; see section 5). Bounds on the missing tasks (pre-registered sensitivity, never a result): KS-120 against A1 (pass 1) over all 57 tasks would be at least 1.19 if the missing tasks cost nothing, 1.42 if they cost what KS-60 cost on them, and 1.50 to 1.52 if they cost KS-60 times the smallest and the largest KS-120/KS-60 ratio of the fully covered chunks (1.45, 1.39); on the covered tasks alone it is 1.55.**

**Success beside cost, on the 42 tasks common to KS-60, KS-120 and K0:** A1 38 and 39 passed (its two passes; flip count 7), KS-60 31, KS-120 34, K0 38. The designs KS and K0 have one pass and no flip count, so the protocol's rule for a success gap cannot be applied to them.

| Chunk | Tasks | KS-120 tasks covered | KS-60 / A1 | KS-120 / A1 | K0 / A1 |
|---|---|---|---|---|---|
| 0 | 21 | 21 | 1.47 | 2.13 | 3.55 |
| 1 | 18 | 18 | 0.82 | 1.14 | 2.12 |
| 2 | 18 | 3 | 0.88 | n/a | 2.39 |

(per-chunk ratios to A1 pass 1, descriptive context only)
## 2.2 GLM-5.3

**Cells (each pass: 57 tasks; M: 38 sibling tasks; KS and M one pass)**

| Design | Pass | Passed | Bill ($) | Requests per task | Cached share | Tasks at a cap | Searches per task | Declared non-core tools (mean, wrappers excluded) | Needed tools already in the array | Bill per passed task ($) |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 (main study) | 1 | 45 / 57 | 1.868 | 13.0 | 0.90 | 3 | 3.23 | - | - | 0.0415 |
| A1 (main study) | 2 | 46 / 57 | 1.743 | 11.5 | 0.89 | 0 | 2.77 | - | - | 0.0379 |
| PS (main study) | 1 | 49 / 57 | 1.486 | 8.3 | 0.81 | 0 | - | 5.0 | 91% | 0.0303 |
| PS (main study) | 2 | 45 / 57 | 2.183 | 11.1 | 0.90 | 3 | - | 4.8 | 92% | 0.0485 |
| CA (main study) | 1 | 53 / 57 | 0.930 | 11.0 | 0.88 | 0 | - | - | - | 0.0176 |
| CA (main study) | 2 | 51 / 57 | 0.955 | 11.5 | 0.90 | 0 | - | - | - | 0.0187 |
| H | 1 | 46 / 57 | 1.695 | 10.3 | 0.90 | 3 | 0.58 | 4.8 | 91% | 0.0368 |
| H | 2 | 46 / 57 | 1.897 | 11.0 | 0.91 | 4 | 0.70 | 4.8 | 91% | 0.0412 |
| M (A1M) | 1 | 31 / 38 | 1.114 | 8.4 | 0.85 | 1 | 0.58 | 3.8 | 74% | 0.0359 |
| KS-60 | 1 | 45 / 57 | 2.515 | 7.6 | 0.71 | 0 | - | 45.0 | 100% | 0.0559 |
| KS-120 | 1 | 29 / 39 | 2.546 | 7.4 | 0.82 | 1 | - | 105.0 | 100% | 0.0878 |
| K0 (main study) | 1 | 44 / 57 | 5.733 | 6.8 | 0.92 | 0 | - | - | - | 0.1303 |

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

| Design | Declared tools | Ratio to A1 pass 1 | Ratio to the mean of A1's two passes |
|---|---|---|---|
| KS-60 | 60 | 1.35 | 1.39 |
| KS-120 | 120 | 2.10 | 2.19 |
| K0 | 469 | 3.07 | 3.18 |

Interpolated crossing of 1: none measured (below the smallest measured size) declared tools (linear interpolation between measured sizes; KS is the oracle-complete best case for declaring; KS declares its tools directly, A1 calls through the wrapper).

- KS-60 against A1 (pooled over A1's two passes): 1.39 (1.15 to 1.74); outside the pilot 1.36 (1.07 to 1.88); price sweep r=0.025 1.75, r=0.05 1.67, r=0.1 1.54, r=0.2 1.37, r=0.5 1.14, r=1.0 1.00; successes per pass 45.0 / 45.5 of 57.

- KS-120 against A1 (pooled over A1's two passes): 2.19 (1.94 to 2.40); outside the pilot 2.22 (1.93 to 2.45); price sweep r=0.025 2.42, r=0.05 2.37, r=0.1 2.28, r=0.2 2.17, r=0.5 2.03, r=1.0 1.96; successes per pass 29.0 / 32.0 of 39.

**KS-120 covers 39 of 57 tasks (18 missing; see section 5). Bounds on the missing tasks (pre-registered sensitivity, never a result): KS-120 against A1 (pass 1) over all 57 tasks would be at least 1.36 if the missing tasks cost nothing, 1.93 if they cost what KS-60 cost on them, and 2.12 to 2.55 if they cost KS-60 times the smallest and the largest KS-120/KS-60 ratio of the fully covered chunks (2.08, 1.33); on the covered tasks alone it is 2.10.**

**Success beside cost, on the 39 tasks common to KS-60, KS-120 and K0:** A1 31 and 33 passed (its two passes; flip count 11), KS-60 32, KS-120 29, K0 29. The designs KS and K0 have one pass and no flip count, so the protocol's rule for a success gap cannot be applied to them.

| Chunk | Tasks | KS-120 tasks covered | KS-60 / A1 | KS-120 / A1 | K0 / A1 |
|---|---|---|---|---|---|
| 0 | 21 | 21 | 1.03 | 2.14 | 2.86 |
| 1 | 18 | 18 | 1.52 | 2.03 | 4.03 |
| 2 | 18 | 0 | 1.62 | n/a | 2.71 |

(per-chunk ratios to A1 pass 1, descriptive context only)

## 3. What the data support [I]

- **H, the staged hybrid, shows no resolved bill advantage over A1 on either model.** H against A1: MiniMax 1.03 (0.89 to 1.21), GLM 0.99 (0.79 to 1.23) (both estimates, the 42 others and the spread S of H (14% and 12%) considered: not resolved). Against PS: 1.02 (0.79 to 1.30) and 0.98 (0.74 to 1.15), not resolved. Against CA H costs more: 1.36 (0.77 to 2.28) on MiniMax (not resolved) and 1.91 (1.07 to 3.00) on GLM, which the protocol's rule calls different. By the protocol's own advance statement, the finding for H is that the hybrid shows no resolved advantage at this scale.
- **What H did change is the number of searches, not the bill.** On the same tasks A1 made 4.16 searches per task (MiniMax) and 3.00 (GLM); H made 0.82 and 0.64, with the predictor's list already holding 94% (MiniMax) and 91% (GLM) of the needed tools. Fewer searches did not by themselves lower the bill by a resolved amount. This is a description of what happened, not an explanation of why.
- **Success of H:** H passed 41.5 of 57 per pass against A1's 50.5 on MiniMax and 46.0 against 45.5 on GLM. The MiniMax gap is not beyond H's own flip count (17 tasks), so the protocol's rule does not call it distinguishable; it is not evidence of equivalence either.
- **Memory seeds on siblings: below 1, not resolved.** M against A1 on the same 38 sibling tasks: MiniMax 0.91 (0.80 to 1.02) and GLM 0.91 (0.76 to 1.06); outside the pilot's tasks 0.84 (0.75 to 0.95) and 0.83 (0.71 to 0.91). M has one pass, so no spread S exists for it and the protocol's rule cannot be applied in full. It made 0.79 and 0.58 searches per task against A1's 4.12 and 2.97; the agent called 163 of 194 (MiniMax) and 114 of 143 (GLM) of the seeds it was given.
- **Size sweep (the best case for declaring: every needed tool is in the array).** KS-120 costs more than A1 on both models: MiniMax 1.55 (1.11 to 2.44) on 42 tasks, GLM 2.19 (1.94 to 2.40) on 39 tasks; **it stays above 1 at every cached/fresh price ratio** (1.25, 1.30, 1.40, 1.55, 1.81, 2.00 on MiniMax; 2.42, 2.37, 2.28, 2.17, 2.03, 1.96 on GLM, for r = 0.025, 0.05, 0.1, 0.2, 0.5, 1.0), and the bounds on the missing tasks keep it above 1 (section 2). The MiniMax figure leans on one task at a cap: without it 1.26 (1.09 to 1.49). **KS-60 against A1 is the point that locates the break-even, and it depends on the cached-read price:** MiniMax 1.05 (0.88 to 1.27) (not resolved; 0.93 at r = 0.025 to 1.23 at r = 1.0) and GLM 1.39 (1.15 to 1.74) (1.75 to 1.00). So the break-even lies near 60 declared tools for MiniMax and at or below 60 for GLM at the real prices, and moves with r. The chunks differ (MiniMax KS-60 / A1 per chunk 1.47, 0.82, 0.88), which is the heterogeneity the intervals reflect.
- **What this does not show:** any ranking of the designs, any statement about a design 'cheaper' than another beyond the rule above, any statement about GMICloud-independent behaviour, or that the sweep would look the same on another provider.

## 4. Limits stated in advance and kept
One benchmark and two models on **one provider that no longer serves them on OpenRouter** (section 5), so the conditions cannot be re-run as they were; the comparison designs (A1, PS, CA, K0) are the main study's runs of 2026-11-13 to 17 and are **not time-matched** to group B (A1's own two passes bound the noise to a few percent); H's predictor is the benchmark's own, not tuned, and in an H record the field `seeds` means the predicted non-core tools; the array of H is constant within a task, so cross-task prefix sharing of A1 is lost; the predicted tools are removed from the searchable catalogue, so a search for a missed tool ranks against a slightly different index than in A1; KS is the oracle-complete best case, declares its tools directly where A1 and H call through the wrapper, and the size axis therefore mixes designs; memory seeds come from the same model's own A1 run, not from other users; M and KS have one pass and no spread S; every interval is flagged unreliable (few scenarios); cached share drifts by 10 to 25 points between arms and chunks inside the data; no real users or long sessions; no test_normal; the by-app and by-tools breakdowns of the numbers file are post hoc and are not interpreted here.

## 5. Incidents (none hidden)
**The provider disappeared mid-sweep.** From about 19:50 on 2026-11-20 every request with the pinned provider (GMICloud, no fallback) returned HTTP 404 `No endpoints found` for both models; OpenRouter's routing funnel and its public endpoint lists (checked again on 2026-11-24) show **no GMICloud endpoint for either model**; its provider page reads 'No active models'. OpenRouter's post of 2026-11-22 describes data-handling incidents, off-boarding of three unnamed providers and says nothing about output integrity; it does not name GMICloud, and the link is therefore an inference, not an established fact. All 5,198 successful group B requests ran on GMICloud with the requested model, none after the disappearance. **Consequence:** 28 of 30 cells are complete; **KS-120 chunk 2 is incomplete for MiniMax (3 of 18 tasks) and was not run for GLM (0 of 18): 33 tasks**, closed as a complete-case result by the pre-registered amendment of 2026-11-24 (`GROUPB-PROTOCOL.md`); the tasks stay resumable as an addendum if GMICloud returns, and no other provider was used. Six task attempts ended by the provider's 404 and are excluded from every count; they are not results about a design. Apart from this outage no cell needed a rerun and no task ended by an exception (checked from the run records). A failed predictor call stops the run instead of ending a task quietly (audit AU5), and the group B helper classes an HTTP 404 pair as a provider-side outage; both are in the protocol amendments. Evaluator errors on counted tasks: none.

## 6. Audits
AU5 (before any request): the hybrid arm's design and harness diff; its findings were applied before the first request. The recomputation of this note's numbers and its claims audit: AUDIT_PLACEHOLDER

## 7. Decisions for the human
- **Closed:** D2's size sweep as a complete-case result (INT-T-087). **Left open, by design:** resuming the 33 KS-120 tasks (only if GMICloud serves both models again, as an addendum, on the human's word), and an anchored provider bridge with a new pinned provider (a later decision tied to the next OpenRouter experiment; about $5 to 7).
- **Still open from the main-study report:** D4 (GLM on the university API), D5 (held-out tasks: needs a new provider pin and therefore the bridge), D6 (per-user memory over time) and the thesis framing. The group B result (no resolved advantage of the hybrid; seeds below 1 but not resolved; declaring everything is above A1 beyond about 60 tools in the best case, conditional on the cached-read price) bears on the framing question "when does deferring tool definitions pay".
