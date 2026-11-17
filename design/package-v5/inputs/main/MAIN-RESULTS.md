# Main study results (AUTH-040, INT-T-066 and INT-T-070; written 2026-11-17)

**What this is:** the controlled comparison of the tool-access designs A1 (search on demand), PS (the benchmark's predicted subset) and CA (the benchmark's code agent) with K0 (all tools declared) as the reference, on all 57 AppWorld dev tasks (19 scenarios of 3), two models (MiniMax-M3 and GLM-5.3 on OpenRouter, pinned provider), **two full passes** for A1, PS and CA and one pass for K0. Protocol, schedule and every amendment: `MAIN-STUDY-PROTOCOL.md`; plan: `CANONICAL-PLAN.md`; numbers: `main-results.json` (`tools/main_analyze.py`), audited by an independent recomputation (AU4). **Estimation only: no thresholds, no accuracy-equivalence claim, models never pooled.** Task text stays local.

## 1. How to read it [reading rules of the protocol]
- A bill ratio of arm X to A1 is the ratio of the totals over the same tasks, both passes pooled, per model; the interval is a bootstrap over the 19 scenarios (2,000 resamples); every interval is **flagged by the code as not reliable when clusters are few** (here 19 clusters for the full set, 14 for the 42).
- **Two co-primary estimates** (protocol amendment of 2026-11-16): all 57 tasks and the 42 outside the pilot. An arm is said to differ from A1 **only when both estimates are on the same side of 1** and the 57-task interval excludes 1 **and** the bill difference exceeds both arms' pass-to-pass spread S; otherwise "not resolved".
- Success is the evaluator's pass/fail (never the log's "completed" label). A success difference is called distinguishable only if it exceeds the larger of the two arms' flip counts F (tasks whose outcome changes between the passes).

## 2.1 MiniMax-M3

**Cells (per pass, 57 tasks each; K0 pass 1 only)**

| Design | Pass | Passed | of which pilot 15 / other 42 | Bill | Requests per task | Cached share | Tasks at a cap | Bill per passed task |
|---|---|---|---|---|---|---|---|---|
| A1 | 1 | 50 / 57 | 12 / 38 | $1.332 | 11.6 | 0.83 | 0 | $0.0266 |
| A1 | 2 | 51 / 57 | 12 / 39 | $1.376 | 12.3 | 0.85 | 0 | $0.0270 |
| PS | 1 | 47 / 57 | 9 / 38 | $1.478 | 13.2 | 0.88 | 4 | $0.0315 |
| PS | 2 | 49 / 57 | 10 / 39 | $1.240 | 11.8 | 0.84 | 1 | $0.0253 |
| CA | 1 | 53 / 57 | 12 / 41 | $1.054 | 13.8 | 0.89 | 0 | $0.0199 |
| CA | 2 | 45 / 57 | 11 / 34 | $0.986 | 13.4 | 0.84 | 0 | $0.0219 |
| K0 | 1 | 49 / 57 | 11 / 38 | $3.629 | 11.1 | 0.96 | 0 | $0.0741 |

**Bill ratio to A1, both passes pooled (co-primary estimates)**

| Design | All 57 tasks | Other 42 tasks | Pilot 15 (exploratory) | Metric B: mean / median / geometric mean of per-task ratios | Successes of 114 (design / A1) | Said to differ from A1 (protocol rule) |
|---|---|---|---|---|---|---|
| PS | 1.00 (0.85 to 1.23) | 0.99 (0.83 to 1.30) | 1.03 (0.77 to 1.49) | 1.07 / 0.89 / 0.96 | 96 / 101 | **not resolved** |
| CA | 0.75 (0.46 to 1.28) | 0.81 (0.41 to 1.59) | 0.60 (0.39 to 1.00) | 1.10 / 0.73 / 0.71 | 98 / 101 | **not resolved** |

**By pass (all 57 tasks)**: PS pass 1 1.11, pass 2 0.90; CA pass 1 0.79, pass 2 0.72.

**Reference K0, pass 1 only: bill of the design divided by K0's, same 57 tasks**

