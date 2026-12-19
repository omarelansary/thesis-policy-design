---
type: "analysis-report"
workstream: "WS6 heterogeneity and cross-model picture"
status: "post hoc, exploratory; not frozen; nothing here is approved, validated or final"
date: "2026-12-19"
data: "inputs/rq/ws6/data/taskpasses.jsonl (3,091 rows); no model or API request; standard library only"
---
# WS6 heterogeneity: where the policy helps or hurts, and whether that is a property of tasks, of models, or of both

All analyses are post hoc and exploratory (stated once). Bill ratio = ratio of sums over matched task-passes (numerator `pol`, denominator `a1` unless stated); accuracy difference is paired (pol minus a1). Intervals are scenario-clustered percentile bootstrap (B = 2000, seed 20261213). The overall estimates reproduce the frozen ones (DeepSeek 0.919 [0.868, 0.975], gpt-oss 0.904 [0.817, 1.007], GLM 0.709 [0.634, 0.792]; the frozen upper limit for gpt-oss is 1.006, a percentile-index difference). Labels: [O] measured, [I] interpreted, [S] speculation. "Oracle" = uses outcomes of the arms or ground-truth task metadata; "deployable" = could be known before the task runs.

## 1. Key findings

1. **No task attribute reliably modifies the effect; the heterogeneity we can see is mostly noise-sized.** [O] 112 omnibus interaction tests (4 contrasts x 14 dimensions x bill and accuracy; 170 subgroup cells). 11 have permutation p < 0.05 (5.6 expected under a global null); none survives Benjamini-Hochberg (smallest q = 0.21). Means: the dependence of saving on difficulty, number of apps, a given app, and variant cannot be separated from chance.
2. **The one coherent signal: savings shrink as the reference solution gets longer.** [O] GLM bill ratio by code-lines tercile 0.55 [0.46, 0.65] / 0.66 [0.56, 0.78] / 0.87 [0.72, 1.04] (p = 0.002, q = 0.21). Pooled over the three models (inverse variance, covariates independent of the arm outcomes), the coefficient of the log bill ratio on log(number of reference API calls) is +0.071 per SD (SE 0.023, z = 3.1; per model +0.031, +0.090, +0.111). Means: the policy saves a little less where the task is more complex. Small, consistent in sign, not an interaction that would survive the multiplicity audit alone [I].
3. **The policy effect is mainly a property of the run, not of the scenario.** [O] The 3 variants of a scenario share 77% of the variance of the a1 log bill (DeepSeek ICC 0.77 [0.69, 0.85]) but only 16% of the variance of the per-task log bill ratio on DeepSeek (ICC 0.16 [0.07, 0.25]), 13% on gpt-oss (0.13 [0.03, 0.23]) and 35% on GLM (0.35 [0.24, 0.45]). For success difference: 0.05 [0.00, 0.19], 0.23 [0.11, 0.35], 0.27 [0.15, 0.37]. Means: which tasks the policy makes cheaper is mostly unstable inside a scenario.
4. **The effect does not transfer across models at task level.** [O] Correlation of scenario-level log bill ratios (139 scenarios): DeepSeek~gpt-oss 0.01 [-0.15, 0.17]; DeepSeek~GLM 0.04 [-0.16, 0.24]; gpt-oss~GLM 0.29 [0.10, 0.46] (0.66 [0.23, >1] after correcting for the reliability of scenario means). The number of scenarios cheaper on all three models is 53 of 139, chance expectation 48; dearer on all three, 5 (expected 3). a1 cap events also overlap across models at chance (DeepSeek~gpt-oss 3 observed vs 4.8 expected; DeepSeek~GLM 21 vs 21.6; gpt-oss~GLM 34 vs 30.0). Means: a task that is hard for the policy or for a1 on one model says almost nothing about another; only gpt-oss and GLM share some scenario signal.
5. **The net effect is three terms with different signs: a clean saving, a rescue, and an overrun loss.** [O] (i) Both arms completed: DeepSeek 0.903 [0.858, 0.951] (n = 360; accuracy +0.033 [+0.006, +0.065]), gpt-oss 0.879 [0.809, 0.958] (343; +0.061 [-0.009, +0.133]), GLM 0.769 [0.694, 0.848] (172; +0.035 [-0.018, +0.088]). (ii) a1 capped and pol completed (rescue): 0.552 [0.372, 0.702] (16; +0.750 [+0.533, +0.933]), 0.515 [0.413, 0.624] (45; +0.311 [+0.178, +0.465]), 0.597 [0.517, 0.692] (226; +0.788 [+0.711, +0.858]). (iii) a1 completed and pol capped or stopped (overrun): 1.533 [1.197, 2.251] (16; -0.750 [-1.000, -0.467]), 2.684 [1.863, 3.845] (21; -0.143 [-0.316, 0.000]), 2.447 [1.229, 5.298] (9; -0.778 [-1.000, -0.444]). Means: the exposure module saves roughly 10 to 23% where nothing goes wrong; the rescue term is large only where a1 often fails to finish (a1 cap rate 9%, 13%, 57%); the overrun term is the main source of loss and of success loss. Cap-proneness is a persistent task-by-model property (DeepSeek: H caps on 42% of a1-capped tasks versus 1.3% of the others; ICC of a1-capped across variants 0.22, 0.25, 0.28), so the rescue is not only regression to the mean (threat T1).
6. **Decomposition of the net saving (share of the a1 bill).** [O] DeepSeek 8.1% = loop traffic saving 13.7% minus a predictor-call cost of 5.7%; gpt-oss 9.6% = 16.1% minus 6.5%; GLM 29.1% = 32.6% minus 3.5%. By outcome class (shares of the whole a1 bill): DeepSeek, 360 tasks both completed +7.0%, a1-capped then pol-finished +4.0%, a1-capped then policy stop +0.4%, a1-completed then policy stop -3.3%; gpt-oss, completed both +8.4%, a1-capped then pol-finished +10.6%, a1-completed then pol-capped -8.8%; GLM, a1-capped then pol-finished +25.6%, completed both +7.3%, a1-completed then pol-capped -3.1%. Means: a clean saving of 7 to 8% of the whole a1 bill, a rescue term that scales with a1's cap rate, and a loss term of 3 to 9% from policy runs that overrun where a1 finished. The predictor call is inside the policy bill (checked for 1,246 policy task-passes: the stored bill equals the sum over all successful requests).
7. **The "hurt" tail is at the size of same-configuration noise and is not predictable from the task.** [O] Tasks with paired ratio > 1.5: DeepSeek 43 of 411 (10.5%), gpt-oss 69 of 417 (16.5%), GLM 38 of 417 (9.1%); cheaper by more than 1.5x: 73 (17.8%), 141 (33.8%), 200 (48.0%). The same-configuration DeepSeek pair (pol vs H, control not firing) has 9.6% above 1.5 and 13.6% below 1/1.5. Scenario-grouped cross-validated AUC for "ratio > 1.5" from deployable task covariates (difficulty, apps, log API calls, log lines, instruction length): 0.51 (DeepSeek), 0.47 (gpt-oss), 0.48 (GLM). Means: no predictable class of dearer tasks exists in these covariates; per-task ratios are heavily draw-dependent.
8. **One class of harm is real and shared across models: the policy run overruns where a1 finished.** [O] DeepSeek: 16 tasks where a1 completed and the policy stopped (cost +3.3% of the a1 bill; net 12 successes lost); gpt-oss: 21 tasks, a1 completed, pol hit the cap (+8.8%); GLM: 9 tasks (+3.1%). Among DeepSeek success losses (19), 12 are policy stops (63%). On the 35 policy-stopped tasks the ratio is 1.150 [0.993, 1.321] and accuracy -0.343 [-0.525, -0.176]. Means: what the control stops is mostly not a runaway; of 35 stops, 19 were a1-capped (saving 0.4%) and 16 were a1-completed (cost 3.3%).
9. **Cross-model summary (DerSimonian-Laird; not pooling of the primary analysis; the same 417 tasks appear in every model).** [O] All three: random-effects bill ratio 0.842 [0.725, 0.979], tau^2 = 0.0155 on the log scale, I^2 = 88%; accuracy difference +0.176 [-0.048, +0.401], tau^2 = 0.0385, I^2 = 98%. The two design models only: 0.916 [0.870, 0.964], tau^2 = 0, I^2 = 0%; accuracy +0.046 [+0.001, +0.090], tau^2 = 0.0005, I^2 = 40% (k = 2: the tau^2 estimates are not informative). Means: DeepSeek and gpt-oss agree on a ~8% saving with a small accuracy gain; GLM differs in kind, so the three do not have a common effect (the t-based prediction interval for a new model, 0.13 to 5.4, is uninformative).
10. **Joint outcome per task.** [O] (a) pol cheaper and not worse / (b) cheaper and better / (c) dearer and worse: DeepSeek 56.7% [51.2, 62.3] / 6.3% [3.7, 8.8] / 2.9% [1.2, 4.8]; gpt-oss 58.8% [53.5, 64.0] / 13.7% [9.8, 17.7] / 5.0% [2.9, 7.4]; GLM 77.2% [71.9, 82.5] / 40.0% [34.3, 46.0] / 2.6% [1.0, 4.6]. Reference (DeepSeek pol vs H, same exposure): 49.4% [44.3, 54.9], 4.9%, 4.4%. Means: the probability that a random task benefits on both is 6%, 14% and 40%; for DeepSeek most of the "cheaper and not worse" share (57%) is the coin-flip share that a same-configuration comparison also gives (49%).
11. **Place_order is a behaviour switch on DeepSeek, not a confound that explains the saving away.** [O] DeepSeek tasks with place_order attempted in either arm (92; a1 never attempts it): ratio 0.822 [0.742, 0.910] versus 0.944 [0.882, 1.012] elsewhere; difference in log ratio -0.138 [-0.263, -0.013]. gpt-oss: 0.887 [0.782, 0.998] versus 0.914 [0.792, 1.062]; accuracy difference on place_order tasks 0.000 [-0.109, +0.101], elsewhere +0.111 [+0.038, +0.185] (difference -0.111 [-0.238, +0.023]). GLM no difference (+0.088 [-0.113, +0.279] in log ratio). Means: the DeepSeek saving is larger on the tasks where the policy induces ordering behaviour and is not resolved on the rest (0.944 [0.882, 1.012]); the cause of the induced behaviour is not isolated.
12. **Few-task drivers and the network switch do not drive the headline.** [O] Dropping the 10 largest savers and the 10 largest losers together: DeepSeek 0.923 [0.890, 0.959], gpt-oss 0.872 [0.811, 0.934], GLM 0.677 [0.621, 0.737]. Dropping only savers (asymmetric) moves DeepSeek to 0.969 [0.922, 1.022] at 10 tasks and 0.998 at 20; dropping only losers moves it to 0.877. Network switch: DeepSeek before 0.952 [0.879, 1.034], after 0.877 [0.809, 0.954] (difference in log ratio +0.082 [-0.031, +0.198]); gpt-oss 0.905 vs 0.901 (difference +0.004 [-0.179, +0.211]).

