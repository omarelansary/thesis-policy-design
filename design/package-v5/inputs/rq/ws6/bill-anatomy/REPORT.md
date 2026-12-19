# WS6 bill anatomy: where the policy's saving (or cost) comes from

**Status.** Post hoc, exploratory analysis of the Phase B held-out runs (offline, standard library, no model request). Nothing here changes a frozen label. Tags: [O] measured, [I] interpreted, [S] speculation. "Oracle" marks a quantity that uses outcomes or hindsight; everything else could be known when the policy runs. Bill at r = 0.08, w = 4 unless a price is named. A / B is the first arm over the second. Intervals are scenario-clustered 95% percentile bootstrap (B = 2000, seed 20261213, the same draws for every statistic of a contrast). Contrasts and n are as in `HELDOUT-RESULTS-2026-12-18.md`: DeepSeek pol/a1 411 task-passes (139 scenarios), gpt-oss 417, GLM 417, DeepSeek H/a1 414, pol/H 411. All numbers reproduce the frozen ratios (0.919, 0.904, 0.709, 0.947, 0.973).

## 1. Key findings

1. **The saving is entirely fewer requests, not cheaper requests.** Requests per task-pass A/B: DeepSeek 0.786 [0.753, 0.821], gpt-oss 0.738 [0.689, 0.787], GLM 0.375 [0.337, 0.419]. The per-request bill is higher under the policy, 1.10 on DeepSeek (prompt 1.012, cache 1.050, output 1.033), 1.14 on gpt-oss, 1.8 on GLM, and the predictor adds 1.066 [1.055, 1.077], 1.078 and 1.052. Meaning: the policy does not shrink prompts or improve caching (its cache-hit share is lower on every model, marginally so on gpt-oss); it removes turns.
2. **The removed turns are search turns.** Searches per task (A1 to pol): DeepSeek 9.0 to 3.3, gpt-oss 8.2 to 0.8, GLM 4.2 to 1.0; each avoided search frees 1.6 [1.4, 1.9] requests on DeepSeek and 1.6 [1.2, 1.9] on gpt-oss. Meaning: the exposure module works by turning "search, then call" into a direct call. On GLM it is something else: 93% of the request saving sits in the 236 tasks where A1 hit a cap (loop prevention), and searches saved explain none of it.
3. **The saving is back-loaded and the cost front-loaded.** In requests 0 to 9 the policy costs 11 points of the comparator's bill (DeepSeek), 13 (gpt-oss), 18 (GLM); from request 10 on it saves 19, 23, 47 points. Meaning: a policy that pays the predictor, a cold first request and a larger tool array up front only wins on tasks that run long enough; the net is 8.1 [2.5, 13.2], 9.6 [-0.6, 18.3], 29.1 [20.8, 36.6] points.
4. **The predictor call is the largest single cost and a design lever.** It is 6.2% (DeepSeek), 7.2% (gpt-oss), 4.9% (GLM) of the policy's bill, mostly output: about 2,000 output tokens per call on DeepSeek, 95% of them reasoning (gpt-oss 617 tokens, 90%; GLM 620, 89%). With the predictor removed (arithmetic on the observed runs, behaviour fixed [S]) pol/a1 would read 0.863 [0.816, 0.916] DeepSeek, 0.839 [0.753, 0.940] gpt-oss (resolved), 0.674 [0.600, 0.756] GLM; with only its reasoning tokens removed 0.870, 0.872, 0.687.
5. **The headline is not carried by a few runaway tasks, but the labels differ by estimator.** DeepSeek pol/a1: ratio of sums 0.919 [0.868, 0.975], geometric-mean paired ratio 0.921 [0.872, 0.976], median paired ratio 0.915 [0.877, 0.960], 99th-percentile winsorised 0.931 [0.880, 0.984]. gpt-oss: ratio of sums 0.904 [0.817, 1.006] (unresolved) but geometric mean 0.873 [0.810, 0.944] and median 0.837 [0.770, 0.899], and every trimmed or winsorised version resolved. Meaning: on gpt-oss the typical task is about 16% cheaper; the unresolved label belongs to the tail-weighted estimator.
6. **The place_order asymmetry in the results note is a measurement artefact.** `place_order` counts only direct calls by name; A1 reaches the tool through `tools__call`. By any route, DeepSeek A1 attempts place_order in 115 of 416 task-passes, pol in 117 of 412, H in 124 of 415 (flag: 0, 92, 96). Corrected splits for DeepSeek pol/a1: tasks with an attempt in either arm 0.974 [0.870, 1.092] (n = 122), none 0.897 [0.840, 0.958] (n = 289, resolved). Meaning: the E7 exclusion removes the 92 tasks where the exposure used the direct route and the request factor is 0.70, the tasks where the exposure worked best; "the saving is tied to place_order" does not follow.
7. **Per solved task the policy is clearly cheaper on every model.** Cost per solved task A/B: DeepSeek 0.887 [0.820, 0.964] (341 against 329 successes), gpt-oss 0.728 [0.580, 0.912] (164 against 132), GLM 0.322 [0.258, 0.398] (326 against 148). Meaning: where accuracy rises, the bill-per-task ratio understates the benefit; the point estimates are cheaper and at least as accurate on all three (the DeepSeek accuracy difference, +0.029 [-0.005, 0.063], includes 0).
8. **Price space.** DeepSeek pol/a1 is resolved cheaper over 70% of the grid r in [0.01, 1], w in [1, 8], never resolved dearer, and point-dearer only for w >= 8 with r < 0.018. At w = 4 it is resolved for r >= 0.04. gpt-oss is resolved for r >= 0.098 at w = 4 (r >= 0.081 at w = 3); under the ScaDS meta vector (0.2, 0.02, 0.6, so r = 0.1, w = 3) it reads 0.889 [0.800, 0.992]. GLM is resolved everywhere. Meaning: the sign is stable; resolution depends on the cache discount, because the policy saves tokens and a deeper discount shrinks what a token saves.
9. **The saving comes from typical tasks; the control's net contribution is small.** DeepSeek pol/a1 splits into 360 completed-completed tasks (ratio 0.903, 7.0 [3.2, 10.5] of the 8.1 points), 16 tasks where pol completed and A1 capped (+4.0 points), 16 tasks where the policy stopped and A1 completed (-3.3 points; pol spent 386k against A1's 252k, and A1 succeeded on 12 of them), 19 policy stop against A1 cap (+0.4). Meaning: the control wins on runaways and loses on false stops, roughly cancelling, consistent with pol/H = 0.973 [0.917, 1.037].
10. **Dispersion is large.** DeepSeek: gross saving 20.0 [16.9, 23.0] points against gross loss 11.9 [9.0, 15.6] points; 58% of tasks are cheaper, 32% are more than 10% dearer. Dropping the 5 most favourable tasks (1.2%) moves the ratio to 0.949 [0.897, 1.004]; dropping the 5 least favourable moves it to 0.893. Meaning: the resolved label sits on a symmetric noisy tail, not on a handful of one-sided outliers.
11. **Wall-clock is not a resource finding.** Task seconds A/B: DeepSeek 0.873 [0.785, 0.972], gpt-oss 0.789 [0.715, 0.875], GLM 0.485 [0.436, 0.538], but API latency is only 4 to 12% of recorded seconds (request spacing dominates), and summed API latency on DeepSeek is 1.040 [0.959, 1.129]: fewer requests but each takes 1.26 [1.17, 1.35] times longer.
12. **The bill effect generalised from development.** Pilot (train, 30 task-passes, 10 scenarios) against held-out: DeepSeek 0.879 [0.755, 1.146] against 0.919; gpt-oss 0.910 against 0.904; GLM 0.682 [0.419, 1.009] against 0.709. Ten-scenario held-out subsets span 0.77 to 1.11 (5th to 95th percentile) on DeepSeek, so the pilot could not have told. What did not generalise: the whole-bill gain of the earlier stand-in (A0 0.818, Stage C H/A1 0.677), which came from tail removal.
13. **Not driven by the network switch or by missing cells.** DeepSeek pol/a1 before the switch 0.959 [0.883, 1.041] (n = 235), after 0.887 [0.819, 0.967] (n = 167); the difference is 0.926 [0.823, 1.039], not resolved. If the 5 pol cells missing under the driver rule had cost twice what A1 spent on them, the ratio would be 0.960.

