# WS6 statistics: strength of the held-out evidence, value of the sample size, generalisation from development

Post hoc, exploratory analysis of the Phase B held-out runs (nothing here is pre-declared and no margin is adopted). Labels: [O] measured, [I] interpreted. Intervals are scenario-clustered (139 scenarios x 3 variants = 417 tasks) unless stated. All numbers are reproducible offline from `ws6/data/taskpasses.jsonl` with the scripts in this folder (standard library only). The frozen point estimates and percentile intervals are reproduced exactly by `check_repro.py`.

Contrast codes: **DS pol/a1**, **DS pol/H** (H = `pol_nocon`), **DS H/a1**, **GP pol/a1** (gpt-oss; policy = H there), **GLM pol/a1**. "Resolved" = the 95% interval lies on one side of 1.

## 1. Key findings

1. **A 50-task study (G = 17 scenarios, 51 tasks) would almost surely have reported "not resolved" on every design-model contrast.** [O] P(interval entirely below 1): DS pol/a1 0.23, GP pol/a1 0.22, DS H/a1 0.14, DS pol/H 0.08; median interval width 0.29, 0.41, 0.26, 0.29. The point estimate would have landed on the wrong side of 1 in 17% (DS pol/a1), 21% (GP), 32% (pol/H) of such studies. Meaning: the effects we are chasing (3 to 10%) are far below what 50 tasks can resolve (minimum detectable saving at 80% power: 21% DeepSeek, 35% gpt-oss), so 50 tasks per cell would not have shown what we see.
2. **Even the full sample is borderline for the effects that are real at their observed size.** [O, I] If the observed ratio were the truth, a same-size replication (139 scenarios) resolves it with probability 0.78 (DS pol/a1), 0.56 (DS H/a1), 0.48 (GP pol/a1), 0.17 (DS pol/H). Scenarios needed for 80% power at the observed effect: **DS pol/a1 140, DS H/a1 257, GP pol/a1 304 (912 tasks), DS pol/H 1,439 (4,317 tasks)**. test_challenge has 139. Meaning: "not resolved" for gpt-oss and for pol/H is mostly a statement about the benchmark's size, not about the policy.
3. **The three variants per scenario are almost as informative as independent tasks.** [O] ICC of the paired quantities is small: log bill ratio 0.12 to 0.16 (DS), 0.13 (GP), 0.35 (GLM); success difference 0.05 to 0.09 (DS), 0.23 (GP), 0.27 (GLM). Design effect 1.0 to 1.7; effective sample 246 to 414 of 411 to 417 tasks. Three variants per scenario carry 1.9 to 3.2 times the information of one (independent tasks: 3). At equal task count (139 tasks), more scenarios beats fewer scenarios x 3 variants by only 0.9 to 1.5 times in information. Meaning: the number of tasks is the sample size, the scenario cluster matters little for the paired contrasts, and the 3-variant design cost nothing.
4. **The gpt-oss "not resolved" (upper limit 1.006) is a knife-edge of the estimator, not a stable finding.** [O] Upper limits of the 95% interval for GP pol/a1: percentile 1.005 (B = 20,000), BCa 1.019, bootstrap-t 1.023, linearised t 1.004, linearised normal 0.998, Bayesian bootstrap 1.007, naive task bootstrap (ignores clusters) 0.994; across 12 seeds at B = 2,000 0.996 to 1.008. Scenario-swap randomisation test: p = 0.051 two-sided (0.025 one-sided). Posterior (Bayesian bootstrap): P(ratio < 1) = 0.967, P(< 0.95) = 0.84, P(< 0.90) = 0.49. Meaning: the evidence is about 97% that the policy is cheaper on gpt-oss, with the size of the saving anywhere from 0% to 18%; "resolved" or "not" depends on the third decimal.
5. **The DS pol/a1 saving is robust to the estimator and survives multiplicity; the gpt-oss one does not.** [O] DS pol/a1 upper limit 0.974 to 0.979 across estimators; randomisation p = 0.006; P(ratio < 1) = 0.997, P(< 0.95) = 0.87, P(< 0.90) = 0.24; Holm-adjusted p over the three primary bill contrasts 0.016 (GP pol/a1 0.116, DS pol/H 0.38); the Bonferroni 98.3% interval is [0.856, 0.989]. Dropping the 5 most favourable scenarios (3.6%) moves the upper limit to 1.007, but dropping the 5 least favourable moves the point by the same amount the other way (0.950 and 0.883 around 0.919): ordinary spread, not a few outliers.
6. **Typical-task development estimates generalised; the whole-bill DeepSeek estimates did not.** [O] DS exposure alone, whole bill: Stage C 0.677 [0.46, 0.99], A0 0.82 [0.69, 1.01] and 0.93 [0.71, 1.19], train pilot 0.906 [0.79, 1.07], held-out **0.947 [0.899, 0.995]**. Typical tasks: Stage C 0.97 [0.88, 1.06], held-out 0.943 [0.892, 0.997]. gpt-oss: Stage C whole 0.950 [0.83, 1.06], typical 0.85 [0.73, 1.00], pilot 0.910 [0.78, 1.04], held-out 0.904 [0.817, 1.006] and typical 0.879 [0.809, 0.958]. GLM: pilot 0.682 [0.42, 1.01], held-out 0.709 [0.634, 0.792]. Only 0.0% of random 19-scenario subsets of the held-out data give a DS exposure ratio as low as 0.677 (2.3% for 0.82). Meaning: the dev DeepSeek whole-bill saving was a tail effect of the development set (A1's capped tasks were 43% of its bill and 721k each; held-out 24% and 418k) and shrank to the typical-task value; the dev winner's-curse reading and a different task population are not separable here.
7. **The development claim that the execution control costs nothing did not hold.** [O] Dev: control saves 14.8% [2.6, 27.1] of the DS bill out of fold with 0 of 660 successes lost. Held-out replay of the same stopping rules (steps, budget, text-only; the error-loop rule cannot be replayed): saves 5.2% [3.4, 7.0] of A1's bill and 4.5% [2.5, 6.7] of H's, and would stop 9 of 49 (A1) and 10 to 11 of 35 to 36 (H) tasks that succeed. Realised: 35 stops, on which H succeeded 16 times and A1 12 times (policy succeeded 0); pol/H = 0.973 [0.917, 1.037]. On cap-prone tasks the control's accuracy difference is -0.275 [-0.512, -0.049] (40 tasks). The small train pilot (n = 30) had predicted pol/H = 0.971, the observed value.
8. **Precision forecasts were wrong in opposite directions.** [O] DS (H as stand-in): predicted 95% half-width of the whole bill at G = 139 +-17.5% (high +-22.4%), observed +-5.3% (0.30 times); accuracy predicted +-0.060, observed +-0.038. gpt-oss: predicted +-8.0%, observed +-11.0% (1.37 times); accuracy predicted +-0.053, observed +-0.062. Meaning: the development tail overstated DeepSeek noise by a factor 3 and understated gpt-oss noise by a third.
9. **The frozen rule had a low chance of saying yes even if every effect were real.** [O, I] With the observed effects as the truth (resampling the 139 scenarios), P(DS pol/a1 resolved and bounded) = 0.79, P(GP pol/a1) = 0.49, P(pol/H) = 0.16, P(forced control on gpt-oss shown dearer or less accurate, 20 scenarios) = 0.38 (lenient reading). **P(rule supports the statement) = 0.19 (0.07 if only (b) counts); 0.37 for (a) on both design models alone.** If the control effect were 5% (pol/H = 0.95) and the others as observed: about 0.14 (0.17 if both pol/a1 ratios were 0.90). Its probability of a false yes is near zero (each leg is a 2.5% one-sided test). Meaning: "not supported at any margin" is almost uninformative about whether the policy works; it mostly says that two of the three legs were underpowered at the effect sizes that occurred.
10. **Under four alternative readings the policy is cheaper than the default on both design models and the control is not shown to add anything.** [O] See section 3.5. Cost per success, DS 0.887 [0.817, 0.965], gpt-oss 0.728 [0.583, 0.903], pol/H 0.958 [0.877, 1.051], GLM 0.322 [0.259, 0.393]. The never-capped stratum (pre-declared) is resolved cheaper on gpt-oss: 0.879 [0.809, 0.958].

## 2. Method (scripts in this folder; run `python3 -I <script>`; outputs are the JSON files of the same name)
- `s_lib.py`: loader and per-scenario sufficient statistics (sum of bills per arm, success difference, matched task counts); the frozen estimators. `check_repro.py` reproduces the frozen table (ratios, B = 2000, seed 20261213 percentile intervals).
- `subsample.py` (`subsample.json`): 500 random scenario subsets per G in {5, 10, 17, 25, 35, 50, 70, 100, 139}, all 3 variants kept, frozen procedure inside each subset (percentile bootstrap, **B = 200** for speed, 2.5/97.5%). Mode **wor** = without replacement (as asked). **wr** = with replacement from the observed 139 (sample treated as the population; valid for any G, extended to 200 and 300). For G close to 139 the wor subsets overlap and understate the spread by about sqrt(1 - G/139); use wr there.
- `variance.py` (`variance.json`): unbalanced one-way ANOVA (scenario groups) of the paired quantities; ICC with a scenario bootstrap; design effect 1 + (m - 1) ICC; actual cluster-robust SEs for 1 and 2 random variants per scenario, 46 scenarios x 3, 17 x 3, 51 x 1.
- `inference.py` (`inference.json`): percentile (B = 20,000), bootstrap-t on the log scale, BCa (scenario jackknife), linearised t (138 df), naive task-level bootstrap, geometric-mean paired ratio, Bayesian bootstrap (Dirichlet(1,...,1) over scenarios, 20,000 draws), scenario arm-swap randomisation test (40,000), cost per success.
- `multiplicity.py` (`multiplicity.json`), `decision.py` (`decision.json`; simulation 2,400 draws, B = 200), `gneed.py` (`gneed.json`; analytic needs, normal approximation on the log ratio with 1/sqrt(G) scaling), `devheld.py`, `strata.py`, `replay.py`, `tail_share.py`, `sensitivity.py`. `train-*.json` are `eval_analyze.py analyze` runs on `inputs/pilot/local/runs-rq-train` (`--passes 1`, prefixes scds-c1, scgp-c1, scgl-c1).

## 3. Results in detail

### 3.1 What a smaller study would have said (`subsample.json`, mode wor, 500 subsets, B_inner = 200)
DS pol/a1 (full sample 0.919, accuracy +0.029):
| G (tasks) | ratio p5 / p50 / p95 | median CI width | P(resolved cheaper) | P(same side of 1) | accuracy p5 / p50 / p95 | P(acc sign matches) | P(acc CI excludes 0) |
|---|---|---|---|---|---|---|---|
| 5 (15) | 0.717 / 0.917 / 1.226 | 0.39 | 0.21 | 0.72 | -0.133 / 0.000 / +0.200 | 0.46 | 0.01 |
| 10 (30) | 0.773 / 0.916 / 1.102 | 0.34 | 0.20 | 0.79 | -0.069 / +0.033 / +0.133 | 0.54 | 0.06 |
| **17 (51)** | 0.805 / 0.919 / 1.051 | 0.29 | 0.23 | 0.83 | -0.060 / +0.020 / +0.100 | 0.65 | 0.07 |
| 25 (75) | 0.825 / 0.920 / 1.021 | 0.24 | 0.29 | 0.91 | -0.040 / +0.027 / +0.093 | 0.72 | 0.09 |
| 35 (105) | 0.845 / 0.922 / 1.000 | 0.21 | 0.27 | 0.95 | -0.019 / +0.029 / +0.078 | 0.77 | 0.10 |
| 50 (150) | 0.861 / 0.919 / 0.981 | 0.17 | 0.39 | 0.98 | -0.007 / +0.034 / +0.073 | 0.85 | 0.14 |
| 70 (210) | 0.876 / 0.920 / 0.968 | 0.15 | 0.50 | 1.00 | 0.000 / +0.029 / +0.058 | 0.93 | 0.13 |
| 100 (300) | 0.890 / 0.918 / 0.943 | 0.13 | 0.76 | 1.00 | +0.010 / +0.030 / +0.047 | 0.99 | 0.15 |

GP pol/a1 (full 0.904, accuracy +0.077):
| G (tasks) | ratio p5 / p50 / p95 | median CI width | P(resolved cheaper) | P(same side) | accuracy p5 / p50 / p95 | P(acc sign matches) | P(acc CI excl. 0) |
|---|---|---|---|---|---|---|---|
| 10 (30) | 0.684 / 0.894 / 1.251 | 0.50 | 0.21 | 0.76 | -0.100 / +0.067 / +0.267 | 0.68 | 0.13 |
| **17 (51)** | 0.735 / 0.891 / 1.146 | 0.41 | 0.22 | 0.79 | -0.059 / +0.078 / +0.216 | 0.79 | 0.14 |
| 35 (105) | 0.785 / 0.899 / 1.050 | 0.31 | 0.24 | 0.86 | -0.010 / +0.076 / +0.162 | 0.91 | 0.22 |
| 50 (150) | 0.809 / 0.907 / 1.004 | 0.27 | 0.26 | 0.94 | +0.013 / +0.080 / +0.147 | 0.97 | 0.29 |
| 100 (300) | 0.855 / 0.903 / 0.954 | 0.23 | 0.30 | 1.00 | +0.040 / +0.077 / +0.107 | 1.00 | 0.55 |

Other contrasts at G = 17 (51 tasks) (full sample): DS H/a1 (0.947): p5-p95 0.832 to 1.068, P(resolved) 0.14, same side 0.78, accuracy sign 0.61. DS pol/H (0.973): 0.836 to 1.114, P(resolved) 0.08, same side 0.68, accuracy sign 0.53 (a coin toss). GLM pol/a1 (0.709): 0.547 to 0.920, P(resolved cheaper) 0.66, same side 0.99, accuracy +0.255 to +0.588, CI excludes 0 in 99%.

Same-size and larger replications, mode wr (observed effect as truth): P(resolved cheaper) at G = 100 / 139 / 200 / 300:
| Contrast | G=100 | 139 | 200 | 300 | Smallest G for P >= 0.80 (wr, interpolated; analytic) |
|---|---|---|---|---|---|
| DS pol/a1 | 0.65 | 0.78 | 0.90 | 0.98 | about 150; analytic 140 |
| DS H/a1 | 0.42 | 0.56 | 0.71 | 0.87 | about 250; analytic 257 |
| GP pol/a1 | 0.40 | 0.48 | 0.61 | 0.77 | about 320; analytic 304 |
| DS pol/H | 0.11 | 0.17 | 0.20 | 0.27 | not reachable: analytic 1,439 |
| GLM pol/a1 | 1.00 | 1.00 | 1.00 | 1.00 | about 28; analytic 30 |
Accuracy (analytic, 95% interval excludes 0 at 80%): GP +0.077 needs G = 188; DS pol/a1 +0.029 needs 419; DS pol/H 2,585; GLM 8. To bound the half-width of the accuracy interval at 0.05 / 0.075 / 0.10: DS needs 70 / 32 / 18 scenarios, gpt-oss 217 / 97 / 55, GLM 258 / 115 / 65 (`gneed.json`). Minimum detectable saving at 80% power, G = 139: DS 8.1% (pol/a1), 7.1% (H/a1), 8.5% (pol/H); gpt-oss 13.8%; GLM 14.6%.
What a 50-task run would most likely have reported (modal label, G = 17): DS pol/a1 "not resolved", point about 0.92 (90% range 0.81 to 1.05), accuracy +0.02 with an interval containing 0 (93%); GP pol/a1 "not resolved", point about 0.89 (0.74 to 1.15), accuracy +0.08 (0.0 to +0.22) with an interval containing 0 in 86%; DS pol/H "not resolved", 0.97 (0.84 to 1.11); GLM "resolved cheaper" (66%) with accuracy clearly better.

### 3.2 Variance structure (`variance.json`)
Paired quantity per task; groups = 139 scenarios; ICC with 95% scenario-bootstrap interval; DE = design effect; n_eff of 411 to 417 tasks.
| Contrast | log bill ratio: ICC [CI], DE, n_eff | success difference: ICC [CI], DE, n_eff | single-arm log bill ICC | single-arm success ICC |
|---|---|---|---|---|
| DS pol/a1 | 0.16 [0.07, 0.25], 1.32, 312 | 0.05 [0.00, 0.18], 1.11, 372 | 0.78 | 0.42 |
| DS pol/H | 0.12 [0.01, 0.23], 1.24, 332 | 0.09 [0.00, 0.21], 1.17, 351 | 0.78 | 0.42 |
| DS H/a1 | 0.12 [0.03, 0.20], 1.24, 334 | 0.09 [0.00, 0.21], 1.18, 352 | 0.80 | 0.50 |
| GP pol/a1 | 0.13 [0.03, 0.22], 1.26, 331 | 0.23 [0.10, 0.34], 1.47, 284 | 0.56 | 0.44 |
| GLM pol/a1 | 0.35 [0.24, 0.46], 1.69, 246 | 0.27 [0.16, 0.38], 1.54, 272 | 0.76 | 0.45 |
[O] A single arm's bill is strongly scenario-clustered (ICC 0.56 to 0.80: scenarios differ in difficulty), but the paired ratio nearly cancels it (ICC 0.12 to 0.16 on DeepSeek and gpt-oss; the linearised residual ICC is 0.0 to 0.18 and its interval includes 0). GLM is the exception (0.35): the policy's effect itself varies by scenario because A1 loops in some scenarios and not in others.
Cluster-robust SE of the log bill ratio / accuracy difference for designs of equal or smaller size (mean over 300 random draws; `variance.json`):
| Design | DS pol/a1 | GP pol/a1 | GLM pol/a1 |
|---|---|---|---|
| 139 scen. x 3 variants (observed) | 0.030 / 0.018 | 0.053 / 0.032 | 0.056 / 0.035 |
| 139 x 2 | 0.035 / 0.022 | 0.062 / 0.036 | 0.063 / 0.039 |
| 139 x 1 | 0.047 / 0.029 | 0.081 / 0.045 | 0.078 / 0.048 |
| 46 x 3 (139 tasks) | 0.051 / 0.031 | 0.087 / 0.055 | 0.095 / 0.060 |
| 17 x 3 (51 tasks) | 0.082 / 0.051 | 0.132 / 0.089 | 0.148 / 0.098 |
| 51 x 1 (51 tasks) | 0.075 / 0.048 | 0.130 / 0.075 | 0.124 / 0.080 |
Information ratio (3 variants against 1, same 139 scenarios; independent tasks would give 3.0): bill 2.45 (DS pol/a1), 2.13 (pol/H), 3.18 (H/a1), 2.34 (GP), 1.92 (GLM); accuracy 2.6, 2.6, 2.5, 2.0, 1.9. 139 x 1 against 46 x 3 at the same 139 tasks: 1.17, 1.26, 0.92, 1.14, 1.49 for the bill. [I] Whether a pass-to-pass noise term exists cannot be separated from a persistent task effect with one pass; development components (WS4) put almost all DeepSeek and gpt-oss variance in the pass term (gpt-oss: pass 0.288, scenario 0.022), which would make a second pass worth about 1.7 times the information.

### 3.3 Alternative inference on the primary contrasts (`inference.json`)
Upper limit of the 95% interval of the bill ratio (lower in brackets):
| Method | DS pol/a1 | DS pol/H | DS H/a1 | GP pol/a1 | GLM pol/a1 |
|---|---|---|---|---|---|
| Percentile, B = 20,000 | 0.976 (0.867) | 1.037 (0.916) | 0.994 (0.898) | 1.005 (0.819) | 0.791 (0.635) |
| Bootstrap-t (log scale) | 0.979 | 1.037 | 0.997 | 1.023 | 0.803 |
| BCa | 0.977 | 1.036 | 0.995 | 1.019 | 0.799 |
| Linearised t, 138 df (log scale) | 0.976 | 1.036 | 0.998 | 1.004 | 0.793 |
| Bayesian bootstrap 95% credible | 0.975 | 1.035 | 0.996 | 1.007 | 0.794 |
| Naive task bootstrap (no clustering) | 0.970 | 1.026 | 0.998 | 0.994 | 0.773 |
| Geometric-mean paired ratio, per task [CI] | 0.921 [0.871, 0.973] | 0.995 [0.949, 1.044] | 0.927 [0.877, 0.978] | 0.873 [0.810, 0.941] | 0.643 [0.590, 0.700] |
| Randomisation test, scenario arm-swap: p two-sided (one-sided) | 0.006 (0.003) | 0.39 (0.19) | 0.038 (0.019) | 0.051 (0.025) | < 0.0001 |
Percentile upper limit over 12 seeds (B = 2000): DS pol/a1 0.973 to 0.978, GP 0.996 to 1.008. Delete-one-scenario ratio range: GP 0.875 to 0.917 (no deletion reaches 1). Share of tasks cheaper under the policy: DS pol/a1 58%, GP 65%, GLM 79%, pol/H 51%.
Accuracy difference, 95% intervals agree to the third decimal across percentile, bootstrap-t, BCa and linearised t (DS pol/a1 [-0.005, 0.065], pol/H [-0.024, 0.049], GP [0.014, 0.139], GLM [0.36, 0.49]).
Bayesian bootstrap (flat prior over scenarios; every probability below is conditional on the sample being representative; values shown as 1.00 mean above 0.999):
| Statement | DS pol/a1 | DS pol/H | DS H/a1 | GP pol/a1 | GLM pol/a1 |
|---|---|---|---|---|---|
| P(ratio < 1) | 0.997 | 0.82 | 0.984 | 0.967 | 1.00 |
| P(ratio < 0.95) | 0.87 | 0.22 | 0.54 | 0.84 | 1.00 |
| P(ratio < 0.90) | 0.24 | 0.01 | 0.03 | 0.49 | 1.00 |
| P(acc diff > 0) | 0.95 | 0.75 | 0.84 | 0.993 | 1.00 |
| P(acc diff > -0.05) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| P(ratio < 1 and acc > -0.05) | 0.997 | 0.82 | 0.984 | 0.967 | 1.00 |
| P(ratio < 0.95 and acc > -0.05) | 0.87 | 0.22 | 0.54 | 0.84 | 1.00 |
Pre-declared secondary strata (frozen method, recomputed in `strata.json`): never-capped tasks DS pol/a1 0.903 [0.858, 0.951] (360 tasks), GP 0.879 [0.809, 0.958] (343), DS H/a1 0.943 [0.892, 0.997], DS pol/H 0.955 [0.907, 1.003]; cap-prone DS pol/H 1.027 [0.843, 1.249] with accuracy -0.275 [-0.512, -0.049] (40 tasks).

### 3.4 Development against held-out
Predicted (pre-freeze) against observed (frozen procedure). Dev values from the cited files (transcribed; those runs are not in this data set); train pilot recomputed (`train-*.json`; 10 scenarios, 30 task-passes, 1 pass).
| Quantity | Pre-freeze estimate [interval], source | Held-out [95%] | Verdict |
|---|---|---|---|
| DS exposure (H/a1), whole bill | 0.677 [0.46, 0.99] Stage C (57 tasks x 2); 0.82 [0.69, 1.01] / 0.93 [0.71, 1.19] A0; 0.906 [0.79, 1.07] train pilot | 0.947 [0.899, 0.995] | shrank toward 1; Stage C outside any 19-scenario subset (p < 0.0001), A0 p = 0.023, pilot held |
| DS exposure, typical tasks | 0.97 [0.88, 1.06] Stage C; 0.956 WS3 grid; 0.92 [0.84, 1.00] WS2 model | 0.943 [0.892, 0.997] | held |
| DS policy / default | 0.879 [0.755, 1.146] train pilot | 0.919 [0.868, 0.975] | held |
| DS control over H (pol/H) | 0.85 (14.8% saving [2.6, 27.1], WS1 out of fold; 0 of 660 successes lost); 0.971 [0.897, 1.112] train pilot | 0.973 [0.917, 1.037] | WS1 reversed; pilot held |
| DS accuracy, H - A1 | +0.061 [-0.018, 0.149] Stage C; +0.061 [+0.009, 0.123] A0 | +0.019 [-0.017, 0.056] | shrank to the interval's lower part |
| gpt-oss policy (= H) / default, whole | 0.950 [0.83, 1.06] Stage C; 0.910 [0.78, 1.04] pilot | 0.904 [0.817, 1.006] | held (slightly larger saving) |
| gpt-oss, typical tasks | 0.85 [0.73, 1.00] Stage C | 0.879 [0.809, 0.958] | held |
| gpt-oss accuracy | 0.000 [-0.114, 0.123] Stage C; 0.000 [-0.10, 0.10] pilot | +0.077 [0.014, 0.139] | better than predicted, inside the dev interval |
| GLM policy / default | 0.682 [0.42, 1.01] pilot | 0.709 [0.634, 0.792] | held |
| GLM accuracy | +0.867 [0.73, 1.00] pilot (A1 success 0.07) | +0.427 [0.357, 0.496] (A1 success 0.355) | shrank to half; A1 loops less on held-out (cap rate 0.57 vs 0.93) |
| Requests per task-pass, policy / default (ok rows) | DS 0.76, gpt-oss 0.95, GLM 0.24 pilot | DS 0.82, gpt-oss 0.77, GLM 0.40 | direction held; gpt-oss saving in requests larger than the pilot |
Precision forecast (WS4, G = 139, one pass, H stand-in) against observed: see finding 8; observed cluster variances of the residual: DS H/a1 0.087 against forecast 0.575; GP 0.321 against 0.121; accuracy DS 0.052 against 0.057 (not inflated by 1.5 as assumed), GP 0.141 against 0.103. The held-out tail is lighter for DeepSeek (A1 capped 9.1% of task-passes, 23.6% of the bill, mean capped bill 418k) than the development set that fixed the forecast (7.9%, 43%, 721k); accuracy of A1 is lower than in dev (DS 0.796 against 0.84; gpt-oss 0.317 against 0.42), consistent with the harder test_challenge population (WS4).
Control replay (`replay.json`): see finding 7. The realised pol-versus-H difference splits into stopped tasks (35; pol/H bill 1.137, 20.5% of H's bill) and the rest (376; 0.930); [I] this split is selection-biased (a task is stopped because the policy run happened to run long), so it does not measure the control's effect; the net effect is 0.973.

### 3.5 The frozen rule, multiplicity, and alternative readings
**Operating characteristics** (`decision.json`; truth = observed effects; 2,400 draws; B = 200; identical at m = 0.05, 0.075, 0.10 because the accuracy lower limits are far above -0.05):
| Leg | P(holds) |
|---|---|
| (a) DS pol/a1 resolved cheaper, accuracy bounded | 0.79 |
| (a) GP pol/a1 resolved cheaper, accuracy bounded | 0.49 |
| both (a) | 0.37 |
| (b) DS pol/H resolved cheaper | 0.16 |
| (c) forced control on gpt-oss (20 scenarios) shown dearer (CI above 1) or less accurate (CI below 0), lenient reading | 0.38 |
| **statement supported** ((a) both and ((b) or (c))) | **0.19** (0.07 with (b) only) |
Analytic P(resolved cheaper) at an assumed true ratio with the observed SE: DS pol/a1 0.80 at 0.92, 0.94 at 0.90; GP 0.35 at 0.92, 0.51 at 0.90, 0.86 at 0.85, 0.99 at 0.80; pol/H 0.14 at 0.973, 0.36 at 0.95, 0.91 at 0.90, 1.0 at 0.85. Joint (a)(a)(b) approximately 0.05 (true 0.919, 0.904, 0.973), 0.17 (0.90, 0.90, 0.95), 0.44 (0.90, 0.90, 0.90); about 0.8 only at (0.85, 0.85, 0.90). [I] The rule can only say yes if the control is a clear additional saving, and the observed additional saving (0.973) is below what the benchmark can resolve (needs G = 1,439).
**Multiplicity.** The primary family is three bill contrasts (DS pol/a1, DS pol/H, GP pol/a1), each with an accuracy interval (six intervals; GLM and the (c) checks are generality or secondary). The rule is an intersection of the (a) legs, so its false-yes rate is bounded by the smallest leg (near 0) and no adjustment is needed to protect it; the multiplicity cost is paid in power. For reporting, the three bill intervals have joint 95% coverage only after widening: Bonferroni 98.3% percentile intervals DS pol/a1 [0.856, 0.989], DS pol/H [0.902, 1.051], GP pol/a1 [0.802, 1.031]. Holm-adjusted two-sided p (z-based, three primary bill contrasts): 0.016, 0.38, 0.116; over eight tests (bill and accuracy of the four contrasts, GLM included): DS pol/a1 bill 0.031, GP accuracy 0.079, GP bill 0.23, DS pol/a1 accuracy 0.32. [O] DS pol/a1 bill survives; the gpt-oss bill and accuracy do not.
**Alternative readings of the same data** (post hoc options for the human; none adopted; no margin chosen). Per model: DS pol/a1, GP pol/a1, DS pol/H (control over H), GLM (generality).
| Reading | What it concludes | Defensible if declared after seeing the data? |
|---|---|---|
| A. Frozen rule | Not supported (a on gpt-oss not resolved, b not resolved, c nothing). | Yes: it is the pre-declared reading. Its weakness is power (finding 9), not validity. |
| B. Posterior statements per model (flat Bayesian bootstrap, threshold stated in advance such as 0.95): P(cheaper) 0.997 DS, 0.967 gpt-oss, 0.82 for the control, 1.00 GLM; P(saving > 5%) 0.87, 0.84, 0.22, 1.00; accuracy loss above 5% excluded in all (> 0.999). | Policy cheaper than the default at about equal accuracy on both design models; control over H not shown. | Defensible as an addition beside the frozen result, with the threshold fixed once and the flat prior disclosed; not as a replacement, since the bootstrap posterior ignores multiplicity and the flat prior ignores development evidence. |
| C. Joint cost-accuracy criterion: P(cheaper and accuracy > -m) equals the cheaper probability here (accuracy is never the binding leg): 0.997, 0.967, 0.82, 1.00; with "cheaper by 5%": 0.87, 0.84, 0.22, 1.00. | Same as B; the one-sided accuracy claim is the weaker leg only if a margin below -0.05 is chosen. | Defensible and natural for a Pareto statement (no margin needed at -0.05 to -0.10); same caveats as B. |
| D. Estimation-first (what the frozen note already reports): saving DS 2.5% to 13.2% [0.868, 0.975], gpt-oss -0.6% to 18.3% [0.817, 1.006], control -3.7% to 8.3% [0.917, 1.037]; accuracy lower limits all above -0.025. | No verdict; the claim the data support is a range. | Most defensible: no threshold, no test, matches the standing principle (estimation only). |
| E. Cost per success (bill / successes, ratio of sums; cluster bootstrap): DS 0.887 [0.817, 0.965], gpt-oss 0.728 [0.583, 0.903], control 0.958 [0.877, 1.051], GLM 0.322 [0.259, 0.393]. | Policy cheaper per solved task on both design models, resolved; control not. | Defensible as a secondary estimand motivated by the accuracy gain (the bill is not the cost of a solved task); weaker if presented as the headline, because it credits accuracy gains as savings and changes the estimand after the fact. |
| F. Typical-task view (pre-declared never-capped stratum; geometric mean per task): DS 0.903 [0.858, 0.951], gpt-oss 0.879 [0.809, 0.958] / 0.873 [0.810, 0.941]; control 0.955 [0.907, 1.003] / 0.995 [0.949, 1.044]. | Policy resolved cheaper on both design models for the typical task; the control adds nothing. | The never-capped stratum is pre-declared, so it is defensible; the geometric mean is post hoc (it was already used in A0 as exploratory) and weights small tasks equally with large ones. |
One-sided intervals or a lower alpha for the gpt-oss leg (one-sided p 0.025 to 0.03) would turn (a) into "resolved", but that choice is made after the result and is not defensible to a reviewer.

## 4. Threats and checks
- **Percentile bootstrap undercovers at small G.** At G = 5 and 10 some subsets are called "resolved dearer" (0.03, 0.01) although the full-sample effect is cheaper, and P(resolved cheaper) does not fall monotonically as G falls; the small-G rows overstate the chance of resolving. The B = 200 inside each subset adds Monte Carlo noise of about 0.01 to the interval limits.
- **wor versus wr.** wor at G = 100 gives P(resolved) 0.76 for DS pol/a1; wr gives 0.65 (the subsets share 72% of the scenarios). Rely on wr for G near or above 139. wr takes the observed effect as the truth; if the observed effect is overstated (winner's curse), the true power is lower.
- **Analytic G scales the observed SE as 1/sqrt(G)** and assumes normality of the log ratio; it agrees with the wr simulation to about 10% (DS pol/a1 140 against about 150; gpt-oss 304 against about 320).
- **Few scenarios drive the effect?** Dropping the 5 / 10 most favourable scenarios gives DS pol/a1 0.950 / 0.971 [upper 1.007 / 1.026] and GP 0.947 / 0.982; dropping the 5 / 10 least favourable gives 0.883 / 0.860 and 0.839 / 0.803; symmetric around the full estimate (`sensitivity.json`).
- **Network switch (2026-12-18 08:41Z).** DS pol/a1 for pairs started before the switch (237 tasks): 0.952 [0.879, 1.034]; pairs with an arm started after (174): 0.877 [0.809, 0.954]; difference 1.4 SE, not significant; pol/H 1.002 against 0.935. For gpt-oss only 46 tasks are late (0.901 [0.768, 1.033]). [I] The late tranche is not exchangeable with the early one (scenario order, reruns), so this is a heterogeneity note, not a correction.
- **place_order and missing cells** were not re-examined here; see the frozen results (E7: DS 0.944 [0.883, 1.016]; gpt-oss 0.914 [0.782, 1.071]). The conclusions of section 3.1 to 3.3 would only weaken if the E7 estimates were taken as primary.
- **Development comparisons mix estimands and tasks.** Stage C and A0 use 57 tasks x 2 passes with H as a stand-in; the train pilot is 10 scenarios of 1 pass; "typical" strata are defined on different arms in each source; the dev precision forecasts were explicitly in-sample.
- **Cost-per-success and geometric-mean readings are post hoc** and move the estimand; they are given only to show what the data say beyond the aggregate bill.
- **The (c) simulation** reads "shown dearer or to lose accuracy" as an interval that excludes no loss/no extra cost; the frozen text does not define it. A stricter reading lowers P(c) and the rule's probability to between 0.07 and 0.19.

## 5. Implications for the research question
[I] Can a per-model policy lower the bill at nearly unchanged accuracy? On this data, yes for the exposure component: on all three models the bill point estimate is 8 to 29% lower, resolved on DeepSeek (0.919 [0.868, 0.975]) and GLM (0.709 [0.634, 0.792]), and on gpt-oss only borderline (0.904 [0.817, 1.006]; posterior P(cheaper) 0.97) with an accuracy difference that excludes 0 on the positive side (+0.077 [0.014, 0.139]); no accuracy lower limit is below -0.025 on DeepSeek and gpt-oss. The part of the policy that is per model, the control choice, is not shown to matter: DS pol/H = 0.973 [0.917, 1.037], and the evidence that the control costs successes on long tasks (finding 7) is stronger than the evidence that it saves money. The design question "does selection according to strengths help" cannot be answered with 139 scenarios: the effect that separates the per-model arm from the fixed H is about 3% and needs about 1,400 scenarios. Why the frozen verdict is negative: leg (a) on gpt-oss is a 0.005 knife-edge, leg (b) targets an effect the benchmark cannot resolve, and leg (c) used 20 scenarios; with the observed effects the rule would have said yes about one time in five.

## 6. Openings left
- **gpt-oss saving (0 to 18%).** Needs about 300 scenarios at one pass. test_challenge has 139, so the cheaper route is replication: if the dev variance split holds (pass noise 0.29 against scenario 0.02), a second and third pass of a1 and pol on gpt-oss (834 task-passes per extra pass) would give about 1.7 and 2.1 times the information (cumulative), enough for 80% power at the observed effect. [U] The held-out variance split is untested; one extra pass on a 30-scenario sample would estimate it.
- **Control effect.** The control fires on about 9% of tasks, so a 139-scenario comparison dilutes it; test it on the tasks where the stop rules fire (or replay them on stored A1 and H runs, which needs per-request error flags to include the error-loop rule) and add a successes-lost column, which is the quantity that failed to generalise.
- **Why the DeepSeek tail shrank.** Whether the lighter held-out tail is a property of the population (fewer loops on unseen Amazon/Gmail tasks) or of the one runaway scenario in dev cannot be separated with these data; the stratified, never-capped estimates are the stable part.
- **Variance of the unmeasured kind.** One pass cannot separate pass noise from persistent task effects; a pair of passes on a subset would settle the design question of passes against scenarios for any future study (all numbers in section 3.2 use tasks as the unit).
