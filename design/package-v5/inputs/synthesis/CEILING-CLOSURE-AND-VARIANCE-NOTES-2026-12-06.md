# Two free analyses on existing data: does a ceiling bound the bill effects that matter, and which run-to-run variance does the stand-in carry (lead, 2026-12-06; INT-T-116, AUTH-071 amendment 5; no model request)

Both analyses read committed files only (`inputs/d6/aw-vectors/aw-per-task-vectors.csv`, `scripts/power/partial.csv`). Scripts and outputs: `scripts/ceiling/decompose.py` and `decompose.stdout.txt`; `scripts/power/reconcile_vw.py` and `reconcile_vw.stdout.txt`. Labels: [F] computed from a named committed file by the lead (the lead's own script; not independently reviewed), [I] interpretation, [U] unknown. The cells overlap in tasks (the same 57 dev tasks recur across studies), so counts of cells are descriptive, not independent evidence.

## 1. Does a ceiling on direct token savings bound the effects that matter?

**Why the question.** The roadmap's entry test for a mechanism was a best-case ceiling from the share of the bill that definitions occupy (3.7% pooled in logged regimes; mutation 1.2%). The human asked whether such a ceiling bounds behavioural change, accuracy, retries, reasoning and task completion (REQ-U1206-05).

**Argument [I].** For a fixed trajectory the bill is a sum over requests of priced token components, so a change of the offered tools changes it through (T1) the definitions' tokens in every request, (T2) cache breaks when definitions change, and, only because behaviour responds, through (T3) the number of requests (searches, retries, loops, recovery turns), (T4) output and reasoning tokens, and (T5) completion: failed and capped tasks still cost, and a lower success rate raises the bill per solved task. A ceiling from the definitions' share bounds T1 and part of T2 **on a fixed trajectory**. It bounds nothing about T3 to T5, which can move the bill in either direction. D6 says the same of repricing: it can show a lever cannot save more than its ceiling, not the sign of a net effect (`D6-ROUND3-REPORT.md` section 4, H-C).

**Test on the stored AppWorld runs [F].** For each arm against its study's A1 (same tasks, mean over passes; reference units; failures, capped tasks and retries inside), the pooled ratio A splits exactly into a **request ratio** (behavioural) and a **bill-per-request ratio** (prompt composition, cache, output). Results over the 18 arm-against-A1 cells that are not K0 (K0 is the all-tools arm whose direct term is the point):
- The request ratio differs from 1 by more than the 3.7% definitions ceiling in **16 of 18** cells, and by more than 10% in 10 of 18 (median absolute log 0.133, range 0.020 to 0.533).
- The same design run twice (pass 2 against pass 1, 12 cells) moves the pooled bill by a median absolute log of **0.158** (0.026 to 0.441) **with nothing changed**: about four times the ceiling.
- The arm effect itself has median absolute log 0.103 (0.004 to 0.782); the bill-per-request ratio has median 0.270.
- Capped (runaway) tasks carry up to 58% of an arm's bill (PS on D5; 48% on D4 against 8% for A1) [F, same file]; behaviour, not definitions, produced that.
- **Accuracy changes the cost per solved task by a lot:** in 16 cells with per-task success, bill per success differs from A by up to about 33% (MiniMax KS-60: A 1.05, bill per success 1.40, accuracy −0.22; MiniMax H: A 1.03, 1.25, −0.16; GLM CA: A 0.52, 0.46, +0.11). The sign of the contrast flips in 1 of 16 cells (GLM PS: A 1.02, 0.98).

**Reading [I].** A ceiling is **not** a valid closure criterion for a mechanism. It tells what the direct term cannot carry; in these runs the behavioural terms are larger than the ceilings, so a mechanism that pays does so, or fails to, through requests, loops and completion. A ceiling can support a narrower statement only: "the direct-token term alone cannot make this mechanism pay in this regime", which tells the experiment what to measure (requests, searches, reasoning tokens, capped tasks, success per task), not whether to run it. The valid closure criteria are (i) a measured net effect with its interval against the smallest effect that would change a consequential decision, or (ii) a bound on **each** term, including the behavioural ones, from experiments or from logs that carry behaviour. For the large-D corner, D6 already states that repricing "fails to settle sign".

**Limits.** The arms differ in more than exposure (PS has a predictor call, CA writes code), so this shows the general point, not the size of any one mechanism's behavioural term; the per-request ratio mixes definitions and history; A1 differs by study; the 57 tasks recur; the committed vectors have no first-request size, so the direct term per arm is not separated here (it would need the prompt of the first request). [U] The behavioural term for a changing-subset policy is unmeasured.

## 2. The stand-in's run-to-run variance: which reading is right?

**The conflict.** R3 gave, for DeepSeek H against the stored A1, Vp 0.050, Vw 0.027 and a 45% persistent share; the challenger R5 found a within-arm run variance of 0.061 instead. These are two estimators of the same quantity under the model E[Var(D)] = Vp + wA + wX, E[Cov(D1, D2)] = Vp (independent arms and runs).

**Result [F].** Vp-hat = 0.0498. (a) The empirical residual Var(D1) − Vp-hat = **0.0266** (R3's number); (b) the model's within-arm noise wA + wX = 0.0351 + 0.0263 = **0.0614** (R5's number; it gives the 45% share, 0.0498/(0.0498 + 0.0614)). R3 therefore combined the residual (a) with the share from (b). For PS and CA the two readings agree to 0.001, so the model holds there. For H they differ by 0.035; a scenario bootstrap puts the gap at −0.035 (2.5% −0.106, 97.5% +0.001): in 79% of resamples the residual is smaller, and zero sits at the edge of the interval.

**Tasks needed (one-sided 0.025, power 0.8, normal approximation, true difference 0, margin m, k runs per arm):**
| m | k=1 (a / b) | k=2 (a / b) | k=3 (a / b) | k=infinity |
|---|---|---|---|---|
| 0.05 | 240 / 350 | 199 / 253 | 185 / 221 | 157 |
| 0.075 | 107 / 156 | 89 / 113 | 82 / 99 | 70 |
| 0.10 | 60 / 88 | 50 / 64 | 47 / 56 | 40 |

**Reading [I].** Reading (b) is the model-consistent one and the one that agrees with PS and CA; reading (a) is an empirical residual from 57 tasks that is smaller than its model value by an amount at the edge of the sampling error. **Neither is chosen for convenience:** the sizes are reported as the range (a to b). At margin 0.05 the range is 185 to 350 tasks for k=1 to 3 against at most 147 in the pool (and 157 at k=infinity); the previous statement "0.05 is not reached at the central estimate" holds under both readings. Which reading is closer to the truth is a question for a larger independent sample, not for the convenience of the pool. [U] Whether the stand-in's variance transfers to a built policy.