## 2. Method (rerun)
All scripts are in this folder; each runs offline with `python3 -I`, reads `../data/*.jsonl` (and, for the pilot, `inputs/pilot/local/runs-rq-train` through the frozen `tools/rq/eval_analyze.py`, imported unchanged).

| Script | Output | Time |
|---|---|---|
| `common.py` | loader, scenario-clustered bootstrap (one set of draws per contrast), Shapley split | library |
| `anatomy.py` | `anatomy-all.json`, `anatomy-schema.json` (parts 1, 2, 3, 5) | 4 min |
| `pricegrid.py` | `price-grid.json` (part 4) | 1 min |
| `moderators.py` | `moderators.json` (place_order routes, switch, task moderators, missing cells) | 3 min |
| `extras.py` | `extras.json` (search turns, counterfactual arithmetic, gross savings and losses) | 2 min |
| `devheld.py` | `dev-vs-heldout.json` (part 6) | 1 min |
| `switchtest.py`, `missing_sens.py` | `switchtest.json`, `missing-sensitivity.json` | seconds |
| `render.py [add\|mult\|profile\|robust\|tails\|strata\|res\|schema]` | prints tables from the JSON | seconds |

Definitions. Bill = fresh + r cached + w completion (reasoning counted in completion, as billed), checked against `taskpasses.jsonl` and `calls.jsonl` row by row (all 3,091 task-passes reconcile exactly; the predictor request is the request with `n_tools == 0`, one per task-pass in policy arms). **Additive split:** each component's difference over the comparator's total bill, so the components sum to ratio minus 1. **Multiplicative split:** log ratio = log(main requests per task) + Shapley split of log(bill per request) over prompt size P, cache-hit share h and output per request O, with b = P(1 - h(1 - r)) + wO, + log(predictor overhead), the last being (total/main) of A over B; the factors multiply to the ratio exactly. **Tails:** shares of the saving rank tasks by the saving itself (an outcome ranking, which inflates shares; see section 4). **Strata** use outcomes (oracle labels, for description only). **Counterfactuals** are arithmetic on observed bills with behaviour held fixed.

