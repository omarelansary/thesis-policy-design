---
type: "results-analysis"
status: "draft for the human and supervisor; independent audit applied (inputs/rq/ws6/audit/AUDIT.md: 6 must-fix and 12 should-fix findings, all addressed); sections 13 to 16 added afterwards, not audited; post hoc analysis of the pre-registered held-out runs; nothing here is approved or final"
author: "lead (synthesis of six WS6 analyses, with the lead's own checks)"
date: "2026-12-19"
frozen_headline: "HELDOUT-RESULTS-2026-12-18.md (pre-declared estimates; unchanged, corrected where section 8 says so)"
---
# What the tool-exposure policy does on held-out tasks, why it works, and how sure we are

**Purpose.** The pre-declared analysis gave a headline: ratios, intervals and a decision rule. This note explains that headline.
- What the policy changes in the agent's behaviour.
- Where the saving and the accuracy change come from, on each model.
- Which parts of the policy carry weight.
- How strong the evidence is.
- Which measurements in the frozen note were wrong.

**Reader.** Supervisor and thesis reviewers who know LLM agents and basic statistics, but not this project's history.

**Status of the analyses.** The headline estimates were pre-declared. Everything else here is post hoc and exploratory. Each analysis has its own report, scripts and JSON under `inputs/rq/ws6/<analysis>/` (index in appendix A). Everything runs offline with no model request.

## 0. The answer in five sentences
1. On all three models, the policy makes tasks cheaper by **removing turns**: mostly tool-search turns on the design models, login-loop turns on GLM. Agent requests per task (predictor call excluded) fall to 0.79 of the default (DeepSeek), 0.74 (gpt-oss) and 0.38 (GLM). Each remaining request costs more: about 1.1 times on the design models and 1.8 times on GLM.
2. The saving is **8% on DeepSeek** (resolved) and **10% on gpt-oss** (a point estimate, not resolved under the pre-declared estimator, whose upper limit is 1.006; the typical-task and cost-per-solved-task measures are resolved, but both are post hoc). On GLM it is **29%**.
3. **No accuracy loss was observed on any model.** The lowest lower limit is −0.012 (DeepSeek). Accuracy is higher where the default agent breaks down on the search-and-call protocol: gpt-oss +0.074 [0.012, 0.137], and GLM +0.432 [0.360, 0.504], almost all of it from tasks where GLM's default agent never manages a tool call.
4. The **execution-control component has no demonstrated function on held-out tasks.** Its development estimate (15% saved, no success lost) shrank on held-out tasks to about 4% saved. In a replay, it stops tasks that would have succeeded.
5. So the evidence supports **"exposure lowers the bill with no observed accuracy loss on every model tested"** (resolved on DeepSeek and GLM, probable on gpt-oss). It does not support **"selecting components per model adds value beyond exposure"**. The frozen decision rule required the second claim. Even if the observed effects are real, it had only about a 0.07 to 0.19 chance of passing at this sample size (section 7.3).

## 1. Setup and definitions
- **Task.** AppWorld test_challenge, held out: 139 scenarios × 3 variants = 417 tasks. Each was run once per arm, at temperature 0, through the university API.
- **Scenario.** A task template; its 3 variants share apps and structure but differ in data. A **task-pass** is one run of one task in one arm.
- **Models.** Two were used to design the policy: DeepSeek-V4.1-Flash and gpt-oss. GLM-5.3-Flash was not, and serves as a generality check.
- **Bill.** Fresh input tokens + r × cached input tokens + w × output tokens, with reference r = 0.08 and w = 4. Prices enter only through r and w, so the results can be re-read at any provider's price ratios (section 7.1). A contrast is a **ratio of sums**: total bill of arm A over total bill of arm B on the same task-passes. Below 1 means A is cheaper.
- **Intervals.** 95%, percentile bootstrap that resamples scenarios (B = 2000). "Resolved" means the whole interval lies on one side of 1. Accuracy is the paired difference in task success.

**What each arm does (mechanism table).**
| Component | What it decides | Decided by | When | Input | On failure |
|---|---|---|---|---|---|
| **A1 (default)** | Fixed: 17 tools are always declared (app logins, supervisor tools, `tools__search`, `tools__call`). Every other app tool must be found by search and called through the `tools__call` wrapper. | fixed rule | design time | — | the agent searches again or calls the wrong tool |
| **Exposure** (in H = `pol_nocon`, and in `pol`) | Which app tools to declare directly in addition to A1's 17 (about 9 more; 22 to 32 declared) | a **predictor call**: one model request without tools before the task starts, reading the instruction and the app list | per task, before the first agent step | instruction, app descriptions | the agent falls back to search and wrapper, as in A1 |
| **Control** (`guard-safe`, in `pol` on DeepSeek only) | Whether to stop the run: at step 44, at a reference bill of 600k, after 20 all-error requests, or after 4 text-only requests | fixed thresholds chosen on development tasks | before every agent request | step count, running bill, error and text-only counts | a stopped run is a failure |
| **Per-model selection** | Control on for DeepSeek, off for gpt-oss | the lead, from development evidence (POLICY-V0) | design time | development results | — |

So `pol` = exposure + control on DeepSeek, and `pol` = exposure only (= H) on gpt-oss and GLM. Ablations, each on the first 20 scenarios: control alone on DeepSeek (`pol_noexp`), and control forced on for gpt-oss and GLM (`pol_forcectl`).

## 2. The results at a glance (corrected grading; section 8)
| Model, contrast | Bill ratio, frozen estimator | Typical task (geometric mean of per-task ratios) | Cost per solved task | Accuracy A vs B, paired difference |
|---|---|---|---|---|
| DeepSeek pol / A1 | **0.919 [0.868, 0.975]** | 0.921 [0.872, 0.976] | 0.895 [0.827, 0.972] | 0.830 vs 0.808, **+0.022 [−0.012, 0.054]** |
| DeepSeek H / A1 (exposure alone) | 0.947 [0.899, 0.995] | — | 0.928 [0.855, 1.002] | +0.017 [−0.019, 0.053] |
| DeepSeek pol / H (control given exposure) | 0.973 [0.918, 1.037] | — | 0.964 [0.881, 1.053] | +0.007 [−0.029, 0.044] |
| gpt-oss pol / A1 | **0.904 [0.817, 1.006]** | 0.873 [0.810, 0.944] | 0.736 [0.592, 0.915] | 0.401 vs 0.326, **+0.074 [0.012, 0.137]** |
| GLM pol / A1 | **0.709 [0.634, 0.792]** | — | 0.321 [0.256, 0.397] | 0.789 vs 0.357, **+0.432 [0.360, 0.504]** |

Sources:
- Bill ratios: the frozen outputs.
- Geometric means: `ws6/bill-anatomy`.
- Cost per solved task and accuracy: `tools/rq/ws6_corrected.py` and `ws6_cps.py`, outputs in `ws6/data/`.
- The geometric mean and cost per solved task are post hoc estimands.
- Bill intervals are the frozen ones. The audit's independent bootstrap reproduces them to within 0.003.

## 3. Mechanism 1: exposure replaces search turns with direct calls
**Where the saving comes from** (`ws6/bill-anatomy`, `ws6/trajectories`):
- **The saving is all in the number of agent requests** (the predictor call excluded).
  - Requests per task, pol/A1: DeepSeek 0.786 [0.753, 0.821], gpt-oss 0.738 [0.689, 0.787], GLM 0.375 [0.337, 0.419].
  - The bill per request is *higher* under the policy: about 1.10 on DeepSeek, 1.14 on gpt-oss, 1.8 on GLM.
  - The policy does not shrink prompts or improve caching. Its cache-hit share is lower, because a task-specific tool list breaks the shared prompt prefix: the first request's cached share falls from 0.65 to 0.36 on DeepSeek.
- **On the design models, the removed requests are mostly searches.** Searches per task, A1 to pol: DeepSeek 9.0 → 3.3, gpt-oss 8.2 → 0.8. Across tasks, each search fewer goes with 1.6 [1.4, 1.9] fewer requests on DeepSeek. That is a cross-task slope, not an intervention effect.
- **GLM's saving is loop prevention, not search removal.** 93% of its request saving is in tasks where A1 looped on login. Per task, setup turns save 55k bill units and search turns 4.8k (audit recomputation). GLM's searches fall only from 4.2 to 1.0. gpt-oss never makes two calls in one turn, so each search costs it a full request. Its first real work call comes at turn 4.4 instead of 10.1.
- **The policy pays up front and saves later.** In requests 0 to 9 it costs 11 points of A1's bill on DeepSeek (13 on gpt-oss, 18 on GLM). From request 10 on it saves 19 (23, 47) points. The up-front cost has three parts:
  - **Predictor call:** 6.2% of the policy bill on DeepSeek, 7.2% on gpt-oss and 4.9% on GLM. 89 to 96% of its output is hidden reasoning (about 2,000 tokens per call on DeepSeek).
  - **A larger tool list:** each declared tool costs 178 tokens on DeepSeek.
  - **A cold first request.**
- **A cheaper predictor is the largest untested lever.** This is arithmetic on the observed runs with behaviour held fixed, a projection rather than a measurement. Without the predictor's cost, pol/A1 would be 0.863 [0.816, 0.916] on DeepSeek and 0.839 [0.753, 0.940] on gpt-oss. Removing only its reasoning tokens gives about 0.87 on both.

**How good the predicted tool set is** (`ws6/policy-internals`). The gold sets are proxies; validated on train tasks, they come within 1 to 4 points of true recall.
- **Recall.** Held out, the seeds cover about 0.80 of the needed tools (DeepSeek 0.83, gpt-oss 0.80, GLM 0.86) against a gold set the size of the reference solution. Against the larger majority gold set, the floor is 0.69 to 0.76 (DeepSeek 0.755). Both are proxies. The train figure of 0.96 uses the true required APIs.
  - Recall falls with task size: 0.97 for tasks needing 3 or fewer tools, 0.70 for 7 or more.
  - It falls with app count: 0.85, 0.76 and 0.67 for 1, 2 and 3+ apps.
  - Held-out tasks are larger: 134 of 417 need 3+ apps, against 6 of 90 in train.
- **The most-missed tool** is `phone__get_current_date_and_time`, missed in 237 of 456 DeepSeek needs. A1 spends a search turn on it in 62.5% of task-passes.
- **What the predictor does well.** App precision is 0.985. History-based and retrieval alternatives reach recall 0.015 and 0.35 on these apps. Of the predictors tried, only the model-based one gives useful recall.
- **On gpt-oss, recall goes with accuracy.** This is an oracle split: the gold set is built from successful runs, so the split is confounded with task ease. The gain over A1 is +0.256 [0.129, 0.384] where the seeds cover the gold set, and +0.033 [−0.040, 0.107] where they do not.

## 4. Mechanism 2: the accuracy gains are rescues from a protocol failure
Counts, p-values and splits in this section use frozen grading unless marked. The 33 regraded task-passes (section 8) move them by at most a few tasks.

**GLM** (`ws6/accuracy-anatomy`, `ws6/trajectories`):
- **The failure.** In 231 of 417 A1 task-passes (55.4%), GLM never calls a tool through the `tools__call` wrapper. All 231 fail, 230 of them at the 50-step cap, stuck in an identical-call **login loop** (median 49 logins). Trajectory example: in `scgl-c1-a1-p1-c35`, task `8a13317_2`, the model writes "I notice the tokens keep regenerating" before each of 46 logins.
- **Where the policy's effect sits.** On those 231 tasks the policy succeeds 0.771 of the time (corrected grading). That accounts for **0.427 of the +0.432** difference. On the 186 tasks where A1 uses the wrapper, accuracy is about equal (+0.011 [−0.051, 0.072], frozen grading) and the bill ratio is 0.849 [about 0.745, 0.995] (audit recomputation).
- **The mechanism** is that declared tools can be called directly, so the wrapper protocol is avoided. The policy declares the needed tools and avoids the wrapper in 62% of tasks. Where it still has to search, it loops too: 18 capped loop runs (4.3%).
- **The GLM effect is not constant over time.** A1 never used the wrapper in 88% of the first 20 scenarios (14 Dec) and in 38 to 58% of later blocks. The paired gain per block ranges from +0.22 to +0.67, and all blocks are above 0. A development replicate shows the same failure (28 of 30 capped). The +0.43 is therefore a mixture: a time- or state-dependent failure rate of the default, times a near-complete rescue. Only the rescue is a property of the policy.

