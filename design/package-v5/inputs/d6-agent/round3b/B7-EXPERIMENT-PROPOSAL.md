# B7: which uncertainties need executable experiments, and a proposal the human can approve or refuse (provisional; nothing here is authorised; no margin, budget or thesis framing is chosen here)

Estimation only. Labels [F] measured by me (outputs `b3`, `b4`, `b7-*`), [F*] from a committed note or the independent reports (their data looks are theirs), [S] arithmetic on measured values, [I] interpretation, [U] unknown. Variances come from the lead's AppWorld per-task vectors (`b7-aw-power-output.txt`), one task family, 57 to 168 tasks per cell, 11 to 16 requests per task.

## 1. What needs a run and what does not
| Uncertainty | Without a run? | Verdict |
|---|---|---|
| T1 direct token term of definitions | yes, done: 2.7 to 4.7% of the pooled bill, 13 to 26% where D ≥ 26k (B1, B4; reproduced) | no run |
| T2 cache cost of a change, rewrite harnesses | yes, done: 0.8 to 1.2% of the bill pooled; 0.12 to 4.8% by harness (B2); latency +0.6 to +3.9 s per change by prefix (B4) | no run |
| T2 for append architectures (vendor claim that appending keeps the cache) | no | one provider probe (a few dollars; nine candidate probes in the architectures review); needs an AUTH |
| T3, T4 sign and size (trajectory length, per-request content) | **no**: B3 shows the two halves of accounts give opposite signs; the interval for requests is about ±35% per tenfold of D | **needs a paired run** |
| Accuracy ("nearly the same") | **no**: no outcome in any log | **needs a paired run** (the thesis objective names it) |
| Large-D (≥ 26k tokens) behaviour | observationally only (46 accounts, confounded by account and harness; sessions that fail before a request are invisible) | **needs a paired run at one large-D anchor** |
| Latency of extra search turns; context pressure and compaction | partly (B4 TTFT; the objectives report) | rides on the same run if cache state and TTFT are logged |
| Real provider billing (write surcharge, TTL, cache price) | no (free gateway; null counts unreported) | the provider probe, or the paired run on one paid provider |
| Per-task success of D5 | yes: re-evaluate saved task databases with the AppWorld evaluator (no API cost; the lead's choice) | free reanalysis |

## 2. What the measured variance allows [S, on AppWorld values]
- Bill, paired log ratio against A1: per-task SD median 0.64 (0.26 to 1.24); scenario ICC median about 0.35 (up to 0.79), design effect median 1.6 (up to 2.6). **A baseline covariate (the task's other A1 pass) removes little**: variance ratio median about 0.93 (0.36 to 1.00; only the low-correlation arms gain), so the lead's "three times fewer pairs" holds only for a few cells.
- Tasks for a 95% half-width on the mean log ratio: ±0.20: 40 raw, 64 with the design effect; ±0.10: 158 and 257; ±0.05: 633 and 1,029 (worst cell SD 1.24: 2,344 and 3,813). **A bill effect of a few percent is not resolvable at AppWorld variance with any feasible task count; effects of 0.15 to 0.25 on the log scale are.**
- Success: discordant share median 0.18 (0.11 to 0.28): ±0.10 needs about 69 tasks, ±0.05 about 277 (up to 540).
- **Break-even instead of a margin:** cost per success is no worse iff the accuracy loss m ≤ s·g (g relative bill saving, s baseline success). At typical D (g ≤ 0.04, s = 0.9) m ≤ 0.036, which needs a resolution near ±0.03: n = 1.96² × 0.18 / 0.03² ≈ 770 tasks. At large D (g 0.13 to 0.26) m ≤ 0.12 to 0.23 and ±0.10 (about 70 tasks) is already informative. **The same budget answers the question where the saving is large and cannot answer it where the saving is small.**
- Tokens per task in AppWorld (A1, pass 1; `b7-aw-tokens-per-task-output.txt`): 11.6 to 15.5 requests; 13k to 31k fresh input; 115k to 310k cache read; 4k to 16k output: about 44k to 125k bill-proxy units per task (K0 about three times the cache read). Budget = tasks × arms × repeats × units × the human's price per unit; the lead converts.

## 3. Proposal (one study; the human approves or refuses; the lead writes the AUTH)
**Study LD (large-D anchor).** Question: at a catalogue of about 26k to 40k definition tokens and sessions of about 10 to 30 requests, what do offering all tools (A1), a deferred/search arm (append architecture where the provider documents it) and a staged/pruned arm do to the bill, to success and to TTFT? Regime: the observed region where the definitions share is 17 to 29% (pooled) and the oracle ceiling 13 to 26% of the bill (B4). Environment: needs scripted success checks and a catalogue of 100 to 300 tools; AppWorld tasks (11 to 16 requests) fit the session length but its catalogue is small, so either distractor tools are added (this changes the task: a stated limit) or another environment is used (TheMCPCompany-like; licence and per-task cost unchecked). I installed and ran nothing.
Estimands per arm against A1, paired by task, cluster = scenario: E1 ratio of mean bills (studentised cluster bootstrap); E2 risk difference in success with the interval shown at m = 0.05 and 0.10 (the human sets m); E3 cost per success; E4 requests, searches and thinking tokens per task (the T3/T4 components); E5 TTFT and end-to-end time. Sample: 100 tasks per arm, two A1 repeats (to measure allowance with the study's own tau), expected half-width of E1 about ±0.16 (SD 0.64, design effect 1.6) and of E2 about ±0.08 at d = 0.18; 200 tasks give ±0.11 and ±0.06. Sequential rule: look at 40, 70, 100 tasks on the E1 half-width only; stop at a half-width of 0.20 or the cap; no look at E2 before the plan is hashed; futility stop if the E1 interval at 70 tasks excludes [−0.35, +0.15].
**Predictions and falsifiers (set before any run, from the logs).**
- LD-1: E1 (staged or deferred over A1) has its point in [ln(0.70), ln(1.10)] = [−0.36, +0.10]. Rationale: the token term cannot exceed the oracle ceiling of 13 to 26%, and T2 to T4 are non-negative under the reviewer's monotonicity assumption; a point below −0.36 would mean menu size shortens trajectories or thinking by more than the token term. **Falsifier:** the 95% interval lies entirely below −0.36 (a behavioural benefit larger than the token term) or entirely above +0.10 (net loss).
- LD-2: E2 lies in [−0.10, +0.05]. **Falsifier:** the interval excludes this range.
- LD-3 (the monotonicity assumption itself): E4 requests per task ratio staged/A1 is within [0.9, 1.2]. **Falsifier:** the interval lies outside; this would show the sign of T3 directly. (Structural arms in D4 moved requests by about −32% with tokens +36%: both signs occur.)
- LD-4: at the deferred arm's first search, TTFT change is under +1 s at a prefix under 30k and over +1 s above 30k (the B4 event-study gradient). **Falsifier:** the reverse.
**Negative control (small D, about 2k tokens):** E4 and E2 only; E1 is not powered (the ceiling is below 1%).
**Not run unless approved:** the provider probe for append against rewrite (one provider, identical prefix after known gaps and with an appended against a rewritten tool block; cents to a few dollars).

## 4. Decisions that are the human's
Whether accuracy is a constraint or an objective; the margin m (the break-even curve above shows what each saving can afford); the budget cap and the price per unit; the environment and whether adding distractor tools is acceptable; whether to fund LD at all given that the typical regime (g ≤ 0.04) cannot be resolved by any feasible run; the thesis framing (regime-indexed or policy-evaluating).

## 5. What I recommend not claiming from reanalysis
A negative result for "typical" regimes (only the token term is small there); that repricing decides the policy; that the behavioural channel is small (B3: not identifiable at the 2% scale); any statement about accuracy.