## 2. Method

Scripts (run from `inputs/rq/ws6/heterogeneity/`, `python3 -I <script>`; each writes one JSON next to it; offline; run time in brackets):
- `common.py`: loading, pairing by (model, arm, task), scenario-cluster bootstrap on per-scenario sufficient statistics, CR1 cluster-robust OLS, correlations. The pol/a1, nocon/a1 and pol/nocon pairs reproduce the frozen matched counts (411, 414, 411 DeepSeek; 417 gpt-oss, GLM).
- `s1_subgroups.py` -> `subgroups.json` (about 6 min): 5 contrasts x 14 dimensions: difficulty, number of apps, API-call tercile (cuts 20, 33), code-line tercile (cuts 45, 67), variant, and in/out for 9 apps. App membership is the union of the apps called in the a1 runs of the three models (supervisor, tools and api_docs excluded; no required-app field exists in the AppWorld ground truth in the run folders). `phone` is called in 76% of tasks as supervisor look-up, so it is a weak indicator. Interaction statistic: n-weighted between-group variance of the group log ratio of sums (or of the accuracy difference). Permutation: 2000 permutations; scenario-level label vectors are permuted across scenarios (variant labels are permuted within scenario). BH over all 140 tests for the 5 contrasts (112 for the four contrasts discussed).
- `s2_scenario.py`, `s2_scenario_icc.py` -> `scenario.json`: ICC(1) (unbalanced one-way, bootstrap over scenarios), cross-model scenario correlations, heaviness predictors, noise benchmark.
- `s3_predictors.py` -> `predictors.json`: cluster-robust OLS (CR1, scenario clusters), z-scored covariates. M1 adds own-a1 terms (oracle), M2 uses other models' a1 log bill and instruction length (no own-arm outcome), M3 = M1 weighted by a1 bill.
- `s4_hurt.py` -> `hurt.json`: flags, profiles, predictability (ridge logistic, 5-fold scenario-grouped CV, 5 repeats), persistence of flags with scenario-permutation p.
- `s5_meta_joint_robust.py` -> `meta_joint_robust.json` (about 2 min): DL meta-analysis (SE = bootstrap SD), joint tables, robustness, decomposition.
- `s6_mechanism.py` -> `mechanism.json`: cap persistence, reliability-corrected correlation, predictor tax by quartile.
- `s7_regression_to_mean.py` -> `rtm.json`: heaviness quartiles by four definitions.
- `s8_summary_numbers.py` -> `summary_numbers.json`: multiplicity audit, pooled coefficients. `s9_trim_placeorder.py` -> `trim_placeorder.json`: symmetric trimming and place_order interaction. `s10_strata.py` -> `strata.json`: both-completed, rescue and overrun strata, and the check that the predictor call is inside the policy bill.

