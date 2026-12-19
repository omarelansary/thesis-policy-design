# WS6 policy internals: exposure, control, factorial, selection (Phase B held-out runs)

Post hoc and exploratory analysis of the stored Phase B runs (2026-12-19). Nothing here is pre-declared or confirmatory; no accuracy margin is adopted (0.05, 0.075, 0.10 shown where useful). Labels: [O] measured, [I] interpreted, [U] unknown; "oracle" = uses outcomes or hindsight; "deployable" = decidable before the task runs. Intervals are scenario-clustered percentile bootstrap (B = 2000, seed 20261213). The gold sets are proxies built from the behaviour of successful runs (test_challenge has no `required_apis.json`); section 3 calibrates them. All figures come from the JSON files in this folder.

## 1. Key findings

1. **The policy's declared set is A1's fixed 17-tool surface plus 9.1 predicted tools on DeepSeek (8.0 gpt-oss, 8.8 GLM), not a shrunken tool set.** [O] A1 declares 17 tools (6 supervisor, 9 logins, `tools__search`, `tools__call`; the brief's "all tools of the task's apps" does not match the data); pol declares 26.1 / 25.0 / 25.8. Each extra definition adds 188 tokens (171 to 207) to the first request on DeepSeek, 97 (85 to 108) on gpt-oss. Meaning: exposure adds tokens to every request and pays back only by removing searches and turns.
2. **Seed recall is about 0.8 on the held-out tasks, not the 0.93 of development, and it falls with task size.** [O] Against a gold of the reference-solution size (top-k most used tools of successful runs, k from `gt_num_apis`): DeepSeek 0.83 (0.79 to 0.87), gpt-oss 0.80 (0.77 to 0.83), GLM 0.86 (0.83 to 0.89); full recall in 60%, 41%, 61% of tasks. Against the larger majority gold: 0.755 (0.715 to 0.796), 0.688, 0.763. On train tasks the same seeds reach 0.96 (true gold). By gold size (DeepSeek): 0.97 for 3 or fewer tools, 0.92 for 4 to 6, 0.70 (0.66 to 0.75) for 7 or more; by apps: 0.85 (1 app), 0.76 (2), 0.67 (3+). Meaning: held-out tasks need more tools and more apps than development tasks (3+ apps: 134 of 417 held-out against 6 of 90 train), and the predictor loses recall with size.
3. **Unseen apps are not the cause: the model-based predictor does not depend on train history.** [O] Of the 402 held-out tasks that have a gold set, 396 involve an app that no train task needs (amazon, gmail, splitwise, todoist) and only 6 use seen apps alone, so a seen-versus-unseen contrast cannot be estimated. Per-app recall (pooled over arms): amazon 0.80, gmail 0.81 (unseen) against phone 0.54, venmo 0.64, file_system 0.61 (seen). A no-model retrieval with the train history reaches 0.35 (0.32 to 0.39) at 14 tools and the history rule 0.015. Meaning: the predictor carries the exposure; history-based parts are useless on this benchmark split.
4. **Misses are systematic and concentrated: `phone__get_current_date_and_time` is missed in 52% (DeepSeek 237 of 456 needs) of its uses, then `phone__search_contacts`, `amazon__show_order`, `amazon__place_order`.** [O] Adding the top 5 tools of the retrieval baseline to the seeds raises recall only from 0.755 to 0.787. Meaning: a fixed companion list for the phone date/time tool would remove the commonest miss at near-zero cost; generic retrieval does not.
5. **Where seeds cover the gold, exposure pays; where they miss, the saving on DeepSeek is not distinguishable from zero but the accuracy gain on gpt-oss vanishes.** [O] Paired with the A1 twin, pol/A1 bill on DeepSeek is 0.848 (0.747 to 0.964) in full-recall tasks (n = 162) against 0.948 (0.890 to 1.012) in tasks with a miss (n = 213); but the control-off arm shows the opposite order (0.957 against 0.925), so the recall-bill link on DeepSeek is not robust. On gpt-oss the accuracy gain over A1 is +0.256 (0.129 to 0.384) in full-recall tasks and +0.033 (-0.040 to 0.107) otherwise; on GLM +0.50 (0.40 to 0.60) and +0.43 (0.34 to 0.52). Slope of log bill ratio on recall: DeepSeek -0.15 (-0.36 to 0.08), gpt-oss -0.29 (-0.70 to 0.10), GLM -1.21 (-1.60 to -0.78). Meaning: recall matters most for the weaker models; on DeepSeek the effect is below the noise.
6. **The predictor call costs 6.1% (5.2 to 7.1) of the DeepSeek pol bill, and 96% of that call is hidden reasoning output.** [O] DeepSeek: 7.9k prompt tokens (97.6% cached), 2,027 output tokens of which 1,935 reasoning (agent requests: about 300 output, 114 reasoning); gpt-oss 617 output (4.5k units, 7.2%, 6.2 to 8.4), GLM 620 (4.9%). Without the predictor call pol/A1 would be 0.863 (0.816 to 0.916) on DeepSeek instead of 0.919. [I] Whether the same recall is reachable with reasoning switched off for the predictor is the cheapest untested lever (up to about 5 points of A1's bill).
7. **Predicted app count matches `gt_num_apps` in 64% (56 to 71) of DeepSeek tasks and over- or under-predicts in 17% / 20%; app precision is 0.985.** [O] App-level recall against the majority gold is 0.78 (0.73 to 0.82); every gold app is predicted in 63% of tasks. Meaning: the predictor rarely names a wrong app, it omits one (mainly secondary apps such as phone).
8. **On DeepSeek guard-safe fired on 36 of 412 pol tasks (28 step 44, 5 budget, 2 error loop, 1 text-only); in a replay on the control-off trajectories it saves only 3.75% (2.1 to 5.6) of the bill and would cut 9 of 339 successes.** [O] All 53 actual stops (36 pol, 1 noexp, 16 forced) are reproduced exactly by the replay (rule and step). The 9 successes are 1 to 5 requests from their end (f37e804_2: stopped at request 34, would finish at 36). Realised pol/pol_nocon: 0.973 (0.917 to 1.037), accuracy +0.012 (-0.024 to 0.047). The development estimate was 14.8% (2.6 to 27.1) saved. Meaning: the rule works as designed but held-out runaways are cheaper (capped DeepSeek runs average 470k units against 721k in development, `ws1/README.md` section 1) and the hard cap at 49 requests leaves little for a step-44 rule to remove.
9. **No threshold combination on the grid saves more than a few percent without losing successes: the zero-loss frontier on DeepSeek is 1.2% (in sample) and the best leave-scenario-out zero-loss rule saves 1.7% with 3 successes lost; the whole ceiling is bounded by the failure share (32.6% of the pol_nocon bill is spent in failed runs).** [O, oracle] Single rules: steps <= 30 saves 17% and loses 40 successes; budget < 300k saves 12% and loses 21; error requests >= 8 saves 6.2% and loses 1; one error loop rule (8 requests) plus text-only 2 saves 6.4% for 1 loss. Guard-safe (3.75%, 9 lost) is dominated by "err >= 8 and text-only >= 2" (6.4%, 1 lost) in sample. Meaning: error-loop signals are the efficient part; the step and budget rules buy little for their risk.
10. **On gpt-oss and GLM the sweep shows a different picture: GLM A1 is mostly runaway (236 of 417 capped, 66% of its bill) and guard-safe saves 8.9% (8.0 to 9.9) there with 3 successes lost; on GLM pol it saves 2.2% (0.8 to 4.0) with 0 lost; on gpt-oss pol 6.7% (4.3 to 9.1) with 3 of 164 successes lost.** [O, oracle] Forced control on 60 tasks fired 11 (gpt-oss: 6 step, 5 error loop) and 5 times (GLM, all step 44): bill 0.931 (0.751 to 1.144) and 0.954 (0.860 to 1.060) of the control-off twin, accuracy -0.133 (-0.283 to 0.017) and +0.033 (-0.050 to 0.133). Meaning: the earlier choice "control off on gpt-oss" is neither confirmed nor refuted; the stop rules are cheap but the 60-task ablation cannot resolve a 5% bill effect.
11. **The 20-scenario ablation cannot test control: control acted on 1 of 60 tasks.** [O] A1 and pol_nocon had no runaway in these 60 tasks (they are cheap, mean A1 bill 81k against 162k overall). Factorial on log bill, exposure main effect +0.179 (0.044 to 0.319), control main -0.016 (-0.078 to 0.055), interaction +0.175 (-0.003 to 0.351); success: exposure -0.050 (-0.100 to 0.000), control +0.017 (-0.033 to 0.067), interaction +0.167 (0.033 to 0.333). Meaning: the only resolved element is that exposure raised the bill on these easy tasks; the interaction cannot be due to control and is noise.
12. **Run-to-run noise between nominally identical configurations is about 10% on the bill and up to 7 points on accuracy.** [O] A1 against pol_noexp (same prompt prefix and tool hash, control did not act in 59 of 60) on 59 tasks: 0.893 (0.826 to 0.987); fresh tokens per request 2,481 against 2,123, cached share 0.855 against 0.875. Pol against pol_nocon where neither run is touched by the rule (n = 363): bill 0.989 (0.945 to 1.033), accuracy +0.041 (0.014 to 0.070), 21 against 6 discordant pairs, concentrated before the network switch (17:2) and absent after (4:4). Meaning: separately run arms cannot resolve contrasts below about 5 to 10% bill or 4 to 7 points accuracy; the realised control effect (0.973) is inside this noise, the replay (paired by construction) is not.
13. **Selecting an arm per task adds nothing deployable.** [O, oracle versus deployable] Oracle per task (success first, then cost) would bill 0.751 (0.715 to 0.790) of A1 at accuracy 0.905 on DeepSeek, 0.726 at 0.501 on gpt-oss, 0.629 at 0.823 on GLM; choosing from the other variants of the same scenario gives 0.911 (0.869 to 0.955) against fixed pol 0.920, i.e. no gain. Leave-scenario-out rules on instruction and predictor features choose pol for 91% to 99% of tasks and match always-pol (DeepSeek bill 0.945 against 0.920; accuracy difference -0.002). Scenario explains little of the per-task arm difference (ICC of log bill ratio 0.16 DeepSeek, 0.13 gpt-oss, 0.35 GLM). Meaning: the oracle gap is selection on run noise; per-model choice (pol on all three) is where the signal is.

## 2. Method

All scripts: standard library only, `python3 -I -B`, run from `design/package-v5`, offline. Order and cost: `lib.py` (loaders, bootstrap) and `gold.py`, `replay.py` are libraries; `lib.build_traj()` builds a per-request trajectory cache (4 s, written to the session scratch directory, not here).
- `exposure.py` (several minutes, slow bootstrap; E1 to E5) -> `exposure.json`.
- `exposure2.py` (about 3 min; recall by size, no-model rules via `tools/rq/policy_exposure.py` read-only, metadata-sized gold) -> `exposure2.json`.
- `train_calibration.py` (seconds; 210 train pilot runs in `inputs/pilot/local/runs-rq-train`) -> `train_calibration.json`.
- `control.py` (about 4 min) -> `control.json`; `factorial.py` (20 s) -> `factorial.json`; `selection.py` (several minutes) -> `selection.json`; `checks.py` (2 s) -> `checks.json`.

Definitions. **Used set** of a run = inner names of executed calls (direct calls plus `tools__call` inner names, route `run`), non-core, in the AppWorld catalogue (473 tools); `called_names` in the task-pass file holds only outer names and misses all inner calls, so it was not used. **Gold**: `any` (union over successful runs of the task, any model or arm), `a1` (union over successful A1 runs), `maj` (used in at least half of the successful runs, at least 2 successes), `topk` (the k most used tools, k = `gt_num_apis` - 3 - `gt_num_apps`, the approximate size of the reference solution's non-core tools). Recall = micro (sum of hits / sum of gold); intervals by scenario bootstrap. **Replay**: the Controller semantics of `policy_control.py` run on stored requests (cumulative reference bill, all-error requests from `events.jsonl` results, text-only requests from the absence of calls); validated by reproducing the 53 recorded stops exactly (rule and step) and the absence of a stop on all other pol runs. **Truncation**: bill is exact for the prefix actually run; a success stopped before its end counts as lost (pessimistic: the state at the stop might already pass; a failed run is never counted as gained); it cannot show how a stopped agent would behave if allowed to continue, and a re-run has fresh sampling noise. Every rule sweep uses outcomes: oracle, in sample. Factorial contrasts: mean of log bill ratios per task (geometric) and ratio-of-sums.

## 3. Results in detail

### 3.1 Exposure

**Declared set (E1)**

| model/arm | n | seeds mean (min to max) | declared total | first-request tokens per definition |
|---|---|---|---|---|
| deepseek A1 | 416 | 0 | 17 | n/a |
| deepseek pol | 412 | 9.1 (0 to 17) | 26.1 | 187.6 (170.7 to 206.8) |
| deepseek pol_nocon | 415 | 9.1 (0 to 17) | 26.1 | 191.1 (174.9 to 209.3) |
| gpt-oss pol | 417 | 8.0 (0 to 18) | 25.0 | 96.8 (85.4 to 107.9) |
| glm pol | 417 | 8.8 (1 to 16) | 25.8 | 165.6 (149.2 to 182.4) |

`recall` in the task-pass file is null in every row; recall was recomputed here. Eight DeepSeek pol runs (15 nocon, 2 gpt-oss) had no valid predictor line and declared nothing extra.

**Gold calibration (train pilot, 30 tasks per cell, true required APIs available)**

| | true gold | maj proxy | any proxy | topk proxy |
|---|---|---|---|---|
| mean gold size | 3.8 | 3.97 | 5.07 | 3.5 |
| DeepSeek pol seed recall | 0.963 (0.917 to 1.0) | 0.973 (0.946 to 1.0) | 0.903 (0.827 to 0.969) | 0.980 |
| gpt-oss pol | 0.868 (0.775 to 0.956) | 0.882 | 0.816 | 0.905 |

The majority and top-k proxies recover the true recall to within 1 to 4 points on train; the union (`any`) is biased low by 6 to 7 points. On held-out the gold sizes are: maj 7.7, `any` 10.6, metadata-expected 5.5, top-k 5.4: the majority gold is about 2 tools larger than the reference solution (agents use extra look-up tools), so recall against `maj` is a floor and against `topk` an upper estimate. [I] The true held-out recall lies between the two (about 0.76 to 0.83 on DeepSeek).

**Seed quality (E2; held-out; micro recall, precision, share of tasks with full recall)**

| arm | gold | n | recall | precision | full recall |
|---|---|---|---|---|---|
| DS pol | maj | 376 | 0.755 (0.715 to 0.796) | 0.637 (0.610 to 0.662) | 0.434 (0.361 to 0.509) |
| DS pol | topk | 376 | 0.828 (0.788 to 0.868) | | 0.596 |
| DS pol | a1 | 361 | 0.661 (0.624 to 0.698) | 0.621 | 0.191 |
| DS pol | any | 398 | 0.642 (0.607 to 0.677) | 0.737 | 0.141 |
| DS pol_nocon | maj | 378 | 0.736 (0.694 to 0.781) | 0.630 | 0.434 |
| gpt-oss pol | maj | 380 | 0.688 (0.656 to 0.719) | 0.664 | 0.205 (0.147 to 0.264) |
| gpt-oss pol | topk | 380 | 0.800 (0.771 to 0.827) | | 0.408 |
| glm pol | maj | 380 | 0.763 (0.731 to 0.795) | 0.673 | 0.384 (0.313 to 0.460) |
| glm pol | topk | 380 | 0.862 (0.832 to 0.890) | | 0.605 |

Use of the declared tools: share of the tools a run actually used that were seeds: DeepSeek 0.70 (0.65 to 0.74), gpt-oss 0.91 (0.89 to 0.93), GLM 0.87 (0.84 to 0.90); share of seeds the run used: 0.68, 0.55, 0.64. gpt-oss rarely leaves the declared set (0.8 searches per task against 8.2 in A1); [I] its accuracy is capped by what is declared, which explains the full-recall dependence of its gain (finding 5).
Call provenance (executed non-core calls, DeepSeek pol): 7,836 seeds, 2,215 found by search, 17 guessed without being shown; 413 direct attempts of undeclared tools (error turns, about 1 per task; A1: 548). GLM never attempts undeclared direct calls.

**Recall by size (DeepSeek pol, maj gold; same pattern in the other arms)**

| stratum | n | recall | full recall |
|---|---|---|---|
| 1 app | 141 | 0.846 (0.799 to 0.890) | 0.57 |
| 2 apps | 116 | 0.762 (0.708 to 0.817) | 0.35 |
| 3+ apps | 119 | 0.673 (0.589 to 0.756) | 0.35 |
| gold <= 3 | 55 | 0.970 (0.927 to 1.000) | 0.93 |
| gold 4 to 6 | 107 | 0.916 (0.880 to 0.947) | 0.69 |
| gold 7+ | 214 | 0.703 (0.655 to 0.748) | 0.18 |

Held-out `gt_num_apps`: 1:156, 2:126, 3:110, 4:21, 6:3 tasks; train: 1:60, 2:24, 3:6.

**No-model rules at the same budget (maj gold, DeepSeek pol; exposure2.json)**: predictor seeds 0.755 (size 9.1); retrieve at |seeds| 0.292 (0.265 to 0.320); retrieve top 14 0.352; history rule 0.015 (size 0.2); seeds plus retrieve top 5 0.787 (size 12.3); seeds plus top 14 0.816 (size 20.1, full recall 0.52).

**Consequence of misses (E3)**: by the run's own misses (tools it used that were not seeds; behavioural, confounded by task difficulty), pol/A1 bill on DeepSeek is 0.819 (0.730 to 0.915) with 0 misses (n = 143; 0.27 searches), 0.828 (0.738 to 0.913) with 1 (n = 68; 1.5 searches), 0.981 (0.910 to 1.055) with 2 or more (n = 200; 6.0 searches); gpt-oss 0.794, 0.995, 1.441 (1.224 to 1.706); GLM 0.595, 0.990, 0.877. `no_matches` is negligible in pol (0.002 to 0.012 per task; A1: DeepSeek 0.010, gpt-oss 0.091, GLM 0.127).
By task-level recall (majority gold; pol minus A1 twin):

| model | class | n | pol/A1 bill | accuracy diff | searches pol / A1 | steps pol / A1 |
|---|---|---|---|---|---|---|
| DS | full | 162 | 0.848 (0.747 to 0.964) | +0.043 (-0.012 to 0.097) | 0.9 / 5.9 | 13.2 / 18.0 |
| DS | miss | 213 | 0.948 (0.890 to 1.012) | +0.019 (-0.030 to 0.065) | 4.6 / 10.7 | 23.9 / 29.0 |
| gpt-oss | full | 78 | 0.739 (0.610 to 0.913) | +0.256 (0.129 to 0.384) | 0.1 / 6.2 | 16.6 / 24.5 |
| gpt-oss | miss | 302 | 0.903 (0.814 to 1.000) | +0.033 (-0.040 to 0.107) | 1.0 / 8.6 | 23.3 / 31.1 |
| GLM | full | 146 | 0.486 (0.418 to 0.566) | +0.500 (0.397 to 0.601) | 0.04 / 3.6 | 8.5 / 32.0 |
| GLM | miss | 234 | 0.785 (0.695 to 0.895) | +0.427 (0.338 to 0.518) | 1.5 / 4.6 | 17.4 / 37.8 |

(The DeepSeek pol_nocon arm gives 0.957 for full recall and 0.925 for miss, so the order is not stable.)

**Predictor (E4)**: pol/A1 and pol-without-predictor/A1: DS 0.919 (0.868 to 0.975) and 0.863 (0.816 to 0.916); gpt-oss 0.904 (0.817 to 1.006) and 0.839; GLM 0.709 and 0.674. Predictor share of the pol bill: DS 6.1% (5.2 to 7.1), nocon 6.6%, gpt-oss 7.2% (6.2 to 8.4), GLM 4.9% (4.3 to 5.7). Predicted app count equals `gt_num_apps` in 0.64 (0.56 to 0.71) DS, 0.65 gpt-oss, 0.67 GLM; app recall 0.78 / 0.71 / 0.81; app precision 0.97 to 0.99.

### 3.2 Control

**Every stop (36 DS pol; list in `control.json` C1_stops)**

| rule | n | steps | mean bill at stop | pol_nocon twin succeeded | A1 twin succeeded |
|---|---|---|---|---|---|
| max_steps 44 | 28 | 44 | 371k | 12 of 27 | 9 of 27 |
| budget 600k | 5 | 35, 36, 38, 40, 41 | 627k | 3 of 5 | 2 of 5 |
| err_requests 20 | 2 | 41, 41 | 315k | 1 of 2 | 1 of 2 |
| notool 4 | 1 | 27 | 557k | 0 of 1 | 0 of 1 |

The stopped tasks are hard ones (twin success 16 of 35 against 82% overall) and the stopped runs had already spent 14.3M units against 12.6M for the twins' complete bills; so twin success shows solvability, not what the stopped run would have done. The error-loop stops fired at request 41, after about 20 wasted requests (9871968_1: twin finished in 10; cdf61bd_1: twin in 9). Decisions: DS pol 7,929 continue and 36 stop over 412 tasks (19.3 per task); noexp 923 and 1; forced gpt-oss 1,209 and 11; forced GLM 765 and 5.

**Forced control (60 tasks)**

| | stops | rules | bill vs control-off pol | accuracy forced / pol | stopped tasks where pol twin succeeded |
|---|---|---|---|---|---|
| gpt-oss | 11 | 6 step 44, 5 error loop (steps 30 to 39) | 0.931 (0.751 to 1.144) | 0.350 / 0.483 | 3 of 11 |
| GLM | 5 | 5 step 44 | 0.954 (0.860 to 1.060) | 0.800 / 0.767 | 1 of 5 |

**Counterfactual sweep (oracle, in sample; replay on complete runs; bill saved, successes lost of successes)**

| base | n | success | capped | guard-safe | guard-tight | loops only | best zero-loss (in sample) | leave-scenario-out zero-loss rule |
|---|---|---|---|---|---|---|---|---|
| DS pol_nocon | 415 | 339 | 21 (15.6% of bill) | 3.75% (2.1 to 5.6), 9 lost | 8.4%, 15 | 0.7%, 0 | 1.2%, 0 | 1.7%, 3 lost |
| DS a1 | 416 | 331 | 38 (23.6%) | 5.2% (3.4 to 7.0), 9 | 10.3%, 21 | 0.2%, 0 | 5.1% (budget 600k + err 12 + notool 2) | 4.8%, 1 |
| gpt-oss pol | 417 | 164 | 29 (19.5%) | 6.7% (4.3 to 9.1), 3 | 10.3%, 10 | 5.1%, 0 | 6.5% | 5.4%, 1 |
| gpt-oss a1 | 417 | 132 | 53 (24.8%) | 6.3% (4.7 to 8.0), 6 | 11.2%, 13 | 2.7%, 1 | 3.7% | 3.8%, 1 |
| GLM pol | 417 | 326 | 19 (12.3%) | 2.2% (0.8 to 4.0), 0 | 3.4%, 0 | 0.8%, 0 | 4.2%, 0 | 3.6%, 1 |
| GLM a1 | 417 | 148 | 236 (66.2%) | 8.9% (8.0 to 9.9), 3 | 15.2%, 3 | 0.9%, 3 | 8.7%, 0 (step 44 + err 8); 14.9% at 1 lost | 8.7%, 1 |

Single-rule rows for DeepSeek pol_nocon (saved, lost): steps <= 44: 3.4%, 7; <= 40: 6.5%, 12; <= 30: 17.0%, 40; <= 20: 33.5%, 103; budget < 450k: 4.3%, 10; < 300k: 12.3%, 21; < 150k: 30.7%, 67; error requests >= 20: 0.3%, 0; >= 12: 4.1%, 1; >= 8: 6.2%, 1; >= 5: 8.0%, 5; text-only >= 4: 0.4%, 0; >= 2: 0.9%, 0; >= 1: 1.7%, 2. Guard-safe on DeepSeek is dominated in sample by "err >= 8 and text-only >= 2" (6.4% for 1 lost). Successes needing more than 30, 40, 44 requests: DeepSeek pol_nocon 40, 12, 7 of 339; A1 69, 18, 9 of 331; gpt-oss pol 18, 10, 3 of 164; GLM pol 2, 0, 0 of 326.
Ceiling: 32.6% (nocon), 37.1% (A1), 78% (gpt-oss A1), 75% (GLM A1) of the bill is spent in failed runs; spend after request 44 in capped runs is only 2.8% (nocon), 4.3% (A1), 3.4% (gpt-oss A1) and 8.1% (GLM A1) of the whole bill, after request 30 8.7%, 13.4%, 13.1%, 29.1%. Mean capped bill: DeepSeek A1 418k, pol_nocon 470k, uncapped 136k.
Concentration (DS nocon, guard-safe): the 34 firings save 2.37M units; top 5 firings 35%, top 10 53%; 80.5% of the saving comes from failed runs; the 9 lost successes come from 6 scenarios (f3a6713 three tasks, f37e804 two, 36705ae, 82d2e01, 92fe421, cdaaea5 one each).

### 3.3 Factorial (DeepSeek, 60 tasks, 20 scenarios, all four cells complete)

| contrast | log bill (95% CI) | ratio-of-sums | success difference |
|---|---|---|---|
| exposure, no control (nocon / A1) | +0.092 (-0.071 to 0.259) | 1.124 (0.964 to 1.359) | -0.133 (-0.250 to -0.033) |
| exposure, with control (pol / noexp) | +0.267 (0.114 to 0.436) | 1.283 (1.053 to 1.647) | |
| control, no exposure (noexp / A1) | -0.103 (-0.178 to -0.025) | 0.922 (0.831 to 1.041) | -0.067 (-0.150 to 0) |
| control, with exposure (pol / nocon) | +0.072 (-0.064 to 0.213) | 1.052 (0.878 to 1.302) | +0.100 (0 to 0.217) |
| exposure main effect | +0.179 (0.044 to 0.319) | 1.201 (1.054 to 1.432) | -0.050 (-0.100 to 0) |
| control main effect | -0.016 (-0.078 to 0.055) | 0.985 (0.901 to 1.104) | +0.017 (-0.033 to 0.067) |
| interaction (E x C) | +0.175 (-0.003 to 0.351) | 1.141 (0.887 to 1.462) | +0.167 (0.033 to 0.333) |

Accuracy by cell: A1 0.900, noexp 0.833, nocon 0.767, pol 0.867. Interval half-widths on log bill: 0.14 (exposure), 0.07 (control), 0.18 (interaction), i.e. +-15%, +-7%, +-19%. Runaways: A1 0, noexp 1, nocon 0, pol 1 of 60. Replay of guard-safe on the A1 and nocon trajectories of these tasks: fires once each, ratio 0.998 (0.996 to 1.000) and 0.999. All four arms ran 2026-12-14 05:32 to 10:50Z (contemporaneous). Noise floor: A1 against pol_noexp on 59 quiet tasks 0.893 (0.826 to 0.987), per-task SD of log ratio 0.31; pol against nocon same configuration 1.017 (0.884 to 1.192) and accuracy +0.086 (0 to 0.203) on the 58 quiet ablation tasks, 0.989 (0.945 to 1.033) and +0.041 (0.014 to 0.070) over the 363 quiet tasks of all scenarios (per-task SD of log ratio 0.365).

### 3.4 Selection by strengths

| model | arm | accuracy | bill/A1 | accuracy diff vs A1 | oracle per task (success, then cost) | leave-variant-out | LOSO stump rule |
|---|---|---|---|---|---|---|---|
| DeepSeek (n = 410) | A1 | 0.802 | 1 | | 0.751 (0.715 to 0.790), acc 0.905 | 0.911 (0.869 to 0.955), acc 0.829 | 0.945 (0.894 to 1.000), acc 0.829, 92% pol |
| | pol_nocon | 0.820 | 0.945 (0.895 to 0.994) | +0.017 (-0.022 to 0.055) | | | |
| | pol | 0.832 | 0.920 (0.868 to 0.975) | +0.029 (-0.005 to 0.063) | | | |
| gpt-oss (n = 417) | A1 | 0.317 | 1 | | 0.726 (0.686 to 0.772), acc 0.501 | 0.895 (0.836 to 0.957), acc 0.412 | 0.905 (0.818 to 1.007), 99% pol |
| | pol | 0.393 | 0.904 (0.817 to 1.006) | +0.077 (0.014 to 0.139) | | | |
| GLM (n = 417) | A1 | 0.355 | 1 | | 0.629 (0.579 to 0.682), acc 0.823 | 0.719 (0.646 to 0.802), acc 0.770 | 0.709 (0.634 to 0.792), 99% pol |
| | pol | 0.782 | 0.709 (0.634 to 0.792) | +0.427 (0.357 to 0.496) | | | |

Arm selected at margin 0.05, 0.075 or 0.10 (cheapest arm whose accuracy point difference is within the margin): pol on all three models. By the interval criterion (accuracy lower bound above -m and bill upper bound below 1) pol on DeepSeek and GLM and A1 on gpt-oss, because the gpt-oss bill interval reaches 1.006. The stump learner's predictor cost is charged to A1 when it routes a task there; features: predicted app and seed counts, unseen predicted app, instruction length, number of app names mentioned. Univariate correlations with log(pol/A1 bill) are all within +-0.13 (the largest: GLM seed count 0.13, 0.01 to 0.27; DeepSeek apps mentioned -0.10, -0.20 to -0.01; gpt-oss predicted apps -0.12, -0.21 to -0.04); with 10 features per model these are consistent with chance. ICC of the per-task log bill ratio across scenarios: 0.16 / 0.13 / 0.35; of the success difference: 0.05 / 0.23 / 0.27.

## 4. Threats and checks

- **Gold is a proxy.** On train it recovers the true recall within 1 to 4 points (majority, top-k) but on held-out the majority gold is 2 tools larger than the reference size; I report both and the truth lies in between. Gold from successful runs of the same models and arms can favour tools those models use (circularity with seeds); the A1-only gold (seed-free) gives lower recall (0.66) because it is a union.
- **Single pass.** No repeats exist; the noise estimates come from same-configuration contrasts (finding 12) and are themselves noisy. The accuracy discordance (17:2 before the switch, 4:4 after) suggests batch heterogeneity, [U] cause not identified (provider state, timing, outage handling).
- **Network switch (after 2026-12-18 08:41Z).** 169 of 416 DeepSeek A1, 167 of 415 nocon, 172 of 412 pol and 45 of 417 gpt-oss tasks started after it; GLM and all ablation arms none. Control replay restricted to tasks before it: DeepSeek nocon 4.05% saved, 7 lost (all: 3.75%, 9); gpt-oss pol 7.0%, 1 lost. Recall before the switch: DeepSeek 0.762 (0.707 to 0.817), gpt-oss 0.691 (same as all).
- **place_order.** Excluding tasks with a place_order call: DeepSeek nocon replay 4.5% saved, 6 lost; recall 0.744 (0.686 to 0.796); gpt-oss pol 4.5% saved, 2 lost. The place_order tasks alone save 0.9% on DeepSeek (4 firings) and 10.7% on gpt-oss.
- **Few tasks.** The replay saving on DeepSeek is spread (top 10 firings 53%); the 9 losses come from 6 scenarios (5 of the 9 from two scenarios, f3a6713 and f37e804), so there are fewer than 9 independent units; the loss-rate interval (0.6% to 5.4%) accounts for clustering.
- **Replay limits.** Pessimistic for success (see Method), exact for the bill prefix, blind to what a stopped agent would do. The twin-based "lost" counts conflate run noise with loss and were not used for the headline.
- **Missing cells.** DeepSeek a1 416, nocon 415, pol 412 of 417; matched-twin tables use the available pairs; the factorial and forced-control tables lose nothing.
- **The ablation scenarios (first 20) are unrepresentative:** A1 bill 81k against 162k, no runaway in A1 and nocon (0 of 60) against 38 of 356 elsewhere. Any inference from them about control does not extend to the other 119 scenarios.
- **Multiplicity.** About 120 intervals are reported; none is corrected; the 10-feature correlations and the per-class tables are descriptive.
- **Not checked.** Per-call latency and timeouts; whether reasoning is on in the agent requests of every arm (output per agent request is 300 to 600 tokens, a1 against pol includes the predictor call); the sampling of the two scenarios that dominate the DeepSeek losses.

## 5. Implications for the research question

[I] A per-model policy lowers the bill at nearly unchanged accuracy mainly through one component, initial exposure, and its action differs by model: on GLM it converts a configuration that fails (236 of 417 runs capped, accuracy 0.355) into a working one (0.782, bill 0.709); on gpt-oss it helps accuracy mostly where the seeds cover the needed tools; on DeepSeek it removes about 6 searches and 5 turns per task (searches 9.0 to 3.3, steps 25.7 to 20.3) and nets 8% (pol/A1 0.919, 0.868 to 0.975) after paying 6% of the bill for the predictor and 1.8k extra prompt tokens. The predictor is the weak spot in cost (hidden reasoning output) and in recall (0.8 and falling with the number of apps and tools). Control, in its guard-safe form, is a small and risky component here: 3.75% (2.1 to 5.6) saved on DeepSeek in replay for 9 of 339 successes, because the environment's hard cap of 49 requests already limits the runaway and a step-44 rule can only cut the last 5 requests; the only part with a clean risk profile is the error-loop signal, which fires rarely. The run-to-run noise (about 10% bill, 4 to 7 points accuracy between identical configurations) is as large as the control effect and the exposure effect on DeepSeek and gpt-oss, which is why those two are not resolved from the contrasts alone. Per-task selection does not help beyond the per-model choice; its oracle gain is selection on noise.

## 6. Openings left

1. **True recall of the predictor.** The held-out ground truth has no `required_apis.json`; only the gold proxy exists (0.76 to 0.83). Minimal experiment: score the predictor on dev or train tasks stratified to 3+ apps (ground truth available), no agent runs needed; or one more predictor pass on the 417 held-out tasks to measure predictor variance.
2. **Reasoning off for the predictor.** The predictor call is 96% reasoning tokens; a run with reasoning disabled for that call on the 417 tasks (about 417 short requests) would show recall and cost together.
3. **Fate of stopped runs.** Twins cannot say whether the 34 flagged DeepSeek runs would have succeeded. Minimal experiment: re-run those 34 tasks 3 times without control and count successes beyond request 44 (about 100 runs).
4. **Control on runaway-rich tasks.** The 20-scenario ablation had no runaways. Re-run the 36 stopped and 38 A1-capped tasks (about 70 tasks, two arms) with and without control, for the factorial.
5. **Noise floor.** A second full pass of A1 on a 60-task subset would measure the same-configuration spread directly; currently it is inferred.
6. **Companion list for `phone__get_current_date_and_time`** and a larger declaration cap for 3+ app tasks can be evaluated offline on the stored predictor outputs (recall only) before any run.
7. **Cause of the 17:2 pre-switch accuracy discordance** between pol and nocon (batch, provider, timing) is not identified from these data.