**gpt-oss:**
- **Robustness.** The +0.074 survives a scenario sign-flip permutation (p = 0.021) and trimming of the scenarios with the largest gains.
- **Where it sits.** It lies almost entirely in tasks that need no purchase: +0.108 on those 279 tasks, against +0.007 on the 138 tasks whose ground truth requires an Amazon order (corrected grading). Frozen grading gives +0.115 [0.039, 0.194] and 0.000 [−0.101, 0.101].
  - On order tasks, both arms fail on payment-card and address selection. gpt-oss guesses ids, producing 354 "does not belong to you" or "does not exist" errors over 128 attempting task-passes, against 1 on DeepSeek.
  - The exposure cannot fix a reasoning error with the right tool.
- **What converts.** Of the 77 tasks only the policy solves, 61 were A1 "completed but wrong" and 14 were A1 caps. "Not a direct tool" errors fall from 1.66 to 0.32 per task.
- **Run noise is large.** Only 66% of A1 successes are repeated by pol.

**DeepSeek.** The default rarely fails on protocol, so there is little to rescue.
- Net accuracy is +0.022 [−0.012, 0.054].
- The scenario permutation p-values (pol/A1 0.14, pol/H 0.60, H/A1 0.39) show no accuracy difference distinguishable from run-to-run noise. "Not shown to differ" is not "shown equal".
- One failure mode is untouched by any arm: **fabricated access tokens**. 4.5% of tasks have 3 or more HTTP 401 errors in every arm. 98% of the failing calls used a token the environment never issued. These tasks account for 16 of the 36 policy stops.

**The general picture across models** (`ws6/heterogeneity`). Every pol/A1 contrast splits into three parts:
| Part | Tasks | DeepSeek | gpt-oss | GLM |
|---|---|---|---|---|
| **Clean saving** | both arms completed | 0.903 [0.858, 0.951] (n = 360) | 0.879 [0.809, 0.958] (343) | 0.769 [0.694, 0.848] (172) |
| **Rescue** | A1 capped, pol completed | 0.55, accuracy +0.75 (16) | 0.52, +0.31 (45) | 0.60, +0.79 (226) |
| **Overrun** | A1 completed, pol capped or stopped | 1.53 (16) | 2.68 (21) | 2.45 (9) |

- The ratios are pol/A1 bill ratios.
- Almost the entire accuracy gain is the rescue term. The strata are defined by outcomes, so that is partly true by construction; the split is descriptive.
- On DeepSeek the three parts cover 392 of 411 tasks. The other 19 (policy stopped, A1 capped) add +0.4 points of A1's bill.

**An interpretation, from three models and untested.** The effect appears largest where the default fails on its own protocol. GLM's default never gets a call through the wrapper in 55% of tasks, and GLM saves 29%. gpt-oss (10%) and DeepSeek (8%) do not differ beyond noise.

## 5. The execution control has no demonstrated function on held-out tasks
- **Realised.** The control fired on 36 of 412 DeepSeek pol task-passes: 28 at step 44, 5 on budget, 2 on error loops and 1 on text-only.
  - On the stopped tasks, the H twin succeeded 16 times and the A1 twin 12 times.
  - pol/H is 0.973 [0.918, 1.037] on bill and +0.007 [−0.029, 0.044] on accuracy.
  - Against A1, the stopped tasks net −2.9 points of A1's bill: −3.3 where A1 completed and +0.4 where A1 capped. Stops are selected from bad draws, so these twin comparisons cannot measure the saving. The replay below is the valid estimate.
  - The bill-anatomy report credits +4.0 points to the control. Those points belong to tasks where the control never acted.
- **Replay of the rule.** This reconstructs what the rule would have done on arms without control, which avoids selecting on bad runs. On the control-off DeepSeek runs (H), guard-safe saves **3.75% [2.1, 5.6]** of the bill and cuts 9 of 339 successes, each 1 to 5 requests from finishing.
  - The replay reproduces all 53 recorded policy stops exactly.
  - An oracle sweep over thresholds finds no rule that saves more than a few percent without losing successes. In sample, the frontier of rules that lose no success saves at most 1.2%. A rule chosen with each scenario held out saves 1.7% and loses 3 successes.
  - **The only efficient signal is error loops.** "≥ 20 all-error requests" never hit a success: 0 of 23 gpt-oss pol runs and 0 of 15 gpt-oss A1 runs that reached it.
- **Why the development claim did not transfer.** Development estimated a 14.8% [2.6, 27.1] saving with 0 of 660 successes lost.
  - Held-out capped runs are cheaper than development ones: about 470k against 721k bill units per run (the arms behind the two figures differ slightly).
  - The hard cap at step 49 leaves a step-44 rule only 5 requests to cut.
  - One reading is that development's whole-bill savings came from removing a runaway tail that held-out tasks have less of: A1's capped tasks were 43% of its bill in development and 24% held out. A winner's-curse reading cannot be separated from it, because the thresholds were chosen on the same development tasks.
- **Ablations.** Forced control on gpt-oss lost a net 8 of 60 successes. At most 3 of those losses come from the 11 stops; the rest is run noise. The 20-scenario factorial on DeepSeek cannot test the control at all: control acted on 1 of 60 tasks, and those scenarios had no runaways.

**Verdict on per-model selection.** Choosing control per model is neither shown to help nor shown to hurt. Resolving pol/H at its observed size would need about 1,400 scenarios (section 7). In the lead's judgement, the control did not earn its complexity on these tasks. An error-loop guard is the only part with a zero-loss region.

## 6. Where the policy helps: heterogeneity
(`ws6/heterogeneity`, 112 permutation tests over 170 subgroup cells)
- **No task attribute reliably modifies the effect.** 11 tests reach p < 0.05, against 5.6 expected under no effect, and none survives a false-discovery correction (smallest q = 0.21).
  - The one coherent pattern is that **savings shrink as the reference solution gets longer**. On GLM, by code-lines tercile: 0.55, 0.66 and 0.87. Pooled over models: +0.071 per SD of log API calls (SE 0.023).
  - This matches the falling predictor recall in section 3.
- **The per-task effect is mostly run noise, not a property of the scenario.**
  - Within-scenario consistency (ICC) of the per-task log bill ratio is 0.16 on DeepSeek, 0.13 on gpt-oss and 0.35 on GLM, while the task's own A1 bill has an ICC of 0.77.
  - Between pol and H, which differ only by a rarely acting control, 74% of task pairs differ by more than 10% in bill. The predicted tool set is identical in only 28% of tasks, despite identical predictor input at temperature 0.
- **The per-scenario effect does not transfer across models.** Scenario-level correlations are 0.01 (DeepSeek–gpt-oss), 0.04 (DeepSeek–GLM) and 0.29 (gpt-oss–GLM).
- **Overruns cannot be predicted in advance.** Tasks with ratio > 1.5 make up 10.5% on DeepSeek, close to the 9.6% between pol and H. A classifier using only information known before the run gets AUC about 0.5.
- **The policy never needs to be switched off per task.** Leave-scenario-out rules on instruction and predictor features choose pol for 91 to 99% of tasks and match always-pol. The per-task oracle (0.75 of A1 on DeepSeek) is selection on run noise, not a deployable gain.
- **An apparent pattern to avoid reporting.** Sorting tasks by A1's own bill makes the policy look as if it hurts light tasks and saves on heavy ones; that is regression to the mean. With heaviness measured independently (from the other models' A1 bills), savings are **larger on light tasks** (DeepSeek 0.81 rising to 0.98).
- **Cross-model summary** (random-effects meta-analysis, labelled as a summary):
  - Two design models: bill 0.916 [0.870, 0.964], I² = 0%. Accuracy +0.041 [−0.008, 0.091] with corrected grading; frozen grading gives +0.046 [0.001, 0.090].
  - All three models: 0.842 [0.725, 0.979], I² = 88%. GLM differs in kind and is reported separately.

## 7. How sure we are
### 7.1 Robustness of the headline (`ws6/statistics`, `ws6/bill-anatomy`)
- **DeepSeek pol/A1 is robust to the estimator, with known limits.**
  - The upper limit is 0.974 to 0.979 across six interval methods, and the randomisation test gives p = 0.006 (Holm-adjusted over the three primary bill contrasts, p = 0.016).
  - Bayesian bootstrap: P(ratio < 1) = 0.997, P(< 0.95) = 0.87.
  - Dropping the 10 largest savers and the 10 largest losers leaves 0.923 [0.890, 0.959].
  - The saving holds over 70% of the price grid (r 0.01–1, w 1–8) and is never resolved dearer. At w = 4 it is resolved for r ≥ 0.04.
  - Known limits, from the frozen note:
    - not resolved at r = 0.025 (0.958 [0.908, 1.017]);
    - not resolved under the cold-first bound (0.961 [0.909, 1.017]);
    - with missing cells counted as failures at their accrued bill, the upper limit reaches 0.998 to 0.999;
    - 8 cells are missing, 5 of them in the policy arm (matched n = 411).
- **gpt-oss pol/A1 sits on a knife-edge for the tail-weighted estimator.**
  - The upper limit ranges from 0.994 to 1.023 by method. The randomisation test gives p = 0.051 two-sided; Holm-adjusted, p = 0.116.
  - Bayesian bootstrap with a flat prior: P(ratio < 1) = 0.967, P(< 0.95) = 0.84. The gpt-oss accuracy gain has a Holm-adjusted p of 0.079. The saving is plausibly anywhere from 0 to 18%.
  - Estimators that weight the typical task are resolved: geometric mean 0.873 [0.810, 0.944]; never-capped stratum (pre-declared) 0.879 [0.809, 0.958]. So is cost per solved task: 0.736 [0.592, 0.915].
  - Price matters. At the ScaDS price vector (r = 0.1, w = 3), gpt-oss is 0.889 [0.800, 0.992], resolved. At a deep cache discount (r = 0.02, the D5-style vector), neither design model is resolved (`ws6/bill-anatomy`, price section).
- **Network switch.** On 18 Dec the route moved to eduVPN. DeepSeek pol/A1 is 0.952 [0.879, 1.034] before the switch (n = 237) and 0.877 [0.809, 0.954] after. The difference is not significant (1.4 SE), but the saving is not resolved on the earlier subset alone. Provider identity is not recorded.

### 7.2 Would 50 tasks have shown the same? Not on the design models.
(500 random 17-scenario subsets per contrast, keeping all variants, with the frozen procedure run inside each subset; inner bootstrap B = 200 for speed)
| Contrast | Point estimate, 5th–95th percentile | P(resolved) | P(on the same side of 1 as the full sample) |
|---|---|---|---|
| DeepSeek pol/A1 | 0.81–1.05 | 0.23 | 0.83 |
| gpt-oss pol/A1 | 0.74–1.15 | 0.22 | 0.79 |
| DeepSeek pol/H | 0.84–1.11 | 0.08 | 0.68 |
| GLM pol/A1 | 0.55–0.92 | 0.66 | 0.99 |

- The smallest saving a 50-task run detects with 80% power is about 21% on DeepSeek and 35% on gpt-oss.
- Scenarios needed for 80% power at the observed effect: DeepSeek pol/A1 about 140, H/A1 about 257, gpt-oss pol/A1 about 304, pol/H about 1,400, GLM about 30. test_challenge has 139 scenarios.
- **139 scenarios was about the minimum for the DeepSeek headline, and too few for gpt-oss and for control-versus-exposure.**
- The three variants per scenario were nearly free: the design effect is 1.0 to 1.7 (an effective sample of 246 to 414 of about 417 tasks).

### 7.3 The pre-declared decision rule
- **What it required.** The frozen rule says "selection by strengths is supported" only if all of these hold:
  - (a) pol is cheaper than A1 on both design models;
  - and either (b) pol is cheaper than H on DeepSeek, or (c) the rejected control is shown dearer or less accurate on gpt-oss.
- **How hard it was.** Taking the observed effects as true, the probability of passing is about **0.19** on a lenient reading of leg (c) and 0.07 on the strictest. Leg (b) alone has probability 0.16. This is a post hoc power calculation from the observed effects. "Not supported" therefore says almost nothing about whether the policy works.
- **What a reviewer can accept.** The analysis that is defensible after seeing the data is estimation-first reporting per model, which this note gives. Recasting the gpt-oss leg as one-sided after the fact would not be defensible.