## 3. Results in detail

### 3.1 Subgroups (bill ratio [95%]; accuracy difference in the text; n tasks in brackets)

| Model | Dimension | Group 1 | Group 2 | Group 3 | Omnibus p (q) |
|---|---|---|---|---|---|
| DeepSeek | difficulty 1/2/3 | 0.88 [0.73, 1.08] (72) | 0.91 [0.82, 1.00] (149) | 0.93 [0.87, 1.00] (190) | 0.76 (0.98) |
| gpt-oss | difficulty | 0.89 [0.68, 1.19] (72) | 1.00 [0.83, 1.21] (150) | 0.84 [0.76, 0.94] (195) | 0.37 (0.80) |
| GLM | difficulty | 0.52 [0.36, 0.71] (72) | 0.65 [0.56, 0.77] (150) | 0.79 [0.68, 0.91] (195) | 0.016 (0.26) |
| DeepSeek | API calls tercile | 0.95 [0.80, 1.13] | 0.88 [0.80, 0.97] | 0.93 [0.87, 1.00] | 0.55 (0.91) |
| gpt-oss | API calls tercile | 0.79 [0.66, 0.92] | 0.90 [0.79, 1.03] | 0.99 [0.82, 1.22] | 0.18 (0.58) |
| GLM | API calls tercile | 0.56 [0.44, 0.73] | 0.69 [0.59, 0.81] | 0.82 [0.70, 0.96] | 0.010 (0.21) |
| DeepSeek | code-line tercile | 0.88 [0.78, 1.00] | 0.92 [0.82, 1.03] | 0.94 [0.87, 1.01] | 0.66 (0.95) |
| gpt-oss | code-line tercile | 0.90 [0.77, 1.04] | 0.89 [0.75, 1.07] | 0.92 [0.78, 1.11] | 0.98 (1.00) |
| GLM | code-line tercile | 0.55 [0.46, 0.65] | 0.66 [0.56, 0.78] | 0.87 [0.72, 1.04] | 0.002 (0.21) |
| DeepSeek | variant 1/2/3 | 0.98 [0.90, 1.07] | 0.87 [0.78, 0.99] | 0.92 [0.85, 0.99] | 0.26 (0.72); accuracy p = 0.025 (0.33) |
| gpt-oss | variant | 0.84 [0.75, 0.93] | 0.99 [0.85, 1.15] | 0.90 [0.74, 1.08] | 0.33 (0.77) |
| GLM | variant | 0.68 [0.60, 0.77] | 0.72 [0.63, 0.85] | 0.73 [0.61, 0.87] | 0.78 (0.98) |
| gpt-oss | number of apps 1/2/3/4+ | 1.09 [0.96, 1.26] | 0.85 [0.69, 1.07] | 0.74 [0.64, 0.85] | 4+: 1.17 [0.86, 1.61]; p = 0.009 (0.21), non-monotone |

