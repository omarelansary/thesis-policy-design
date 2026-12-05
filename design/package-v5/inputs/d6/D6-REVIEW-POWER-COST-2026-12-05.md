# Power, sample size and cost from existing paired AppWorld data (independent researcher; filed by the lead, 2026-12-05)

Provenance: fresh-context researcher under AUTH-071 amendment 2 (INT-T-111). No new runs, no money, no API calls. numpy, pandas and scipy are not installed: everything is pure standard-library Python (normal approximation, exact binomial enumeration, Monte Carlo with seeds 20261205/20261206/777). **No scripts or outputs were saved**: the guard refused the Write tool for the Linux scratch folder (the lead checked `tools/guard.py`: the scratch exemption is a Windows-only pattern; the numbers below are what the inline runs printed and cannot be re-run from files). The researcher read D6's round-3b power output only after computing its own. The lead has not re-run these numbers. Labels: [F] computed from named files, [S] stated in a named note, [I] interpretation, [U] unknown.

## 0. Data and conventions [F]
- `aw-per-task-vectors.csv`: 3,271 rows. Four dev cells use the same 57 dev tasks (19 scenarios of 3): MiniMax-M3 and GLM-5.3 on OpenRouter/GMICloud (main, group B), GLM-5.3 on ScaDS (D4), DeepSeek on ScaDS. D5 is test_normal, 168 tasks (56 scenarios), 1,176 rows, salted-hash ids, **`passed` blank**: no paired success analysis possible; success only as aggregate counts (A1 143/145, PS 138/149, CA 153/157, K0 154 of 168), per the test-split rule.
- `passed` = evaluator pass/fail; all 38 runs ending at step cap or task cap count as failures (passed = 0); 77 failed requests are billed 0 and counted; vector cost totals reproduce the notes' bills exactly. Temperature 0 is not deterministic on these routes (the same task can end at the cap in one attempt and finish in 18 requests in another).
- Arms: A1 search on demand; PS the benchmark's predicted subset; CA the benchmark's code agent; K0 all 469 definitions; H the staged hybrid (predictor picks up to 20 tools, then A1's surface); KS oracle-complete set plus distractors (60 or 120); M memory seeds on siblings. H, M and KS exist only for the two OpenRouter models, one pass (H two), M and KS-120 only 38 to 42 tasks (GMICloud lost). Bill proxy = fresh + cache_write + 0.1*cache_read + 5*output.

## 1. Allowed pools [S: 17-benchmark-register, 18-e2e-readiness section 3.3, D5 and D6 notes]
| pool | tasks (scenarios) | status |
|---|---|---|
| AppWorld train | 90 (30) | exploration pool; P1 and P2 ran on train/dev with outcomes visible; the exact train share seen is [U] |
| dev | 57 (19) | all 57 run with outcomes visible in every study; 15 tasks (5 scenarios) were pilot tuning data |
| train + dev | 147 (49) | named in the readiness note as the primary pool for a K0/A1 study; 132 (44) after removing the pilot 15; a proposal in a note, not a rule |
| test_normal | 168 (56) | confirmatory reserve; used once in D5 (DeepSeek only); aggregate-only, no per-task or paired reading; nothing opened here |
| test_challenge | 417 | best 2024 open model 7%; floor unmeasured for current models |
[I] The PS predictor's three demo tasks come from train; their scenarios probably must be dropped if train is used with PS (about 123 to 132 left). The practical future pool is at most 132 to 147 tasks (44 to 49 scenarios). Amazon tasks occur only in the test splits (sqlmodel issue 229 breaks place_order).

## 2. Paired accuracy, per cell [F]
Risk difference RD = X minus A1; interval from per-task mean difference over available passes, scenario-clustered, t(18); n = 57 unless stated. "Pass 1 b/c" = tasks only X passed / only A1 passed.
| cell | X | A1 success (2-pass mean) | pass 1 b/c, pass 2 b/c | RD pooled [95%] | half-width | cluster DEFF vs naive |
|---|---|---|---|---|---|---|
| MiniMax | PS | .886 | 2/5, 3/5 | -.044 [-.132,+.044] | .088 | 1.36 |
| MiniMax | CA | .886 | 5/2, 4/10 | -.026 [-.134,+.082] | .108 | 1.79 |
| MiniMax | H | .886 | 2/10, 2/12 | **-.158 [-.279,-.037]** | .121 | 1.61 |
| MiniMax | K0 (1 pass) | .88 | 4/5 | -.018 [-.143,+.108] | .125 | 1.26 |
| MiniMax | KS-60 (1 pass) | .88 | 2/14 | **-.211 [-.354,-.067]** | .144 | 1.11 |
| GLM, OpenRouter | PS | .798 | 7/3, 9/10 | +.026 [-.111,+.164] | .137 | 1.89 |
| GLM, OpenRouter | CA | .798 | 11/3, 8/3 | +.114 [-.033,+.261] | .147 | 1.95 |
| GLM, OpenRouter | H | .798 | 7/6, 9/9 | +.009 [-.155,+.173] | .164 | 1.99 |
| GLM, OpenRouter | K0 | .79 | 5/6 | -.018 [-.182,+.147] | .165 | 1.79 |
| GLM, ScaDS (D4) | PS | .912 | 3/3, 5/4 | +.009 [-.078,+.095] | .087 | 1.45 |
| GLM, ScaDS (D4) | CA | .912 | 4/3, 5/0 | +.053 [-.001,+.107] | .054 | 0.90 |
| GLM, ScaDS (D4) | K0 | .93 | 3/3 | .000 [-.093,+.093] | .093 | 1.04 |
| DeepSeek, ScaDS | PS | .842 | 6/1, 5/3 | +.061 [-.015,+.138] | .077 | 0.71 |
| DeepSeek, ScaDS | CA | .842 | 9/1, 7/1 | +.123 [+.023,+.222] | .100 | 1.01 |
| DeepSeek, ScaDS | K0 | .82 | 6/3 | +.053 [-.044,+.149] | .097 | 0.77 |
- **Noise floor (same design, pass 1 against pass 2):** mean flip share 0.137 over 14 design cells (median .13, range 0 to .30); A1 alone: MiniMax .123, GLM .193, D4 .140, DeepSeek .070. Arm against A1 within a pass: discordant share median about 0.18 (0.09 to 0.33).
- **Informative tasks** (mixed outcomes across A1/PS/CA runs): MiniMax 28 of 57, GLM-OpenRouter 29, D4 15, DeepSeek 14; always-pass 29, 28, 42, 42; never-pass 0, 0, 0, 1. A1 alone (2 repeats): always-pass 47/40/48/46, never-pass 3/6/1/7, flipped 7/11/8/4.
- **Scenario clustering:** ICC of A1 success .64 (MiniMax), .47 (GLM-OR), .14 (D4), .22 (DeepSeek); ICC of the paired difference median .26 (-.15 to .48); cluster-robust DEFF on the RD median 1.40 (0.71 to 1.99); noisy with 19 clusters.
- P2 (OpenAI mini models, 30 Spotify tasks, 10 scenarios): `all` repeat flip share .20 and .27 at s about .65; cross-arm discordance .17 to .30; RD half-widths .11 to .29: high discordance at s about .7.
- Variance components (moment estimators from 2 passes): persistent task-level variance of the arm difference V_p median .022 (-.019 to .110), pooled mean .036; within-task run noise w median .14 (.035 to .22); same-design persistence kappa pooled .39 (-.12 to 1.0); cross-arm correlation not estimable per cell; rho_AB = .64 used (reproduces pooled V_p and single-run discordance .137 at s about .87).

## 3. What the existing data rule out [F]
Harms are negative; the lower limit L is the largest harm not excluded; a margin m can be shown only if m > -L; models never pooled. None of the pooled cells shows non-inferiority at 0.03 or better, except DeepSeek CA (L = +.023) and D4 CA (L about -.001, A1 weak there). Margins not excluded: MiniMax PS .13, CA .13, K0 .14, **H harm shown (RD -.16, CI excludes 0)**; GLM-OR PS .11, CA .03, K0 .18, H .16; GLM-ScaDS PS .08, CA .00, K0 .09; DeepSeek PS .015, CA benefit, K0 .044. KS-60 on MiniMax shows harm (-.21). Median half-width 0.10 with 2 passes, 0.165 with one: harms of about 0.15 to 0.2 can be ruled out in most cells; no margin below about 0.10 can be claimed (0.03 only for CA on GLM, where CA scored higher). [I] "Equivalence" here is only estimation; INT-T-022 forbids the word.

## 4. Sample sizes for non-inferiority (one-sided alpha 0.025) [F]
**4.1 Exact paired test, one run per task and arm** (Farrington-Manning score test, exact trinomial power, true RD = 0; boundary size .021 to .025). Tasks per arm:
| m | d=.09 | d=.14 | d=.18 | d=.25 | d=.33 |
|---|---|---|---|---|---|
| power .8: .03 | 815 | 1240 | 1582 | 2187 | 2880 |
| .05 | 313 | 456 | 577 | 792 | 1038 |
| .075 | 148 | 212 | 263 | 355 | 463 |
| .10 | 92 | 126 | 152 | 202 | 261 |
| .15 | 49 | 60 | 72 | 92 | 118 |
| .20 | 33 | 36 | 41 | 53 | 67 |
| power .9: .05 | 410 | 608 | 770 | 1059 | 1390 |
| .075 | 198 | 280 | 348 | 473 | 620 |
| .10 | 118 | 163 | 203 | 269 | 350 |
| .15 | 60 | 78 | 94 | 122 | 157 |
| .20 | 40 | 48 | 55 | 70 | 89 |
d is the single-run discordance: parametric mapping gives d about .135 at s = .9, .315 at s = .7, .375 at s = .5 (data cover s about .73 to .97; s = .5 is extrapolation). If the true RD is -m/3 instead of 0, n rises 2.1 to 2.7 times (m = .10, d = .14: 270). The closed form 7.85*d/m^2 understates the exact n at m >= .10 by 15 to 40%. Multiply by about 1.4 for scenario clustering (range .7 to 2.0).
**4.2 Repeated measures** (n tasks = (z_a + z_b)^2 (V_p + w/k) DEFF / m^2 + z_a^2/2; power .8, DEFF 1.4, rho_AB .64, kappa .39; k repeats per task and arm; x1.34 for power .9; /1.4 for no clustering):
| m | s=.9: k=1 | k=2 | k=3 | k=5 | k=inf | s=.7: k=1 | k=2 | k=3 | k=5 | k=inf |
|---|---|---|---|---|---|---|---|---|---|---|
| .03 | 1652 | 982 | 759 | 580 | 312 | 3851 | 2287 | 1766 | 1349 | 723 |
| .05 | 597 | 356 | 275 | 211 | 114 | 1388 | 825 | 638 | 488 | 262 |
| .075 | 267 | 160 | 124 | 95 | 53 | 619 | 369 | 285 | 218 | 118 |
| .10 | 152 | 91 | 71 | 55 | 31 | 350 | 209 | 162 | 124 | 68 |
| .15 | 69 | 42 | 33 | 26 | 16 | 157 | 95 | 74 | 57 | 32 |
| .20 | 40 | 25 | 20 | 16 | 10 | 90 | 55 | 43 | 33 | 19 |
Total runs per arm are n*k (repeats trade runs for tasks, which matters because the pool is at most about 132 to 147). s = .5 is about 10% above s = .7 at small m. The k = inf floor rests on V_p, poorly measured; DeepSeek cells (CA and PS about +.06 to +.12 above A1) drive the high end.
**Smallest margin reachable (power .8):**
| pool | s=.9, k=1 / 3 / inf (DEFF 1.4) | s=.7, k=1 / 3 / inf | best case s=.9, DEFF 1, k=inf |
|---|---|---|---|
| 42 tasks | .19 / .13 / .083 | .29 / .20 / .127 | .07 |
| 132 | .107 / .072 / .046 | .163 / .110 / .071 | .039 |
| 147 | .101 / .068 / .044 | .155 / .105 / .067 | .037 |
DEFF 2.0 raises the 132-task values to .128 / .086 / .055 at s = .9. Conclusion [F/I]: margin 0.03 infeasible in any allowed pool at any k; 0.05 feasible only at s about .9 with k >= 5 and DEFF <= 1.4; 0.075 and 0.10 feasible with repeats at s about .9 (0.10 needs k >= 5 at s = .7); 0.15 and 0.20 feasible with k = 1 or 2.
**Estimation-only (95% half-width h; tasks):**
| s | h | k=1, DEFF 1 | k=1, DEFF 1.4 | k=3, DEFF 1.4 | k=inf, DEFF 1.4 |
|---|---|---|---|---|---|
| .9 | .05 | 208 | 291 | 134 | 55 |
| .9 | .10 | 52 | 73 | 34 | 14 |
| .9 | .15 | 24 | 33 | 15 | 7 |
| .7 | .05 | 485 | 679 | 311 | 127 |
| .7 | .10 | 122 | 170 | 78 | 32 |
| .7 | .15 | 54 | 76 | 35 | 15 |
Sequential precision stopping (check every 10 tasks from 30): mean n equals the fixed-n values, coverage .93 to .96: no saving.
**Informative tasks and baseline adjustment [F]:** A1 pass-1 outcome as covariate for X2 minus A2: r^2 median .007 (DeepSeek only .11 to .40): practically no variance gain. Screening by both arms' pass-1 outcome leaves 21% of tasks "informative" (d = .47, mean diff +.03), carrying only 50% of the discordance (the screened-out 79% still have d = .127). [I] Restriction changes the estimand and costs one run per arm per pool task.
**Simulation check** (3,000 to 4,000 replicates, scenario-resampled tasks, empirical per-task probabilities shifted to RD = 0, five configurations, k = 1 and 3, m = .10 and .15): analytic n gave simulated power .56 to .88 (mostly .74 to .86 against nominal .80); with cluster-robust SE at n*DEFF power .82 to .95 and boundary size .03 to .06; a naive SE gave size up to .12 under clustering. [I] Analytic numbers hold within about plus or minus 10 points; cluster-robust analysis is required.

## 5. Bill (log ratio of per-task bill proxy, X over same-design A1 in the same pass) [F]
Per-run SD median .66 (.29 for GLM PS pass 1 to 1.24 for D5 CA). Persistent / run variance of the log ratio: PS and H about .027 / .18; CA main and D4 about .43 / .12; CA DeepSeek dev and D5 about .47 to .69 / .71 to .76; all 14 rows .30 / .18. Correlation of the log ratio across passes: PS/H .03 to .57; CA .78 to .84 (DeepSeek and D5 .38 to .50); same-design log-bill correlation across passes .58 to .95. Scenario DEFF on the mean log ratio median 1.87 (1.08 to 2.83). Baseline-covariate adjustment (same-pass log A1 bill): r with log ratio about 0 for PS/H; -.45 to -.87 for CA; -.64 to -.86 for K0; split-half check (3,000 scenario splits): realised residual-variance ratio about 0.10 above 1 - r^2 at 28 tasks per half (CA .62 vs .45, K0 .67 vs .56), 0.04 at 84 per half; factor about 1.0 for PS/H (no gain), .24 to .6 for CA, .26 to .59 for K0.
Tasks needed (relative reduction delta in the geometric-mean per-task bill; two-sided .05, power .8; entries k=1 / x1.9 DEFF / k=3 with DEFF):
| arm profile | delta .05 | .10 | .20 | .30 |
|---|---|---|---|---|
| PS/H-like | 618 / 1174 / 469 | 147 / 279 / 117 | 33 / 62 / 27 | 13 / 25 / 11 |
| CA-like, adjusted | 1641 / 3118 / 1559* | 389 / 739 / 370* | 87 / 165 / 83* | 34 / 65 / 33* |
| DeepSeek dev and D5-like | 3431 / 6519 / 5541 | 814 / 1545 / 1314 | 182 / 345 / 293 | 71 / 135 / 115 |
| median of 14 rows | 1432 / 2721 / 2177 | 340 / 645 / 516 | 76 / 144 / 116 | 30 / 57 / 46 |
(* baseline adjustment applied to the DEFF-inflated figure, factor .5.) Interval half-width h (log units), k = 1, no DEFF: median profile .05 -> 738, .10 -> 185, .20 -> 47, .30 -> 21; PS/H 319, 80, 20, 9; CA 846, 212, 53, 24. [I] Repeats help only PS/H-like arms; CA-like and DeepSeek-like arms are limited by persistent task differences. **The headline estimand (ratio of totals, A) is heavy-tailed** (capped tasks carry 45 to 59% of A1 and PS bills, D5 note): D5 PS/A1 = 1.17 (0.67 to 1.91) at 168 tasks corresponds to a log half-width about .52 against about .22 from the mean-log SE (SD about 1.0, DEFF about 2): the ratio-of-totals variance is up to about 5 times larger [S: arithmetic from the D5 note], so n for the ratio of totals could be several times these tables.

## 6. Cost and what each cell establishes
Per-task cost by arm and route [F; min/median/max of cell means; the studies' assumed prices, not a bill]:
| route | A1 | PS | CA | H | K0 |
|---|---|---|---|---|---|
| MiniMax-M3 on OpenRouter ($; 0.24/0.048/0.96 per M tokens) | .0234/.0238/.0241 | .0218/.0238/.0259 | .0173/.0179/.0185 | .0225/.0244/.0262 | .0637 (1 cell) |
| GLM-5.3 on OpenRouter ($; 0.70/0.13/2.2 per M) | .0306/.0317/.0328 | .0261/.0322/.0383 | .0163/.0165/.0167 | .0297/.0315/.0333 | .1006 (1 cell) |
| DeepSeek on ScaDS (reference units, money = 0) | .0136/.0183/.0188 | .0099/.0167/.0219 | .0145/.0178/.0228 | not run | .0213/.0224/.0234 |
| DeepSeek requests per task (quota units) | 12.6/14.8/15.5 | 9.5/10.8/13.2 | 12.7/14.7/15.7 | not run | 8.5/8.8/9.2 |
A single capped task costs up to 3 to 10% of a cell's total (max per task $0.26 MiniMax CA, $0.30 GLM H, $0.72 GLM KS-120 or PS at a cost stop).
**Units, money and free [verified]:** the "40,000 units" are **university API requests** (D6 charter line 47), not tokens or money; about 16,703 used, about 23,300 remain, at most 5,000 per pilot. ScaDS now serves **DeepSeek-V4.1-Flash only** (GLM-5.3 and MiniMax no longer served, Round-2 charter); free in money. Pacing at least 8 s between requests (one in flight), about 450 requests per hour; D5's 504 task runs took 1.5 to 2 days. The pinned OpenRouter provider (GMICloud) no longer exists on OpenRouter (D4 limits, RECOVERY note): money for MiniMax or GLM needs a new provider, price and quantisation [U]. OpenRouter ledger $59.6 billed over 18,734 requests (2026-11-11 to 11-21); the three ScaDS ledgers are reference units (7.75, 23.6, 24.1). OpenAI P2 cost $12.69 for 480 task-runs on 30 Spotify tasks (about $0.013 to $0.041 per task-run).
**Cost of feasible cells** (three arms A1, K0, staged; 132-task pool; DEFF 1.4; rho .64; k the smallest in {1,2,3,5,10} with n <= 132; z-approximate n, exact k = 1 is 15 to 40% higher; MM and GLM dollars at study prices min to max; DS = typical requests, share of the 23,300 quota, hours at 8 s):
| s | m | power | k | n | runs per arm | MiniMax $ | GLM $ | DeepSeek requests (quota share; hours) |
|---|---|---|---|---|---|---|---|---|
| .9 | .05 | .8 / .9 | infeasible (163 / 217 tasks at k = 10) | | | | | |
| .9 | .075 | .8 | 3 | 124 | 372 | 41-42 | 60-62 | 12,800 (.55; 28 h) |
| .9 | .075 | .9 | 5 | 127 | 635 | 70-72 | 102-106 | 21,900 (.94; 49 h) |
| .9 | .10 | .8 | 2 | 91 | 182 | 20-21 | 29-30 | 6,270 (.27; 14 h) |
| .9 | .10 | .9 | 2 | 121 | 242 | 27-28 | 39-40 | 8,330 (.36; 19 h) |
| .9 | .15 | .8 / .9 | 1 | 69 / 91 | 69 / 91 | 8 / 10 | 11 / 15 | 2,380 (.10) / 3,130 (.13) |
| .9 | .20 | .8 / .9 | 1 | 40 / 53 | 40 / 53 | 4 / 6 | 7 / 9 | 1,380 (.06) / 1,830 (.08) |
| .7 | .075 | .8 / .9 | infeasible (168 / 224 at k = 10) | | | | | |
| .7 | .10 | .8 | 5 | 124 | 620 | 68-71 | 100-103 | 21,300 (.92; 47 h) |
| .7 | .10 | .9 | 10 | 128 | 1280 | 140-146 | 206-213 | 44,100 (1.89; 98 h): exceeds the quota |
| .7 | .15 | .8 / .9 | 2 | 95 / 125 | 190 / 250 | 21 / 27 | 31 / 40 | 6,540 (.28) / 8,610 (.37) |
| .7 | .20 | .8 / .9 | 1 | 90 / 119 | 90 / 119 | 10 / 13 | 15 / 19 | 3,100 (.13) / 4,100 (.18) |
The 5,000-per-pilot cap limits a single pilot to about 138 task-triples. Two arms instead of three cut the cost by about one third; K0 dominates cost on OpenRouter (2 to 3 times A1) and is the cheapest in requests on ScaDS.
**Sequential variant** (4,000 reps; four equally spaced looks, O'Brien-Fleming-type boundaries 4.05/2.86/2.34/2.02; non-binding futility at looks 2 and 3 if the point estimate is worse than -m): m = .15 (Nmax 72), RD 0: P(NI) .84, futility .02, mean n .75 of fixed; m = .10 (152): RD 0 -> .82/.03/.77; RD -.10 -> .04/.59/.72; RD -.20 -> .00/.99/.51; m = .075 (263): RD 0 -> .82/.03/.79; RD -.075 -> .03/.61/.71. Savings about 21 to 25% when arms are equal, 28 to 50% when the arm is clearly worse; fixed-design power and size essentially unchanged; at small n (m = .15, 72 tasks) the Wald z-test at the boundary gave .076, so exact or score tests are needed at the looks.
**What each cell would establish [I; not a recommendation]:** m .20 or .15: harms larger than that excluded at s about .9, about $4 to $15 (OpenRouter) or 1,400 to 3,100 quota requests; m .10: s about .9 with k = 2 ($20 to $40 or 6,300 to 8,300 requests), s about .7 only with k = 5 (about 21,000 requests, 92% of the quota); m .075: s about .9 only, k = 3 to 5, 55 to 94% of the quota or $41 to $106; m <= .05: not reachable in the allowed pools; estimation-only h = .10: 73 tasks at s = .9 (k = 1), about 6,000 requests for three arms; h = .05: 291 tasks, beyond the pool (needs k >= 3 with 134 tasks).

## 7. What the data cannot support [verified per study]
One benchmark and one harness family (AppWorld; short results, 8 requests per task; 17 to 29% of A1's bill from definitions in the original range; pool 44 to 49 scenarios of 3 sibling tasks). Dev tasks seen in every study; the pilot 15 informed arm definitions; PS/CA are the benchmark's shipped arms, not the thesis policy. OpenRouter main/group B: a pinned provider that no longer exists, fp8, GLM reasoning effort medium, MiniMax reasoning on, temperature 0, step cap 50, per-task cost stop $0.75, max_tokens 16,384; K0 one pass; M and KS one pass and 38 to 42 tasks; 19 scenarios (notes flag every bootstrap interval as unreliable; simulated coverage about .89 to .92). ScaDS: GLM-5.3 is 4-bit (W4A8) at maximum reasoning (not tested here), shared the API with D5 for about 20 of 30 hours, one PS task censored at the cost stop; DeepSeek has no provider pin and no reasoning parameter, the proxy refuses allowed_tools, prices are an assumption, and the sign of the comparison with K0 flips between assumed and list cache price. Held-out D5: aggregate-only, no paired accuracy, flip count or per-task covariate; bills of 5 to 59% depend on capped tasks; a sqlmodel issue may affect some tasks; whether per-task bills may be used under the rule is the human's open question (D5 note). Nothing validated outside GLM, MiniMax and DeepSeek; DeepSeek and GLM-ScaDS accuracy rows must not be pooled with OpenRouter rows. No real users and no multi-turn sessions: AppWorld tasks are single-turn, so headline A equals B exactly there.

## 8. Comparison with D6 round 3b (read after the researcher's own numbers)
D6: bill half-width delta on the mean log ratio with SD .64 and DEFF 1.63: 633 tasks (1,029 with DEFF) for plus or minus .05, 158 (257) for .10, 40 (64) for .20; baseline covariate removes little (variance ratio median .93); accuracy n = 1.96^2*d/h^2 (about 69 for h .10, 277 for .05 at d = .18); break-even m <= s*g with 770 tasks for m = .036 (taken as plus or minus .03). Agreement: pooled-profile numbers are close (median profile k = 1, DEFF 1.9: .05 -> 738 (1,402), .10 -> 185 (351), .20 -> 47 (88)); the covariate gain is concentrated in low-correlation arms (CA, K0); D6's accuracy numbers equal the estimation-only table at d = .18 without clustering. Differences: (1) arm profile: D6 uses one median SD; PS/H-like arms need about half the tasks at k = 1 (319 against 633 for plus or minus .05 without DEFF), CA-like and DeepSeek/D5-like need 1.3 to 5 times more (846, 1,768); (2) repeats: averaging k = 3 passes cuts run noise (PS/H-like n falls to 134 for plus or minus .05 without DEFF); (3) DEFF 1.87 median (1.08 to 2.83) against D6's 1.63 from pass 1 including K0/KS rows; (4) adjustment: realised factor about .8 overall with same-pass adjustment for CA/K0 against .93 with an independent baseline (consistent once the covariate is specified); (5) **estimation against non-inferiority: D6's 69 / 277 / 770 are interval-width numbers; a non-inferiority test at power .8 needs about 2.0 times as many (exact 152 at m = .10, d = .18), at power .9 about 2.7 times, plus the cluster factor 1.4**; for the break-even m = .036 at s = .9, g = .04: estimation 534, NI at power .8 1,091 (1,527 with DEFF), against D6's 770; at g = .10 (m = .09): estimation about 70 to 86 against NI 136 to 245; (6) estimand: both use the mean log ratio; the ratio of totals can need several times more. Net: D6's 630 to 1,030 for a few-percent bill effect is at the optimistic end for CA-like arms and the pessimistic end for PS/H-like arms with repeats; its 40 to 115 for 15 to 25% sits inside 33 to 182 (delta .2, profiles); its cost-per-success numbers (about 70 and 770) are estimation widths; equivalent NI tests at power .8 need about 140 to 175 and 1,100 to 1,500.

## 9. Decisions left to the human (the researcher's list)
Margin m: .15 to .20 reachable now with 1 to 2 runs per task ($4 to $31 or 1,400 to 6,500 requests); .10 needs s about .9 and k = 2, or s about .7 and k = 5 (6,000 to 21,000 requests); .075 only s about .9 with k = 3 to 5 at DEFF <= 1.4 (12,800 to 22,000 requests); .05 or tighter not reachable in a pool of at most 132 to 147 tasks (needs a different benchmark or larger pool such as test_normal or constructed tasks, or estimation-only reporting). A margin tied to cost per success (m <= s*g) is large only if g >= 10%. Power .9 costs about 1.34 times the tasks of .8 (at s about .7, m = .10 it pushes k to 10 and the quota over 100%). Route: DeepSeek on ScaDS is free in money but uses requests (about 36 per task-triple), capped at 5,000 per pilot and 23,300 in all, one model family, no H or M arm; OpenRouter MiniMax or GLM needs a new provider with unknown price and comparability (figures above are study prices, not a quote). Budget cap and whether any money is allowed; whether the held-out split may be used for a paired design (its per-task outcomes are off limits, so only aggregate unpaired comparisons there). Design choices that change n: repeats k; cluster-robust analysis at scenario level (DEFF median 1.4, up to 2.0); mean log ratio against ratio of totals; sequential design with futility stops (saves about 21 to 25% with equal arms, 28 to 50% with a clearly worse arm, at the price of exact-test care).

## Lead's reading (provisional)
- This is the first power analysis in the project that separates estimation from non-inferiority and uses the repeat structure; it supersedes the simple formulas in the synthesis (`D6-LEAD-SYNTHESIS...`: 157/52 tasks for delta .10) for any planning, and it confirms the science review's challenges 4, 5 and 8 independently (D6's sizes are interval widths).
- **A 57-task study cannot establish accuracy maintenance at any margin below about 0.15.** With the pool at most about 132 to 147 tasks, margins of 0.075 to 0.10 are feasible only with repeats at s about 0.9; 0.05 is out of reach in AppWorld dev/train. This is the main fact for the margin decision and it is independent of D6's design.
- The existing data show one harm already: **H (the staged hybrid) lost 0.16 accuracy on MiniMax (CI excludes 0) and KS-60 lost 0.21**; GLM and DeepSeek show no harm. The accuracy side of the staged policy is therefore not a formality.
- Process finding for the human: the Linux guard blocks writes to the scratch directory (the exemption in `tools/guard.py` is a Windows pattern); researchers cannot save scripts. Widening that exemption is the human's decision (config/guard).
- Open question flagged by the researcher and the science review: the ratio-of-totals estimand may need several times more tasks than the mean-log tables; this is decisive for any bill claim in the headline (A) and has not been quantified.
