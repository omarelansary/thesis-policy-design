# Researcher report R4: estimands and robust statistics for the bill contrast (2026-12-06)

**Provenance.** Final report of a fresh-context subagent (general-purpose) launched by the lead under AUTH-071 amendment 3 (INT-T-114), launch 4 of at most 6 (the numbering follows the order of launching: R1 requirements, R2 regime selection, R3 statistical design (pending), R4 estimands). Briefed with questions, not conclusions; read-only; no network. Its scripts and `results.json` are in `scripts/estimand/` (copied unchanged from the session scratchpad; they read the git-ignored raw A0 traces and `inputs/d6/aw-vectors/`). The text below is its report **verbatim** (model output; the harness indent is removed); it is evidence of what the researcher reported, **not a verified fact**. The lead has re-run none of it. Its "proposal for REGISTER-level wording" is a proposal for the human; nothing in the register has been changed. The researcher reproduces A0's committed figures (A 0.818 and 0.929; B mean 0.937, median 0.897, geometric mean 0.817), which is a partial check of its pipeline.

---

REPORT: estimands and robust statistics for the bill contrast. This is a proposal; nothing in it is a decision. [F] means computed from a named committed file, [I] means interpretation.

Scripts and outputs are in /tmp/claude-1000/s/323883559803/scratchpad/estimand/. Run them with `python3 -I`.
- Per-task A0 extraction: extract_a0.py.
- Library and cell builder: lib.py, cells.py.
- Main statistics and bootstrap: run.py, with its output in results.json.
- Diagnostics: diag.py, agg.py, capshare.py, final.py.
- Sample size: ss.py, ss_variant.py.
- Intervals and simulation: intervals.py, sim.py.

Nothing was blocked by the guard. I wrote nothing outside the scratch folder. Bytecode writing was disabled when importing the committed tools.

