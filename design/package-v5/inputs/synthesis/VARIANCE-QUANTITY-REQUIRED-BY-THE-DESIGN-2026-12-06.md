# Which variance does the design need? (lead, 2026-12-06; ledger W-16; INT-T-117, AUTH-071 amendment 6; existing data only, no model request)

**Status.** Resolves the methodological question the human left open ("reporting both is transparent, but determine whether they estimate the quantity required by our experimental design"). The script is the lead's own, not independently reviewed: `scripts/power/design_variance.py`, output `design_variance.stdout.txt`. Earlier section 2 of `CEILING-CLOSURE-AND-VARIANCE-NOTES-2026-12-06.md` (two readings) is **superseded in its conclusion** and stays as the record. Labels: [F] computed from committed vectors, [I] interpretation, [U] unknown.

## 1. The quantity the design requires
A paired comparison estimates the accuracy difference as Dhat = the mean over N sampled tasks of (arm X's k-run mean − baseline's k-run mean). Its variance is

**Var(Dhat) = (Vp_c + Vw_c / k) / N,**

where **Vp_c** is the persistent (task-by-arm) variance of the contrast, **Vw_c** the within-arm run-to-run variance of the contrast, **both measured at the level at which tasks are sampled, that is with scenario clusters** (three tasks per scenario in AppWorld; 19 clusters), and in the **regime of the future experiment** (arm, model, route, contemporaneous baseline). Only this quantity determines the tasks and runs needed.

## 2. What the two earlier readings were, and why the choice between them is not the consequential one [F]
- Reading (a) = Var(D₁) − Vp-hat and reading (b) = wA + wX are two estimators of the same iid-task quantity under independence of arms and runs. **Pooled over all 11 two-pass cells (627 task-cells) they agree to three decimals: 0.131 and 0.131.** The A0 gap (0.027 against 0.061) is a feature of that one cell and of 57 tasks (the scenario bootstrap puts it at −0.035, 2.5% −0.106, 97.5% +0.001). The distinction between (a) and (b) is **not consequential when pooled over cells, and is consequential in the A0 cell itself** (224 against about 350 tasks at 0.05, k = 1), and the earlier choice to carry both as a range was harmless but answered the wrong question.
- **Three differences are consequential:**
  1. **Regime.** Vw varies by a factor of about 10 across cells: cluster-aware Vw_c is **0.027 to 0.060 on DeepSeek** (the stand-in H, PS, CA) and 0.12 to 0.29 on MiniMax and GLM (table in the stdout; 9 cells on 2 models and 2 studies). The stand-in's variance is the **lowest** in the stored data; the reason is probably that the stand-in and other DeepSeek X arms are near ceiling (CA 0.96 in both passes, so its within-arm term is 0), not that DeepSeek's baseline is high (A1 is 0.82 to 0.86, below MiniMax's 0.88 to 0.89) [I]. A planning value from the stand-in understates what a built policy on another model needs.
  2. **Clusters.** Task-level iid formulas ignore that tasks of one scenario are alike. Pooled, the cluster-aware persistent term is **0.077 against 0.037 (iid)** and the within term 0.157 against 0.131. The A0 cell alone shows no inflation (Vp_c 0.044, iid 0.050), so the size of the cluster effect is itself uncertain, but its direction is the one that makes the experiment larger.
  3. **Estimand.** If the claim is about the population of tasks the benchmark represents, Vp_c counts. If it is only about these 57 (or 147) specific tasks, Vp_c drops out and only Vw_c / k matters, but then nothing is said about other tasks. This is a choice of target (supervisor question S6), not of estimator.

## 3. What the design requires, numerically [F; descriptive, cells overlap in tasks]
Using the cluster-aware quantities, normal approximation, one-sided 0.025, power 0.8, true difference 0 (the same convention as before):
| source of Vp_c, Vw_c | margin 0.05 (k = 1 / 2 / 3) | 0.075 (k = 1 / 2 / 3) | 0.10 (k = 1 / 2 / 3) |
|---|---|---|---|
| A0 cell alone (DeepSeek stand-in, 0.044, 0.027) | 224 / 181 / 167 | 100 / 81 / 74 | 56 / 46 / 42 |
| pooled over all two-pass cells (0.077, 0.157) | 733 / 487 / 405 | 326 / 217 / 180 | 184 / 122 / 102 |
The A0-cell row replaces the earlier "185 to 350" (that was the iid, stand-in-only number). The pooled row is a **regime-mixed** figure, not a forecast for any one arm. Fixed-task inference (Vp_c dropped): standard error of Dhat 0.052 at 57 tasks and k = 1 (pooled Vw_c) and 0.037 at k = 2.

## 4. Resolution (what the methodology is) [I]
1. **No planning variance is taken from the stand-in or from the pool.** The variance that sizes a comparison is measured **on the arms and model of that comparison, in the same session** (an internal pilot or a blinded re-estimation step): run both arms on a first block of tasks with k = 2, estimate Vp_c and Vw_c cluster-aware from that block, then fix N and k by the pre-declared formula and the standard of 2.3 of the roadmap. This is the usual remedy when the variance is unknown and regime-dependent; it must be written into the protocol before the first request, with the stopping rule and the rule for what happens to the block's data (kept in the analysis, so no waste, with the usual caution that the final test statistic accounts for the adaptive step).
2. **The estimator for reporting** is the cluster-robust paired difference (scenario clusters), with k runs per arm, bootstrap or sandwich interval, not the iid formula; the undercoverage with 19 clusters is stated (R4).
3. **Both readings (a) and (b) are retired** as planning inputs. Where an iid number is needed for orientation it is the pooled 0.131 with the regime range 0.03 to 0.29 beside it.
4. **Consequence for sizes.** For a built arm on GLM or MiniMax-like behaviour the accuracy comparison at 0.05 needs several hundred tasks (405 to 733 pooled), more than the pool (147) and more than the 185 to 350 quoted before; at 0.10 about 100 to 184. These are planning-order figures with a wide range; the real number comes from the internal pilot of the experiment itself.
5. **Not resolved [U].** Whether runs on a single route at a single time have extra shared noise (day-level drift) that makes Vw_c depend on whether arms are interleaved (contemporaneous) or run in blocks; the stored passes were not interleaved with the baselines. The design should interleave; this is already M5.

## 5. Consequences for records (proposals)
W-16 closes with this note (the question is answered: the iid readings are retired; the design quantity is regime- and cluster-specific and is measured inside the experiment). Document 19's size tables (rev 3) and the roadmap section 2.3 figures "185 to 350" are to be read as the stand-in iid figures; the cluster-aware figures above replace them where sizes are quoted. This changes no hypothesis status and no margin.

## 6. Qualifications from the independent review R7 (the lead's corrections)
- The cluster-aware direct estimate (V1 − C) is the same quantity as reading (a); the replacement figures 167 to 224 take the (a) end, so the A0-cell row is not a neutral value.
- The A0 cell's cluster-aware components are very uncertain (Vp_c 0.081, 95% interval 0.000 to 0.214; Vw_c 0.048, 0.000 to 0.148; one cell has a negative covariance), so **planning variance is known only to a factor of about 3 to 4**: plan on an upper bound or measure it in the experiment's own internal pilot.
- The internal pilot needs a stated minimum number of scenario clusters (at least the 19 of the stand-in's pool; fewer clusters means more undercoverage) and a pre-registered re-estimation rule whose effect on the final non-inferiority test is accounted for; both are to be written in the protocol before the first request.
- Section 2 item 1 is corrected above: the near-ceiling explanation concerns the X arms.