Apps, DeepSeek bill ratio in / out: gmail 0.89 / 1.01 (p = 0.026, q = 0.33); file_system 0.86 / 0.98 (p = 0.036, q = 0.39); spotify 0.77 / 0.94 (36 tasks); amazon 0.93 / 0.91. gpt-oss accuracy difference gmail in / out +0.140 [+0.062, +0.220] / -0.033 [-0.128, +0.058] (p = 0.005, q = 0.21). GLM accuracy difference splitwise in (21 tasks) +0.048 [-0.231, +0.318] versus +0.447 [+0.378, +0.518] (p = 0.012, q = 0.22). H vs policy (DeepSeek, control): no dimension with q below 0.40.

Where the 11 p < 0.05 are: DeepSeek pol/a1 3, gpt-oss 2, GLM 5, DeepSeek pol/H 1, over 112 tests. Accuracy differences by difficulty are flat in every model (DeepSeek +0.056, +0.040, +0.011; gpt-oss +0.111, +0.080, +0.062; GLM +0.361, +0.420, +0.456).

### 3.2 Cluster-robust regressions (per-task log bill ratio; coefficients per +1 SD; SE in parentheses)

| Model | Covariate set | difficulty | num_apps | log API calls | log code lines | other / own term |
|---|---|---|---|---|---|---|
| DeepSeek | M2 (deployable-ish) | -0.030 (0.042) | +0.076 (0.031) | +0.031 (0.035) | -0.026 (0.046) | other-models a1 bill +0.043 (0.034); instruction words -0.050 (0.027) |
| gpt-oss | M2 | -0.007 (0.051) | -0.038 (0.057) | +0.090 (0.046) | -0.071 (0.061) | +0.059 (0.049); +0.023 (0.046) |
| GLM | M2 | +0.061 (0.059) | -0.036 (0.055) | +0.111 (0.040) | -0.025 (0.059) | +0.169 (0.046); -0.090 (0.039) |
| DeepSeek | M1 (oracle) | +0.004 (0.039) | +0.054 (0.034) | +0.107 (0.034) | +0.036 (0.046) | own a1 log bill -0.220 (0.036); a1 capped -0.021 (0.033) |
| gpt-oss | M1 | +0.061 (0.046) | -0.120 (0.046) | +0.167 (0.044) | +0.148 (0.055) | -0.491 (0.048); +0.026 (0.031) |
| GLM | M1 | +0.064 (0.052) | -0.039 (0.047) | +0.267 (0.040) | +0.222 (0.057) | -0.463 (0.028); -0.101 (0.030) |