## 3. Results in detail

### 3.1 Additive split (points of the comparator's bill; negative = saving)
| Contrast | Total | Main fresh | Main cached | Reasoning out | Visible out | Predictor (fresh, cached, output) |
|---|---|---|---|---|---|---|
| DeepSeek pol/a1 | -8.1 [-13.2, -2.5] | -3.6 [-5.4, -1.6] | -7.5 [-9.7, -5.2] | -1.3 [-2.7, +0.3] | -1.4 [-1.8, -0.8] | +0.1, +0.4, +5.2 (sum +5.7) |
| gpt-oss pol/a1 | -9.6 [-18.3, +0.6] | -4.9 [-8.2, -0.9] | -7.9 [-11.7, -3.3] | -2.5 [-5.7, +0.3] | -0.8 [-1.0, -0.6] | +2.3, +0.7, +3.5 (sum +6.5) |
| GLM pol/a1 | -29.1 [-36.6, -20.8] | -12.1 [-14.8, -9.3] | -19.2 [-22.2, -16.0] | -0.2 [-2.5, +2.4] | -1.0 [-2.1, +0.1] | +0.5, +0.6, +2.5 (sum +3.6) |
| DeepSeek H/a1 | -5.3 [-10.1, -0.5] | -2.6 | -6.0 | -1.7 | -1.2 | +0.1, +0.4, +5.8 |
| DeepSeek pol/H | -2.7 [-8.3, +3.7] | -0.9 [-2.7, +1.1] | -1.6 [-4.0, +1.1] | +0.6 | -0.1 | 0.0, 0.0, -0.7 |

[O] Token types do not carry the story: fresh and cached input fall together because the whole conversation is shorter. Main-loop output is a small part of the saving (-1.3 to -2.7 points on DeepSeek and gpt-oss) and is outweighed by the predictor's output (+3.5 to +5.8 points).

### 3.2 Multiplicative split (A/B; factors multiply to the ratio)
| Contrast | Requests | Prompt/request | Cache share | Output/request | Predictor overhead | **Ratio** |
|---|---|---|---|---|---|---|
| DeepSeek pol/a1 | 0.786 [0.753, 0.821] | 1.012 [0.978, 1.046] | 1.050 [1.027, 1.074] | 1.033 [1.019, 1.051] | 1.066 [1.055, 1.077] | 0.919 |
| gpt-oss pol/a1 | 0.738 [0.689, 0.787] | 1.059 [1.000, 1.138] | 1.024 [0.999, 1.050] | 1.048 [1.013, 1.073] | 1.078 [1.066, 1.091] | 0.904 |
| GLM pol/a1 | 0.375 [0.337, 0.419] | 1.174 [1.084, 1.268] | 1.176 [1.125, 1.237] | 1.302 [1.239, 1.371] | 1.052 [1.045, 1.060] | 0.709 |
| DeepSeek H/a1 | 0.803 [0.768, 0.837] | 1.036 [0.998, 1.074] | 1.038 [1.019, 1.063] | 1.023 [1.011, 1.036] | 1.071 [1.058, 1.085] | 0.947 |
| DeepSeek pol/H | 0.981 [0.940, 1.026] | 0.978 [0.942, 1.015] | 1.010 [0.989, 1.032] | 1.010 [0.991, 1.030] | 0.994 [0.984, 1.003] | 0.973 |
| DeepSeek control only / a1 (20 scen.) | 0.989 [0.944, 1.034] | 0.998 | 0.934 [0.885, 0.984] | 1.000 | 1.000 | 0.922 |

