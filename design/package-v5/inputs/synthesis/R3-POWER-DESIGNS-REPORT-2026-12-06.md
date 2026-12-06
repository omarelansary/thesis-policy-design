# Researcher report R3: power and feasibility of tight accuracy margins under alternative designs (2026-12-06)

**Provenance.** Final report of a fresh-context subagent (general-purpose) launched by the lead under AUTH-071 amendment 3 (INT-T-114), launch 3 of at most 6. Briefed with questions, not conclusions, and told not to propose weakening the accuracy criterion; read-only; 6 of 12 web searches, snippet level. Its scripts and `partial.csv` (counts of unit tests passed per task; no test names or text) are in `scripts/power/` (copied unchanged from the session scratchpad; they read `inputs/d6/aw-vectors/`, the git-ignored dev `evaluation.json` files and the A0 traces). The text below is its report **verbatim** (model output; the harness indent is removed); it is evidence of what the researcher reported, **not a verified fact**. The lead has re-run none of it. The researcher reproduced the earlier power review's half-widths, DEFFs and exact non-inferiority sizes (a partial check of its pipeline). Every "feasible" or "infeasible" below is conditional on its stated inputs (success rate, Vp, Vw, k, estimand), several of which are estimated from 57 tasks in 19 scenarios and are themselves uncertain; the lead's reading is in `SYNTHESIS-2026-12-06.md`.

---

REPORT: power and feasibility of tight accuracy margins in AppWorld (AUTH-071 amendment 3, item iv). Nothing here is a decision. Labels: [F] computed from a named committed file, [P-snippet] prior art read at snippet level, [I] interpretation, [S] simulation under a stated model, [U] unknown. All scripts are in /tmp/claude-1000/s/323883559803/scratchpad/power/. Run order and outputs are listed at the end. I used 6 of 12 web searches, all snippet level.

CONVENTIONS. Power 0.8, one-sided alpha 0.025. Tasks are from the normal approximation, n = (1.96+0.84)^2 * (DEFF_p*Vp + Vw/k)/m^2 + 1.92. For k=1 the exact test needs 13 to 34% more (m 0.05 to 0.10). Vp is the persistent task-by-arm variance of the paired difference (estimated as cov of two pass-differences). Vw is run-to-run variance (single-run variance minus Vp). Requests are for two arms run contemporaneously: 29.6 requests per task-run pair x 1.09 retries = 32.3 per task per run. That pair cost is doc 19's A1 plus S figure. A0 measured about 25 successful requests per pair.

1. REPRODUCTION [F]
- The paired risk differences, half-widths (clustered, t(18)) and scenario DEFF in the power review's section 2 reproduce exactly. Examples: MiniMax PS .088 / 1.36, GLM-OpenRouter H .164 / 1.99, DeepSeek CA .100 / 1.01.
- The exact paired non-inferiority sizes of its table 4.1 reproduce. At m=.05, d=.14 I get 458 (it has 456). At m=.10 I get 126 (126), and at m=.05, d=.09, 313 (313).
- The arithmetic of the claim holds under its inputs. At k=1, d=.14, m=.05 you need about 456 tasks, against a pool of 132 to 147.
- Which assumption does the work (m=.05, s=.9 profile, Vp .0265, Vw .110, power .8):

| Change | Tasks needed |
|---|---|
| Review's setup (DEFF 1.4 on everything, k=1) | 602 |
| DEFF applied to the persistent part only | 464 |
| No clustering | 430 |
| k=3 / k=5 / k=10 (no clustering) | 200 / 154 / 120 |
| Run noise averaged out completely (k=inf) | 85 |
| s=.7 profile instead of .9, k=1 | 998 (2.3x) |
| Power .9 | x1.34 |
| Exact instead of normal, k=1 | +13% |

- So the dominant inputs are Vw (set by the success rate) and k. Next come the choice of what the pool is (see section 2), then clustering.
- The one-sided alpha and the pool size matter least.
- On the only open route (DeepSeek) the picture differs from the review's pooled one. Component estimates per cell [F, q1c_components2.py; q3_boot_components.py]:

| Cell | Vp | Vw | Persistent share of single-run variance |
|---|---|---|---|
| DeepSeek H (A0) vs stored A1 | .050 (scenario-bootstrap 10 to 90%: .017 to .083) | .027 | 45% |
| DeepSeek PS | .086 | .043 | 66% |
| DeepSeek CA | .110 | .035 | 76% |
| OpenRouter / D4 cells, median | about .02 | about .13 to .20 | 0 to 37% |