**Method.** I built the cells from `aw-per-task-vectors.csv` (23 arm-against-A1 cells) and from the raw A0 traces (5 A0 cells), using per-model price tables and the studies' convention (per-task mean over each side's passes).
- Reproduction against committed figures: A0 A 0.818 and 0.929 (first attempt counted); metric B mean 0.937, median 0.897, geometric mean 0.817; D4 PS/A1 1.36; DeepSeek K0/A1 1.46; GLM CA/A1 0.52.
- D5's committed 1.17 and 1.21 are pass-1 figures; my D5 cells use the pass mean, which gives 1.08 and 1.12.
- Bootstrap: 2,000 resamples, seed 0, clustered by scenario (the `scenario` column for D5's hashed ids).

## 1. Definitions

Let X be the arm's bill for task t, Y the baseline's, r = X/Y, and n the number of tasks.

| Statistic | Formula | Targets | Question it answers |
|---|---|---|---|
| A, ratio of totals | ΣX/ΣY | E[X]/E[Y], a ratio of expected costs | What happens to total spend; bill-weighted, so heavy tasks dominate |
| Arithmetic mean bill | mean X / mean Y | the same as A when the tasks are the same | Same as A |
| Mean of ratios | mean(r) | E[X/Y] | The average per-task relative change; each task counts equally, cheap-baseline tasks dominate |
| Median ratio | median(r) | the median task's ratio | The typical task, ignoring magnitude |
| Geometric mean of ratios | exp(mean ln r) | exp E[ln r] | A multiplicative typical effect |
| Session-mean rate | mean over sessions of bill/turns | E[bill/turns] | A random session |
| Pooled rate | Σbill/Σturns | E[bill]/E[turns] | A random turn |

Relations between them:
- A equals the baseline-weighted mean of r, so A − mean(r) = cov(r, Y)/mean(Y). The two coincide only if r is uncorrelated with the baseline bill.
- The mean of ratios is at least the geometric mean (Jensen), with equality only if r is constant. This held in all 27 cells.
- The geometric mean of ratios equals the ratio of the geometric means of the bills, exactly (maximum difference 1e-15 over 24 cells). It does not equal the ratio of medians or of means.
- Under lognormal bills, ln A − ln GM = (σx² − σy²)/2. So A and the geometric mean differ exactly when an arm changes the dispersion or the tail. Across 24 cells the correlation of ln(A/GM) with that gap is 0.92, and the signs agree in 17 of 24.
- All statistics coincide only if X = cY for every task, a purely proportional effect.
- The median and geometric mean coincide if ln r is symmetric.

**Is "headline A equals B exactly" true for single-turn AppWorld?** It is true only for B(i), and only if a turn is a task.
- For B(i), with one turn per session, bill/turn is the task's bill, so the session mean is the arithmetic mean and equals A. A0 H against A1 is 0.818 both ways.
- If a "turn" were a request, it fails. Session-mean rate ratio against pooled rate against A in A0 is 0.98, 0.97 and 0.82. For K0 against A1 on D4 it is 4.03, 4.17 and 2.37, because arms change the request count.
- It is false for B(ii): A0 gives 0.937 against 0.818.
- It is false for B(iii), a mean of shares. The pooled share is bill-weighted and the session mean is not, even with one turn per session. FreeInference shows 5% against 10 to 12.5%.
- The sentence in D6-REVIEW-POWER-COST section 7 needs "B(i), turn = task" added.

## 2. Numbers [F]

Each cell shows the statistic with its 95% scenario-clustered bootstrap interval. "LOO" is the range of the statistic when each task is left out (task) or each scenario is left out (scen).

| Cell | A | Mean of ratios | Median | Geometric mean |
|---|---|---|---|---|
| A0 H/A1 (re-roll) | 0.82 [0.69, 1.01] | 0.94 [0.79, 1.18] | 0.90 [0.82, 0.94] | 0.82 [0.70, 0.97] |
| A0 H/A1 (first attempt counted) | 0.93 [0.71, 1.19] | 0.97 [0.80, 1.23] | 0.91 [0.84, 0.95] | 0.86 [0.74, 1.02] |
| D4 GLM PS/A1 | 1.36 [0.79, 1.93] | 1.27 [0.81, 1.86] | 0.77 [0.65, 0.90] | 0.86 [0.72, 1.06] |
| DeepSeek PS/A1 | 0.79 [0.55, 1.01] | 0.83 [0.73, 0.96] | 0.84 [0.80, 0.87] | 0.72 [0.60, 0.84] |
| D5 PS/A1 (pass mean, 168 tasks) | 1.08 [0.63, 1.72] | 1.51 [1.02, 2.13] | 0.86 [0.82, 0.92] | 0.88 [0.73, 1.08] |
| Main GLM CA/A1 | 0.52 [0.37, 0.75] | 0.71 [0.58, 0.84] | 0.64 [0.57, 0.80] | 0.62 [0.48, 0.77] |

| Cell | LOO task, A | LOO task, geometric mean | LOO scen, A | Top 1/3/5 tasks' share of arm bill (A1 in brackets) | Capped tasks' share of bill (arm, A1) | A without capped tasks |
|---|---|---|---|---|---|---|
| A0 re-roll | 0.78 to 0.87 | 0.79 to 0.85 | 0.76 to 0.86 | .10/.24/.36 (.12/.24/.34) | 31%, 34% (6 tasks) | 0.86 |
| A0 first attempt counted | 0.87 to 1.00 | 0.83 to 0.88 | 0.83 to 0.99 | .13/.28/.39 | 39%, 34% | 0.86 |
| D4 PS | 1.20 to 1.39 | 0.82 to 0.88 | 1.06 to 1.41 | .13/.37/.54 (.08/.17/.24) | not computed | 0.89 |
| DeepSeek PS | 0.65 to 0.84 | 0.70 to 0.75 | 0.68 to 0.88 | .28/.38/.45 (.12/.24/.34) | not computed | 0.76 |
| D5 PS | 0.95 to 1.16 | 0.87 to 0.90 | 0.90 to 1.20 | .14/.29/.39 (.07/.18/.26) | not computed | 0.86 |
| Main GLM CA | 0.51 to 0.56 | 0.61 to 0.64 | 0.50 to 0.63 | .04/.10/.16 | not computed | 0.63 |

Capped tasks and the A0 refused task:
- In A0, 6 of 57 tasks are capped, and the leave-out tables above are on all 57 with failures kept.
- One refused first attempt moves A by +0.111 (0.818 to 0.929). The same task moves the mean of ratios by +0.029, the median by +0.011 and the geometric mean by +0.040.
- A−1 splits into a capped-task part and an uncapped part. For A0 re-roll, −0.182 = −0.089 capped + −0.093 uncapped. Counting the first attempt, −0.071 = +0.022 capped + −0.093 uncapped.
- For D4 PS, +0.359 = +0.447 capped + −0.089 uncapped.
- Excluding capped tasks is labelled "conditioning on an outcome".

Across all 27 cells:
- Top-1 task share of the arm's bill: median 0.10, max 0.28. Top-5: median 0.31, max 0.54.
- Capped tasks hold a median 21% of an arm's bill (range 0 to 63%).
- Median log-range when one task is left out: median ratio 0.013, geometric mean 0.051, mean of ratios 0.081, A 0.115 (max 0.36).
- Median log-range when one scenario is left out: 0.041, 0.084, 0.115, 0.142 in the same order.
- Cells whose leave-one-task-out range straddles 1: A 8, mean of ratios 3, geometric mean 3, median 0.
- Median log-width of the 95% interval: A 0.47, mean of ratios 0.44, geometric mean 0.33, median 0.32.
- Dropping capped tasks changes the log of the statistic by a median of 0.083 for A (max 0.52), 0.038 for the mean of ratios, 0.036 for the geometric mean and 0.008 for the median.

**Sign disagreement about 1.**
- For A, mean of ratios, median and geometric mean, the point estimates fall on different sides of 1 in 10 of 27 cells. That is 9 of the 17 cells where A is between 0.75 and 1.33.
- Adding the per-request-rate ratio as a fifth statistic gives 14 of 27, and 13 of 17.
- In the near-1 cells, a median of 47% of bootstrap resamples (four statistics) or 66% (five) have the statistics on both sides of 1.
- A and the geometric mean differ in sign in 5 cells; A and the mean of ratios in 4; A and the median in 7.
- "Interval excludes 1" holds for A in 9 of 27 cells, mean of ratios 15, median 20, geometric mean 19. A and the geometric mean disagree on this in 10 cells, including A0 re-roll.

## 3. Which statistic

**Most stable:** the median, then the geometric mean, then the mean of ratios, with A the least stable.

**Which answers "total operational cost including failures and recovery":** only A, because it is linear in dollars. It is the ratio of expected costs, and one minus it is the saving in total spend. The other statistics let one runaway task count as one observation among many, which is the opposite of what the aim requires. The cost of A is variance and tail sensitivity, which should be shown, not hidden by trimming.

**Estimation of A as a ratio of means.**
- The delta method on the log scale, clustered by scenario, gives A0 re-roll 0.67 to 1.00 and first attempt counted 0.69 to 1.24. These compare with the percentile bootstrap at 0.69 to 1.01 and 0.71 to 1.19.
- Fieller on cluster totals gives 0.66 to 1.03 and 0.63 to 1.23. For D4 PS it gives 0.51 to 1.94 against the bootstrap's 0.79 to 1.93, so the intervals differ materially in the heavy-tailed cell.
- Fieller was not unbounded in these cells, but it can be when the denominator is poorly determined.

**Heavy-tail simulation (19 scenarios of 3 tasks, 400 runs, each statistic against its own truth).**

| Setting | SD of ln A | Coverage of A | SD of ln geometric mean | Coverage of geometric mean |
|---|---|---|---|---|
| Light tails | 0.065 | 0.92 | 0.055 | 0.93 |
| Wide lognormal | 0.25 | 0.90 | 0.15 | 0.93 |
| Spikes: 5% of tasks, ×15 | 0.40 | 0.86 | 0.12 | 0.92 |
| Pareto α = 1.5 (infinite variance) | 0.49 | 0.88 | 0.13 | 0.92 |

- With fewer spikes in the arm than in the baseline (2% against 5%), the targets themselves differ: true A is 0.753 and true geometric mean 0.922. A's coverage was 0.83 and the geometric mean's 0.90.
- [I] The percentile bootstrap undercovers for A at 19 clusters, as the A0 note already says.
- The bills in the committed data are bounded by step and cost caps, so the variance is finite there. In an uncapped deployment the tail could be heavier.

**Geometric mean, medians and means.** The geometric mean of ratios is the ratio of geometric means of bills. It estimates the ratio of medians (or typical bills) only if ln bills are symmetric. A differs from it by roughly the difference in log-variance, so a gap between A and the geometric mean is a tail signal, not noise.

## 4. Naming and what to report beside A

Proposed names:
- **A, pooled bill ratio:** the arm's total bill divided by the baseline's total bill over the same tasks (per turn, total bill over total turns).
- **B(i), session-mean bill per turn:** the mean over sessions of each session's bill divided by its user turns, with a turn meaning a user turn, never a request. It equals A when every session has one turn.
- **B(ii), task-ratio summaries (retire the letter B):** the mean, median and geometric mean ("typical-task ratio") of per-task bill ratios between an arm and its baseline.
- **B(iii), session-mean definitions share:** the mean over sessions of the share of the bill spent on tool definitions. The pooled definitions share is the bill-weighted counterpart and must be labelled as such.

To report beside A, without trimming the headline:
1. The geometric mean (typical-task ratio) with its interval. It is stable, unit-free and symmetric under inversion, and is the ratio of geometric bills.
2. The top 1, 3 and 5 task shares of each arm's bill.
3. The leave-one-task-out and leave-one-scenario-out range of A.
4. The split of A−1 into a capped-task part and an uncapped part. This keeps the failures and shows how much of the headline comes from them.
5. Optionally the median. I would not recommend the mean of ratios as a companion. It is biased upward by Jensen's inequality, dominated by cheap baseline tasks, and in D5 it ranged 1.5 to 2.4 against A of 1.1.

## 5. Sample size

- On the 20 development cells, with per-model prices, pass means and an iid task bootstrap, the per-task SD of the log statistic has medians: A 0.75, mean of ratios 0.62, median 0.47, geometric mean 0.51.
- Tasks needed for a ±0.05 half-width (median over cells): A 871, mean of ratios 589, median 343, geometric mean 397.
- The per-cell ratio of tasks needed, against the geometric mean, has a median of 2.8 for A (interquartile range 1.7 to 3.9), 1.8 for the mean of ratios and 1.0 for the median.
- On the three D5 cells, A needs about 4.5 times as many tasks as the geometric mean.
- **The earlier "about 2.3 times" reproduces.** Running the committed d6r3d_aw_percentiles.py gives 2.27 for the 20 development cells (2.69 for all 23). That is under D6's proxy price (cache 0.1, output ×5) and pass 1 only. With per-model prices on pass 1 I get 2.78, so the figure depends on the price weights.
- These figures ignore scenario clustering. They compare variances of statistics that target different quantities, so they are not a like-for-like power comparison.

## Proposal for REGISTER-level wording

"The headline bill statistic A is the pooled bill ratio: the arm's total bill over the baseline's total bill on the same tasks, with failures, capped tasks and retries included and nothing trimmed; per turn it is total bill over total user turns. The secondary B is, by name, one of three different objects: B(i) session-mean bill per turn, with equal weight per session, a turn being a user turn; B(ii) task-ratio summaries, namely the mean, median and geometric mean of per-task bill ratios; B(iii) session-mean definitions share. When every session is a single turn, B(i) equals A. B(ii) and B(iii) do not equal A. For arm-against-baseline contrasts, report beside A the geometric mean of per-task ratios, the top 1, 3 and 5 task shares of each bill, the leave-one-task-out and leave-one-scenario-out range of A, and the split of A−1 into capped and uncapped tasks."

## What I could not check
- Real multi-session data. B(i) against A with turns above 1 is not tested; I did not read SWE-chat or any session data.
- The hosting cause of the 400 refusals, the drift of the stored baselines, and the real prices. Bills are in reference units or assumed prices.
- D5 per-task success is not stored.
- "Runaway" is not separately identifiable in the CSV, which has no per-request tokens. I used the capped flag and the refused-task relabelling, and did not inspect individual traces.
- Percentile, delta and Fieller intervals only. BCa and bootstrap-t were not tried. The simulation is a toy and does not represent any specific arm.
- The main-study and group-B metric B tables were not cross-checked cell by cell; I spot-checked D4, DeepSeek, D5, A0 and main GLM CA/A1.
