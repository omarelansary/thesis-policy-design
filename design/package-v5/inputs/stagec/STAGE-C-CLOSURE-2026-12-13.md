# Stage C closure: validity, predictions, reconciliation, robustness, audit and corrections (2026-12-13)

Status: **exploratory**, as before; Stage C is closed with this note. Authority: AUTH-077 (INT-T-132): offline only, no model request. This note **amends** `STAGE-C-RESULTS-2026-12-13.md` (the results note); where the two differ, this note holds (section 8 lists every change). Numbers: `closure-dsflash.json`, `closure-gptoss.json` (`tools/stagec_closure.py`; it reuses the results note's loader, bill and bootstrap unchanged and adds the views below) and `EVAL-OFFLINE-VALIDATION-2026-12-13.txt`. Independent audit: section 7 (fresh-context agent that did not run Stage C; own code; every headline number reproduced). Labels: [F] computed from the stored runs, [I] interpretation, [U] unknown. DS = DeepSeek-V4.1-Flash, gp = gpt-oss-120b; r = cached-input price relative to fresh (reference 0.08).

## 1. Data integrity [F]
- **Attempts.** Ledgers: DS 8,938 (8,901 in runs, 37 probes), gp 20,180 (20,167, 13); aggregate 29,118. Trace rows 8,870 and 20,156: the difference is one attempt in each of 31 and 11 run tags, the request in flight when a process was stopped (ledgered, never answered). The results note's attempt counts were trace rows. Error rows (115, 225) carry no usage and no bill; no ok row lacks usage (VC2 as declared; not reconciled to a provider invoice, which the route does not give).
- **Loader.** 741 task-passes per model. 22 (task, arm, pass) cells ran more than once; every earlier run ended in `Stop` (a process stop, outcome-blind), so no rerun was selected on an outcome; the audit confirmed no duplicate request ids.
- **Offline evaluation** (tasks finished in stopped processes): **99 task-passes in 8 folders** (DS 70, gp 29), not 108 in 9 as the results note and the incident log said (an addition error; the per-arm counts in the log already summed to 99). Validation: 211 task-passes re-evaluated against stored results, 211 identical; **16 of those were entries written by the offline tool itself, so 195 are independent** (harness-written, from normally finished processes). The stopped-process population cannot be checked against a harness evaluation (none exists); what was checked: its saved outputs have exactly the same 18-file structure as all 1,382 harness-evaluated task-passes, its failure-reason mix matches, and a missing output raises an error rather than a silent failure (audit).
- **Harness versions.** DS A1, TA, A1-S, X0 ran under four successive harness versions (sha prefixes db7398be, b5b1f808, 8a26615b, 8be83e20 = commits 961a3fb, 9005ac8, ed5b9fd, 50b15c2); the diffs change only the limiter's pacing, its admission wait and a limits log line, nothing the model sees. gp ran one version.
- **Timing.** The tier-2 arms and K0 were not contemporaneous with A1: DS A1 ran 12-07 to 12-12, A1-SP and H 12-12 evening to 12-13, K0 12-11 to 12-12; gp A1 12-10 to 12-12, A1-SP and H 12-12 to 12-13. The interleaving claim of the design holds for A1, TA, A1-S and X0 only. Per-pass H/A1 (DS 0.687 and 0.666) shows no sign of drift, which does not exclude it.
- **VC1** holds (A1 17 tools throughout; TA from 17, never shrinking; A1-S, A1-SP, H constant and equal to the recorded count; K0 469; X0 20, or 21 in scenario 50e1ac9 where 15 core plus 6 needed tools exceed 20, as the rule implies). **VC3** holds (one harness exception: DS H 383cbac_1 pass 1, after the predictor call). **VC4**: A1 pass-to-pass S per chunk DS 0.22, 0.11, **0.48**; gp 0.20, 0.12, 0.03; no flag (threshold 0.54); DS chunk 3 comes from two capped A1 task-passes in pass 1.
- **Arm fidelity (audit):** every arm does what document 22 section 4.2 says; the ground-truth tool list is used only by the oracle arms and for logging; H's predictor examples are training tasks, not dev tasks; TA's information equals A1's.

## 2. Predictions P1 to P4, final scoring [F]
| | Prediction | Score | Detail |
|---|---|---|---|
| P1 | DS TA/A1 1.19 to 1.22 at reference weights, from cache loss | **Not met as declared** (whole bill 0.812, 0.63 to 1.11) | On the 45 tasks never capped in any arm or pass: **1.204 (1.10 to 1.32), inside the prediction**. On the 12 cap-prone tasks 0.447: A1 ran away more often there. Decomposition on uncapped pairs: mechanical 1.16 to 1.22, trajectory 0.95, misfit 1.00. |
| P2 | gp: cached share below 0.05 after an append; A1 at or above 0.9 | First half **not met** (4.2% of 409 events), second **met** (0.939) | gp keeps more of the prefix after an array change than the Stage A rule assumed. |
| P3 | A1 minus A1-S per avoided search at least about one request bill at equal prices; excess behavioural | **Not contradicted; the behavioural excess is not shown** | All pairs: DS 1.56 (-0.62 to 3.93), gp 0.97 (0.21 to 1.82). Pairs where neither arm is capped: DS **0.88 (0.60 to 1.14)**, gp 1.48 (0.62 to 2.19). DS's whole-sample point comes from the tail; on typical tasks one avoided search saves about the search request itself. |
| P4 | A1 cached share at least 0.9 on both models | **Met** (0.904, 0.939) | DS's margin depends on the capped tasks (uncapped A1 0.838). |

## 3. The bill: tail, stratification and sensitivity [F]
**The tail.** Task-passes that reach the 50-step cap (or a context refusal) are failures in every case. DS: rare and very expensive (mean 0.33M to 1.38M reference tokens per capped task-pass, against a task-pass median of about 50k); A1 9 of 114 carrying 43% of its bill; they fall on **12 tasks in 6 scenarios** (13 if H's one harness exception is counted, as the audit did; this note keeps exceptions apart from caps), and scenario 37a8675 alone is 22% of A1's bill. gp: frequent (19 to 22% per arm), cheap (about 0.1M), on the same tasks in every arm.

**Two-part bill (recommended by the audit; reported here beside the pre-declared ratio of sums):**
| Arm | DS cap rate | DS mean bill, uncapped task-passes | gp cap rate | gp mean bill, uncapped |
|---|---|---|---|---|
| A1 | 7.9% | 73.2k | 19.3% | 50.1k |
| TA | 1.8% | 85.2k | 20.2% | 55.7k |
| A1-S | 5.3% | 57.0k | 19.3% | 40.1k |
| A1-SP | 5.3% | 60.5k | 21.1% | 39.9k |
| X0 | 2.6% | 58.5k | 21.9% | 41.0k |
| K0 (pass 1) | 1.8% | 113.9k | 19.3% | 122.2k |
| H | 3.5% (plus 1 harness exception) | 68.9k | 21.9% | 43.6k |

**Bill ratio against the comparator, by view** (task-level stratification: "never-capped" = the tasks no arm capped in either pass, symmetric across arms, DS 45 tasks / gp 35; "cap-prone" = the rest; cold-first = the first request of every task fully fresh; for H, "cold start" makes both its predictor call and its first agent request fresh):
| Contrast | Whole bill, r=0.08 (pre-declared) | Never-capped tasks, r = 0.025 / 0.08 / 1.0 | Cap-prone tasks, r=0.08 | Cold-first (H: cold start) | Scenario jackknife (min to max) |
|---|---|---|---|---|---|
| DS TA/A1 | 0.812 (0.63 to 1.11) | 1.26 / **1.20 (1.10 to 1.32)** / **0.87 (0.80 to 0.93)** | 0.45 | 0.81 | 0.77 to 0.92 |
| gp TA/A1 | 1.171 (1.00 to 1.36) | 1.38 / **1.23 (1.05 to 1.49)** / **0.82 (0.67 to 0.97)** | 1.12 | 1.17 | 1.13 to 1.23 |
| DS A1-S/A1 | 0.735 (0.43 to 1.13) | 0.86 / **0.85 (0.76 to 0.93)** / 0.77 | 0.63 | 0.73 | 0.65 to 0.93 |
| gp A1-S/A1 | 0.853 (0.74 to 0.96) | 0.76 / **0.74 (0.62 to 0.87)** / 0.67 | 0.95 | 0.84 | 0.82 to 0.87 |
| DS A1-SP/A1-S | 1.093 (0.76 to 1.53) | 1.08 / **1.08 (1.02 to 1.14)** / 1.07 | 1.11 | 1.11 | 0.94 to 1.26 |
| gp A1-SP/A1-S | 1.073 (0.94 to 1.22) | 1.04 / 1.04 (0.93 to 1.15) / 1.07 | 1.09 | 1.07 | 1.02 to 1.11 |
| DS X0/A1 | 0.785 (0.35 to 1.36) | 0.82 / **0.80 (0.70 to 0.88)** / 0.65 | 0.78 | 0.77 | 0.52 to 0.99 |
| gp X0/A1 | 0.893 (0.78 to 0.99) | 0.81 / **0.77 (0.66 to 0.87)** / 0.66 | 0.99 | 0.88 | 0.86 to 0.92 |
| DS K0/A1 | 1.040 (0.65 to 1.88) | 1.32 / **1.69 (1.48 to 2.10)** / 3.74 | 0.57 | **1.51** | 0.87 to 1.19 |
| gp K0/A1 | 2.377 (2.04 to 2.73) | 1.50 / **1.98 (1.71 to 2.31)** / 3.39 | 2.71 | **2.73** | 2.29 to 2.42 |
| DS H/A1 | **0.677 (0.46 to 0.99)** | 1.00 / **0.97 (0.88 to 1.06)** / 0.82 | **0.41 (0.18 to 0.85)** | **0.73** (cold start) | 0.63 to 0.82 |
| gp H/A1 | 0.950 (0.83 to 1.06) | 0.87 / **0.85 (0.73 to 1.00)** / 0.80 | 1.03 | **1.04** (cold start) | 0.92 to 0.98 |

Also computed (closure files): winsorised whole-bill ratios at the pooled 90th, 95th and 98th percentiles (DS TA/A1 1.04, 1.00, 0.88; DS H/A1 0.90, 0.87, 0.76); an output-weight sweep (DS whole TA/A1 1.00, 0.91, 0.81, 0.72 at output weights 1, 2, 4, 8, because 57% of DS A1's bill is output); median per-task ratios (as before: TA/A1 1.16 and 1.20, A1-S/A1 0.84 and 0.84, H/A1 0.94 and 0.88).

## 4. Accuracy [F]
- **DS: every accuracy difference between arms equals the difference in capped task-passes.** Success among uncapped task-passes: A1 96/105, TA 103/112, A1-S 101/108, A1-SP 101/108, X0 105/111, H 103/109 (92 to 95% throughout). The accuracy question on DS is a runaway question.
- **gp: TA's deficit is consistent and not a cap effect.** Uncapped success TA 37/91 against A1 48/92; net -5 and -6 tasks in the two passes; discordant task-passes 3 (TA only) against 14 (A1 only), exact p about 0.013 ignoring clustering; interval of the difference -0.18 to -0.01. It does not pass the programme's flip rule (A1's F is 12), which is a statement about the rule, not evidence of equality. No other gp difference is consistent across passes.
- No accuracy margin exists; nothing here is a non-inferiority statement.

## 5. Earlier studies' reading rules, applied post hoc [F]
Rule (D5, A0): a bill ratio is called different from 1 only if its interval excludes 1 and its distance from 1 exceeds the larger pass-to-pass S of the two arms; an accuracy difference only if the net task change per pass exceeds the larger flip count. On the whole bill: gp A1-S/A1, K0/A1, K0/X0 resolved; **DS H/A1 formally passes but is not robust** (the bootstrap upper bound moves between 0.99 and 1.003 with the random seed; dropping scenario 37a8675 gives 0.815; cold start 0.73, 0.49 to 1.03; never-capped tasks 0.97, 0.88 to 1.06); it is recorded as **not resolved**. No accuracy difference passes the flip rule.

## 6. The selector check [F, I]
- **Its menu was not deployable**: three of its six arms (A1-S, A1-SP, X0) need the ground-truth tool list. Re-run with {A1, TA, H}: no selector beats the fixed best arm on either model (DS H 51.5 successes, 4.59M tokens; gp H and A1 tie at 24.0 successes, H 3.32M). The leave-one-scenario-out "single best arm" benchmark is biased down when two arms tie in-sample (gp: the arm better on the training folds is worse on the held-out one, so the LOSO single arm scores 19.0); the fixed best arm is the right benchmark. On gp the selector picks H 13 times and A1 6 times (the earlier text "picks TA in some folds" was wrong for gp).
- **In-sample oracle headroom is pass noise**: choosing per task from pass 1 and scoring on pass 2 does no better than the single best arm (DS 49, 6.50M against 51, 5.53M; gp 25, 3.36M against 24, 3.35M), and pass 2's own in-sample oracle is as large as pass 1's.
- **Stable per-task heterogeneity**: on DS, the apparent stable component for the information arms (all tasks: A1-S/A1 SD 0.39) **vanishes on never-capped tasks** (0.00 for A1-S/A1 and H/A1; 0.16 for X0/A1; 0.14 for TA/A1, rho 0.17): it was the tail. On gp it is real for information (never-capped A1-S/A1 SD 0.39, pass-to-pass rho 0.50; H/A1 0.29, rho 0.42; X0/A1 0.21) and not detectable for TA/A1 (rho 0.03). "Absent" means not detectable at 57 tasks and two passes.

## 7. Independent audit and its resolution
A fresh-context agent that did not run Stage C audited the results note, this note (in draft), the code and the run folders, offline, with its own loader and statistics (report summarised here; scratch code under the session scratchpad, not kept). **It reproduced every headline number** (counts, successes, caps, cached shares, bills, ratios, conditional and median views, VC4, P1 to P3, Spearman and variance values; intervals within 0.00 to 0.03 from seed differences) **and found no code bug**. Its findings, and what was done:
| Id | Severity | Finding | Resolution |
|---|---|---|---|
| F1 | consequential | DS H/A1 fragile: seed-dependent upper bound at 1, jackknife, cold start includes 1, typical-task views include 1; the whole saving sits in the capped part | **Accepted.** Verified (section 3, 5); "H saves 6 to 12%" and "resolved" withdrawn. |
| F2 | consequential | TA/A1 sign depends on r: TA cheaper at equal prices (shorter trajectories), A1 cheaper at low r; break-even r about 0.3 to 0.4 | **Accepted.** Verified: never-capped DS 1.20 at 0.08, 0.87 at 1.0; gp 1.23 and 0.82; the layout claim is now a function of r (section 3, 9). |
| F3 | consequential | the pre-declared cold-first bound was not shown; it moves K0 and H | **Accepted.** Shown for every contrast (DS K0/A1 1.51; gp K0/A1 2.73; gp H/A1 1.04 at cold start). |
| F4 | consequential | the DS tail is concentrated in scenarios | **Accepted.** Jackknife ranges reported. |
| F5 | consequential (estimand) | "neither capped" conditions on a post-treatment outcome; use a task-level, arm-symmetric stratification and a two-part report | **Accepted.** Never-capped versus cap-prone strata and the two-part table replace the earlier conditional view. |
| F6 | consequential | DS accuracy differences equal cap differences; gp TA deficit consistent | **Accepted.** Section 4. |
| F7 | minor to consequential | offline-evaluation validation partly circular; 108 versus 99 | **Accepted.** 195 independent; 99 in 8 folders; file-structure check added (section 1). |
| F8 | minor | LOSO single-arm benchmark biased by ties; gp picks misreported | **Accepted.** Section 6. |
| F9 | minor | DS "stable information heterogeneity" is tail-driven | **Accepted.** Verified on never-capped tasks (section 6). |
| F10 | minor | P3's DS point is the tail | **Accepted.** Conditional line added (section 2). |
| F11 | minor | padding is +5 definitions and unresolved | **Partly accepted.** On never-capped tasks DS 1.08 (1.02 to 1.14) excludes 1, gp 1.04 does not; stated as "+5 definitions, about +4 to 8%, resolved on DS typical tasks only". |
| F12 | minor | H's harness exception counted with its caps; X0's context refusal with step caps | **Accepted.** Separated in the two-part table. |
| F13 | note | harness versions and non-contemporaneous tier-2 arms | **Accepted.** Verified the diffs are limiter and logging only (section 1). |
| F14 | note | output weight fixed at 4 | **Accepted.** Sweep reported (section 3). |
| F15 | note | VC2 not reconciled to provider cost | **Accepted.** Stated (section 1). |
No discrepancy remains open between the lead and the auditor. What the auditor could not check: the ledger reconciliation (it spot-checked), the predictor recall and pad sizes, the earlier studies' S values, the limiter and gate code, route-side changes over the days of the run, provider-side billing.

## 8. Changes to the results note (it is amended by this note, not rewritten)
| Results note | Now |
|---|---|
| Attempts 8,870 and 20,156 | 8,938 and 20,180 ledger attempts incl. probes; trace rows as before |
| Offline evaluation: 108 task-passes in 9 folders, validated on 12 | 99 in 8; 195 independent validations plus a file-structure check |
| P1 "outweighed by shorter trajectories" | the tail; on never-capped tasks P1's interval holds (1.20); at equal prices TA's shorter trajectories make it cheaper |
| P3 not scored | scored (section 2) |
| P4 met | met; DS margin rests on capped tasks |
| DS "every modified arm cheaper than A1, H 0.68 resolved" | whole-bill statement only, driven by 12 cap-prone tasks; on never-capped tasks TA is dearer at r = 0.08, H not resolved, A1-S and X0 cheaper |
| "Models disagree on TA and H" | at r = 0.08 they agree in direction on typical tasks; the disagreement is the DS tail; gp's TA accuracy deficit is a genuine model difference |
| "Deployable one-feature selector" | its menu was oracle-informed; deployable re-run in section 6 |
| VC4 not computed; VC1, VC2 not re-audited | done (section 1) |
| 19 to 22% capped or refused per gp arm | unchanged; the DS H count of 5 includes one harness exception (4 caps) |

## 9. What Stage C establishes (exploratory; both models; reference prices unless stated) [I]
1. **Declaring the tools a task needs lowers the bill** (oracle information): never-capped tasks DS 0.85, gp 0.74, robust to price, cold start and scenario. It is a ceiling for any predictor, not a deployable gain.
2. **The layout choice depends on the price of cached input:** array append (TA) is dearer than message append (A1) by about 20 to 23% at r = 0.08 on typical tasks and cheaper by 13 to 18% at equal prices; break-even near r = 0.3 to 0.4. On gp, TA also lost accuracy in both passes.
3. **The full catalogue (469) does not pay here:** typical tasks 1.3 to 3.7 times A1 over the price sweep (DS) and 1.5 to 3.4 (gp); DS's whole-bill 1.04 reflects A1's tail.
4. **Over-declaring a few definitions is cheap but not free:** +5 definitions cost about 4 to 8%.
5. **The deployable hybrid H has no robust typical-task saving on DS** (0.97, 0.88 to 1.06) and a borderline one on gp (0.85, 0.73 to 1.00) that disappears at a cold start (1.04). Its whole-bill advantage on DS sits on the cap-prone tasks (0.41).
6. **On DS, runaway tasks decide the average bill and the accuracy differences.** On the 12 cap-prone tasks A1 ran away more than TA and H (and succeeded less: 14 of 24 against 20); with 2 to 9 events per arm, in 6 scenarios, whether a mechanism changes runaway risk is not shown [U].
7. **Per-task selection** has no stable target between layouts on either model; the stable heterogeneity is in the value of information, on gp only.

## 10. Unmet evidence requirements and limits (reported separately) [U]
No accuracy margin; K0 one pass; one route per model; 57 dev tasks seen by the arm designers; 19 scenario clusters (intervals unreliable at this size); runaway incidence per arm not estimable; the 50-step cap sets the bill of every runaway, so whole-bill ratios depend on it; tier-2 arms and K0 not contemporaneous with A1; per-task heterogeneity from two passes only; gp's 19 to 22% capped share limits its accuracy contrasts; the offline-evaluated population is validated indirectly.