- The review's "k=3 roughly halves the tasks" holds for OpenRouter and D4. For DeepSeek H, going from k=1 to k=3 takes the tasks for m=.05 only from 244 to 187, and the floor at k=inf is 159.
- Because Vp is poorly estimated from 57 tasks and 19 scenarios, "infeasible in the pool" is not established at m=.05. Using the scenario bootstrap of Vp and Vw for DeepSeek H, the probability that the needed tasks fit the pool is:

| Margin | k | Pool | DEFF_p=1 | DEFF_p=1.4 |
|---|---|---|---|---|
| .05 | 1 | 147 | .15 | .08 |
| .05 | 3 | 147 | .35 | .18 |
| .05 | inf | 147 | .42 | .25 |
| .075 | 3 | 147 | .97 | .80 |
| .10 | any | any | about 1 | about 1 |

- The probabilities at k=inf and for the 132 pool are in the same script.

2. DESIGNS (profile "DS-H" = Vp .050, Vw .027, measured on A0; profile "s.9" = review's pooled Vp .0265, Vw .110)

| Design | m=.05 | m=.075 | m=.10 | Needs that does not exist |
|---|---|---|---|---|
| Superpopulation, two arms, k=1 [F] | DS-H 244 tasks (about 275 exact), 7,900 requests; s.9 430 tasks | 109 tasks (about 135 exact), 3,500 requests; s.9 192 | 62 tasks (about 83 exact), 2,000 requests; s.9 109 | nothing for .075 and .10; .05 exceeds the pool |
| Same, k=3 [F] | DS-H 187 (18,100 requests; P(fits 147)=.18 to .35); s.9 200 | DS-H 84 (8,100); s.9 90 (8,700) | DS-H 48 (4,700); s.9 51 | .05 still exceeds the pool at median Vp |
| k=inf floor [F] | DS-H 159; s.9 85 | 72; 39 | 41; 23 | not a design: a bound |
| Pool treated as the target (all N tasks run, k runs; var = Vw/(N k)) [I on estimand, F on numbers] | DS-H: k=1 suffices at N=132 to 147 (minimum margin about .038; about 4,300 to 4,800 requests). s.9: k>=2.3 at 147 (about 14,200 requests). s.7: k>=5.5 (about 28,500, over quota) | s.9: k=1 suffices at 147 (4,750). s.7: k=3 (14,200) | k=1 suffices at s.9 and s.7 | the human's acceptance that the claim is about these tasks only; the pool is exploratory (all outcomes seen, tuned arms) |
| Add test_normal (168) to the 147 (315 tasks) | DS-H: k=1 needs 244, 7,900 requests; s.9: k=2 needs 258, 16,700 requests | feasible with k=1 at either profile | feasible with k=1 at either profile | human opens the held-out split. Today it is aggregate-only, with no stored per-task success. Whether it may be used paired is still the human's open question |
| test_challenge (417) | not usable: floor 7% for 2024 models, current floor unmeasured; an absolute margin at s of 0.1 to 0.3 means something different, so relative margins would be needed [I] | same | same | floor pilot, access |
| Other benchmarks in the register (MCPMark 127, Toolathlon 108, tau2 about 114 per domain, BFCL 200 per category; ToolSandbox 1,032, ETAPP 800, DolphinBench 600 are larger) | Mostly 100 to 200 tasks, live services, low success rates | same | same | each needs its own inspection, access and licence; all exploratory under the register |
| Constructed task families with known truth | Unbounded n, but per-pair variance is [U]. If Vrun is .15 to .25, k=1 needs about 470 to 790 tasks [S] | about 210 to 350 | about 120 to 200 | the family, its validity argument, a pre-fixed rule so it does not favour the policy (register's construction safeguards) |
| Stored A1 baseline plus new S runs | Baseline noise floor Vw_A/k_A with k_A=2. Only the 57 dev tasks have DeepSeek A1; train tasks have none | | | any broader use needs new baseline runs |
| Group-sequential, four looks (the review's simulation) [P] | mean n 0.75 to 0.79 of fixed when arms are equal; the maximum n is unchanged | | | saves requests, not pool; spends alpha, so conflicts with estimation-only (INT-T-022) unless declared |
| Two-stage allocation (1 pair of runs everywhere, then 4 more only on tasks not both-pass) [S, fitted latent model, N=147] | s.9-like: RMSE .012 at 246 pair-runs against .020 for uniform k=2 at 294, so about 2x fewer runs, with a small bias (-.002 to -.003). DeepSeek-like: no gain, and a naive version has bias -.017 | | | an estimator pre-declared before use |
| Covariate adjustment (A1 pass-1 outcome plus partial credit, difficulty, number of tests) [F, n=57] | Adjusted R2 about 0 for most OpenRouter and D4 cells; .14 to .16 for DeepSeek H; .39 to .46 for DeepSeek CA. For H, 159 becomes about 135 at k=inf | | | optimistic: adjusted R2 on 57 tasks |
| Partial-credit score (fraction of unit tests passed) [F] | Not more efficient. Relative efficiency for the same harm m (converted as m*(1-q), q=mean credit of failing runs): 0.84 to 5.6, median about 1.3 (needs more tasks) | | | it is a different estimand; a margin in its units would be a new human decision |
| Success-at-2 (pass@2) or pass^2 [F] | Lower or higher variance, but a different construct; a margin of .05 on pass@2 is not the same strictness | | | the thesis would have to define accuracy that way |
| Risk ratio or odds ratio margin | No information gain: same discordant pairs. It re-expresses the margin. For s=.84, m=.05 is RR .94 or OR .72 | | | the human's choice of scale. [P-snippet] a relative scale needs more tasks for unfavourable outcomes and fewer for favourable outcomes |

3. NOISE COMPOSITION [F]
- The review's same-design flip share (mean .137) is run-level noise. Persistence is route-dependent. On DeepSeek, A1 flips between passes in only 7% of tasks and H in about 5%. The 6 cross-arm discordant tasks of A0 are mostly consistent across passes, so they are task-level differences between arms, not noise.
- On MiniMax and GLM-OpenRouter the flip shares are 12 to 29%, mostly run noise (Vw .13 to .26).
- So "temperature-0 non-determinism" is irreducible per run but removable by averaging. Task-level arm-by-task interaction is removable only by more tasks, or by redefining the target as the pool.
- With 19 scenarios, DEFF is cell-specific. DeepSeek cells show .71 to 1.01. The OpenRouter cells show 1.4 to 2.0, and their cross-pass sibling covariances are large. The review's single 1.4 hides this.

4. CONTEMPORANEOUS VERSUS STORED BASELINES
- Variance [F]: a contemporaneous A1 with 2 passes has the same variance as the stored one (Vp + Vw/2 for each arm). Interleaving buys bias protection, not precision.
- What the repo shows about drift:
  - Within the DeepSeek study, A1 requests per task fell from 14.53 to 12.58 between passes (ratio of totals .87). The bill ratio of totals between passes is .72 (variance.json).
  - D4 shows .91 and GLM-OpenRouter .88.
  - The A0 control (10 tasks) has a request-ratio interval of about .90 to 1.12. By my SD-based estimate it cannot detect a within-study-size drift of 13%.
  - For accuracy, a 10-task control has 6 to 13% power against a true drift of .05 to .10. That is the size of the margins under discussion.
  - Refusals were 2 of 124 task runs in December against 0 of 285 in November (one-sided Fisher p .09). The A0 note counts about 120 HTTP 429 rows against 1.
  - Together these show a different route state, not an accuracy drift of known size.
- Cost [F]:
  - The A0 ledger shows 1,628 requests in 10.8 hours, which is 151 per hour. That is neither the 450 per hour of the 8-second floor nor doc 19's 200 per hour.
  - Remaining quota is 40,000 - 16,703 - 1,628 = 21,669.
  - Re-running A1 contemporaneously for A0's design (57 tasks, 2 passes) costs about 1,840 requests (about 12 hours). That is about 1.1 times the cost of A0 itself, and roughly 12 times the 150-request control.
  - The whole remaining quota is about 144 hours at 151 per hour.
- For a margin of .05 to .075, contemporaneous baselines are required if a baseline-period shift of a few points is plausible. For .10 or looser, the stored baseline plus the control is weak but not decisive. [I]

5. SEPARATION
- Infeasible in the current AppWorld pool and design (superpopulation inference, ≤147 tasks):
  - m=.05 at the median Vp. DeepSeek H needs 187 to 244 tasks at k=1 to 3, and 159 even at k=inf. The probability that it fits 147 is 8 to 42%, depending on Vp and DEFF. It is unresolved, not impossible.
  - m=.03 at any k (DS-H k=1 needs about 670 tasks by normal approximation, more exactly).
- Feasible with more runs or a better estimator:
  - m=.075 at s about .84 to .9 (DS-H k=1 to 3: 84 to 135 tasks, 3,500 to 8,100 requests).
  - m=.10 at k=1 to 2 (about 2,000 to 5,900 requests).
  - Covariate adjustment helps only DeepSeek.
  - Group-sequential and two-stage allocation save requests, not tasks.
- Feasible only with new populations or access:
  - m=.05 with comfortable power: test_normal added (315 tasks), constructed families, or new benchmarks.
  - Each of these needs the human's access decision or construction.
- Infeasible under any defensible design:
  - m=0 (true equivalence).
  - A margin smaller than the unmeasurable bias floor of a drifting shared route, where more tasks do not help.
  - Any claim that goes beyond the task population actually sampled.
  - A finite budget does not make a positive margin impossible in principle. At m=.03 with a new population, DS-H k=1 needs about 670 or more tasks, about 22,000 requests, which is the whole remaining quota.

6. ERRORS AND HIDDEN ASSUMPTIONS FOUND
- DEFF multiplies the whole variance including run noise, which does not cluster. This overstates k=1 sizes by about 23% (602 against 464).
- The review's pooled V_p (median .022, mean .036) hides the route split. On DeepSeek V_p is 2 to 4 times larger and repeats help much less. Its repeat tables overstate the benefit of k on the only open route.
- The k=inf floor and "0.05 unreachable" treat Vp as known. Its 10 to 90% interval is wide.
- Doc 19 section 4 costs three arms, including K0, at 38.4 per task-run pair times k. K0 is an outer anchor needing one pass. With two arms, the "over quota" rows become 20,000 (m=.10, s=.7, k=5, n=124; 92% of the remaining 21,669) and 20,500 (m=.075, power .9, k=5; 95%). They are still very large, but not over quota. They also take about 130+ hours.
- Doc 19 uses a quota of 23,300, but 21,669 remains.
- The review's text says "0.05 feasible only at s about .9 with k>=5, DEFF<=1.4" in section 4.2, which gives 211 tasks and exceeds the pool. It conflicts with its own section 6 "not reachable".
- The normal approximation understates exact size at k=1 by 13 to 34%. The review's simulation shows power .56 to .88 at the nominal .8.
- I could not reproduce the review's sequential figures.

7. WHAT WOULD CHANGE MY ANSWERS
- A larger sample estimate of Vp for S on DeepSeek, especially from a design that does not reuse the 57 dev tasks. This is the main uncertainty.
- Paired per-task success on test_normal, if the human allows it.
- Evidence of baseline drift of known size (a larger contemporaneous control).
- A decision that the target is the pool, or an explicit superpopulation of AppWorld-like tasks.
- Per-step or longer-horizon outcome data, or a validated constructed family.

COULD NOT CHECK
- True S-versus-A1 Vp. It is a property of S and is estimated from 57 tasks and 19 scenarios.
- Clustering of run noise within scenarios and time-of-day structure of noise (timestamps not examined).
- Exact power with clustering for k>1 (analytic only).
- D5 paired success (blank by rule) and any test_normal pairing.
- Per-unit-test data beyond counts: I used only counts of tests passed and number of tests, from the dev evaluation.json files already in the workspace (git-ignored local runs; no test names or text).
- The sequential figures of the power review.
- Web: only snippets, 6 searches, [P-snippet]: Miller 2024 (arXiv 2411.00640: paired question-level differences, clustered SE, superpopulation framing); Bowyer et al. 2025 (arXiv 2503.01747: CLT error bars undercover below a few hundred items, consistent with the 19-cluster undercoverage here); scale of the non-inferiority margin changes sample size (PMC8847766 and related); design-based versus superpopulation variance must be declared; blinded sample-size re-estimation in non-inferiority designs can inflate type I error at small n; concurrent versus non-concurrent control and time-trend bias in platform trials. None was read in full.

SCRIPTS (all under /tmp/claude-1000/s/323883559803/scratchpad/power/; run with python3 -I)
- common.py: loader and helpers.
- extract_partial.py: writes partial.csv (counts only).
- q1_cells.py: RD half-widths and DEFF reproduction.
- q1b_components.py: Vw and Vp per cell, binary and partial credit.
- q1c_components2.py: Vp, Vrun, sibling covariance.
- q2_partial_re.py: partial-credit efficiency.
- q3_boot_components.py: scenario bootstrap of Vp and Vw and implied tasks.
- nisize.py: exact paired non-inferiority power and sizes (reproduces the power review's table 4.1).
- q2_designs.py: design tables, DEFF convention check, pool-as-target sizes.
- sim_adaptive.py and sim_adaptive2.py: latent-model simulation of uniform and two-stage allocation.
- q5_covariate_passk_drift.py: covariate R2 and pass@2.
- q4_drift.py: pass-to-pass drift, detectability and Fisher test.
- q6_final_tables.py: probability that the needed tasks fit the pool, doc 19 row recomputation, and scale mapping.

No file in the repository was edited. No API call, no installs, no held-out split opened, no run.