[O] The saving of control alone is a cache effect (0.934), not fewer requests: with the control on, tasks end at the same request count but the cache-hit share is higher (0.875 against 0.855). Over 60 task-passes in 20 scenarios this is exploratory.

Descriptives (matched sets; A1 | pol): requests per task DeepSeek 24.4 | 20.2 (one is the predictor), gpt-oss 28.9 | 22.3, GLM 35.0 | 14.1; prompt tokens per request 31.3k | 30.6k, 12.4k | 13.1k, 13.6k | 16.4k; cached share 0.919 | 0.908, 0.932 | 0.923, 0.912 | 0.870; output tokens per request 403 | 536, 162 | 212, 168 | 437; reasoning share of output 0.50 | 0.59, 0.86 | 0.88, 0.48 | 0.54; bill split fresh/cached/output for A1 DeepSeek 39/36/25%, pol 39/31/30%. Predictor per call: DeepSeek about 190 fresh, 7.7k cached, 2,030 output tokens, 10.9 s (17% of the arm's API latency); gpt-oss 1.6k fresh, 5.8k cached, 617 output, 5.2 s; GLM 0.5k fresh, 6.9k cached, 620 output, 3.5 s.

### 3.3 Turn profile and tool-schema cost
Bill by request index (per task, DeepSeek pol/a1; points of A1's bill saved, positive = saving):
| Request index | 0 | 1-4 | 5-9 | 10-19 | 20-29 | 30-39 | 40+ |
|---|---|---|---|---|---|---|---|
| DeepSeek | -3.9 | -5.1 | -2.0 | +4.4 | +6.0 | +2.5 | +6.2 |
| gpt-oss | -0.9 | -6.8 | -5.4 | +3.4 | +9.2 | +7.9 | +2.3 |
| GLM | -0.3 | -7.7 | -10.0 | +9.1 | +10.7 | +13.3 | +13.9 |

Intervals are in `anatomy-all.json` (DeepSeek: -3.9 [-4.8, -3.1] at index 0, +6.2 [3.4, 9.2] at 40+). Requests at the same index cost about the same in both arms (DeepSeek index 10-19: 6.9k against 6.6k per request); the policy wins because fewer tasks reach late indices.

Tool-array tokens (first agent request, OLS of prompt on declared tool count and instruction length; policy arms declare 17 to 35 tools, A1 always 17 in a text layout):
| Model | Tokens per declared tool | Intercept | Predicted prompt at 17 tools | A1 observed first prompt | Mean tools declared, pol (A1 17) | First-request cached share, A1 / pol |
|---|---|---|---|---|---|---|
| DeepSeek | 178 | 1.84k | 4.87k | 4.97k | 26.1 | 0.65 / 0.37 |
| gpt-oss | 93 | 2.42k | 3.99k | 3.97k | 25.0 | 0.25 / 0.15 |
| GLM | 153 | 1.73k | 4.33k | 4.33k | 25.8 | 0.43 / 0.07 |

[O] The same per-tool cost reproduces A1's constant first prompt within 2%, so A1's text layout and the policy's array layout cost the same tokens per tool. The policy declares about 9 more tools (+1.6k tokens on DeepSeek, +0.7k gpt-oss, +1.4k GLM) and loses most of the cache on its first agent request (the tool array changes per task): fresh tokens in that request 4.3k against 1.7k (DeepSeek), 4.2k against 3.0k, 5.5k against 2.5k. [I] The schema and cold-start cost is of the order of 2 to 3 points of the bill (a warm first request alone is worth 2.5 points on DeepSeek: 0.894 [0.843, 0.948]); against it, the turns saved from request 10 on are worth 19, 23 and 47 points (finding 3).

### 3.4 Tails and robust estimators (pol/a1; ratio [95%])
| Estimator | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| ratio of sums | 0.919 [0.868, 0.975] | 0.904 [0.817, 1.006] | 0.709 [0.634, 0.792] |
| geometric mean of paired ratios | 0.921 [0.872, 0.976] | 0.873 [0.810, 0.944] | 0.643 [0.588, 0.701] |
| median paired ratio | 0.915 [0.877, 0.960] | 0.837 [0.770, 0.899] | 0.686 [0.627, 0.752] |
| trim 5% largest bills | 0.925 [0.875, 0.984] | 0.855 [0.795, 0.931] | 0.670 [0.614, 0.739] |
| trim 10% largest bills | 0.911 [0.859, 0.974] | 0.836 [0.774, 0.901] | 0.667 [0.611, 0.724] |
| trim 5% largest abs. differences | 0.938 [0.903, 0.979] | 0.850 [0.803, 0.920] | 0.717 [0.656, 0.781] |
| trim 10% largest abs. differences | 0.960 [0.926, 0.991] | 0.875 [0.825, 0.929] | 0.720 [0.671, 0.778] |
| winsorised at pooled 95th / 99th pctile | 0.932 / 0.931 (upper 0.982, 0.984) | 0.880 / 0.888 (upper 0.948, 0.975) | 0.690 / 0.696 |

DeepSeek H/a1: ratio of sums 0.947 [0.899, 0.995], geometric mean 0.927 [0.876, 0.978], median 0.925 [0.884, 0.962]; trimming the 5% (10%) largest differences gives 0.967 [0.928, 1.008] (0.976 [0.941, 1.011]), unresolved. DeepSeek pol/H: every estimator lies between 0.97 and 1.01, all unresolved.

Distribution of bills per task (DeepSeek, pol | a1): median 97k | 109k, mean 145k | 157k, 90th percentile 325k | 361k, 99th 615k | 674k, maximum 673k | 1,005k. The top 10% of tasks hold 32% | 31% of the total bill in both arms. Share of tasks cheaper under the policy: 58% [53, 64] DeepSeek, 65% [60, 70] gpt-oss, 79% [73, 84] GLM.

Dropping extreme tasks (ratio of sums, k tasks dropped):
| k | DeepSeek: k largest savings | DeepSeek: k largest losses | gpt-oss: largest savings | GLM: largest savings |
|---|---|---|---|---|
| 1 | 0.928 [0.876, 0.982] | 0.911 [0.861, 0.967] | 0.919 [0.826, 1.017] | 0.713 |
| 5 | 0.949 [0.897, 1.004] | 0.893 [0.845, 0.945] | 0.939 [0.847, 1.041] | 0.727 |
| 10 | 0.969 [0.916, 1.024] | 0.877 [0.831, 0.927] | 0.960 [0.863, 1.068] | 0.744 |

[O] The saving is concentrated: ranked by saving, the top 1% of DeepSeek tasks (4) carry 34% [19%, 91%] of the net saving and the top 5% (20 tasks) about 100% [63%, 273%]. [I] These shares are inflated by ranking on the outcome and by the offsetting losses (gross losses 12 points); they say the net effect is a difference of two large opposed tails, not that a few tasks are special.

By end state (A class, B class; DeepSeek pol/a1; points of A1's bill; A1 accuracy in brackets):
| A / B | n | Ratio | Points saved |
|---|---|---|---|
| completed / completed | 360 | 0.903 | +7.0 [+3.2, +10.5] |
| completed / capped | 16 | 0.552 | +4.0 [+1.8, +6.7] |
| policy stop / capped | 19 | 0.967 | +0.4 [-0.9, +2.0] |
| policy stop / completed | 16 | 1.533 | -3.3 [-6.2, -1.1] (A1 accuracy 0.75) |
gpt-oss: completed/completed 343, 0.879, +8.4 [3.0, 13.7]; completed/capped 45, 0.515, +10.6 [6.7, 14.7]; capped/completed 21, 2.684, -8.8 [-16.8, -3.3]; capped/capped 8. GLM: completed/capped 226, 0.597, +25.6 [18.5, 31.9]; completed/completed 172, 0.769, +7.3 [4.4, 10.6]; capped/completed 9, 2.447, -3.1.

### 3.5 Like for like and cost per solved task (pol/a1; oracle strata)
| Stratum (A succeeds / B succeeds) | DeepSeek n, ratio | gpt-oss n, ratio | GLM n, ratio |
|---|---|---|---|
| both succeed | 310, 0.899 [0.847, 0.956] | 87, 0.860 [0.779, 0.955] | 131, 0.792 [0.718, 0.883] |
| both fail | 51, 0.974 [0.889, 1.069] | 208, 0.962 [0.830, 1.125] | 74, 0.914 [0.739, 1.128] |
| only pol succeeds | 31, 0.657 [0.482, 0.845] | 77, 0.733 [0.622, 0.874] | 195, 0.545 [0.473, 0.621] |
| only A1 succeeds | 19, 1.395 [1.071, 2.022] | 45, 1.003 [0.823, 1.213] | 17, 1.684 [0.855, 3.399] |
| **Cost per solved task, pol/a1** | **0.887 [0.820, 0.964]** | **0.728 [0.580, 0.912]** | **0.322 [0.258, 0.398]** |
| same at r = 0.02 / 0.5 | 0.929 [0.862, 1.007] / 0.812 | 0.758 [0.604, 0.947] / 0.678 | 0.361 / 0.250 |
| Share of bill spent on failed tasks, pol vs A1 | 0.349 vs 0.358 | 0.708 vs 0.784 | 0.336 vs 0.753 |

[O] Where both succeed the policy is 10 to 21% cheaper, so the saving is not an artefact of the accuracy difference. Tasks A1 fails and the policy solves are cheaper under the policy too (A1 spends on loops or wrong turns). The 19 DeepSeek tasks only A1 solves cost the policy 1.40 times as much: false stops and runaways, the cost of the policy's losses. [I] gpt-oss spends 71 to 78% of the bill on tasks that fail, in both arms: accuracy 0.39 against 0.32, so most of the bill buys nothing; the policy's solved-task advantage is as much about accuracy as about turns.

### 3.6 Price space (pol/a1; full 41 x 15 grid in `price-grid.json`)
Resolved-cheaper share of the grid r in [0.01, 1] (log), w in [1, 8]: DeepSeek 70% (rest point-cheaper except 1.8% point-dearer), gpt-oss 50% (rest point-cheaper), GLM 100%, H/a1 60% (10% point-dearer), pol/H 0% (all point-cheaper). Upper-limit crossing r at w = 1, 2, 3, 4, 6, 8: DeepSeek (none), (none), 0.024, 0.040, 0.076, 0.112; gpt-oss 0.046, 0.063, 0.081, 0.098, 0.131, 0.167; H/a1 (none), 0.023, 0.046, 0.069, 0.117, 0.165. The point ratio crosses 1 only for DeepSeek at w = 8 (r = 0.018) and H at w = 6 (r = 0.024) and w = 8 (r = 0.044).

Named vectors found in the repository (all applied to every model; r = cached/input, w = output/input):
| Vector | r, w | DeepSeek pol/a1 | gpt-oss pol/a1 | GLM pol/a1 | DeepSeek H/a1 |
|---|---|---|---|---|---|
| ScaDS meta in all 1,627 held-out run-meta files (0.2, 0.02, 0.6) | 0.1, 3 | 0.898 [0.847, 0.952] | 0.889 [0.800, 0.992] | 0.669 [0.596, 0.749] | 0.928 [0.878, 0.978] |
| frozen reference | 0.08, 4 | 0.919 | 0.904 | 0.709 | 0.947 |
| GLM-5.3 (0.70, 0.13, 2.2) and Z.ai (1.40, 0.26, 4.40) | 0.186, 3.14 | 0.873 [0.820, 0.929] | 0.868 [0.777, 0.974] | 0.617 [0.543, 0.698] | 0.907 |
| MiniMax-M3 (0.24, 0.048, 0.96) | 0.2, 4 | 0.878 [0.824, 0.934] | 0.870 [0.780, 0.976] | 0.625 | 0.911 |
| gpt-oss Groq (0.15, 0.075, 0.60) | 0.5, 4 | 0.841 [0.785, 0.901] | 0.842 [0.747, 0.952] | 0.550 | 0.881 |
| D5-style (0.18, 0.0036, 0.72) | 0.02, 4 | 0.963 [0.912, 1.019] | 0.941 [0.851, 1.043] | 0.796 [0.720, 0.880] | 0.985 [0.940, 1.029] |
| gpt-5-mini (0.25, 0.025, 2.0) | 0.1, 8 | 0.945 [0.890, 1.006] | 0.918 [0.827, 1.018] | 0.754 | 0.971 |
| gpt-5.4-mini (0.75, 0.075, 4.5) | 0.1, 6 | 0.929 [0.876, 0.987] | 0.908 [0.819, 1.009] | 0.725 | 0.957 |
Other cases (Qwen3.8, CoreWeave) lie between these. DeepSeek pol/H is point-cheaper (0.96 to 0.98) and unresolved under every vector. [O] Heavier output weights and deeper cache discounts both push the ratio towards 1, because the policy's saving is in input tokens and its extras (predictor, bigger turns) are in output.

### 3.7 Secondary resources (pol/a1)
| | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| Requests | 0.827 [0.795, 0.863] | 0.772 [0.724, 0.822] | 0.404 [0.365, 0.448] |
| Task seconds | 0.873 [0.785, 0.972] | 0.789 [0.715, 0.875] | 0.485 [0.436, 0.538] |
| Summed API latency | 1.040 [0.959, 1.129] | 0.926 [0.836, 1.023] | 0.750 [0.666, 0.850] |
| Latency per request | 1.257 [1.170, 1.349] | 1.199 [1.099, 1.286] | 1.858 [1.652, 2.113] |
| Output tokens | 1.101 [1.022, 1.188] | 1.008 [0.884, 1.129] | 1.053 [0.928, 1.196] |
| Fresh / cached tokens | 0.913 / 0.800 | 0.925 / 0.811 | 0.720 / 0.463 |
| API latency share of seconds, A1 | 0.10 | 0.04 | 0.04 |

[O] Seconds per request are about equal across arms (DeepSeek 26 s A1, 28 s pol; gpt-oss 55 s, 56 s): recorded seconds follow requests and are dominated by harness spacing, not by the model. [I] The honest latency finding is the API latency: no resolved reduction on DeepSeek, because the policy's turns and its predictor call (11 s, 17% of the arm's latency) are longer.

### 3.8 Development against held-out (bill ratio at r = 0.08; requests per task A, B)
| Source (n task-passes) | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| ws2 model-based forecast for exposure (`model`), typical tasks | 0.92 [0.84, 1.00]; out of fold 0.923 | 0.88 [0.77, 1.02]; out of fold 0.865 | not modelled |
| Stage C dev, H/a1 whole bill (two passes) | 0.677 [0.46, 0.99] | 0.950 [0.83, 1.06] | |
| Stage C dev, H/a1 never-capped | 0.97 [0.88, 1.06] | 0.85 [0.73, 1.00] | |
| A0 stand-in H/a1 (57 dev tasks x2) | 0.818 [0.689, 1.010] | | |
| Train pilot, pol/a1 (30) | 0.879 [0.755, 1.146]; acc 0.967 / 0.900; requests 10.3 / 13.5 | 0.910 [0.781, 1.042]; acc 0.60 / 0.60; 28.1 / 29.5 | 0.682 [0.419, 1.009]; acc 0.93 / 0.07; 11.3 / 46.4 |
| **Held-out pol/a1** (411, 417, 417) | **0.919 [0.868, 0.975]**; 0.83 / 0.80; 20.2 / 24.4 | **0.904 [0.817, 1.006]**; 0.39 / 0.32; 22.3 / 28.9 | **0.709 [0.634, 0.792]**; 0.78 / 0.36; 14.1 / 35.0 |
| Held-out never-capped (frozen) | 0.903 [0.858, 0.951] (360); H/a1 0.943 [0.892, 0.995] | 0.879 [0.808, 0.957] (343) | 0.769 (172) |
| Random 10-scenario held-out subsets, 5th / 50th / 95th percentile | 0.77 / 0.92 / 1.11 | 0.69 / 0.89 / 1.25 | 0.51 / 0.70 / 0.98 |

[O] On typical (never-capped) tasks the held-out saving matches the forecasts (DeepSeek H/a1 0.943 against 0.97 observed and 0.92 modelled; gpt-oss 0.879 against 0.85 and 0.88). Factor structure also matches the pilot: requests factor 0.69 / 0.92 / 0.22 in the pilot against 0.79 / 0.74 / 0.38 held-out; predictor overhead 1.18 in the pilot against 1.07 (the pilot's tasks were shorter, 10.3 requests, so the fixed predictor cost weighed more). [O] The development promise that did not generalise: the whole-bill reductions of Stage C (0.677) and A0 (0.818), which rested on removing a runaway tail (cap-prone 0.41 in Stage C; held-out cap-prone 0.960 [0.821, 1.119] for pol/a1, 51 tasks). [I] Held-out accuracy and cap rates differ from train: place_order attempts and Amazon/Gmail tasks appear in test_challenge only.

### 3.9 Moderators and adversarial splits
DeepSeek pol/a1 by the task's number of apps (ground truth): 1 app 0.853 [0.764, 0.958] (n = 156), 2 apps 0.935, 3 apps 0.946, 4 apps 0.987 [0.850, 1.111]; by difficulty 1, 2, 3: 0.877, 0.907, 0.932. GLM: 0.52, 0.65, 0.79 across difficulty. The saving is larger on simpler tasks and shrinks as more apps are needed (the predictor's seed list covers fewer of them); gpt-oss is not monotone (n small). Splitting by A1's own request count (outcome-conditioned, regression to the mean applies) gives DeepSeek 1.180 [1.049, 1.342] for the 148 tasks where A1 needed <= 17 requests, 0.835 for those needing > 29, i.e. the fixed predictor cost swamps short tasks; the arm-independent proxy (ground-truth solution lines) shows 0.880, 0.923, 0.937 and no short-task penalty, so the short-task penalty is a selection effect of conditioning on A1's luck, not a property the policy could know in advance.

Network switch (DeepSeek, tasks with both arms entirely before / after 08:41Z): pol/a1 0.959 / 0.887; H/a1 0.948 / 0.953; pol/H 1.001 / 0.930. After-minus-before in logs for pol/a1: ratio of ratios 0.926 [0.823, 1.039]; for H/a1 1.005 [0.915, 1.111]. gpt-oss after the switch has 41 pairs (0.920).

Missing cells (DeepSeek): the 5 pol cells missing under the driver rule are the tasks where A1 spent 499k to 699k on the three largest and 323k to 425k on the rest (A1 mean 162k, median 111k): they are the expensive tail, 3.9% of A1's matched bill. Ratio if those cells had cost 0.5, 1, 1.5, 2 times A1's bill: 0.904, 0.923, 0.941, 0.960. The 2 H cells give 0.941 to 0.963.

## 4. Threats and checks
- **Ratio-of-sums weights.** Large tasks dominate. Checked with geometric mean, median, trims and winsorising: the DeepSeek saving survives all but the 10%-largest-difference trim for H; gpt-oss is resolved under all of them. The tails are two-sided (gross loss 12 to 22 points), so no single direction of outlier explains the net.
- **Outcome-ranked shares.** Sorting tasks by the saving inflates the share of the top tasks; do not read "top 5% = 100%" as concentration without the gross-loss counterpart.
- **Strata use outcomes.** Both-succeed, only-one-succeeds and end-state classes condition on results in both arms; they describe the saving, they do not forecast it.
- **place_order.** Corrected for the route artefact. On gpt-oss the accuracy gain is confined to tasks with no place_order attempt (+0.116 [0.042, 0.189], n = 285; with an attempt -0.008, n = 132): the place_order tasks fail under both arms (accuracy 0.18 to 0.19), so the gain is confined to the other tasks. The cause of the route difference (seeds put place_order in the declared set) is mechanical; whether the model attempts the purchase more often was not tested here. [U] whether A1 and the policy differ in what they do inside those tasks.
- **Decomposition choices.** The Shapley split depends on the ordering average, the split into main loop and predictor is exact, and the request factor counts raw requests, so a task that is simply longer for reasons unrelated to search is not separated from one that was shortened. The search-slope (1.6 requests per avoided search) is a regression across tasks, not an intervention.
- **Counterfactual arithmetic** (predictor free, warm start) holds behaviour fixed and cannot be realised without a new run; the first-request warm start assumes the whole prefix could be cached, which the changing tool array prevents.
- **Pilot.** 30 task-passes in 10 scenarios; intervals of +-0.25; the pilot tasks were used while developing the policy.
- **Network switch and missing cells.** No difference resolved; sensitivity bounded above (0.960).
- **Not done.** Per-call price drift, provider identity (not recorded), and any test of the predictor's quality here (see `policy-internals`).

## 5. Implications for the research question
[I] A per-model policy can lower the bill at nearly unchanged accuracy in this data, with the following structure. (a) The mechanism is the removal of search turns by pre-declaring the right tools. It works on every model; it needs a model that otherwise spends turns searching (A1 searched 9, 8 and 4 times per task) or loops (GLM). (b) It costs a fixed front-load (predictor 5 to 7%, cold first request 2.5 points, larger tool array) that long tasks repay and that no task can avoid; the benefit therefore scales with how many turns A1 would have taken, which the policy cannot observe in advance. (c) The cache-hit share is lower under the policy on all models, so the saving is relatively larger when the cache discount is shallower (r high) and relatively smaller at the deepest discounts and at high output weights; a model-agnostic billing statement should carry this dependence. (d) Accuracy did not fall on any model, and where A1 loops it rose sharply; per solved task the policy is cheaper on all three (0.32 to 0.89). (e) The control module's net contribution is not resolved on DeepSeek (false stops cost as much as the stopped runaways save) and its effect on gpt-oss and GLM, from 60 task-passes, is a cache difference, not a turn difference.
What would make the saving larger: a cheaper predictor (without reasoning, shorter, or cached), tool sets whose array is stable across tasks, a better seed list for tasks that need 3 or more apps.

## 6. Openings left
1. **Predictor design** is the largest controllable cost (5 to 7 points). A minimal run: the same 60 task-passes per model with predictor reasoning off and output capped, held-out arm `pol` otherwise unchanged; the endpoint is the bill ratio and the seed recall.
2. **Causal test of search removal.** Randomly strip `tools__search` from A1's tool set (keeping all definitions in the text layout) on 20 scenarios: if the bill falls by the same 1.6 requests per search, the mechanism is established without a predictor.
3. **Why the pol arm's cache share is lower.** A stable tool array (always declare the union of the seeds of the three most common app sets) would test whether the cold first request is separable; Stage A found that tool-array changes lose the cache.
4. **False stops.** 16 DeepSeek tasks stopped by the control that A1 completed (12 of them successes). A log review of what the policy's runs did on those tasks (not done here) and, as a speculation [S], a stop rule that also consults the predicted tool set might avoid part of the loss.
5. **Route artefact in `place_order`.** The frozen flag should be recomputed by any route before the E7 sensitivity is reported anywhere; this report does not edit it.
6. **Price realism.** The meta vector (0.2, 0.02, 0.6) is a reference, not a billed price; prices for the university route are unknown. Which side of the DeepSeek and gpt-oss resolution boundary (r about 0.04 and 0.10) the real price lies on is not answerable from this data.
