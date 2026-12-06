# A scientific justification of an accuracy-preservation standard, independent of the task pool, quota and budget (lead, 2026-12-06; ROADMAP 2.3, H1; INT-T-117, AUTH-071 amendment 6; existing data only, no model request)

**Status.** The human did not choose a numerical margin and asked for the standard's justification to be established independently of the pool, quota and budget. This note derives the standard from what "nearly the same accuracy" is for, shows that the numerical margin is a function of one quantity that only a deployer, the supervisors or the human can state, and demonstrates the reporting on stored cells. **No number is chosen.** The script is the lead's own, not independently reviewed: `scripts/accuracy/net_cost_phi.py`, output `net_cost_phi.stdout.txt`. Labels: [F] computed, [I] interpretation, [S] speculation or illustration, [U] unknown.

## 1. What the standard is for
The thesis claim is a bill reduction "with accuracy nearly the same". A reduction in the bill is worth having only if the user is not left worse off, and a user is worse off when a task fails. So the standard must say how much failure a given saving can pay for. That is a statement about the user's cost of a failure, not about a task pool.

## 2. Derivation [I]
Let b be the baseline's mean bill per attempt, s its success rate, and let a policy X have bill ratio A (pooled, failures inside) and success s − d (d is the accuracy loss). Let a failure cost the user φ·b (φ = the cost of a failed task in units of one baseline attempt's bill; φ includes rework, review time and harm). The expected cost per task is bill + φ·b·(1 − success). Then X is preferred to the baseline if and only if

**d ≤ (1 − A) / φ**   (equivalently A + φ·d ≤ 1).

Two limiting valuations bracket it:
- **Retry valuation** (a failure only means running the task again at the same price, φ = 1/s, about 1.1 to 1.4 for success 0.7 to 0.9): d ≤ s(1 − A), the cost-per-solved-task break-even already in the roadmap (J1). For A = 0.8 and s = 0.85 the tolerable loss is 0.17.
- **High-stakes valuation** (a failure is worth many attempts: a human must detect and repair it, or it is silent): φ = 30 gives d ≤ 0.007 at A = 0.8, and φ = 100 gives 0.002. [S] Illustration: an attempt costs a few cents at the reference prices of the AppWorld cells (the mean bill of an A1 task is about $0.02 to $0.10); a minute of a person's time is worth more than that, so a repair that takes several minutes is φ of the order of 10 to 1,000.