R-squared of the log bill ratio: M1 0.16 / 0.39 / 0.49 (DeepSeek, gpt-oss, GLM), M2 0.03 / 0.03 / 0.12. The M1 fit is dominated by the own-a1 bill term, which is mechanical (section 3.3 and threat T2). Success difference: nothing exceeds 2 SE in M2 except, on GLM, the other-model a1 bill (-0.088 (0.036): tasks heavy for the other models gain less accuracy); in M1 a1 capped predicts a gain (+0.108 (0.027), +0.052 (0.030), +0.356 (0.026)), which is the rescue effect of finding 5. Weighted M3 (approximates the ratio of sums) gives the same signs. Pooled M2 over three models: log API calls +0.071 (0.023); instruction words -0.046 (0.020) (longer instruction, more saving; one of ten pooled coefficients, z = -2.3, uncorrected); all others |z| < 1.4. Which tasks the policy makes cheaper: those with short reference solutions (few API calls), and, on GLM, those that other models find light. Which it makes dearer: those with long reference solutions, and the specific runs that overrun.

### 3.3 Heaviness and regression to the mean (bill ratio by quartile of the heaviness measure)

| Model | Heaviness = own a1 bill (Q1 light ... Q4 heavy) | = own policy bill | = geometric mean of the two | = other models' a1 bill (independent) |
|---|---|---|---|---|
| DeepSeek | 1.30, 1.08, 0.96, 0.83 | 0.72, 0.76, 0.86, 1.03 | 0.95, 0.91, 0.92, 0.92 | 0.81 [0.70, 0.92], 0.89, 0.94, 0.98 [0.90, 1.08] |
| gpt-oss | 1.85, 1.21, 0.89, 0.62 | 0.55, 0.58, 0.74, 1.47 | 0.84, 0.95, 0.69, 1.06 | 0.83 [0.68, 1.04], 0.84, 0.90, 1.00 [0.82, 1.28] |
| GLM | 1.17, 0.88, 0.72, 0.52 | 0.36, 0.41, 0.62, 1.22 | 0.55, 0.49, 0.63, 0.95 | 0.47 [0.39, 0.60], 0.53, 0.76, 0.96 [0.81, 1.13] |
| DeepSeek pol vs H | 1.32, 1.26, 0.96, 0.88 | 0.86, 0.77, 0.95, 1.06 | 1.07, 0.97, 1.00, 0.95 | by a1 bill (independent of both): 1.12 [0.95, 1.34], 0.93, 0.94, 0.98 |

Reading [I]: sorting by one arm's own bill produces a gradient and sorting by the other produces its mirror image, so the pattern "the policy is dearer on light tasks (predictor tax) and much cheaper on heavy tasks" is largely an artefact of noise in the sorting variable. The geometric-mean sort is flat on DeepSeek and not on gpt-oss and GLM (GLM 0.55, 0.49, 0.63, 0.95: the a1 variance on GLM is larger than the policy variance, so the mean-difference plot is itself tilted). The predictor-call cost is real but fixed: mean 8.9k (DeepSeek), 4.5k (gpt-oss), 3.5k (GLM) bill units, i.e. 5.7%, 6.5% and 3.5% of the mean a1 bill; it is 15.7%, 12.8% and 7.2% of the a1 bill in the lightest quartile and 3.3%, 3.5% and 2.3% in the heaviest (quartiles by own a1 bill). With an independent heaviness measure, all three models show the opposite direction (more saving on tasks light for the other models): the main loop saves a larger share on short tasks.

### 3.4 Scenario-level structure

| Quantity | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| ICC of a1 log bill across variants | 0.77 [0.69, 0.85] (A: 0.78 [0.69, 0.85]) | 0.45 [0.32, 0.56] (pol 0.56 [0.46, 0.65]) | 0.52 [0.34, 0.65] (pol 0.76 [0.67, 0.82]) |
| ICC of per-task log bill ratio | 0.16 [0.07, 0.25] | 0.13 [0.03, 0.23] | 0.35 [0.24, 0.45] |
| ICC of success difference | 0.05 [0.00, 0.19] | 0.23 [0.11, 0.35] | 0.27 [0.15, 0.37] |
| Reliability of a 3-variant scenario mean of the log ratio | 0.37 | 0.31 | 0.61 |
| Scenarios with a cheaper pooled bill | 87 of 139 (63%) | 93 (67%) | 115 (83%) |
| Spearman: own a1 log bill vs log ratio (mechanical) | -0.23 [-0.38, -0.07] | -0.27 [-0.43, -0.10] | -0.17 [-0.33, -0.01] |
| Spearman: other models' a1 log bill vs log ratio (independent) | +0.07 [-0.10, +0.24] | +0.16 [-0.01, +0.33] | +0.43 [+0.28, +0.58] |
| Spearman: reference API calls (variant 1) vs log ratio | +0.07 [-0.10, +0.25] | +0.19 [+0.02, +0.35] | +0.28 [+0.12, +0.44] |