| Design | All 57 | Other 42 | Passed (design / K0, of 57) |
|---|---|---|---|
| A1 | 0.37 (0.27 to 0.47) | 0.35 | 50 / 49 |
| PS | 0.41 (0.28 to 0.57) | 0.40 | 47 / 49 |
| CA | 0.29 (0.19 to 0.45) | 0.30 | 53 / 49 |

**Run-to-run spread (the protocol's S and F)**

| Design | S: bill pass 2 against pass 1 | F: tasks whose outcome flipped (of 57) |
|---|---|---|
| A1 | 3.3% | 7 |
| PS | 16.1% | 10 |
| CA | 6.4% | 16 |

**Where the difference sits (post hoc, exploratory; groups overlap because a task can use several apps; apps with 1 or 2 scenarios have no or very wide intervals; bill ratio to A1, pooled; 'n' = tasks)**

| Design | 2 to 3 tools needed | 4 to 6 tools needed | By app (tasks that use the app) |
|---|---|---|---|
| PS | 0.86 (0.76 to 0.96) (n=27) | 1.08 (0.86 to 1.46) (n=30) | file_system 0.88 (n=6); phone 1.12 (n=27); simple_note 0.97 (n=3); spotify 0.85 (n=30); venmo 1.30 (n=21) |
| CA | 1.13 (0.53 to 2.36) (n=27) | 0.56 (0.35 to 0.94) (n=30) | file_system 0.26 (n=6); phone 0.96 (n=27); simple_note 0.38 (n=3); spotify 0.55 (n=30); venmo 1.38 (n=21) |

**Price sensitivity (bill ratio to A1 when the cached-input price is r times the fresh price; real prices here: 0.2) and the cold-start bound**

| Design | r=0.025 | 0.05 | 0.1 | 0.2 | 0.5 | 1.0 | Cold first request |
|---|---|---|---|---|---|---|---|
| PS | 0.97 | 0.97 | 0.99 | 1.00 | 1.03 | 1.06 | 1.06 |
| CA | 0.61 | 0.64 | 0.68 | 0.75 | 0.87 | 0.96 | 0.75 |

*PS without the tasks that hit a cap in either design (37a8675_1, 37a8675_2, 4fab96f_2, 4fab96f_3, df61dc5_3): 0.90 (0.83 to 0.98).* The capped tasks stay in the totals; this line is a sensitivity only, not the primary estimate (the primary is in the table above).
## 2.2 GLM-5.3

**Cells (per pass, 57 tasks each; K0 pass 1 only)**

| Design | Pass | Passed | of which pilot 15 / other 42 | Bill | Requests per task | Cached share | Tasks at a cap | Bill per passed task |
|---|---|---|---|---|---|---|---|---|
| A1 | 1 | 45 / 57 | 10 / 35 | $1.868 | 13.0 | 0.90 | 3 | $0.0415 |
| A1 | 2 | 46 / 57 | 9 / 37 | $1.743 | 11.5 | 0.89 | 0 | $0.0379 |
| PS | 1 | 49 / 57 | 13 / 36 | $1.486 | 8.3 | 0.81 | 0 | $0.0303 |
| PS | 2 | 45 / 57 | 11 / 34 | $2.183 | 11.1 | 0.90 | 3 | $0.0485 |
| CA | 1 | 53 / 57 | 14 / 39 | $0.930 | 11.0 | 0.88 | 0 | $0.0176 |
| CA | 2 | 51 / 57 | 13 / 38 | $0.955 | 11.5 | 0.90 | 0 | $0.0187 |
| K0 | 1 | 44 / 57 | 11 / 33 | $5.733 | 6.8 | 0.92 | 0 | $0.1303 |

**Bill ratio to A1, both passes pooled (co-primary estimates)**

| Design | All 57 tasks | Other 42 tasks | Pilot 15 (exploratory) | Metric B: mean / median / geometric mean of per-task ratios | Successes of 114 (design / A1) | Said to differ from A1 (protocol rule) |
|---|---|---|---|---|---|---|
| PS | 1.02 (0.83 to 1.28) | 0.84 (0.77 to 0.90) | 1.41 (0.86 to 2.14) | 1.01 / 0.83 / 0.88 | 94 / 91 | **not resolved** |
| CA | 0.52 (0.36 to 0.75) | 0.52 (0.32 to 0.80) | 0.54 (0.33 to 0.88) | 0.71 / 0.64 / 0.62 | 104 / 91 | **yes (bill)** |

**By pass (all 57 tasks)**: PS pass 1 0.80, pass 2 1.25; CA pass 1 0.50, pass 2 0.55.

**Reference K0, pass 1 only: bill of the design divided by K0's, same 57 tasks**

| Design | All 57 | Other 42 | Passed (design / K0, of 57) |
|---|---|---|---|
| A1 | 0.33 (0.24 to 0.42) | 0.32 | 45 / 44 |
| PS | 0.26 (0.19 to 0.33) | 0.25 | 49 / 44 |
| CA | 0.16 (0.14 to 0.19) | 0.15 | 53 / 44 |

**Run-to-run spread (the protocol's S and F)**

| Design | S: bill pass 2 against pass 1 | F: tasks whose outcome flipped (of 57) |
|---|---|---|
| A1 | 6.7% | 11 |
| PS | 46.9% | 14 |
| CA | 2.6% | 4 |

**Where the difference sits (post hoc, exploratory; groups overlap because a task can use several apps; apps with 1 or 2 scenarios have no or very wide intervals; bill ratio to A1, pooled; 'n' = tasks)**

| Design | 2 to 3 tools needed | 4 to 6 tools needed | By app (tasks that use the app) |
|---|---|---|---|
| PS | 1.02 (0.74 to 1.28) (n=27) | 1.01 (0.82 to 1.46) (n=30) | file_system 1.08 (n=6); phone 1.03 (n=27); simple_note 1.49 (n=3); spotify 0.86 (n=30); venmo 1.15 (n=21) |
| CA | 0.56 (0.39 to 0.85) (n=27) | 0.50 (0.31 to 0.81) (n=30) | file_system 0.17 (n=6); phone 0.53 (n=27); simple_note 0.25 (n=3); spotify 0.60 (n=30); venmo 0.84 (n=21) |

**Price sensitivity (bill ratio to A1 when the cached-input price is r times the fresh price; real prices here: 0.19) and the cold-start bound**

| Design | r=0.025 | 0.05 | 0.1 | 0.2 | 0.5 | 1.0 | Cold first request |
|---|---|---|---|---|---|---|---|
| PS | 1.10 | 1.08 | 1.05 | 1.01 | 0.96 | 0.93 | 1.11 |
| CA | 0.45 | 0.47 | 0.49 | 0.53 | 0.57 | 0.60 | 0.52 |

*PS without the tasks that hit a cap in either design (68ee2c9_1, 68ee2c9_2, 68ee2c9_3, 6c2c621_1, 6c2c621_3): 0.98 (0.80 to 1.30).* The capped tasks stay in the totals; this line is a sensitivity only, not the primary estimate (the primary is in the table above).

*CA without the tasks that hit a cap in either design (68ee2c9_1, 68ee2c9_2, 68ee2c9_3): 0.63 (0.50 to 0.79).* The capped tasks stay in the totals; this line is a sensitivity only, not the primary estimate (the primary is in the table above).

## 3. What the data support [I]

- **A1, PS and CA all cost a fraction of K0.** Pass 1 on the same 57 tasks: A1 0.37 (MiniMax) and 0.33 (GLM) of K0's bill; PS 0.41 and 0.26; CA 0.29 and 0.16. The intervals are far from 1 for every design. K0 passed 49 (MiniMax) and 44 (GLM) of 57; K0 has one pass, so no flip count exists for it and **no success comparison with K0 is made**. K0 has no pass-to-pass spread S either, so its ratios cannot be tested against one.
- **PS against A1: not resolved on either model.** MiniMax 1.00 (0.85 to 1.23), GLM 1.02 (0.83 to 1.28); on GLM the 42-task estimate (0.84) and the 57-task estimate lie on different sides of 1, and PS's bill moved by 47% between the passes (three tasks reached the step cap in pass 2; why is not analysed here).
- **CA against A1: on GLM, cheaper, about half (resolved by the protocol's rule); on MiniMax, not resolved.** GLM 0.52 (0.36 to 0.75) (other 42: 0.52 (0.32 to 0.80)); MiniMax 0.75 (0.46 to 1.28) (other 42: 0.81 (0.41 to 1.59)). On MiniMax the median per-task ratio is 0.73 but the mean 1.10: CA is cheaper than A1 on more than half of the tasks and the mean is pulled up by tasks where it is dearer (no per-task count is in the numbers file). The post hoc breakdowns (section 2.1) give point estimates by app from 0.26 to 1.38, with intervals that include 1 where they exist; they suggest where to look, nothing more.
- **Success cannot be ranked.** Successes of 114 (A1 / PS / CA): MiniMax 101 / 96 / 98; GLM 91 / 94 / 104. The outcome of 4 to 16 tasks of 57 flips between the passes for every design, which is as large as the differences between designs: **no success difference between designs is distinguishable by the protocol's rule**, on either model. (CA on GLM passed more in both passes; the rule does not call it distinguishable.)
- **CA's ratio to A1 changes with the assumed cached-input price on MiniMax** (0.61 at r=0.025 to 0.96 at r=1.0) and much less on GLM (0.45 to 0.60); PS stays between 0.97 and 1.06 (MiniMax) and between 0.93 and 1.10 (GLM). Cold-first-request bound: PS 1.06 and 1.11, CA 0.75 and 0.52 (MiniMax, GLM).
- **Memory** was not part of this study (pilot-scale result: seeds save searches, not dollars; `../pilot/EXTENSION-RESULTS.md`). **Catalogue-size conditions** were not varied here (pilot-scale break-even near 63 to 74 tools).

## 4. What this does not show [limits, stated in advance and kept]
One benchmark (57 dev tasks), two models on one route and provider, K0 for one pass; PS and CA are the benchmark's own shipped methods; the pilot's 15 tasks informed how the arms were defined, which is why the 42 others are co-primary; no real users, no long sessions, no test_normal; 19 scenarios means wide intervals; the bill is the cache-priced bill of the provider's reported tokens at the stated prices, not a measure of latency. A reading of the data as "design X is best" is **not** supported: the supported statement is the conditional one above, and the thesis may report it as a result with its limits (a conditional or negative result is still a thesis).

## 5. Incidents (none hidden)
Provider-side failures were frequent enough to need rules: an error-flagged answer, an empty answer and pairs of HTTP 502; each was handled by rerunning the unfinished tasks (up to three attempts, after a wait), recorded in the protocol amendments; six tasks of the final data came from reruns, none is missing or counted twice (14 of 14 arm-model-pass combinations hold 57 unique tasks). **Evaluator errors:** the benchmark's batch evaluator logged errors for 19 task entries in 6 runs; every one is a task that was not part of that run's own task list (it had been left for the rerun), and **none is a task that enters the counts**; every counted task has an evaluation entry (an `UNSCORED` entry in `main-results.json` would show otherwise; there is none). Provider errors beyond pairs of HTTP 502 were also logged (GLM CA pass 1: 3 error calls; GLM K0: 1) and did not stop a task. The success swings between passes are real and shown in the cell table (MiniMax CA 53 then 45; GLM PS 49 then 45). K0 ran on all 57 tasks (decision D1 of 2026-11-16), not only the pilot's 15 as the original limitation said. A false alarm of the driver and a false positive of its pass-1 gate were fixed and recorded. The audit agents' independent recomputations matched the numbers file (pass 1 and the final numbers).

## 6. Decisions for the human
- **D2** (group B: the staged hybrid, the size sweep at scale, memory seeds on siblings) and the thesis-framing question: this study answers "what do the designs cost" with a conditional result; the staged, memory-aware policy of the thesis is **not yet tested**.
- **D3** a full DeepSeek study (pilot passed); **D4** GLM on ScaDS; **D5** held-out tasks; **D6** per-user memory over time (needs a source with real users).
- The raw run records (about 200 MB, git-excluded) should be archived outside the repository (`tools/run_scripts/backup_runs.sh <folder>`).