**Consequence.** There is no deployment-independent number. A defensible standard has the form "accuracy is preserved at valuation φ if the estimated net-cost difference is at or below zero", and the reported result is **the window of φ for which the policy is shown to pay**, with its interval. The margin of a conventional non-inferiority test is the special case d = (1 − A)/φ at one chosen φ and the observed A; choosing d first and then looking at A would be circular (the roadmap's J1 warning), so the margin is never pre-declared on its own.

## 3. What it demands, and what it does not [I]
1. **The requirement on evidence follows from φ and the saving, not from the pool.** At φ = 3 and A = 0.8, a loss above 0.067 cancels the saving; at φ = 30 it is 0.007. The accuracy comparison must be precise enough to put the *interval of the net-cost difference* on one side of zero for the φ of interest. With a per-task variance of about 0.1 (the stored cells; 0.03 to 0.29 by regime, VARIANCE note), a half-width of 0.007 needs about 7,800 task-runs and 0.067 about 90. A claim at high φ therefore needs evidence no benchmark pool of the size we have can supply; this is a fact about the claim, and the principle says it must be stated as a limit of what can be established, not hidden by a smaller φ.
2. **The standard does not restrict the claim to a favourable φ.** Reporting the whole φ axis (or a stated set: retry valuation, a moderate and a high-stakes one) prevents a choice of valuation that happens to fit the data. The choice of which φ the thesis *asserts* is a scope decision (supervisor question S5, now phrased as "what does a failed task cost, in a deployment you care about, relative to its token bill?").
3. **Difficult cases stay inside:** failed, capped and refused tasks are counted as failures with their bills, in both terms. Subgroup or severity-weighted failure costs are a refinement (φ may differ by task type); they must be declared before the data, not chosen after.
4. **Estimand and unit.** The unit is the task attempt scored by the benchmark's executable tests; the net cost is the paired per-task difference averaged over tasks, with scenario clusters; the same estimator reports the accuracy difference and the bill ratio beside it. Pass@k or partial credit are different estimands and need their own φ.
5. **Run-to-run noise (J2) is a limit of detection, not a justification:** a difference below the baseline's own pass-to-pass discordance (about 0.14 on a single task) cannot be told from noise in one run; averaging over tasks reduces it by the sampling formula, not by redefining the standard.

## 4. Demonstration on stored cells [F, descriptive; cells overlap in tasks]
Net-cost difference (policy − A1) in units of A1's mean bill per task, at φ = 0, 1.2, 3, 10, 30, scenario-bootstrap 95% intervals (full table in the stdout):
| cell (vs A1, mean over two passes unless noted) | A | accuracy difference | net cost at φ = 0 | at φ = 3 | at φ = 30 |
|---|---|---|---|---|---|
| GLM CA (main) | 0.52 | +0.114 | −0.48 [−0.63, −0.25] | −0.82 [−1.23, −0.34] | −3.9 [−7.7, +0.0] |
| DeepSeek PS (D5 pass design) | 0.79 | +0.061 | −0.21 [−0.46, 0.00] | −0.39 [−0.82, −0.05] | −2.05 [−4.49, −0.08] |
| MiniMax CA | 0.75 | −0.026 | −0.25 [−0.54, +0.31] | −0.17 [−0.62, +0.43] | +0.54 [−2.53, +3.33] |
| MiniMax H (stand-in) | 1.03 | −0.158 | +0.03 [−0.11, +0.21] | +0.50 [+0.16, +0.85] | +4.76 [+1.44, +8.26] |
| MiniMax KS-60 | 1.05 | −0.219 | +0.05 [−0.12, +0.27] | +0.71 [+0.34, +1.13] | +6.63 [+3.17, +10.04] |
| GLM PS (main) | 1.02 | +0.026 | +0.02 [−0.17, +0.29] | −0.06 [−0.50, +0.39] | −0.77 [−4.28, +2.94] |
**Reading [I].** (i) For GLM CA and DeepSeek PS the policy pays at every φ shown: the standard is satisfied without a margin because accuracy did not fall. (ii) For MiniMax CA the saving (A = 0.75) is shown at φ = 0 only with an interval that includes zero, and at φ = 10 the point estimate crosses zero: the answer to "does it pay" **changes with φ and is unresolved at the sample size**; the break-even φ\* is 9.4. (iii) For MiniMax H and KS-60 accuracy fell, A did not, and the policy is worse than the baseline at every φ above about 1. A single margin chosen before looking would have decided (ii) arbitrarily; the φ-window states exactly where it flips. (iv) No cell yields a statement "accuracy preserved at high φ": the intervals at φ = 30 are wide (a failure of one task in 57 shifts net cost by a large amount).

## 5. What remains a value judgement, and the proposal [I]
- **Settled by derivation (methodological, mine):** the form of the standard (net-cost difference as a function of φ with the accuracy difference and bill ratio reported beside it); the estimand and the clustering; difficult cases inside; the φ-window as the reported result; no margin pre-declared on its own.
- **Not settled (needs the supervisors or the human, ROADMAP H1):** which φ the thesis asserts. Options for the human to put to the supervisors: (a) only the retry valuation (φ ≈ 1/s) and an explicit statement that high-stakes valuations are outside the claim, a **declared limit**; (b) a set of three valuations reported side by side; (c) a valuation tied to a stated deployment of interest. Each makes a different amount of evidence necessary (item 3.1). The lead recommends (b) as the default reporting and asks for the supervisors' view on the asserted φ; the recommendation is about reporting breadth and is not a margin.
- **Not done here:** no sample size is fixed (it depends on φ, A and the arm's own variance measured in its experiment; VARIANCE note), no stored data are used to set φ.