DeepSeek pol vs H (same exposure, control rarely fires): ICC of log ratio 0.12 [0.01, 0.22], SD of the per-task log ratio 0.40 on the 376 pairs without a policy stop, versus 0.50 for pol vs a1. a1 heaviness itself is only moderately shared across models (Spearman of scenario a1 log bill 0.37 to 0.43), so "heavy" is partly a model-specific notion.

Cross-model Pearson of scenario log ratios and their reliability ceilings: DeepSeek~gpt-oss 0.01 (ceiling 0.34); DeepSeek~GLM 0.04 (0.47); gpt-oss~GLM 0.29 (0.44). Cross-model accuracy-difference correlations: +0.12 [-0.05, +0.29], -0.13 [-0.28, +0.02], 0.00 [-0.16, +0.16].

### 3.5 Characterising dearer and success-losing tasks (pol vs a1)

| | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| ratio > 1.5 / < 1/1.5 | 43 / 73 | 69 / 141 | 38 / 200 |
| tasks where only a1 / only pol succeeds | 19 / 31 | 45 / 77 | 17 / 195 |
| gross extra / gross saved bill (share of a1 bill) | 11.9% / 20.0% | 21.9% / 31.5% | 11.7% / 40.8% |
| share of a1 bill in tasks where pol is cheaper | 65% | 73% | 83% |
| dearer tasks: pol hit cap/stop (vs other tasks) | 21% (7%) | 26% (3%) | 21% (3%) |
| dearer tasks: pol searches per task (others) | 4.3 (3.1) | 2.5 (0.5) | 2.3 (0.9) |
| dearer tasks: mean a1 bill (others), thousands (mechanical, T2) | 86 (166) | 43 (75) | 81 (102) |
| CV AUC for ratio > 1.5: task covariates / + own a1 terms / other-model a1 only | 0.51 / 0.64 / 0.51 | 0.47 / 0.76 / 0.49 | 0.48 / 0.73 / 0.61 |
| CV AUC for success loss: task covariates / + own a1 terms | 0.48 / 0.63 | 0.60 / 0.62 | 0.53 / 0.82 |

Same-configuration reference (DeepSeek pol vs H): 46 above 1.5, 54 below 1/1.5, success discordance 23 / 28, i.e. 51 of 411 discordant pairs against 50 for pol vs a1. The success flips of the policy against a1 on DeepSeek are as numerous as those between two nearly identical arms. Persistence: the DeepSeek flags of pol/a1 and H/a1 overlap (dearer 22 of 43 and 46, chance 4.8; loses 7, chance 1.1; permutation p = 0.0005), but they share the a1 draw, so this shows that a1's cheap or successful draw is shared, not that a task class exists; across models the overlap is at chance (dearer: DeepSeek~gpt-oss 8 vs 7.2, DeepSeek~GLM 4 vs 3.8, gpt-oss~GLM 10 vs 6.3, p = 0.09).

Largest absolute extra bills (see `hurt.json`): DeepSeek policy stops at step 43 to 46 on tasks a1 finished in 18 to 38 steps (c8f5f44_2: 620k vs 120k; 9871968_1, a wishlist purchase: 411k vs 55k); gpt-oss and GLM: pol reaches the 50-step cap where a1 completes (0de03ad_3 gmail star/unstar on gpt-oss: 583k vs 57k, neither successful; 4ac4a8d_3 on GLM: 805k vs 57k). These are the "overrun" class of finding 8.

### 3.6 Joint outcome (share of matched tasks; bill band x accuracy; pol vs a1)

| Model (n) | cheaper, worse | cheaper, same | cheaper, better | dearer, worse | dearer, same | dearer, better |
|---|---|---|---|---|---|---|
| DeepSeek (411) | 1.7% [0.7, 2.9] | 50.4% [45.1, 55.6] | 6.3% [3.7, 8.8] | 2.9% [1.2, 4.8] | 37.5% [31.9, 43.1] | 1.2% [0.2, 2.4] |
| gpt-oss (417) | 5.8% [3.6, 8.2] | 45.1% [39.8, 50.4] | 13.7% [9.8, 17.7] | 5.0% [2.9, 7.4] | 25.7% [21.1, 30.2] | 4.8% [2.9, 7.2] |
| GLM (417) | 1.4% [0.5, 2.6] | 37.2% [31.9, 42.7] | 40.0% [34.3, 46.0] | 2.6% [1.0, 4.6] | 12.0% [8.2, 16.1] | 6.7% [4.1, 9.8] |
| DeepSeek pol vs H (411) | 1.2% | 44.5% | 4.9% | 4.4% | 43.1% | 1.9% |