### 7.4 Development against held-out (generalisation)
| Quantity | Development | Held-out | Verdict |
|---|---|---|---|
| Exposure on typical (never-capped) tasks, DeepSeek | 0.97 [0.88, 1.06] (Stage C) | 0.943 [0.892, 0.997] | held |
| Same, gpt-oss | 0.85 [0.73, 1.00] | 0.879 [0.809, 0.958] | held |
| Exposure on the whole bill, DeepSeek | Stage C 0.677; A0 0.82 | 0.947 [0.899, 0.995] | shrank (tail removal or winner's curse; the two cannot be separated) |
| Control saving, DeepSeek | 14.8% [2.6, 27.1], 0 of 660 lost | 3.75% [2.1, 5.6] (replay), 9 lost; pol/H 0.973 | **shrank** (same sign; now with lost successes) |
| GLM pol/A1 bill | pilot 0.682 | 0.709 | held |
| GLM accuracy gain | pilot +0.867 | +0.432 | halved; A1 loops less held out |

Precision forecasts also missed, in opposite directions. The DeepSeek bill half-width was forecast at ±17.5% and observed at ±5.3%; gpt-oss was forecast at ±8.0% and observed at ±11.0%.

## 8. Corrections to the frozen results note, and to working descriptions
1. **place_order (E7) was mis-measured.**
   - **Error.** The flag counted only direct calls by name. A1 reaches the tool through `tools__call`.
   - **Corrected counts** (any route, from `events.jsonl`): DeepSeek A1 115 of 416, H 124 of 415, pol 117 of 412. The frozen flag showed 0, 96 and 92. On gpt-oss: 119 and 128.
   - **Purchases are never mistaken.** Attempts occur only in the 138 tasks whose ground truth requires an order, in every model and arm.
   - **Corrected E7 for DeepSeek pol/A1:** excluding tasks with an attempt in either arm gives 0.897 [0.840, 0.959], **resolved**. On tasks with an attempt in either arm (n = 122), the ratio is 0.974 [0.870, 1.092].
   - **Status.** This is a post hoc amendment of a pre-declared sensitivity analysis, made after unblinding. It is reported because the pre-declared flag did not measure what E7 intended to measure: purchase attempts. Both versions stay on record.
   - **Other models,** E7 by any route: gpt-oss 0.916 [0.791, 1.062], not resolved, as frozen; GLM 0.662 [0.565, 0.776].
   - **So** the frozen statement "the DeepSeek saving does not survive E7" is withdrawn. On GLM the asymmetry is real (A1 49 of 417, pol 131), because A1 loops before reaching the purchase.
   - The lead verified the counts independently.
2. **33 finished task-passes had never been graded** (25 completed, 7 capped, 1 policy stop).
   - **Error.** The harness grades a run folder only after its last task. Folders stopped mid-way left earlier finished tasks ungraded, and the frozen loader counted them as failures.
   - **Fix.** They were graded offline with AppWorld's own evaluator on the stored databases. The grader matched the stored result on 17 of 17 check tasks. Script: `tools/rq/ws6_rescore.py`; outputs: `ws6/data/rescore.json`, and the check in `ws6/data/rescore-check.jsonl`.
   - **Effect on accuracy:** DeepSeek pol/A1 moves from +0.029 to **+0.022 [−0.012, 0.054]**, gpt-oss from +0.077 to +0.074, GLM from +0.427 to +0.432. Bills are unchanged.
3. **A1 declares 17 fixed tools, not all tools of the task's apps.** This corrects a working description, not the frozen note. The protocol said so ("search on demand"); a working description had it wrong. The policy therefore *adds* about 9 tools; it does not narrow a large list. This changes how the mechanism is explained, not any number.
4. **A biased comparison to avoid** (not in the frozen note).
   - Comparing pol with H only on tasks where the control never acted conditions on the policy's own outcome.
   - On those tasks the policy looks better on accuracy: +0.041, n = 363, frozen grading. In the full sample the difference is +0.007.
   - An unexplained pattern remains: on these tasks the discordance is 17:2 before the network switch and 4:4 after.

## 9. What this means for the research question
**The question:** can a per-model tool-access policy lower the average bill at nearly unchanged accuracy?

| Claim | Evidence | Strength |
|---|---|---|
| Model-predicted tool exposure lowers the bill against the search-on-demand default | DeepSeek 0.919 [0.868, 0.975]; GLM 0.709 [0.634, 0.792]; gpt-oss 0.904 [0.817, 1.006] (typical task 0.873 [0.810, 0.944]); design-model summary 0.916 [0.870, 0.964] | **strong on DeepSeek and GLM; probable on gpt-oss** (P(cheaper) = 0.967) |
| …with no observed accuracy loss | Paired differences +0.022, +0.074 and +0.432; all lower limits > −0.02 | **no loss observed**; gains where the default fails on protocol |
| The mechanism is fewer turns (search turns on the design models, login-loop turns on GLM), paid for by an up-front predictor cost | Sections 3 and 4; consistent on all models and in trajectories | strong (descriptive) |
| The effect is largest where the default fails on its own protocol | GLM (55% of tasks with no call through the wrapper) far above the design models; gpt-oss and DeepSeek within noise of each other | interpretation, 3 models |
| Per-model selection of the control adds value | pol/H 0.973 [0.918, 1.037]; replay 3.75% saved with 9 successes lost; development estimate shrank | **not supported**, and untestable at this sample size |
| The effect generalises from development to held-out | Typical-task effects held on both design models; tail-driven and control effects did not | **mixed, informative** |

**Suggested thesis statement** (the lead's wording, for the human to judge): *"Exposing a model-predicted subset of tools in place of search-on-demand lowered the token bill on held-out tasks on all three models tested: by 8% on DeepSeek (resolved), 10% on gpt-oss (not resolved under the pre-declared estimator; P(cheaper) = 0.97 under a flat-prior Bayesian bootstrap) and 29% on GLM. No accuracy loss was observed, and accuracy rose where the default agent failed on the search protocol. A second component, execution control selected per model, did not add measurable value, and its development estimate shrank on held-out tasks."* This is a positive result for exposure and a negative one for control.

## 10. Threats that remain
- **One pass per arm.** Run noise is large: pol and H disagree on success in 12% of tasks, and the predicted tool set differs between nominally identical runs in 72% of tasks. Intervals include this noise, but per-task attributions are unreliable and only aggregates carry information.
- **GLM failure-rate drift** over the run (section 4). The size of the GLM effect depends on when the default was run.
- **Network switch** (section 7.1). Provider identity is not recorded.
- **Proxy gold sets** for predictor recall. They were validated on train tasks; held-out ground truth has no required-API list.
- **Post hoc estimands.** Geometric mean and cost per solved task were not pre-declared. The pre-declared headline is still reported first.
- **One benchmark** (AppWorld) and **one serving route.**
- **Confirmatory status.** Only the frozen estimates in `HELDOUT-RESULTS-2026-12-18.md` are confirmatory. The corrections in section 8 were made after unblinding, and the E7 correction moved in the policy's favour. They are measurement fixes, and both versions are reported.
- **No static-exposure arm.** It is untested whether a model is needed to choose the exposed tools, or whether declaring a fixed set of common tools, or simply avoiding the wrapper, would do as well.

## 11. Openings, ranked by value per cost
Each item that sends model requests needs the human's authorization.
1. **Predictor with reasoning off, or a cheaper predictor.** It is 89–96% reasoning tokens, and the projected pol/A1 is about 0.86–0.87.
   - First step, scoring the predictor's recall on train and dev tasks: predictor calls only, no agent runs.
   - Then a held-out arm.
2. **A repeat pass of A1 and pol on DeepSeek.** This measures the noise floor directly and separates rescue from regression to the mean.
3. **gpt-oss: one or two more passes of A1 and pol.** This turns P = 0.97 into a resolved interval or not; about 300 scenarios' worth of information is needed.
4. **An error-loop-only guard,** tested on the stopped and capped tasks: the one control signal with a zero-loss region.
5. **GLM: rerun A1 on the first 20 scenarios** to tell server-state drift from task content.
6. **A static-exposure arm** (a fixed set of common tools, no predictor) to test whether the predictor adds value beyond avoiding the wrapper.

## 12. The hardest questions a reviewer will ask (from the audit)
1. **Does model-predicted exposure add anything beyond simply not using the wrapper?** Partly answered (section 16.3): on GLM, a fixed list of nine tools did not match the predictor on cost per solved task or success; still open on apps the history covers and on the design models.
2. **Why trust an 8% saving from one pass, when near-identical arms disagree on 12% of tasks?** The intervals include this run noise. The DeepSeek result holds across six interval methods and a randomisation test (p = 0.006), but per-task claims are not made (sections 7.1 and 10).
3. **Which results are confirmatory?** Only the frozen estimates. The section 8 corrections are post hoc measurement fixes, and both versions are shown.
4. **How much does the price model drive the result?** The sign is stable over the price grid. Resolution needs r of about 0.04 or more (DeepSeek) or 0.1 or more (gpt-oss) at w = 4 (section 7.1).
5. **What remains of "selection by strengths"?** Only a uniform exposure rule survives; per-model choice of the control shows no measurable value (sections 5 and 9).

## 13. What the study's size bought, what it did not, and what went wrong (for later readers and agents)
Added 2026-12-19 after the audit; **not audited**. The section records evidence about the study design itself, so that later designs can use it. Labels: [O] measured, [F] stated in a cited record, [I] the lead's interpretation, [U] unknown. The interpretations are one reading of the evidence, not rules. A later designer should weigh them against their own question, constraints and evidence, and may reach other conclusions. Each item names what would argue against it.

### 13.1 What each part of the design bought
The sources are `ws6/statistics/REPORT.md` (500 random scenario subsets per size, the frozen procedure inside each) and the run logs. Busy hours = hours in which at least one task of that model was running.

| Part | What it delivered | Smallest sample with about the same answer [O] | Cost [O] |
|---|---|---|---|
| DeepSeek pol/A1 (bill 0.919) | Resolved saving, no accuracy loss shown | About 140 scenarios for 80% power. At 17 scenarios (51 tasks): resolved in 23% of subsets, wrong side of 1 in 17% | 72 busy hours for all DeepSeek arms |
| DeepSeek pol/H (control, 0.973) | Not resolved | About 1,440 scenarios; the benchmark has 139 | Included above (a third arm) |
| gpt-oss pol/A1 (0.904) | Not resolved on the bill; accuracy +0.074 [0.012, 0.137] | About 300 scenarios for the bill at one pass | 98 busy hours (slowest model) |
| GLM pol/A1 (0.709, accuracy +0.43) | Both resolved | About 20 scenarios for the bill (P = 0.66 at 17); 8 for accuracy | 67 busy hours |
| GLM over 139 scenarios | The default's failure rate drifts over time (88% to 38–58% by block; section 4) | Needed the long time span, not the sample size | — |
| Per-request logging | Every mechanism finding (search turns, predictor cost, login loops, control replay) | Tens of tasks would show each mechanism | — |
| A third model (GLM) | A different mechanism (rescue from a protocol failure) | Variety, not size | — |
| Held-out vs development | The control's saving shrank from 14.8% to 3.75%; predictor recall fell from 0.96 to about 0.8 | Needed held-out tasks; size not tested | — |

### 13.2 What went wrong, as recorded
1. **The precision projection before the freeze was too optimistic for two of three bill contrasts.** [F] `PHASE-B-REQUEST-2026-12-13.md` section 1 projected 95% half-widths at G = 139 from a train pilot of 10 scenarios. It also stated that the real intervals would be wider on harder held-out tasks.
   - [O] Projected against realised half-widths:

     | Contrast | Projected | Realised |
     |---|---|---|
     | DeepSeek pol/A1 bill | 0.049 | about 0.054 |
     | DeepSeek pol/H bill | 0.030 | about 0.060 |
     | gpt-oss pol/A1 bill | 0.038 | about 0.095 |
     | DeepSeek accuracy | 0.024 | about 0.033 |
     | gpt-oss accuracy | 0.027 | about 0.063 |

   - [I] Ten easy train scenarios underestimate held-out variance. The pilot was the only variance source available then.
   - Against: the warning was written down, and no better variance source existed before the held-out runs.
2. **The control contrast was sized on a development estimate that did not transfer.** [F] The request cites WS1's development estimate of 0.85 [0.73, 0.97] next to the pilot's 0.97. [O] Held out: 0.973. [I] The development estimate came from a component tuned on those same tasks, and the pilot (independent tasks) was closer.
   - Against: with one pilot of 10 scenarios, the pilot estimate alone was also uncertain.
3. **One pass for every model.** [F] Reason given: cross-task variance dominates (WS4). [O] `ws6/statistics` reports a development variance split for gpt-oss in which pass-to-pass noise dominates (0.29 against 0.02 for scenarios). If that split holds, extra passes would have added more information for gpt-oss than extra scenarios. [U] Which variance basis WS4 used was not rechecked here, and the held-out split is untested.
4. **The same size for every model.** [O] GLM's main effects were resolvable at about 20 scenarios. [I] A per-model size would have freed GLM time.
   - Against: GLM's drift finding needed the long span, and its size estimate is more precise at 139.
5. **A decision rule with low power.** [O] With the observed effects taken as the truth, the three-leg rule would say yes with probability 0.07 to 0.19 (section 7). [I] So its "not supported" carries little information about the policy. A per-leg power check before freezing would have shown this.
6. **Measurement checks only after unblinding.** [O] Two problems were found only post hoc:
   - The `place_order` flag counted only direct calls.
   - 33 task-passes were never graded, because their folders were stopped before evaluation.

   [I] A completeness and flag check on the pilot folders would probably have caught both before the freeze.
7. **No arm without a model-chosen tool set.** [O] There was no static-exposure arm and no cheaper predictor, so the first reviewer question (section 12) is open. Section 14 shows how much of it can be predicted offline.
8. **Time.** [F] The request expected the run to take "about a day". [O] Wall-clock spans were 112 h (DeepSeek), 103 h (gpt-oss) and 73 h (GLM), including outages and the network switch.

### 13.3 What the evidence supports about method (interpretations, for the reader to weigh)
- [I] Whether a larger run pays off depends on the effect size relative to the noise, and that ratio differed by a factor of ten across contrasts (minimum detectable saving at G = 139: DeepSeek 8%, gpt-oss 14%, GLM 15%). It can be estimated per contrast before running. Held-out variance per model now exists (`ws6/statistics/variance.json`, `gneed.json`).
- [I] Mechanism questions converged on small numbers of tasks. Effect-size questions on binary outcomes needed hundreds. These are different questions with different sample needs.
- [I] Parts of a question can be settled by arithmetic on stored runs before any new run (section 14). A run is then needed only for what the arithmetic holds fixed, mainly the change in behaviour and accuracy.
- [I] Model variety revealed more than repetition on one model did.
  - [O] The effect was largest where the default failed its own protocol. Default success rates (frozen grading): DeepSeek 0.80, gpt-oss 0.32, GLM 0.36 (pol 0.78).
  - Against: three models are too few to separate "weak model" from "protocol failure".
- Open for any later design: which contrasts are worth running given their power, more passes or more scenarios, a fixed size or stages with stopping rules declared in advance, and which models span the behaviours of interest.

## 14. Step 0: offline predictions for the two proposed arms (no model request)
Added 2026-12-19, **not audited**. Script `inputs/rq/ws6/step0/step0.py`, output `step0.json`. Gold sets are the policy-internals proxies (section 3). Bill ratios use matched tasks and a scenario bootstrap (B = 2000, seed 20261213), and reproduce the frozen 0.919, 0.904 and 0.709.

**A static tool list cannot reach the predictor's coverage on these tasks.** [O] Micro recall of the needed non-core tools against the majority gold (380 tasks; the reference-size gold gives the same order):

| Tool set | Recall | Tasks fully covered |
|---|---|---|
| Fixed list: the 9 tools most needed by train tasks | 0.18 | 0% |
| Fixed list: train top 30 | 0.24 | 0% |
| Fixed list: best possible 9, chosen from the held-out answers (oracle, not deployable) | 0.42 | 1% |
| Fixed list: best possible 30 (oracle) | 0.73 | 20% |
| No-model keyword retrieval (BM25), 9 tools per task | 0.28 | 3% |
| Predictor seeds (DeepSeek pol, 9.1 tools on average) | 0.755 | 43% |

- The cause: train tasks use 5 apps and held-out tasks 9. Amazon, Gmail, Splitwise and Todoist never appear in train.
- The train top-9 list is mostly Spotify tools. The oracle top-9 is mostly Amazon and Gmail.

**Projected bill of a static arm on DeepSeek.** [I] This is a projection under a stated assumption: the saving scales with the share of needed tools covered, relative to H's seeds. The larger tool list and the colder cache are ignored, so the projection is optimistic for the static arm.

| Static list | Projected static/A1 |
|---|---|
| Train top 9 | about 0.97 |
| BM25 | about 0.96 |
| Oracle top 9 | about 0.94 |

For comparison, H/A1 is 0.947 and H without its predictor cost is 0.885. A difference of 0.02 to 0.03 between a static arm and H, or between a static arm and A1, is far below what 139 scenarios can resolve (section 7: about 1,400 scenarios for a 3% contrast).

**GLM: success depends on covering the needed tools, not on declaring any tools.** [O] Frozen grading; the gold exists only for tasks with 2 or more successes, a selection toward easier tasks.
- GLM pol success by seed recall: 0.96 at full recall (n = 146), 0.78 at partial recall (218), 0.56 below 0.5 (16).
- A1 on the same tasks: 0.38.
- [I] A static list covers about 0.18 of the needs, so it would leave GLM using the wrapper for most tools, where it loops. The prediction is accuracy close to A1's, far below pol's. On GLM that difference (about 0.4) would be resolvable at about 20 scenarios.
- Against: recall and task ease are confounded. "Any declared tool breaks the loop" is not excluded by this data; only a run can exclude it.

**Cheaper predictor: projected pol/A1 with behaviour held fixed** [O, arithmetic on stored runs]:

| Model | As run | Predictor without reasoning tokens | Predictor removed |
|---|---|---|---|
| DeepSeek pol | 0.919 [0.868, 0.975] | 0.871 [0.824, 0.925] | 0.863 [0.816, 0.916] |
| DeepSeek H | 0.947 [0.899, 0.995] | 0.894 [0.847, 0.941] | 0.885 [0.838, 0.931] |
| gpt-oss pol | 0.904 [0.817, 1.006] | 0.873 [0.787, 0.973] | 0.839 [0.753, 0.940] |
| GLM pol | 0.709 [0.634, 0.792] | 0.688 [0.614, 0.770] | 0.674 [0.600, 0.756] |

- Predictor call per task, mean tokens: DeepSeek 7,527 prompt (98% cached), 1,938 output of which 1,850 reasoning; gpt-oss 6,919 / 573 / 518; GLM 6,883 / 580 / 514.
- [I] On DeepSeek, removing the reasoning tokens recovers about 85% of the predictor's cost.
- What the arithmetic cannot know: whether a predictor without reasoning, or a smaller predictor, keeps the seed recall (about 0.8). If recall holds, the projection applies. If it drops, behaviour moves toward A1.
- Recall can be measured with predictor calls alone on train/dev tasks, where the true required tools are known, without agent runs.

## 15. Follow-up runs of 19 December (WS7; AUTH-082): cheaper predictor, static list, same-day controls
Added 2026-12-19, **not audited**. DeepSeek and GLM are final (the GLM same-day control finished at 19:10Z).
- **Sources:** `inputs/rq/ws7/README.md`, `results.json` (from `tools/rq/ws7_analyze.py`) and `screen/score.json`.
- **Method:** contrasts are paired on tasks, with a scenario bootstrap (B = 2000, seed 20261213), bill at r = 0.08 and w = 4. Tasks without an evaluation record were graded offline (`ws7/rescore.json`).
- **Status:** these are post hoc follow-ups on held-out tasks that were already analysed; none of it is confirmatory.

### 15.1 Predictor recall screen (train and dev tasks, true required tools; predictor calls only)
| Predictor | Recall | Tasks fully covered | Bill units per call |
|---|---|---|---|
| DeepSeek with reasoning (as in phase B) | 0.949 | 83% | 4,081 |
| DeepSeek, reasoning off (`chat_template_kwargs: {"thinking": false}`) | 0.902 | 67% | 1,040 |
| gemma-4-26B-A4B-it | 0.822 | 47% | 1,399 |

[O] 144 tasks per candidate. [I] Reasoning off is the better cheap candidate on both recall and cost, so it was run on held-out tasks.

### 15.2 The same configuration is not the same on another day (DeepSeek)
[O] The frozen policy, rerun on 19 Dec on the first 30 held-out scenarios (90 tasks), compared with the same policy in phase B on the same tasks (14 Dec):
- **Bill: 1.40 [1.10, 1.81].**
- Success: −0.067 [−0.178, +0.056].
- Agreement on success: 80%. 6 tasks succeeded only on 19 Dec and 12 only on 14 Dec.

What changed:
- Agent requests per task went from 13.5 to 21.0.
- Prompt tokens per task went from 330k to 693k.
- Predictor output per call fell from 2,075 to 1,407 tokens.
- Latency per request fell from 2.8 s to 1.7 s.
- The cached share barely moved (0.86 to 0.89). The chosen tools overlap with phase B's at Jaccard 0.81.

Interpretation and what it means for the study:
- [I] The served model or its serving changed between the two dates under the same model name. Provider identity is not recorded, so this is not proven.
- [I] **Day-to-day drift on this route (about +40%) is several times the policy's saving (8%).** Contrasts are therefore valid only between arms run at the same time.
- Phase B interleaved all arms of a model per chunk of 3 tasks, so its contrasts are same-time contrasts. Any comparison across days (development vs held-out, phase B vs follow-ups) carries this drift.

[O] **Small samples are unstable even within a run.** Phase B's own pol/A1 on these 30 scenarios is 1.105 [0.916, 1.335], against 0.919 on all 139.

### 15.3 Cheaper predictor (DeepSeek, same day, 90 tasks)
[O] Reasoning-off predictor against the frozen policy, both run on 19 Dec:
- Bill: **1.023 [0.942, 1.111]**.
- Success: **+0.056 [−0.022, +0.133]**. Agreement 86%; 9 tasks succeeded only with the cheap predictor, 4 only with the frozen one.
- Predictor bill per task: 1,242 against 6,415 (−81%).
- Declared tools: 7.7 against 9.8. 71% of the reasoning predictor's tools are kept.
- Agent requests per task: 21.9 against 21.0.

[I] The predictor's saving was about 3% of the bill on 19 Dec; the whole bill did not fall, because the agent side came out 5.7% higher [−2.6%, +14.8%]. The projection with behaviour held fixed (0.871 against 0.919, section 14) did not materialise. **Correction (section 16.2):** an earlier version of this paragraph said the extra request came from "more look-ups" after tools were dropped. The paired data do not support that: searches rose by 0.09 per task and do not track the seeds lost.
- It was also smaller than projected for a second reason: on 19 Dec the reasoning predictor itself cost 6.4k bill units per task, not phase B's 14.5k.
- **No saving shown and no accuracy loss shown.** A saving of up to about 6% is not excluded at 30 scenarios.

### 15.4 Static tool list on GLM (first 20 held-out scenarios, 60 tasks), with the same-day default
| GLM, same 60 tasks | Day | Success | Tasks looping to the step cap | Bill per task |
|---|---|---|---|---|
| Default (A1), phase B | 14 Dec | 0.10 | 53 | 101k |
| Default (A1), control | 19 Dec | 0.27 | 37 | 128k |
| Static list (9 train tools) | 19 Dec | 0.45 | 26 | 140k |
| Predictor policy, phase B | 14 Dec | 0.77 | 3 | 63k |

[O] Contrasts (95% scenario-clustered bootstrap, 20 scenarios; bill ratio first arm over second):
- **Static against the same-day default (the controlled contrast):** bill 1.09 [0.83, 1.38], not resolved. Success +0.18 [+0.05, +0.32], an interval that excludes 0 (unadjusted).
- **Drift of the default itself, 19 Dec against 14 Dec:** bill 1.27 [1.09, 1.47], success +0.17 [0.00, +0.32]. The same configuration was dearer and, by point estimate, more successful on the later day.
- Across days, as first reported: static against the phase B default, bill 1.39 [1.02, 1.84], success +0.35 [+0.20, +0.50]. About half of that success difference and most of that bill difference is the default's own drift.
- Phase B policy against static is still a cross-day contrast: bill 0.45 [0.34, 0.60], success +0.32 [+0.12, +0.48]. No same-day policy arm was run on GLM, so this difference cannot be separated from drift.

[I] On the same day, a fixed list of nine common tools rescued some tasks that loop under the default (capped tasks 26 against 37, success +0.18) at about the same bill (not resolved). It rescued far fewer than the predictor did on 14 Dec (3 capped, success 0.77), but that comparison crosses days, and the default's own success moved by 0.17 between them, so the size of the predictor's advantage over a static list is not settled by these runs.

[U] Whether the predictor adds value beyond a static list on GLM would need a same-day policy arm. On the design models this question was not tested at all (no static arm there).

Section 14 predicted a result close to A1. The same-day result is between A1 and the policy, nearer A1 on cost and in between on success.

## 16. Closing the two questions of the follow-up runs, and what stays open (offline; no model request)
Added 2026-12-19, **not audited**. Code: `tools/rq/ws7_deep.py`; outputs `inputs/rq/ws7/deep/` (A, B, C json). The two questions the follow-up runs were meant to settle (section 11, items 1 and 6; section 12, question 1):
- **Q1.** Does a model-predicted tool list add value beyond a fixed list, or beyond simply avoiding the search wrapper?
- **Q2.** Can the predictor's cost be cut without raising the whole bill?
Success is the corrected grading (the 33 tasks regraded). Bill: r = 0.08, output weight 4. Intervals: scenario-clustered bootstrap, B = 2000, seed 20261213. Each part below is a post hoc analysis of stored runs.

### 16.1 First, how far can same-day and cross-day contrasts be trusted? (part A)
Phase B interleaved the arms, so the same-time contrasts hold whatever the day did. The cross-day contrasts of section 15 need the day effect to be common to all arms. The run itself can test that: scenarios were cut into thirds by start time.

| DeepSeek (matched tasks) | Third 1 (14 to 15 Dec) | Third 2 (15 to 18 Dec) | Third 3 (18 Dec) |
|---|---|---|---|
| Default: tasks hitting the step cap | 5% | 10% | 11% |
| Default: searches per task | 7.3 | 10.2 | 9.4 |
| Default: bill per task | 124k | 194k | 156k |
| **Policy / default bill** | **0.979 [0.866, 1.116]** | **0.920 [0.844, 0.998]** | **0.870 [0.792, 0.959]** |
| Success difference | 0.000 [−0.05, +0.05] | +0.053 [−0.02, +0.13] | +0.014 [−0.04, +0.07] |

- [O] The default's level moves by a factor of 1.6 within the run. The policy never hit the cap in any third. The slope of the log bill ratio over the run is **−0.26 [−0.42, −0.10]**.
- [O] gpt-oss: 0.81, 1.05, 0.85 (slope +0.08 [−0.13, +0.29]). GLM: 0.67, 0.79, 0.66 (slope +0.22 [−0.02, +0.45]); the GLM default's success was 0.25, 0.41, 0.42.
- [O] Splitting each third into typical tasks (neither arm hit the cap) and runaway tasks (either did): typical 1.03 [0.92, 1.19], 0.91 [0.83, 1.00], 0.94 [0.86, 1.04] (n = 134, 119, 123); runaway 0.77 [0.54, 1.01], 0.95 [0.73, 1.07], 0.68 [0.49, 0.83] (n = 7, 13, 15). The runaway tasks carry 20%, 20% and 26% of the default's bill.
- [I] **On DeepSeek the saving grew over the run, and the runaway share does not explain it alone.** The default's capped share rose from 5% to 11%, but the first third shows no saving even on typical tasks, and the intervals are wide. The cause is not identified: candidates are the default's runaway rate, the route change on 18 Dec, and chance. It does mean the arm effect is **not demonstrably common-mode across days**: a cross-day contrast mixes the arm effect with whatever moved the default.
- [U] The slope is a post hoc test over three models, and the route changed on 18 Dec (section 7.1). It does not weaken the frozen same-time contrast, but it does limit "8% on any day" to "8% at the default's runaway rate seen in this run".

### 16.2 Q2: the cheaper predictor (part C)
| DeepSeek, same 90 tasks, 19 Dec | Frozen policy | Reasoning-off predictor | Ratio [95%] |
|---|---|---|---|
| Predictor bill per task | 6,415 | 1,242 | 0.194 [0.156, 0.252] |
| Agent-side bill per task | 158,109 | 167,139 | 1.057 [0.974, 1.148] |
| Whole bill per task | 164,524 | 168,381 | **1.023 [0.942, 1.111]** |
| Requests per task (predictor call included) | 21.97 | 22.94 | |
| Searches per task | 0.73 | 0.82 | |
| Agent bill per request | 7,198 | 7,285 | |
| Success | 0.800 | 0.856 | +0.056 [−0.022, +0.133] |

- [F] **The predictor is only 3.9% of the frozen policy's bill on this day** (6.1% in phase B; gpt-oss 7.2%; GLM 4.9%). Making it free would save at most that. The cheaper predictor removes 81% of it, so about 3.1% was available, and the observed change is +2.3%.
- [O] The difference is the agent side (+5.7%, interval includes 0 and −2.6%), at an unchanged cost per request (7,198 against 7,285) and 0.97 more requests per task. The whole-bill interval includes both the expected −3.1% and a 11% rise.
- [O] **The seeds the cheaper predictor dropped do not explain the agent side.** Per task, 2.8 declared tools were lost on average, 0.85 of them needed (proxy gold). Searches per lost tool: +0.002 [−0.03, +0.04]. Searches per needed lost tool: +0.05 [−0.02, +0.18]. The agent bill moves by −12.7k [−20.2k, −3.5k] per needed tool lost, a sign that cannot be causal and shows only run noise. Tasks fully covered by the cheaper predictor: whole ratio 1.13 [0.98, 1.25], searches unchanged (0.48 against 0.48). Partial coverage: 1.02 [0.93, 1.13], searches 0.98 against 0.84.
- [O] Recall against the proxy gold fell from 0.87 to 0.78 on these tasks (the screen on train and dev predicted 0.95 to 0.90).
- [I] **The earlier explanation (fewer tools, more look-ups) is withdrawn.** Run-to-run noise on the agent side of about ±10% is enough to produce the observed difference. The honest reading is that the cheaper predictor has a ceiling of about 3 to 4% on DeepSeek and the data neither show that saving nor rule out a cost.
- [I] **Status: unresolved; closure is the human's decision.** An earlier version of this bullet proposed closing by consequence because the predictor is only 3.9% of the bill. That argument is withdrawn as a scientific closure: the roadmap (section 0, point 2) already withdrew ceiling-based closure, and a ceiling on one term does not bound behavioural change. What can be said is that no saving was shown, that resolving a 3% effect would take about 240 scenarios (half-width scales with 1/√scenarios), and that no decision named in this note depends on it. The step 0 projection (0.871) assumed behaviour held fixed and is superseded for DeepSeek.

### 16.3 Q1: predictor against a fixed list, on GLM (part B)
| GLM, same 60 tasks | Policy (14 Dec) against its own same-day default | Static list (19 Dec) against its own same-day default |
|---|---|---|
| Bill ratio | 0.627 [0.460, 0.831] | 1.093 [0.833, 1.379] |
| Success difference | +0.667 [+0.500, +0.817] | +0.183 [+0.050, +0.317] |

- [O] **Ratio of the two ratios (policy over static): 0.57 [0.40, 0.81]**. Difference of the success differences: **+0.48 [+0.23, +0.72]**. Each arm is measured against a default run the same day, so a level shift common to both arms drops out.
- [O] Cost per solved task (ratio of sums, same 60 tasks): policy 83k [53k, 131k]; static 312k [188k, 549k]; policy over static **0.27 [0.17, 0.40]**. The default costs 1.01M (14 Dec) and 482k (19 Dec) per solved task.
- [O] Requests per task: default 44.8 and 38.0, static 31.0, policy 14.0. Tasks that hit the cap: 53, 37, 26 and 3. No capped task succeeded in any arm.
- [I] **Sensitivity to the day effect.** The default's success went from 0.10 to 0.27 (logit shift +1.19) and its bill per task rose by 27%. Giving the policy the same shift gives success 0.92 and bill 80.5k per task, against the static list's 0.45 and 140k. The conclusion survives a day effect the size of the default's. Section 16.1 shows the day effect is not exactly common-mode, but the policy's ratio against the default stayed between 0.66 and 0.79 in every third of phase B, well below the static list's 1.09.
- [F] **The two arms occupy different coverage ranges, so the coverage mechanism cannot be tested here.** The share of needed tools (proxy gold, 57 tasks) that the declared list contains is 0.19 on average for the static list and 0.90 for the predictor. No task had full static coverage; no task had predictor coverage below one half. Success by coverage class (predictor: 0.55 for partial, 0.94 for full coverage) mixes coverage with task type.
- [F] This was predicted by construction: on test_challenge a list built from train history cannot cover tasks on unseen apps (WS2: leave-app-out recall 0 to 0.08; step 0: train top-9 recall 0.176 on these tasks).
- [I] **Verdict for Q1.**
  - **On GLM and unseen-app tasks:** indicated, not controlled. The cross-day contrast favours the predictor on cost per solved task (about a quarter) and on success, and survives a day effect the size of the default's, but no same-day predictor arm exists and 16.1 shows the day effect is not demonstrably common-mode.
  - **Open elsewhere:** (1) tasks on apps the history covers, where the fixed list is a fairer competitor; WS2's offline model on development tasks puts a history-only rule at 0.96 (DeepSeek) and 0.92 (gpt-oss) of the default against 0.92 and 0.88 for the predictor, a gap of about 4 points; (2) the design models on held-out tasks, where no static arm was run (step 0 projected about 0.97 for DeepSeek; untested).

### 16.5 Can a fixed list be simulated from the logs? (replay; `tools/rq/ws7_replay.py`)
Method: each logged default trajectory is replayed as if a list L had been declared up front. The share of its search requests that belongs to tools in L disappears (with the tokens of their results), every remaining request carries the definitions (premium 1 + 0.10 × |L| / 10; sensitivity 0.05 and 0.15), and the predictor call is added. The success outcome cannot be replayed.

**Validation first (replay the default with the predictor's own seeds against the policy arm actually run, same tasks):**
| Typical tasks (neither arm capped) | Replay, predictor seeds | Actual policy / default | Share of the saving reproduced | Per-task correlation |
|---|---|---|---|---|
| DeepSeek (n = 376) | 0.994 [0.977, 1.010] | 0.953 [0.898, 1.013] | about 13% | 0.03 |
| gpt-oss (n = 343) | 0.936 [0.917, 0.955] | 0.879 [0.809, 0.958] | about 53% | 0.41 |
| GLM (n = 172) | 0.945 [0.924, 0.964] | 0.769 [0.694, 0.848] | about 24% | 0.10 |
On all tasks, DeepSeek 1.002 against 0.919, gpt-oss 0.943 against 0.904, GLM 1.062 against 0.709. An empty list reproduces the default exactly (1.000).

- [I] **The replay is a first-order model that reproduces only part of the policy effect, and on all tasks it does not even reproduce the sign on DeepSeek (1.002 against 0.919) or GLM (1.062 against 0.709).** On typical tasks it points the right way on all three models, within noise on DeepSeek. What it omits is behaviour that changes when tools are known, such as fewer error and login turns and shorter runaways. It cannot, on these logs, predict a saving.
- [O] **Fixed list of nine train tools, replayed on all 139 scenarios:** DeepSeek 1.039 [1.033, 1.045] (premium 0.05 to 0.15: 0.996 to 1.082), gpt-oss 1.032 [1.021, 1.042] (0.990 to 1.075), against the default. The list covers 18% (DeepSeek) and 16% (gpt-oss) of the tools the tasks used, so it removes few searches while every request carries nine more definitions. Static over the replayed policy: 1.04 and 1.10.
- [I] **What this supports:** a list that cannot cover the tasks has no search-removal mechanism to offer on these apps, and its premium roughly cancels what little it removes. This agrees with the real GLM arm (same-day 1.09 [0.83, 1.38]) and with step 0 (about 0.97 projected, slightly optimistic). **What it does not support:** a precise number for the static arm, because the validation shows the replay missing a large part of the real policy effect. The static question on apps the history covers cannot be answered from these logs, because test_challenge contains none (16.3).

### 16.6 What is left for any better seed source on top of the policy (replay on the policy arm's own trajectories; `ws7_replay.py ceiling`)
| | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| Share of the policy's bill spent on the searches that remain (requests and result tokens) | 12.8% [10.7, 15.0] | 4.9% [3.5, 6.4] | 5.8% [4.2, 7.3] |
| Ceiling: every remaining search removed for free, bill over the policy's | 0.872 [0.850, 0.893] | 0.951 [0.936, 0.965] | 0.942 [0.927, 0.958] |
| Tasks with at least one missed tool (used through the wrapper, not declared) | 269 of 412 | 92 of 417 | 145 of 417 |
| Commonest misses | phone date and time (133), phone search contacts (57), file system show directory (54) | payment card tools (20, 18) | phone date and time (65), payment cards (27) |
| Replay: add the three commonest misses to every list (in sample, premium 0.10 per 10 tools), over the policy | 1.002 [0.998, 1.007] | 1.018 [1.014, 1.022] | 1.013 [1.009, 1.017] |

- [O] Whatever supplies extra seeds (a user's history, a companion list, a better predictor) can recover at most these shares, and only if it is free and exact. A fixed list of the three commonest misses recovers nothing: the definitions it adds cost what the searches it removes save.
- [I] This is a ceiling on one term with behaviour held fixed, which the roadmap says cannot close a mechanism. It does bound what a seed source could add to the policy as run, not what a different design could do.

**Cross-check from the memory pilot, and limits (added after the consultant's review of 2026-12-20; the pilot is still running).**
- [O] A second, independent method: pilot P's oracle arm (the exact needed tools offered as seeds, 3 per task) against the plain default gave a bill ratio of 1.021 [0.878, 1.188] with strong habits and 0.950 [0.867, 1.043] without. Search requests fell from 4.33 to 2.25 per task, about 4% of the bill; the seed block cost about 1.4%; of 322 searches left, 5 re-found seeded tools. Source: memory worktree, `inputs/mp/` interim look of 2026-12-20 (consultant's scratchpad; interim, unaudited, matched against an A1 that is not interleaved with the arm).
- [I] The two methods agree on the order of magnitude (a few percent up to 13% of a bill), with different assumptions. Neither is a bound: the replay reproduced only part of the policy's real effect (16.5), and the oracle arm sits on the plain default, not on the policy.
- [O] The two shares are not the same quantity. The pilot's 13.1% is search requests alone, before the policy; this note's 12.8% for DeepSeek counts requests and their result tokens, after the policy.
- [O] Pilot P's own-versus-placebo contrast is 0.922 [0.817, 1.039] with strong habits and 1.069 [0.978, 1.157] without: unresolved. The same arm type differs by 7.6 points between the two populations, which is more than the room above.
- [O] Held-out tails were lighter than in development (A1's capped tasks: 43% of its bill in development, 24% held out; section 7). The pilot's A1 this week has a lighter tail still (5 of 147 tasks capped, 4.8% of its bill; no task above 49 requests), against 51% in November (D5). So "execution control showed no function" is a statement about this period and route, not about guards in general.
- [O] The "static list" statements are about AppWorld: no gain on unseen apps (replay 1.03 to 1.04; GLM same-day 1.09 [0.83, 1.38]). They do not say a small global tool set never helps; one cited study (TRACER, arXiv 2610.21267, read by the consultant through a fetch summary) found it helped in one setting, in tokens and accuracy.
- [O] Literature scope. Hwang et al. (arXiv 2610.21571) tested next-tool suggestion graphs on 34-tool benchmarks and counted model calls, not dollars or caching; its pruning variant lowered success significantly in 12 settings and its text-insight memory helped at 1.03 to 1.11 times the calls (both figures from the consultant's fetch-agent summary of the paper, not checked against the full text by me; the stored auditor note confirms the 2.72 times calls and the text-insight sentence). Pruning that lowers success elsewhere is a caution for any exposure policy. It is not evidence about per-user tool memory. Unread leads, from search results only: arXiv 2608.22708 (changing small lists can cost more than a large fixed one), 2503.00771, 2505.13176.
- [O] Real-log recurrence (memory worktree `evidence/m2-recurrence.md`, rows R5 to R8; exploratory, developer sessions on a free gateway): own minus global coverage over all loads -0.06 [-0.14, +0.03], over custom MCP tools +0.23 [+0.13, +0.34] (the handover labels the first "built-in"; the source row says "all"); own minus another user's +0.14 (all), +0.24 (MCP); own minus colleagues in the same repository +0.144 (40 users). These point to user-specific signal in real logs and do not change the net-bill result (about -0.4% to +0.1%).
- [O] A union analysis of memory seeds and predictor seeds is only partly possible on the pilot's tasks (train and development): predictor outputs exist for 57 development tasks (A0, stand-in predictor, DeepSeek) and the raw records are git-ignored. It would be descriptive only.

### 16.7 Do tasks where the predictor missed a needed tool fail or cost more? (offline; `tools/rq/ws7_miss.py`; output `ws7/deep/F-miss-vs-outcome.json`; requested by the consultant)
Unit: a policy-arm task-pass with a majority gold (tools used by most successful runs of that task, any arm); n = 375, 380, 380. A miss is a gold tool the run did not declare. The gold does not depend on the run's own path (a run that fails early is not made to look as if it needed fewer tools), but it is built from successful runs of the same models. Intervals: scenario-clustered bootstrap, B = 2000.

| | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| Tasks with at least one miss | 57% | 80% | 62% |
| Success, no miss / at least one miss | 0.944 / 0.869 | 0.782 / 0.334 | 0.959 / 0.765 |
| The default's success on the same tasks, no miss / miss | 0.901 / 0.850 | 0.526 / 0.301 | 0.459 / 0.338 |
| Success, miss minus no miss, standardised over gold-size strata | -0.070 [-0.130, -0.012] | -0.255 [-0.503, -0.020] | -0.166 [-0.267, -0.020] |
| Policy minus default in success, no-miss minus miss, standardised | +0.016 [-0.042, +0.078] | +0.334 [+0.098, +0.580] | -0.017 [-0.135, +0.211] |
| Policy over default, bill: no miss / miss | 0.848 / 0.948 | 0.739 / 0.903 | 0.486 / 0.785 |

- [O] Tasks with a miss succeed less, and the gap survives standardising for the size of the gold set (the main confound: bigger tasks need more tools and have more chances to miss). The standardisation leaves out the largest tasks (gold of 10 or more), where no task is free of a miss.
- [O] The default also does worse on the same tasks, which says much of the gap is task difficulty, not the miss. On DeepSeek and GLM the policy's advantage over the default is the same with and without a miss (difference +0.016 and -0.017, both including 0). On gpt-oss the advantage sits in the tasks without a miss: +0.26 against +0.03 raw, +0.33 [+0.10, +0.58] standardised.
- [O] The saving is smaller where tools were missed: policy over default 0.95 against 0.85 on DeepSeek, 0.90 against 0.74 on gpt-oss, 0.79 against 0.49 on GLM. This is the same fact as 16.6 seen from the task side.
- [I] This is a check of the failure mode the consultant names (TRACER's out-of-list steps), not a causal estimate. It says a better seed source has most to gain on gpt-oss, where misses are common (80%) and the policy's success advantage appears only without them. It does not say adding seeds would remove the failures: 16.6 found that adding the commonest missed tools to every list did not lower the bill.

### 16.8 Would a no-model retrieval list have done as well as the predictor? (replay; `ws7_replay.py retrieval`; output `ws7/deep/E2-replay-retrieval.json`; requested by the novelty audit)
Method as in 16.5: the repo's own retrieval rule (BM25 of the instruction against the catalogue fused with the train-history prior, `tools/rq/policy_exposure.py`, variant `retrieve`) gives a list per task, replayed on the logged default trajectories, premium h = 0.10, no predictor call. Held-out instructions, no model request.

| Replay of A1 under | DeepSeek | gpt-oss | GLM (not trusted) |
|---|---|---|---|
| The predictor's own seeds (reference; the policy actually run was 0.919, 0.904, 0.709) | 1.002 [0.987, 1.017] | 0.943 [0.927, 0.958] | 1.062 |
| Retrieval list, k = 9 (the predictor's mean size) | 1.023 [1.016, 1.030] | 0.987 [0.975, 0.998] | 1.063 |
| Retrieval list, k = 14 | 1.052 [1.043, 1.061] | 1.007 [0.994, 1.020] | 1.104 |
| Share of the tools a task used that the k = 9 list contains | 0.31 | 0.33 | 0.16 |
- [O] The retrieval list covers about a third of the tools a task uses (the predictor's recall against the majority gold is 0.755) and replays 2.1% (DeepSeek) and 4.7% (gpt-oss) dearer than the predictor's list; a longer list is dearer still. On GLM the two do not differ, and GLM's replay is not trusted.
- [I] This is the same kind of evidence as 16.5: a first-order replay that reproduces only part of the policy's real effect, so it supports an ordering at most, and not a size: the 2 to 5% gap is smaller than the replay's own error on the predictor's list (1.002 and 0.943 replayed against 0.919 and 0.904 actually run). It cannot answer whether retrieval would have done as well. It does not show that a retrieval list would not have saved anything in a real run. The train-history prior cannot cover the unseen apps, which is part of why retrieval does worse here.

### 16.9 How much of the default's input is definitions returned by searches? Would a router-style design have a prize? (offline; `ws7_replay.py defshare`; output `ws7/deep/E3-a1-definition-share.json`; question from the consultant's reading of CacheRouter, 2608.22708)
Question. CacheRouter keeps retrieved definitions out of the main model's history (a separate request holds them). If the definitions that searches return are a small part of the default's input, a design that keeps them out has little to remove. Method: on the default's own held-out trajectories, the result of every search (characters / 4, an approximation) is read once fresh by the next request and then carried by every later request of the task. Shares are ratios of sums over tasks; scenario-clustered bootstrap, B = 2000. No model request.

| Default arm (A1), held-out | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| Search results as a share of all prompt tokens | 11.9% [11.1, 12.9] | 25.2% [23.8, 26.6] | 13.3% [11.9, 14.8] |
| Search results as a share of the bill (fresh read at price 1, later reads at the cached price 0.08) | 7.6% [7.1, 8.2] | 15.7% [14.7, 16.7] | 7.5% [6.7, 8.4] |
| Tasks with at least one search | 416 of 416 | 417 of 417 | 409 of 417 |

- [O] Search results are 12% to 25% of the default's input tokens but 7.5% to 16% of its bill, because carried tokens are billed at the cached price.
- [I] This is an upper bound on what any design that keeps found definitions out of the main prompt could remove: it ignores that such a design still pays for its own request, still makes the search request (the result text is the only part removed), and misses tools. It also overlaps with what the exposure policy already removes (a declared tool needs no search), whose measured bill is 0.92, 0.90 and 0.71 of the default. So a router-style design has no prize on this benchmark beyond the policy on DeepSeek and GLM (at most about 8%, before its own cost, and not additive), and at most about 16% on gpt-oss. It was not tested; no source tested it on a multi-step executable benchmark with cache terms (CacheRouter: 30 questions, one run, assumed price). **No experiment is warranted by this question.**
- Limits: the 4-characters-per-token rule is not calibrated here (the share of tokens could be higher or lower by a fifth); the result text includes wrapper text that is not a definition; the shares are on the default's behaviour, which a different design would change; the figures are shares of the default, not predicted savings.

### 16.10 External mechanisms, assessed from our own failure modes (offline; `ws7_replay.py delegation`; output `ws7/deep/E4-delegation-conditions.json`; status: lead's assessment, **challenged by the consultant and revised 2026-12-20**; the first version is in git, 5307170)
Method. Start from what limits the policy (not from the mechanisms): the limits are in the left column. For each external mechanism, successful or not, compare the conditions it was shown under with ours, using the logged held-out trajectories and the literature record (`lit/L1.md` sections F and G, primary-reading note section 7). No model request. [F] our numbers; [I] the dispositions. External figures are the consultant's fetch-agent reads, not hash-verified.

**Our conditions, measured on the held-out default (A1) and the policy arm** (long-tail = non-core tools; the wrapper channel is `tools__call`, the other calls go to directly exposed tools; apps from the tool names; ratios of sums, bootstrap over scenarios):
| | DeepSeek A1 / policy | gpt-oss A1 / policy | GLM A1 / policy |
|---|---|---|---|
| Long-tail calls per task: through the wrapper / to exposed tools | 24.6 / 0 and 5.5 / 19.0 | 12.1 / 0 and 1.4 / 12.6 | 7.3 / 0 and 1.7 / 15.3 |
| Distinct long-tail tools per task | 9.2 / 9.0 | 5.0 / 4.9 | 2.8 / 6.5 |
| Share of tasks using two or more apps | 88% [83, 93] / 86% | 64% [57, 71] / 60% | 33% [27, 39] / 76% |
| Requests with a search, per task | 7.1 / 2.9 | 8.2 / 0.8 | 3.6 / 1.0 |
| Mean bill per task (units) | 161,591 / 145,490 | 69,750 / 63,062 | 99,957 / 70,885 |
| Policy bill: remaining searches, requests and carried results (16.6) | 12.8% [10.7, 15.0] | 4.9% [3.5, 6.4] | 5.8% [4.2, 7.3] |
| Requests made only of login or credential calls, share of the bill | 4.8% [4.0, 5.6] / 5.5% [4.7, 6.4] | 8.3% [7.6, 9.0] / 8.6% [7.7, 9.6] | **65% [59, 70]** / 11% [8.5, 14.3] |
(GLM's default loops on login in 55% of tasks, which is why its A1 row does little real work. A1's carry share equals 16.9's, a consistency check.)

**Router arithmetic (what the first version got wrong).** A router that executes the call removes the remaining search requests as well as their carried results, so the ceiling is the 16.6 share, not the carry alone (the first version said at most 3%: wrong reason). A router added to the policy is invoked only for wrapper-channel calls (5.5, 1.4, 1.7 per task), not for the exposed ones. Break-even cost per invocation, c* = (share x mean bill) / (wrapper calls per task):
| Design | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| Router added to the policy: ceiling per task (units) / wrapper calls / c* | 18,600 / 5.46 / **3,400** | 3,100 / 1.36 / **2,300** | 4,100 / 1.69 / **2,400** |
| Net at an assumed 2,500 units per router request, as a share of the policy bill | +3.4% | −0.5% | −0.2% |
| Router instead of the default: ceiling (search requests and carry, 16.9 and E4) / long-tail calls / c* | 48,600 / 24.6 / **2,000** | 29,000 / 12.1 / **2,400** | 17,300 / 7.3 / **2,400** |
| Net at 2,500 units, as a share of the default's bill (the policy already gives 0.92, 0.90, 0.71) | −8.0% | −1.8% | −0.9% |
The 2,500 units (about 2,000 fresh tokens and a short output per router request) is the consultant's assumption, not measured; with it, the add-on is positive only on DeepSeek, by 3.4%, and turns negative if a router request costs more than 3,400 units (for example a router that reasons like the predictor). Every figure is inside the policy's own interval (about ±5%).

**Our limits, and what external work offers for each**
| Our failure mode or bottleneck | External mechanism, and the conditions it was shown under | Why it may or may not transfer | Disposition |
|---|---|---|---|
| Search turns and carried results left after exposure (4.9% to 12.8% of the policy bill) | **Delegation** (CacheRouter: one run, 30 questions, 51 skills, 4 routed, assumed 1:50 price, input only; Agent-as-a-Tool; Route, Don't Overload, abstract only) | The router regime is 4 calls in 30 questions; ours 12 to 25 long-tail calls per task over 5 to 9 tools. Delegation also hides the definitions the model needs to write arguments across several calls: untested here. Arithmetic above | **Not supported as an addition: unresolved on DeepSeek (+3.4% at the assumed cost, negative above 3,400 units), zero or negative on gpt-oss and GLM; negative as a replacement for the default. No experiment is warranted.** Deferred as an alternative architecture; reopen if result text becomes much longer, the catalogue much larger, a measured router cost is far below 2,000 units, or a route bills definitions differently |
| Needed tool not on the list (65%, 22%, 35% of tasks); search fallback quality | **LaunchDarkly** (vendor tutorial, Claude Haiku 5.5, 170 BFCL tasks, **two runs**): all 128 tools loaded 70.7% against search-on-demand 27.3%, with 3 against 19 failed tasks with no tool call; most traced failures were a **missed search** (wrong top five), after which the model asked the user or said it had no tool and stopped (the authors: a property of that setup, strictest form, no tool kept loaded). ITR (low grade; 6.1% naive against 2.4% with a fallback) | This is the failure of a search fallback after a miss, the case 16.7 measures (tasks with a miss succeed less, mostly difficulty); it is not our GLM login loop. Our default's fallback is the same family; whether it fails like that depends on the model and the descriptions (BFCL descriptions share boilerplate). A prompt-only fix of the default (a login hint, a stop rule) was not tested, so GLM's 0.709 and +0.43 are against the unmodified default | **Scope condition on the GLM result; no run.** ITR: not evidence |
| Needed calls change topic within a task | **Per-step re-selection** (Vanta: 280 tools, cost per run −48% despite a cache-hit drop, only 3% of conversations switch topic; Tool-Prune: array changes per query cost 2.5 to 3.6 times) | 60% to 88% of our tasks span two or more apps. As array edits the cache is lost (Stage A, Tool-Prune, Vanta); as appended text it is kept, and the ceiling is the remaining searches, 4.9% to 12.8% of the policy bill | **Defer** (parked in the map: per-step cache-safe appends) |
| Runaway and looping tasks (default's capped tasks 24% of its bill held-out; GLM login loop) | **Loop guards and step caps** (outside work: accuracy costs, BAGEN −1.6 to −4.2 points, consultant's read); Hwang et al. 2610.21571: tool-level suggestions did not improve the cost-accuracy trade-off (H-EPM +0.016 at 2.72 times the calls; ToolNet, which restricts the visible tools, −0.121 on BFCL-v4); text "Insight" memory did (+0.029, +0.047 at 1.03 to 1.11 times the calls); a one-line "do not give up" instruction matched the tool suggestions at about 1.0 times the calls | Hwang's "soft prior" is the text memory, not a tool list. Our exposure is a tool-level list with a fallback, the weak form there; nothing in Hwang supports it, and our held-out result stands on its own. Guards cost accuracy at the edge here too: replay saves 3.75% at 9 of 339 successes (16.4) | **Defer** (execution control; conditions unchanged) |
| Requests, the main cost driver, spent on login sequences | **Meta-tool bundling (AWO, 2601.22037, AppWorld test-normal, 168 tasks, coding agent, closed models, cached pricing, one run, no intervals, meta-tools derived on the evaluation tasks so no held-out):** five composite tools, all login routines; −15.0% (GPT 5.1) and −4.2% (Claude Sonnet 4.5) in cost, success +3.6 and −3.6 points; gpt-oss: calls +4.2%, the model forgot or over-picked the meta-tool | Same benchmark and the same lever (fewer requests). Login-only requests are 5.5%, 8.6%, 11% of the policy bill (an upper bound that counts every such request; a bundle still needs one request per login group), 65% of GLM's default. **Measured (E4, 20 Dec, after the consultant's challenge):** on the policy arm only 19.7% [16.4, 23.5], 42.9% [40.5, 45.5] and 23.2% [17.9, 30.2] of the login-only requests are credential calls (passwords, profile), the part a bundle that absorbs the credential call into the login would remove (2.30, 4.12 and 3.29 login-only requests per task, of which 0.45, 1.77 and 0.76 credential-only); by request count that is about 1.1%, 3.7% and 2.6% of the policy bill. A bundle spanning several apps would remove more (not computed). Differences: AWO's agent writes code with several API calls per request, ours makes one tool call per request (our code-agent arm, CA, explored that lever: CA/A1 0.78 in D4, 1.21 in D5, unresolved); AWO's gpt-oss result is negative | **Defer, with a measured bound.** It is the one external mechanism that is complementary to the policy (the policy does not touch login requests) and of the same order as the policy's DeepSeek saving. A built arm is not warranted by an upper bound that ignores the cost of the model forgetting the tool; if the human wants a combination claim, the smallest informative test is login-bundled against policy on DeepSeek and gpt-oss, of the order of the held-out comparison (not computed) |
| Does pruning or a short list hurt at some sizes? | External failed results (consultant's reads): ToolNet −0.121 on BFCL-v4; TRACER's GPT-5.4 below the full registry at 8 of 12 budgets; Tool-Prune: pruning buys nothing at 60 tools | The catalogue size matters: our 469 tools make loading all cost 75,000 tokens per request, where pruning has room; at tens of tools it may not. Our exposure removes nothing (search stays as fallback), unlike ToolNet | **Scope statement:** the result is for a large catalogue; no run |
| Cold start; no history in the predictor | History or bundle memory (PEToolLLM, PTR, TRACER, ETAPP, ToolSpectrum; MERIT, Beyond the Context Window): simulated or synthetic histories, accuracy metric, small catalogues; Mem2ActBench: tool selection is not the bottleneck on its benchmarks | At 469 tools selection drives the bill; none meters billed cost with cache | **Targeted validation already running** (pilot P, own AUTH) |
| Does an LLM predictor beat a cheap list? | RAG-MCP, Tool-Prune's top five: tiny or single-step benchmarks, tokens only, low grade | 16.8: no evidence either way | **Not proposed;** a billed arm only if the human widens the claim (G0b); by analogy with 16.2 of the order of 240 scenarios (not computed for this contrast) |
| Loading everything (K0) against deferral | MiniMax (−43.8% on 162 tools), Tool-Prune, Baseten, vendor tool search | Development, 57 tasks: A1/K0 1.13, 0.97, 0.79 at cached prices 0.025, 0.05, 0.1: the sign depends on the cached price and the catalogue size, as in the external results | **Scope statement only**; a vendor route needs spending that is not authorized |
| Period dependence of our own saving (0.98, 0.92, 0.87 over the run) | none | 16.1 | **Targeted validation, the one evidence-backed test on record:** the default and the policy on the same 90 tasks on a second day (about 1,900 requests; 16.4); needed only if 8% is the headline |
Rejected as evidence: Tool Attention (a simulation), ITR, RAG-MCP (low grade). **No new experiment is warranted by any external mechanism; the three conditional tests are the second-day repeat, a billed retrieval arm (if the claim widens) and a login-bundling arm (if a combination claim is wanted).**
- Limits. The wrapper channel counts calls, not decisions; the router cost is an assumption; the login-only measure counts requests whose every call is a login or credential call (call step taken as the request index, as elsewhere in this note); success under delegation or bundling cannot be replayed; the 4-characters-per-token rule is uncalibrated; the external figures are fetch-agent reads (Hwang appendices C.2 to D and AWO's figures not seen).

### 16.11 Final policy synthesis, a draft recommendation: components, not architectures (offline; `ws7_replay.py failshare`; output `ws7/deep/E5-failure-bill-share.json`; lead's draft of 2026-12-20, **not yet challenged by the consultant; the choice of final configuration is the human's**)

> **Correction, 2026-12-22 (WD-180).** Until today this section, the map, the draft and the supervisor deck said that the policy sends the predicted definitions as *appended text*. It does not. The harness adds them to the tool list before the first agent request (`tools/v5_policy.py`, `FixedSurface(core + seeds)`; the held-out logs show 17 tools declared in the default and 25 on average in the policy) and the list stays constant during the task. Text is how *search results* arrive, in every arm. No result changes; the description does. One cost follows: a list that differs per task does not share the cached prefix across tasks on the first request (WS2: about 3% to 4% of the bill on DeepSeek).
Method (principle 11). (1) Split our policy into its components and each external architecture into its components, so that rejecting an architecture does not reject its parts. (2) Match each component to the failure mode it addresses, using the conditions under which it was shown (16.10; consultant's F and G of `lit/L1.md`). (3) Label each piece of evidence: **measured** (our runs, interval), **bounded** (replay or ceiling: a room, not an effect), **[I]** interpretation, **cited** (another's read, not re-run). (4) Compare whole configurations. No model request; the one new measurement is the share of each bill spent on failing tasks (below).

**A. Our policy, component by component**
| Component | What it addresses | Evidence | Verdict |
|---|---|---|---|
| Delivery: the list is declared once at task start and never changed; what search finds arrives as text (cache-safe) | A tool array changed mid-task loses the cache | Measured, two models (Stage A and C); cited: Tool-Prune, Vanta, vendor documents agree | **Keep** |
| Exposure of a short predicted list (about 9 tools declared directly) | Search requests and the results they carry (the main cost on the design models) | Measured held-out: requests per task 0.79, 0.74, 0.38 of the default; bill 0.947 [0.899, 0.995] (DeepSeek, exposure alone), 0.904 [0.817, 1.006], 0.709 [0.634, 0.792] | **Keep** |
| The list's source: one predictor call at task start (5 to 7% of the bill) | Which tools to declare | Measured: a fixed list on GLM is dearer (1.093 [0.83, 1.38] against its same-day default, cross-day contrast with the policy 0.57 [0.40, 0.81], indicated not controlled); a cheaper predictor shows no saving (1.023 [0.942, 1.111], one day, 90 tasks). Bounded: replayed fixed and retrieval lists are no cheaper than the default or 2 to 5% dearer than the predictor's. Not tested held-out on the design models | **Keep; "a predictor is needed" is not claimed** |
| Search as the fallback | A needed tool not on the list (57%, 80%, 62% of tasks miss at least one; 16.7) | Measured: tasks with a miss succeed less (mostly difficulty); cited: LaunchDarkly, a missed search followed by giving up | **Keep** (it is the safeguard against that failure) |
| Execution control (stops at a step, a bill, error or text-only loops) | Runaway tasks | Measured: policy against exposure alone 0.973 [0.918, 1.037], accuracy +0.007 [−0.029, 0.044]. Bounded (replay): saves 3.75% [2.1, 5.6] at a cost of 9 of 339 successes; the error-loop signal alone never met a success (0 of 38 runs) and the best loss-free rule saves at most 1.2% in sample | **Drop from the configuration; defer.** This is a tie-break (simplicity, and the replay's lost successes), not a finding that the control has no function: the test of it had a 7% to 19% chance of passing |
| Per-model choice of control | Different models, different failures | The frozen rule was not met; it had a 7% to 19% chance of passing at this size (7.3) | **Drop** |

**B. External mechanisms as components**
| Component (architecture it comes from) | Failure mode it could address | Conditions differ in | Verdict |
|---|---|---|---|
| Cache-safe layout (CacheRouter, Tool-Prune, Baseten) | Cache loss | None: we already append text | Already in the policy |
| A cheap model executes long-tail calls (CacheRouter router) | Remaining searches and carried results (4.9% to 12.8% of the policy bill) | Their router served 4 calls in 30 questions; our tasks make 12 to 25 long-tail calls over 5 to 9 tools | Not supported as an addition; unresolved on DeepSeek (+3.4% at an assumed cost, negative above 3,400 units), negative elsewhere (16.10) |
| Bundled meta-tools (AWO) | Login-only requests, 5.5%, 8.6%, 11% of the policy bill; the removable part (credential calls absorbed into the login) is 20%, 43%, 23% of them, about 1.1%, 3.7%, 2.6% of the bill (E4, by request count) | Their agent writes code; closed models, one run, no intervals, meta-tools derived on the evaluation tasks, Claude's success fell 89.3% to 85.7%, gpt-oss worse; ours makes one call per request | **The one complement with same-benchmark cost evidence (with those limits);** no test with the policy; conditional (16.10) |
| Text memory of lessons (Hwang's "Insight") | Failing tasks (an accuracy question, not a bill one) | Near request-neutral (1.03 and 1.11 times the calls; the 2.7 times figure is H-EPM, a tool suggestion); the gain is small (+0.029, +0.047), significant in 4 of 9 and 5 of 9 models, with one significant loss; text in the system prompt, small catalogues | Deferred: it bears on accuracy (the supervisors' "as high as possible", G0a), not on the bill; see the failing-task shares below |
| History or bundle memory for the list (PEToolLLM, PTR, TRACER) | Cold start of the predictor | Small catalogues, simulated histories, tokens not billed cost | **Pending the audited pilot** |
| Restricting the visible tools (ToolNet −0.121 on BFCL-v4) | Fewer tools in the prompt | Removes tools; ours removes nothing, search stays | Avoided by design |
| Loop and step guards (BAGEN) | Runaways | Cost accuracy at the edge there and here | Deferred with our control |
| Retrieval list (RAG-MCP, ITR) | The list's source | Low grade, tokens only, small catalogues | Not evidence; an offline replay only |
| Per-step re-selection, as array edits | Topic changes | 60% to 88% of our tasks span two or more apps; array edits lose the cache | Rejected as array edits; deferred as text appends |

**C. What the failing tasks cost (new, measured; E5).** The share of each arm's bill spent on tasks that do not succeed, and how much of it on tasks that never complete (step cap or stop) against tasks that complete with a wrong result (the success flag is the as-logged one; the corrected grading moves a few tasks):
| Arm | Failing tasks, share of bill | Never completed | Completed, wrong |
|---|---|---|---|
| DeepSeek default | 0.371 [0.285, 0.456] | 0.236 [0.153, 0.318] | 0.134 [0.077, 0.201] |
| DeepSeek exposure alone | 0.326 [0.229, 0.417] | 0.156 [0.077, 0.239] | 0.170 [0.101, 0.245] |
| DeepSeek policy | 0.354 [0.264, 0.442] | 0.245 [0.158, 0.334] | 0.109 [0.055, 0.170] |
| gpt-oss default / policy | 0.784 [0.729, 0.833] / 0.708 [0.636, 0.769] | 0.248 / 0.195 | 0.537 / 0.513 |
| GLM default / policy | 0.753 [0.693, 0.804] / 0.336 [0.247, 0.418] | 0.660 / 0.118 | 0.094 / 0.218 |
- [O] A third of the DeepSeek bill and 71% to 78% of gpt-oss's goes to tasks that fail; on gpt-oss most of it to tasks that complete and are wrong (capability, not runaway), on GLM's default two thirds to tasks that never complete (the login loop). The never-completed share of the DeepSeek default (0.236) matches the 24% of section 5 (for the DeepSeek policy arm the control's own stops count as never completed).
- [I] A stop rule can only act on the never-completed part, and its measured function there is small (section 5). A mechanism that raises success (memory of lessons) acts on the completed-wrong part, but turning a wrong completed task into a right one does not lower the bill (it can raise it), so these shares are a ceiling for the cost per solved task, which is an accuracy question (G0a), and not for the bill. **They show where a mechanism could act, not a saving, and success cannot be replayed.**

**D. Configurations compared**
| Configuration | Bill against the default (held-out) | Accuracy difference | Evidence | Verdict |
|---|---|---|---|---|
| Default (search on demand) | 1 | 0 | Baseline | Comparator |
| **Exposure alone** (predicted list declared in the tool list once at task start (not changed during the task), search fallback; no control, one configuration for all models) | 0.947 [0.899, 0.995] DeepSeek; 0.904 [0.817, 1.006] gpt-oss; 0.709 [0.634, 0.792] GLM | +0.017 [−0.019, 0.053]; +0.074 [0.012, 0.137]; +0.432 [0.360, 0.504] | Measured, held-out, three models (on gpt-oss and GLM it is the policy that was run) | **Best supported among the configurations measured held-out** (against the policy it is a tie, broken by simplicity) |
| The existing policy (exposure plus control on DeepSeek) | 0.919 [0.868, 0.975] DeepSeek | +0.022 [−0.012, 0.054] | Measured; the extra 2.7 points are not resolved (pol/H 0.973 [0.918, 1.037]) and the replay costs successes | An option, not better justified |
| Simpler than exposure (fixed list, retrieval list, cheaper predictor) | cheaper predictor 1.023 [0.942, 1.111] (one day, 90 tasks; includes a 5.8% saving and an 11% rise); fixed list on GLM 1.093 [0.83, 1.38] of its same-day default; replays cannot order lists (the predictor's own list replays at 1.002 against a real 0.919) | fixed list on GLM +0.183 [0.050, 0.317]; others not measured | Replay and one-day tests | **Unresolved; not tested held-out on the design models** |
| Exposure plus a complement (bundling, memory seeds, router, text memory) | not measured | not measured | Bounded only (16.6, 16.10, C above) | **None justified now;** memory seeds wait for the audit; bundling is conditional |
- [I] **Draft recommendation (the lead's reading; the human decides).** The configuration best justified by the evidence is *exposure alone*: predict a short list at task start, declare it in the tool list once (it stays constant during the task), keep search as the fallback, with no execution control and no per-model choice. It is the simplest configuration measured held-out: cheaper by point estimate on every model (resolved on DeepSeek, narrowly, and on GLM; not resolved on gpt-oss) with no observed accuracy loss. Against the policy that was run it is a **tie** (0.973 [0.918, 1.037]; the comparison had a 7% to 19% chance of showing a difference), broken by simplicity and by the replay's lost successes; nothing in the evidence shows the control has no function. It is the best supported among the configurations actually measured held-out; the strong alternatives (a fixed or retrieval list on the design models, a default fixed by a prompt) were not measured. It differs from the policy that was run only on DeepSeek, by about 3 points of bill that are unresolved and that the replay buys with successes. **Caveat:** on DeepSeek its cost-per-solved-task interval includes 1 (0.928 [0.855, 1.002]); the DeepSeek saving is thin (0.5% to 10%) and the held-out period shows it moves (0.98, 0.92, 0.87 over the run).
- [I] **No complement is justified yet.** Memory is the one component left open by design. **Decision rule for memory, fixed before the audited result (draft; no threshold).** The pilot is estimation-only (no test, no verdict; INT-T-022). Own history against the popularity placebo (the plan's primary pair) is reported in both populations (strong habit and none) as a bill estimate and an accuracy estimate with intervals, and read by direction only: a saving in both populations with accuracy not lower makes it a candidate; anything else is recorded as *not included, unresolved*, not rejected; a loss is reported as a loss. A candidate still cannot join before its union with the predictor's list is tested, which the logs held cannot do (a conditional test, not authorized); so the pilot alone cannot include memory and no minimum size is needed now. The pilot's smallest resolvable effect is 13.8%, 21.5% or 29.0% while the simulated effect of own history over the popularity list is about −3% to +2% (decision brief of 16 Dec), so *unresolved* is the expected outcome. Login bundling is the other candidate, with a measured removable part of about 1% to 4% of the policy bill and contrary external evidence (gpt-oss).
- [I] **Not integrated: the audited memory result.** The pilot has not produced one (16.4, map). Nothing from its interim looks is used.
- **Validation essential to this recommendation (nothing else is):** (1) the audited pilot result (running, its own authorization) before memory is included or excluded; (2) an independent audit of sections 13 to 16 including this one (offline, the consultant); (3) only if the DeepSeek saving is quoted as a number: the default and the policy on the same 90 tasks on a second day (about 1,900 requests; 16.4), the one evidence-backed test on record that bears on it, which needs your authorization. Not essential to this recommendation: a billed static or retrieval arm (it bears on whether a predictor is needed, which is not claimed), a bundling arm (a combination claim), a router, per-step re-selection, loading everything held-out (G0b decides whether the all-tools baseline is required).
- Limits. The configurations were not compared with a default fixed by a prompt (a login hint, a stop rule), which matters most for GLM, whose 0.709 and +0.432 are against the unmodified default. The failing-task shares use the as-logged success flag; E5 is a ceiling; the external figures are the consultant's reads, not hash-verified; the comparison of configurations on DeepSeek rests on the exposure-alone arm run in the same period and on the same tasks (H, 415 task-passes).

### 16.4 What is still not closed (in order of what would change a decision)
| Question | State | Evidence | What would close it (needs the human's authorization) |
|---|---|---|---|
| Does the DeepSeek saving depend on the period (default's runaway rate, route)? | **Open** | 16.1: ratio 0.98, 0.92, 0.87 over the run; typical tasks alone 1.03, 0.91, 0.94 | The default and the policy on the same tasks on a second day (DeepSeek: A1 on the 90 same-day tasks, about 1,900 requests) |
| Predictor against a fixed list on apps the history covers | **Open** | 16.3 and 16.5; cannot be replayed from held-out logs (no covered apps) | A fixed-list arm on development-type tasks with leave-scenario-out history |
| gpt-oss saving (0.904 [0.817, 1.006]) | **Open; probable** | Section 7.2: about 300 scenarios needed; thirds 0.81, 1.05, 0.85 | One or two more passes of both arms on gpt-oss |
| Cheaper predictor on DeepSeek | **Unresolved**; no saving shown; not needed by any decision named here | 16.2 | About 240 scenarios to resolve 3%; the human decides whether it matters |
| Execution control | **Deferred, not closed**: not shown to matter on held-out tasks, in a period with a lighter runaway tail than development | Section 5 | Reopen if a same-day default shows a heavy runaway tail, a model or route shows a loop failure exposure does not remove, or an offline replay of a revised guard on logged runs loses no success (the error-loop signal first); the map node holds the conditions |
| Predictor against a fixed list on the design models, held-out | **Bounded by replay, not measured** | 16.5: replay 1.03 to 1.04 of the default (0.99 to 1.08 over the premium range) | A static arm on the design models |

## Appendix A: sources (all under `design/package-v5/`)
| Analysis | Report | What it covers |
|---|---|---|
| Shared data | `inputs/rq/ws6/data/` (`tools/rq/ws6_extract.py`) | 3,091 task-passes and every request; reproduces the frozen ratios exactly |
| Bill anatomy | `inputs/rq/ws6/bill-anatomy/REPORT.md` | decomposition, tails, price space, cost per success, dev vs held-out |
| Accuracy anatomy | `inputs/rq/ws6/accuracy-anatomy/REPORT.md` | failure taxonomy, discordant pairs, GLM loops, stops, place_order, ungraded tasks |
| Policy internals | `inputs/rq/ws6/policy-internals/REPORT.md` | predictor recall, control replay and frontier, factorial, selection |
| Heterogeneity | `inputs/rq/ws6/heterogeneity/REPORT.md` | subgroups, scenario and cross-model effects, regression to the mean, meta-analysis |
| Statistics | `inputs/rq/ws6/statistics/REPORT.md` | subsampling, power, estimators, Bayesian bootstrap, frozen rule, dev vs held-out |
| Trajectories | `inputs/rq/ws6/trajectories/REPORT.md` | behaviour metrics, 58 case studies, mechanism codebook |
| Audit | `inputs/rq/ws6/audit/AUDIT.md` | independent check of every number; findings applied 2026-12-19 |
| Step 0 | `inputs/rq/ws6/step0/step0.py`, `step0.json` | offline predictions for a static-exposure arm and a cheaper predictor (section 14) |
| WS7 follow-ups | `inputs/rq/ws7/` (`README.md`, `results.json`, `screen/`), `tools/rq/ws7_analyze.py`, `ws7_predictor_screen.py` | cheaper predictor, static list, same-day controls (section 15) |
| WS7 deep analysis | `tools/rq/ws7_deep.py`, `tools/rq/ws7_replay.py`; `inputs/rq/ws7/deep/` (A, B, C json) | time stability, cheaper-predictor decomposition, predictor against static list (section 16) |
| Corrections | `tools/rq/ws6_rescore.py`, `ws6_corrected.py`, `ws6_cps.py`; `inputs/rq/ws6/CORRECTIONS.md` | grading of the 33 tasks, E7 by any route, corrected accuracy and cost per success |