"Dearer" includes equal bills. With a 10% tolerance (cheaper = ratio < 0.9, dearer = ratio > 1.1), cheaper and not worse is 47.4% [42.6, 52.1] (DeepSeek), 49.9% [44.6, 55.2] (gpt-oss), 69.1% [63.3, 74.8] (GLM); the noise reference DeepSeek pol vs H is 37.5% [32.3, 43.0]. P(not worse in success, any bill) is 95.4% [92.9, 97.6], 89.2% [85.6, 92.6], 95.9% [93.8, 97.8]. Dearer and better (the policy "pays for accuracy"): 1.2%, 4.8%, 6.7%. Of the net saving, tasks where pol is cheaper contribute +20.0% (DeepSeek), +31.5%, +40.8% of the a1 bill, and tasks where it is dearer cost 11.9%, 21.9%, 11.7%.

### 3.7 Robustness (pol vs a1; ratio [95%]; accuracy difference)

| Variant | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| all | 0.919 [0.868, 0.975]; +0.029 | 0.904 [0.817, 1.007]; +0.077 | 0.709 [0.634, 0.792]; +0.427 |
| excluding place_order (either arm) | 0.944 [0.882, 1.012] (319) | 0.914 [0.792, 1.062] (288) | 0.692 [0.602, 0.802] (304) |
| only place_order | 0.822 [0.742, 0.910] (92) | 0.887 [0.782, 0.998] (129) | 0.756 [0.658, 0.860] (113) |
| before switch (both runs) / after (either) | 0.952 [0.879, 1.034] (237) / 0.877 [0.809, 0.954] (174) | 0.905 [0.807, 1.020] (371) / 0.901 [0.768, 1.033] (46) | not applicable |
| drop 10 largest savers / losers (only) | 0.969 [0.922, 1.022] / 0.877 [0.837, 0.918] | 0.960 [0.862, 1.077] / 0.822 [0.764, 0.889] | 0.744 / 0.646 |
| drop 10 largest of both tails | 0.923 [0.890, 0.959] | 0.872 [0.811, 0.934] | 0.677 [0.621, 0.737] |
| trim 10% of tasks at each end by ratio | 0.940 [0.911, 0.969] | 0.865 [0.823, 0.907] | 0.657 [0.619, 0.694] |
| median of the per-task ratio / share of tasks cheaper | 0.915 / 58.4% | 0.837 / 64.5% | 0.686 / 78.7% |
| both arms completed | 0.903 [0.858, 0.951] (360) | 0.879 [0.809, 0.958] (343) | 0.769 [0.694, 0.848] (172) |
| a1 capped / a1 not capped | 0.797 (35) / 0.953 (376) | 0.597 (53) / 1.005 (364) | 0.625 (236) / 0.874 (181) |

## 4. Threats and checks

- **T1. Conditioning on an a1 outcome (cap) selects bad a1 draws.** The a1-capped stratum is by construction the high-bill draws, so some of its saving is regression to the mean. Checked: H (no control) caps on 42% of a1-capped tasks and 1.3% of the others (DeepSeek); gpt-oss pol caps on 15% versus 5.8%; cap-proneness persists across variants (ICC 0.22 to 0.28). Cap events do not overlap across models. Not resolved: without a repeated a1 pass the rescue size cannot be separated from the draw. Minimal test: a second a1 pass on the 35 + 53 + 236 capped tasks.
- **T2. Own-a1 heaviness is mechanically coupled to the ratio.** log ratio = log pol - log a1, so regressing on log a1 gives a negative slope from a1's noise alone (the mirror sort in section 3.3 and the same-config pair demonstrate it). Everything labelled "own a1 bill" is oracle and mechanical; only the independent measures (other models' a1 bill, reference API calls) are interpretable.
- **T3. Multiplicity.** 170 subgroup cells, 112 omnibus tests; the subgroup intervals in section 3.1 are not corrected. Findings 1 and 2 are stated at the level that survives the audit (none at q < 0.10; the lowest q is 0.21).
- **T4. Permutation test for shared scenarios.** Labels are permuted across scenarios, so the p-values test the association between the label and the effect with the correlation structure inside a scenario preserved; apps are derived from a1 behaviour (a model that loops or flounders calls more apps), so app membership is partly an outcome; the `phone` result (permutation p = 1.000 for accuracy on gpt-oss and GLM) reflects near-identical groups.
- **T5. Non-independence across models.** The same 417 tasks enter all three models; the DL standard errors assume independence. The scenario-effect correlations are about zero (DeepSeek) or modest (gpt-oss~GLM 0.29), so the bias is small but not zero. The k = 2 and k = 3 tau^2 estimates are weak; the meta-analysis is a descriptive summary.
- **T6. Place_order.** a1 on DeepSeek never attempts it, pol does on 92 tasks. The 13% lower log ratio on those tasks is a post hoc subgroup and the behaviour differs between arms; it is not an effect of the task itself. Excluding them leaves 0.944 [0.882, 1.012] (the frozen E7 reading).
- **T7. Network switch (2026-12-18 08:41Z).** DeepSeek after the switch is cheaper (0.877) than before (0.952), difference not resolved (+0.082 [-0.031, +0.198]); gpt-oss shows none. Timing and arm are interleaved (medians of the first request differ by about 22 minutes between arms on DeepSeek and under 2 hours on gpt-oss), so a systematic effect on the ratio would require an arm-by-time interaction; the data do not exclude a small one.
- **T8. Missing cells.** 8 DeepSeek task-passes are missing in the frozen selection; pairs use only matched tasks (411, 414, 411). Subgroup cells with n < 25 (4+ apps; splitwise 18 to 21; spotify 36) carry wide intervals and are not interpreted.
- **T9. Policy-stop tasks are partly by design.** The control is part of `pol` on DeepSeek only; on gpt-oss and GLM the cap at step 50 plays the role. The comparison of overrun costs across models therefore mixes a designed stop (step 44) with an unmanaged cap.

## 5. Implications for the research question

[I] Whether a per-model policy can lower the bill at nearly unchanged accuracy:
- **On these data, yes for the bill, and no evidence of an average accuracy loss; the mechanism has three terms, all model-specific in size.** A clean saving where nothing goes wrong (both arms completed: 0.903, 0.879, 0.769, resolved, accuracy +0.03 to +0.06), minus a predictor cost of 3.5 to 6.5% of the a1 bill, plus a rescue of a1 runs that loop or cap (large only where a1 does so often: GLM 57%, gpt-oss 13%, DeepSeek 9%), minus an overrun loss where the policy run hits the cap or stop and a1 finished (DeepSeek 16 tasks, gpt-oss 21, GLM 9). The accuracy gain of the policy is almost entirely the rescue (DeepSeek +12 of a net +12 successes, GLM +178 of a net +178).
- **No task feature predicts where the policy hurts, and the pattern does not transfer across models** (CV AUC about 0.5 from deployable covariates; scenario effects uncorrelated for DeepSeek; caps overlap at chance). A gate based on task type (difficulty, apps, solution length) cannot be defended by these data. A per-model calibration is necessary, and what can be calibrated at run time is the control signal: the dearer tasks show more search calls (4.3 vs 3.1, 2.5 vs 0.5, 2.3 vs 0.9) and more policy stops or caps (21%, 26%, 21% vs 3 to 7%).
- **The control, as set, is not a clean gain on DeepSeek held-out tasks:** of 35 stops, 16 were a1-completed (cost 3.3% of the bill, 12 successes lost) against 19 a1-capped (0.4% saved, no success change). The pol vs H contrast is unresolved (0.973 [0.918, 1.037]); on the tasks where neither arm stopped it is 0.955 [0.907, 1.003] (371, H completed). An upper bound on what a perfect overrun detector could add: 3.3% (DeepSeek), 8.8% (gpt-oss), 3.1% (GLM) of the a1 bill [S].
- **Per task, the policy is a lottery with a positive tilt more than a deterministic improvement:** only 6%, 14% and 40% of tasks are both cheaper and more successful, and about half of the DeepSeek "cheaper and not worse" share is what a same-configuration rerun would also show.
- **The cross-model summary is one number for DeepSeek and gpt-oss (about 8% cheaper, accuracy +0.05) and not for GLM**; the thesis should present models separately and use the cross-model figure only as a descriptive check.

## 6. Openings left

- **Noise floor.** Without a repeated a1 (and a repeated pol) pass the run-to-run variance at temperature 0 can only be bounded through the pol-vs-H pair, whose configurations differ in the control. A second pass of a1 and pol on the same 139 x 3 tasks (one model, DeepSeek) would settle: the true per-task heterogeneity of the effect (variance components scenario x task x pass), the size of the regression to the mean in the capped stratum, and whether the 35 capped tasks recur.
- **Cap rescue versus mean saving.** A pass of a1 with the same cap and control (`pol_noexp` on all tasks, currently 20 scenarios) would separate the rescue term from the exposure term on DeepSeek, and the forced control on gpt-oss and GLM (20 scenarios) would do so for those models.
- **The overrun class.** The 16 + 21 + 9 tasks where a1 finishes and the policy overruns: a trajectory-level reading of the lm_calls would show whether they are due to an under-exposed tool (searches, no matches), to the place_order demonstrations, or to loops; this decides whether a runtime trigger (search count, error count) can catch them. Not done here (this workstream used the task-pass table only).
- **Required-app labels.** App membership here comes from a1 calls; a ground-truth app list per task would remove the outcome-dependence of the app subgroups.
- **Power.** With 139 scenarios the minimum detectable interaction on the bill ratio is about 0.15 to 0.25 for a group of 100 tasks; the null interaction results exclude only large moderators, not moderate ones.
