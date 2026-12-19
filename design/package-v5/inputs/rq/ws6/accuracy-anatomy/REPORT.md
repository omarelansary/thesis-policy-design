# WS6 accuracy anatomy: why success differs between arms, by model

Post hoc and exploratory (WS6, written 2026-12-19; offline, standard library only). Nothing here was pre-declared, intervals are not adjusted for the many looks, and no accuracy margin is adopted. Labels: [O] measured, [I] interpreted, "oracle" = uses outcomes or ground truth, "deployable" = decidable before or during the run. Intervals: scenario-clustered percentile bootstrap, B = 2000, seed 20261213, unless stated. Accuracy differences are paired (first arm minus second).

## 1. Key findings

1. **GLM's A1 failure is a call-protocol failure, not a context or array-size effect.** [O] In A1, 231 of 417 task-passes (55.4%) never call `tools__call`; 0 of 231 succeed, 230 end at the 50-step cap, every one with an identical-call login loop (median 49 `*__login` calls, all 231 had a repeated login as the most repeated call). The other 186 task-passes use the wrapper and succeed at 0.796 [0.722, 0.861] with 3.2% capped. Meaning: GLM can do these tasks (about 0.80 once it calls a tool through the wrapper); in 55% of tasks it cannot.
2. **The policy's +0.427 [0.357, 0.496] on GLM is 0.422 from the 231 never-called tasks and 0.005 from the other 186.** [O] On the 231, pol succeeds 0.762 [0.689, 0.832] against 0 (paired +0.762 [0.689, 0.832]); on the 186 A1 succeeds 0.796 and pol 0.806, paired +0.011 [−0.051, 0.072]; A1 tasks GLM does not cap: A1 0.812 [0.737, 0.876] against pol 0.807 [0.740, 0.869] (n = 181). Meaning: a "rescue from looping" yes, but the mechanism is that declared tools can be called directly; where the wrapper works, the policy adds nothing on GLM.
3. **The size of the GLM effect is not a constant: it drifts over the run.** [O] A1 never used the wrapper on 88% of the first 20 scenarios (started 2026-12-14 05:33Z) against 38 to 58% in later blocks; the paired effect ranges from +0.22 [0.05, 0.38] (c41-c60) to +0.67 [0.50, 0.82] (c1-c20), all 7 blocks above 0. A separate development replicate (10 other scenarios, 2026-12-13 20:00-22:00Z) shows the same: A1 2 of 30 used the wrapper, 28 of 30 capped. [I] Either server state or an unobserved prompt property controls whether GLM uses the wrapper; temperature 0 does not make this stable. The point estimate 0.43 is a mixture, not a property of the policy.
4. **GLM's policy arm still fails the same way when the needed tool is not declared:** [O] 18 capped task-passes (4.3% [2.2, 6.7]), all with login loops (median 43 logins); 25 task-passes carry the loop signature (7 succeeded). Meaning: the policy shrinks the exposure to the failure (tasks that use `tools__call` fall from 45% of A1 task-passes (all of them depend on it) to 35%) but does not remove it.
5. **gpt-oss: +0.077 [0.014, 0.139] is real as a sampling statement and is entirely outside purchase tasks.** [O] Scenario sign-flip permutation p = 0.021; dropping the 5 scenarios with the largest net gain leaves +0.042, above the 95% upper limit of the same trimming under the null (0.032). On the 138 tasks whose ground truth requires an Amazon order the difference is 0.000 [−0.101, 0.101] (A1 0.188, pol 0.188); on the other 279 it is +0.115 [0.039, 0.194]. Meaning: the policy cannot help where gpt-oss fails at payment-card selection.
6. **gpt-oss gain sources:** [O] of 77 pol-only successes, 61 were A1 completed-but-wrong and 14 were A1 caps (53 A1 caps against 29 pol caps). A1 had 1.66 "not a direct tool" errors per task against 0.32 and 30.3 requests against 23.6. Only 66% of A1 successes repeat in pol (87 of 132) and 53% in the other direction: success on gpt-oss is a noisy draw, and the arm effect is a shift of 32 net tasks inside 122 discordant pairs (29%).
7. **DeepSeek: the policy's net +0.029 [−0.005, 0.063] is a sum of −0.029 from the 35 stopped tasks and +0.058 from the other 376.** [O] The A1 twin of the 35 stopped tasks succeeded 12 times (34%), the H (`pol_nocon`) twin 16 times (46%); on stopped tasks pol minus A1 is −0.343 [−0.525, −0.177]. Meaning: the control costs accuracy on the tasks it stops; the +0.058 elsewhere is partly selection (stopped tasks are by definition failures) and is not an exposure effect.
8. **A stopped DeepSeek run is not a doomed run, but the deployable precision of the rules differs.** [O, replay on arms without control] Of H runs that reach request 44, 31 do; 7 (23%) later succeed; the rule would save 3.4% of H's bill (A1: 49 reach, 9 succeed, 4.9% saved). The 600k budget rule: 6 H runs reach it, 2 succeed (0.9% saved); on A1 6 reach it, 0 succeed (1.4% saved). The all-error rule at 20 never hits a success (0 of 23 gpt-oss pol runs, 0 of 15 A1; saving 3.8% and 1.2% of those arms' bills). Meaning: the error rule is precise and model-specific; the step rule trades 0.27 to 0.5 successes per 100k bill units saved on DeepSeek and gpt-oss alike, with no limit between 36 and 48 clearly better.
9. **Twin-based "bill saved by the stop" is not estimable.** [O] The 35 stopped tasks cost more than their twins even after being cut (pol 14.3M against A1 12.4M and H 12.6M bill units) because stopped tasks are selected as bad draws. [I] Only the replay in finding 8 (conditioning on state at request 44) is free of this selection.
10. **Run-to-run noise sets the scale of every DeepSeek difference.** [O] pol and H differ only in the stop rule, yet 51 of 411 pairs (12.4%) disagree on success, as many as pol against A1 (12.2%). Only 28 of the 116 pairs with an identical declared set have the same step count. Scenario permutation p-values: pol/A1 0.142, pol/H 0.604, H/A1 0.385. Meaning: none of the DeepSeek accuracy contrasts is distinguishable from nondeterminism; accuracy there is "not shown to differ", which is not "shown equal".
11. **33 task-passes (1.1%) have no evaluation record and count as failures.** [O] These come from run folders that were stopped before `evaluation.json` was written (25 of them `completed_called`). DeepSeek A1 holds 7 (4 completed) against 1 for pol. Scoring only pairs where both are scored, pol/A1 on DeepSeek becomes +0.020 [−0.015, 0.052] (frozen +0.029); gpt-oss (+0.077) and GLM (+0.433) do not move. Meaning: about a third of the frozen DeepSeek point difference is a missing-evaluation artefact; the evaluator can be run offline on the stored databases.
12. **`place_order`: the exposure arms do not attempt purchases more often; they attempt them by a different route.** [O] Counting any route (events.jsonl, `inner` name), attempts are 115 of 416 (A1), 124 of 415 (H), 117 of 412 (pol) on DeepSeek, and 119 / 128 on gpt-oss; the frozen flag counts only direct calls (0 against 92). 138 of 417 tasks require an order (ground truth: `amazon.Order` expected to change). DeepSeek attempts on 115 of the 138 in A1, 124 in H, 117 of 136 in pol, and on none of the other tasks in any arm (in no model and arm is a non-required task ever ordered). Required tasks that are not attempted succeed 0 of 23 (A1), 0 of 19 (pol), 0 of 14 (H).
13. **The frozen E7 result (DeepSeek saving not resolved after excluding place_order tasks) comes from the route flag, not from purchase behaviour.** [O] Excluding tasks with a true attempt in either arm: bill ratio 0.897 [0.840, 0.959], accuracy +0.038 [−0.003, 0.082]; excluding the 138 purchase tasks (oracle): 0.897 [0.839, 0.962]; on purchase tasks only: 0.955 [0.861, 1.050]. Meaning: the DeepSeek saving sits in the 275 non-purchase tasks and is resolved there; the frozen flag removed the direct-route tasks, where pol is cheapest.
14. **DeepSeek has a distinct failure mode that the policy does not touch: fabricated access tokens.** [O] 4.5% of tasks have 3 or more HTTP 401 errors in every arm (18 / 19 / 20); in those tasks success is 2 of 18 (A1), 3 of 19 (pol), 5 of 20 (H); 98% of the failing calls (262 of 267 with a token) used a token the environment never issued. These tasks are 16 of the 36 policy stops (44% against 4.6% overall).
15. **Partial credit agrees with binary success where the effect is large and adds power only there.** [O] gpt-oss z = 2.38 (binary) against 2.62 (partial, substantive tests); GLM 12.2 against 15.8; DeepSeek pol/A1 1.17 against 0.27 (partial +0.004 [−0.022, 0.028]). Meaning: DeepSeek's binary difference comes from tasks crossing the pass line, not from broadly better partial results.

## 2. Method

All scripts are in this folder, standard library only, run with `python3 -I` (inputs: `../data/taskpasses.jsonl`, `../data/calls.jsonl`, the run folders and the AppWorld task data through the `data` link; no model request).

| Step | Script | Output |
|---|---|---|
| 1 | `extract_features.py` | `features.jsonl`: per task-pass counts from `events.jsonl` (inner tool name, route, errors), `environment_io.md` (identical calls, error kinds) and `calls.jsonl` |
| 2 | `task_meta.py` | `task_meta.json`: expected changed models (so `requires_purchase`), tests, difficulty |
| 3 | `s1_taxonomy.py` | taxonomy, flags, discordant pairs (`s1_taxonomy.json`) |
| 4 | `s2_partial_strata.py` | partial credit, unscored sensitivity, strata, network-switch split |
| 5 | `s3_glm.py` | GLM mechanism and blocks |
| 6 | `s4_gptoss_stops.py` | gpt-oss, forced control, DeepSeek stops, replay of step and budget rules |
| 7 | `s5_place_order.py` | `place_order` |
| 8 | `s6_robust.py`, `s7_tokens.py`, `s8_errrule.py` | permutation, trimming, redraw rates, 401 tokens, error-rule replay |

Failure codes (one per failed task-pass, in this priority): `policy_stop:<rule>`; `context_refusal_or_exception`; `cap:` (terminated at the 50-step cap) split into `identical_call_loop` (at least 8 identical consecutive calls or at least 40% of calls repeat an earlier call), `error_heavy` (at least 30% of calls error) and `other`; `ended_without_complete`; `completed_unscored` (no evaluation record); `wrong:answer`, `wrong:state`, `wrong:other_assert` (complete_task called; the first failed test kind in that priority; "other" are task-specific assertions). Flags overlap and are computed for all task-passes. Predictor requests (`n_tools == 0`) are excluded from text-only counts. Partial credit uses "substantive" tests, the ones a no-op agent fails (`no_op_fail`); 14.8% of all tests are `no_op_pass`.

Replay: for arms without active control (A1 and H on DeepSeek; A1 and pol on gpt-oss; pol on GLM), recompute per-request reference bills from `calls.jsonl` (r = 0.08, w = 4) and apply a rule offline: stop after request L, or when cumulative bill reaches B, or after the T-th all-error step. "Lost" = tasks that succeeded after the stop point; "saved" = bill of the cut requests. This conditions on the observed state and uses no counterfactual draw. The step-to-request mapping for the all-error rule is approximate (step = request + 1).

## 3. Results in detail

### 3.1 Failure taxonomy (n, rate, [clustered 95%]); all task-passes of each arm

| code | DS A1 (416) | DS H (415) | DS pol (412) | gpt-oss A1 (417) | gpt-oss pol (417) | GLM A1 (417) | GLM pol (417) |
|---|---|---|---|---|---|---|---|
| success | 331 (.796) [.742,.847] | 339 (.817) [.763,.868] | 341 (.828) [.778,.874] | 132 (.317) [.259,.381] | 164 (.393) [.331,.458] | 148 (.355) [.297,.417] | 326 (.782) [.727,.835] |
| policy stop, max_steps | | | 28 (.068) [.041,.101] | | | | |
| policy stop, budget | | | 5 (.012) [.002,.027] | | | | |
| policy stop, err / no-tool | | | 2 / 1 | | | | |
| cap, identical-call loop | | 1 | | 1 | | 235 (.564) [.499,.624] | 18 (.043) [.022,.067] |
| cap, error-heavy | 16 (.038) [.022,.058] | 8 (.019) | | 33 (.079) [.053,.110] | 18 (.043) [.024,.065] | | |
| cap, other | 22 (.053) [.026,.086] | 12 (.029) | | 18 (.043) [.019,.072] | 11 (.026) [.010,.046] | | |
| refusal / exception | | | | 1 | | | |
| completed, unscored | 4 | 2 | 0 | 7 | 7 | 1 | 3 |
| wrong, answer | 1 | 6 | 1 | 20 (.048) | 24 (.058) | 0 | 1 |
| wrong, state | 18 (.043) [.017,.074] | 21 (.051) | 13 (.032) | 85 (.204) [.158,.257] | 69 (.165) [.120,.213] | 19 (.046) | 21 (.050) |
| wrong, other assertion | 24 (.058) [.026,.091] | 26 (.063) | 21 (.051) [.025,.080] | 120 (.288) [.235,.343] | 124 (.297) [.235,.357] | 14 (.034) | 48 (.115) [.072,.158] |
| mean substantive partial credit of "wrong" | .77 (43) | .73 (53) | .77 (35) | .44 (225) | .49 (217) | .58 (33) | .67 (70) |

Other arms: DeepSeek `pol_noexp` (60): success 50, stops 1 (max_steps), wrong 9. gpt-oss `pol_forcectl` (60): success 21, stops 11 (6 max_steps, 5 err_requests), wrong 27, unscored 1. GLM `pol_forcectl` (60): success 48, stops 5 (all loop-signature max_steps), wrong 7. The one gpt-oss refusal is the context 400.

Character of the failures [I]:
- DeepSeek: caps are long tasks (the 22 `cap:other` A1 tasks need a mean 92 ground-truth API calls against 46 for successes, 19 searches at the median) or token-fabrication spirals (`error_heavy`). Completed-wrong tasks are close misses (partial .77).
- gpt-oss: most failures are completed-but-wrong (65% of A1 task-passes), with partial credit .44 to .49. Only 1 task-pass per arm shows an identical-call loop: gpt-oss does not loop.
- GLM: the failure is the loop; once the loop is gone the failure profile (wrong 20%) looks like DeepSeek's.

Selected flags (share of task-passes; all arms in `s1_taxonomy.json`):

| flag | DS A1 | DS H | DS pol | gpt-oss A1 | gpt-oss pol | GLM A1 | GLM pol |
|---|---|---|---|---|---|---|---|
| identical-call loop signature | 0 | .007 | .002 | .002 | .002 | .595 | .060 |
| at least 3 HTTP 401 | .043 | .048 | .046 | .122 | .074 | .010 | 0 |
| at least 5 all-error requests | .058 | .053 | .061 | .396 | .271 | .024 | .012 |
| any text-only request (agent requests) | .012 | .010 | .010 | .585 | .441 | .022 | .010 |
| `tools__call` never used | 0 | .376 | .345 | .029 | .772 | .554 | .652 |
| success if at least 5 all-error requests | .33 | .23 | .36 | .16 | .21 | .50 (10) | .40 (5) |

gpt-oss's all-error requests and text-only turns are common (40% and 59% of A1 task-passes) and halve success (0.16 against 0.42 without 5 or more all-error requests in A1).

### 3.2 Discordant pairs

Counts are task pairs where exactly one arm succeeds ("only X").

| contrast | n | only first | only second | McNemar exact p | scenarios with a discordance (first / second) |
|---|---|---|---|---|---|
| DS pol / A1 | 411 | 31 | 19 | 0.119 | 26 / 15 (at most 2 per scenario) |
| DS pol / H | 411 | 28 | 23 | 0.576 | 23 / 20 |
| DS H / A1 | 414 | 31 | 23 | 0.341 | 26 / 18 |
| gpt-oss pol / A1 | 417 | 77 | 45 | 0.005 | |
| GLM pol / A1 | 417 | 195 | 17 | <0.001 | 104 / 15 (at most 3) |

What converts (code of the losing arm, [O]):
- DS pol-only (31): A1 wrong:state 7, wrong:other 7, wrong:answer 1, cap:error-heavy 6, cap:other 6, A1 unscored 4. A1-only (19): pol policy stop 12 (max_steps 9, budget 2, err 1), pol wrong 7.
- DS pol-only against H (28): H wrong 21 (answer 5), cap 5, unscored 2. H-only (23): pol stop 16 (max_steps 12, budget 3, err 1), pol wrong 7.
- gpt-oss pol-only (77): A1 wrong:other 35 of 120 convert (29%), wrong:state 19 of 85 (22%), wrong:answer 7 of 20, caps 14 of 53, unscored 2. A1-only (45): pol wrong:other 18 (of 124), wrong:state 13 (of 69), wrong:answer 10 (of 24), caps 3, unscored 1.
- GLM pol-only (195): A1 identical-call loop 179, A1 wrong 16. A1-only (17): pol loop 7, pol wrong 9, unscored 1.

Characterisation of the discordant sets [O]: on DeepSeek the pol-only wins are simpler tasks (mean difficulty 2.26, 1.81 apps) and the A1-only wins harder (2.53, 2.26 apps; all matched 2.29, 2.0); stopped tasks have 52.7 ground-truth API calls against 46.8 overall. In the DeepSeek pol/A1 contrast 104 of 139 scenarios have a net difference of zero and no scenario has more than a 2-task net.

### 3.3 Partial credit (substantive tests; pairs where both are scored)

| contrast | n | binary diff [95%] | z | partial diff [95%] | z | corr of paired diffs |
|---|---|---|---|---|---|---|
| DS pol / A1 | 405 | +0.020 [−0.015, 0.052] | 1.17 | +0.004 [−0.022, 0.028] | 0.27 | 0.66 |
| DS pol / H | 408 | +0.010 [−0.025, 0.045] | 0.54 | −0.011 [−0.034, 0.011] | −0.94 | 0.69 |
| DS H / A1 | 408 | +0.015 [−0.022, 0.051] | 0.80 | +0.018 [−0.006, 0.041] | 1.48 | 0.75 |
| gpt-oss pol / A1 | 403 | +0.077 [0.015, 0.140] | 2.38 | +0.069 [0.015, 0.123] | 2.62 | 0.71 |
| GLM pol / A1 | 411 | +0.433 [0.363, 0.504] | 12.2 | +0.504 [0.439, 0.566] | 15.8 | 0.87 |
| DS pol_noexp / A1 (20 scen.) | 60 | −0.067 [−0.150, 0.000] | −1.7 | −0.052 [−0.133, 0.000] | −1.4 | 0.89 |
| gpt-oss forcectl / pol (20 scen.) | 59 | −0.119 [−0.271, 0.017] | −1.5 | −0.082 [−0.197, 0.044] | −1.3 | 0.69 |

z = estimate over the bootstrap standard deviation. Among failures, mean substantive partial credit is 0.47 (pol) and 0.51 (A1) on DeepSeek, 0.45 against 0.40 on gpt-oss, and 0.57 (pol) against 0.07 (A1) on GLM (A1 failures there do nothing). Near misses (partial at least 0.5) are 57% of DeepSeek pol failures and 61% of A1 failures.

### 3.4 GLM mechanism

| set | n | A1 success | pol success | A1 capped | A1 median logins | A1 median searches | A1 bill / task |
|---|---|---|---|---|---|---|---|
| A1 used `tools__call` | 186 | 0.796 [.722,.861] | 0.806 [.742,.869] | 3.2% | 3 | 6 | 80,012 |
| A1 never used it | 231 | 0 | 0.762 [.689,.832] | 99.6% | 49 | 2 | 116,016 |

- 96.5% of the 231 searched at least once and received schemas in text, yet never called `tools__call` (the call-through tool whose description says "call them through tools__call").
- Request level [O]: A1 has 17 tools in every request (constant); pol 24.8 on average (0 to 33); mean prompt 13,597 against 16,358 tokens; A1 loop tasks 12,972 per request against 16,347 for non-loop A1 tasks. Finish reasons in A1 loop tasks: 99.9% `tool_calls`, 1 `length`, 16 `stop` of 11,899. Completion per request 115 tokens in loops against 399. Bill: 66% of A1's GLM bill is spent in capped tasks (pol 12%).
- Neither array size nor prompt size explains the loop: A1's array is the same in loop and non-loop tasks and the prompt is smaller in loops. [I] The model reads the schema text and does not translate it into the wrapper call; with declared tools the translation is not needed.
- Wrapper use in A1 depends weakly on the task: 60% of one-app tasks against 33% of three-app tasks; 57% (difficulty 1) to 37% (difficulty 3); 37 / 44 / 32 / 26 scenarios use it in 0 / 1 / 2 / 3 of 3 variants against 24 / 57 / 46 / 12 expected under independence, so scenario-level traits matter (over-dispersion).
- Over time: wrapper never used on 0.88 (c1-c20), 0.58, 0.50, 0.48, 0.38, 0.47, 0.58; paired effect +0.67, +0.57, +0.22, +0.33, +0.37, +0.37, +0.47 (block CIs in `s3_glm.json`). Pol success shows no trend (0.63 to 0.92).
- pol by wrapper use: never used `tools__call` 272 tasks, success 0.824; used it 145, success 0.703 (needed tools were not declared). Paired effect 0.456 [0.381, 0.529] on the first group and 0.372 [0.239, 0.497] on the second: the effect is large even where the policy did not declare the needed tools.
- Forced control on GLM (20 scenarios): 5 stops, all max_steps in loop-signature runs; their pol twins were 3 identical-call-loop caps, 1 completed-wrong run with a loop signature, and 1 success; accuracy +0.033 [−0.050, 0.133].

### 3.5 gpt-oss

Gain by exogenous strata (paired pol minus A1, [95%]):

| stratum | n | diff |
|---|---|---|
| difficulty 1 / 2 / 3 | 72 / 150 / 195 | +0.111 [−0.014, 0.250] / +0.080 [−0.020, 0.173] / +0.062 [−0.036, 0.164] |
| 1 app / 2 apps / 3+ apps | 156 / 126 / 135 | +0.051 / +0.103 / +0.082 (all intervals include 0) |
| ground-truth API calls at most 10 / 11-20 / 21-35 / over 35 | 31 / 115 / 146 / 125 | +0.161 [−0.111, 0.455] / +0.044 / +0.021 / +0.152 [0.064, 0.246] |
| purchase required / not | 138 / 279 | 0.000 [−0.101, 0.101] / +0.115 [0.039, 0.194] |

- The gain is spread: 46 scenarios net positive, 28 negative, 65 zero; no scenario nets more than 3 of 3.
- Gain is similar whether pol used the wrapper (+0.063 [−0.040, 0.171], n = 95) or not (+0.081 [0.010, 0.153], n = 322).
- Conditioning on the A1 trajectory (a1 capped +0.264 [0.140, 0.396]; A1 wrapper errors +0.226 [0.077, 0.390]; at least 5 all-error requests +0.121 [0.034, 0.218]; no friction +0.05) points to friction removal. [I] These strata are defined by the A1 outcome and carry regression to the mean: an independent redraw of A1's failures succeeds 27% of the time, of A1's caps 26%, and a redraw of A1's successes repeats only 66%.
- Purchase tasks: 100 of the 119 A1 attempting tasks hit at least one `place_order` error (mean 2.2 per task; pol 103 of 128, 4.0 per task); the messages are the wrong payment card ("does not belong to you" 77, "expired" 60, "id 0 does not exist" 27, balance 21 across A1 calls). Success after an error 19 of 100 (A1), 15 of 103 (pol). DeepSeek has 15 such tasks in A1 and recovers (11 succeed).
- Forced control (`pol_forcectl`, 60 tasks of 20 scenarios): 11 stops (6 max_steps at step 44, 5 err_requests at steps 30 to 39). Twins in pol: the 6 max_steps stops failed in 6 of 6 (2 capped, 4 wrong); the 5 err_requests stops had 3 successful twins. Net −8 tasks (−0.133 [−0.283, 0.017]); 13 of the 49 non-stopped pairs disagree (27%, as in pol against A1), so the stops explain at most 3 of the 8. The err-request rule is nevertheless precise in replay (0 of 23 pol runs and 0 of 15 A1 runs that reach 20 all-error requests succeed): the successful twins reached success by a different trajectory that never accumulated the errors. [I] twins are redraws, not counterfactuals.

### 3.6 DeepSeek stops (36 in pol, 35 matched; rules: 28 max_steps, 5 budget, 2 err_requests, 1 no-tool)

| view | n | result |
|---|---|---|
| A1 twin of stopped tasks | 35 | 12 succeed (max_steps 9 of 27; budget 2 of 5; err 1 of 2), 19 capped, 4 wrong |
| H twin | 35 | 16 succeed (max_steps 12 of 27; budget 3 of 5; err 1 of 2), 15 capped, 4 wrong |
| twin successes needing more than 44 steps | | A1 2, H 3 (the stop could not have been avoided in those) |
| pol minus A1 on stopped / non-stopped | 35 / 376 | −0.343 [−0.525, −0.177] / +0.064 [0.032, 0.098] (selection) |
| bill, stopped tasks: pol / A1 twin / H twin | | 14.3M / 12.4M / 12.6M (not a saving; selection) |

Replay on arms without control (successes lost, share of the arm's bill saved, runs reaching the limit):

| rule | DS A1 | DS H | gpt-oss A1 | gpt-oss pol | GLM pol |
|---|---|---|---|---|---|
| step limit 36 | 31 lost, 14.2%, 78 | 18, 10.2%, 48 | 13, 14.1%, 112 | 13, 10.2%, 65 | 1, 3.5%, 20 |
| step limit 40 | 18, 9.3%, 60 | 12, 6.5%, 37 | 12, 8.8%, 93 | 10, 6.4%, 51 | 0, 2.4%, 18 |
| step limit 44 (frozen) | 9, 5.0%, 49 | 7, 3.4%, 31 | 5, 4.5%, 72 | 3, 3.7%, 39 | 0, 1.3%, 18 |
| step limit 48 | 2, 1.0%, 41 | 4, 0.8%, 25 | 1, 0.8%, 56 | 1, 0.7%, 32 | 0, 0.3%, 18 |
| budget 500k | 4, 3.0%, 15 | 6, 2.6%, 13 | 0, 0.1%, 1 | 0, 0.4%, 2 | 0, 1.0%, 1 |
| budget 600k (frozen) | 0, 1.4%, 6 | 2, 0.9%, 6 | none | none | 0, 0.7%, 1 |
| 20 all-error requests (frozen) | 0, none reach | 0, 0.3%, 2 | 0, 1.2%, 15 | 0, 3.8%, 23 | 0, 0.3%, 1 |
| 12 all-error requests | 0, 3.8%, 16 | 1, 4.1%, 11 | 3, 7.1%, 50 | 4, 9.4%, 42 | 0, 0.3%, 1 |

[I] On DeepSeek the step rule at 44 costs 7 to 9 successes (1.7 to 2.2 points) for 3.4 to 5% of the bill, roughly 0.3 successes per 100k bill units saved at every limit between 36 and 48; there is no limit with a clearly better trade. Successes at request 44 or later exist (a 5-friend purchase task needs 43 to 45 requests in both twins). The error rule is the only rule with a zero-loss region, and it fires mainly on gpt-oss.

### 3.7 place_order

| arm | n | attempted, any route | direct | via `tools__call` | frozen flag | on required tasks | on non-required |
|---|---|---|---|---|---|---|---|
| DS A1 | 416 | 115 | 0 | 115 | 0 | 115 of 138 | 0 |
| DS H | 415 | 124 | 96 | 39 | 96 | 124 of 138 | 0 |
| DS pol | 412 | 117 | 92 | 38 | 92 | 117 of 136 | 0 |
| DS pol_noexp | 60 | 20 | 0 | 20 | 0 | 20 of 21 | 0 |
| gpt-oss A1 | 417 | 119 | 20 | 119 | 20 | 119 of 138 | 0 |
| gpt-oss pol | 417 | 128 | 128 | 2 | 128 | 128 of 138 | 0 |
| GLM A1 | 417 | 49 | 0 | 49 | 0 | 49 of 138 | 0 |
| GLM pol | 417 | 131 | 113 | 18 | 113 | 131 of 138 | 0 |

- The route is determined by the declared set [O]: when the predictor declares `place_order` (86 of 136 required DeepSeek pol tasks, 0 of 276 others) the agent attempts it in 92% of tasks; when not declared, 12% (through the wrapper). The seed list contains `place_order` exactly when it is declared. `pol_noexp`, which has no exposure, attempts as often as A1: neither the demonstrations nor the declared set raises the attempt rate on DeepSeek; they change the route. GLM's A1 rate (11.7%) is low only because 89 of its 138 required tasks never attempt an order (they loop first).
- Attempts are legitimate and not harmful on DeepSeek [O]: success on required tasks that attempt is 0.922 (A1), 0.906 (pol), 0.887 (H); no task outside the required set orders anything in any arm. Required tasks that never attempt fail (0 of 23 A1, 19 pol, 14 H; A1 codes: 14 error-heavy caps, 6 other caps, 3 wrong), so a missed order is a failure to act (caps and spirals), not a refusal. This is a comparison of outcomes, not a causal effect of attempting.
- DeepSeek place_order errors: 15 of 115 attempting A1 tasks, 27 of 117 pol; 11 of 15 and 25 of 27 of those still succeed; messages are balance (16 / 15 / 17 calls in A1 / pol / H), expired card (12 / 13 / 16).

Bill and accuracy by `place_order` set (DeepSeek pol / A1; n; bill ratio [95%]; accuracy diff):

| set | n | bill ratio | accuracy |
|---|---|---|---|
| all matched (frozen) | 411 | 0.919 [0.868, 0.975] | +0.029 [−0.005, 0.063] |
| excluding the frozen direct-route flag | 319 | 0.944 [0.882, 1.012] | +0.025 [−0.016, 0.066] |
| excluding true attempts in either arm | 289 | 0.897 [0.840, 0.959] | +0.038 [−0.003, 0.082] |
| excluding required-purchase tasks (oracle) | 275 | 0.897 [0.839, 0.962] | +0.040 [−0.007, 0.085] |
| required-purchase tasks only (oracle) | 136 | 0.955 [0.861, 1.050] | +0.007 [−0.044, 0.067] |

H/A1: 0.947 on all, 0.940 [0.891, 0.993] excluding true attempts. gpt-oss pol/A1 excluding true attempts: 0.916 [0.791, 1.062]; accuracy +0.116 [0.042, 0.190]. GLM: 0.662 [0.565, 0.776].

### 3.8 Strata for DeepSeek and GLM (accuracy; paired diff in `s2_partial_strata.json`)

- DeepSeek by difficulty (1 / 2 / 3): A1 0.861 / 0.765 / 0.795; pol 0.917 / 0.800 / 0.816; pol minus A1 +0.056 / +0.040 / +0.011 (all intervals include 0). By ground-truth API calls (at most 10, 11-20, 21-35, over 35): pol minus A1 +0.129, +0.035, −0.021, +0.057, none resolved. The cap and stop losses fall on the long tasks (stopped tasks 52.7 mean API calls).
- GLM: effect grows with the number of apps (+0.327 for 1 app, +0.452 for 2, +0.519 for 3+; pol success is flat at 0.76 to 0.79); with difficulty +0.361, +0.420, +0.456. Following the wrapper-use dependence on apps in finding 1, this is the same mechanism.
- Network switch (2026-12-18 after 08:41Z): DeepSeek pol/A1 +0.034 [−0.013, 0.083] before (n = 237) and +0.023 [−0.028, 0.069] after (n = 174); H/A1 +0.008 / +0.035; pol/H +0.038 / −0.023. gpt-oss pol/A1 +0.092 [0.030, 0.153] before (n = 371) and −0.044 [−0.234, 0.146] after (n = 46, 17 scenarios). Per-arm DeepSeek accuracy after the switch is higher in every arm (A1 0.822 against 0.777).

## 4. Threats and checks

| Finding | What could make it wrong | Check |
|---|---|---|
| 1, 2 (GLM protocol) | the 55% could reflect the harness (A1 interface) rather than GLM | events and `lm_calls.jsonl` read for one task: tools present, schema returned by `tools__search`, model repeats `login`; 231 of 231 never-called tasks loop |
| 3 (drift) | blocks are time and scenario at once; the first 20 scenarios might simply be harder | the dev replicate (different scenarios, earlier time) gives the same early high rate, which supports state or time; cannot be separated without a re-run; pol success is flat across blocks |
| 5, 6 (gpt-oss) | few scenarios, noise, regression to the mean in conditioned strata | permutation p 0.021, scenario sign test p 0.047, leave-one-out range 0.070 to 0.085, trimming above the null for 3, 5, 10 scenarios; exogenous strata used for the main statements; the conditioned ones flagged |
| 5 (time) | the post-switch gpt-oss pairs (46) show −0.044 | too small to separate from 0 or from +0.092 (interaction z about 1.3); not resolved |
| 7, 8, 9 (stops) | twins are redraws; selection | replay on arms without control, which needs no counterfactual draw; twin numbers reported with the selection caveat |
| 10 (noise) | pol versus H also differ in the stop | excluding stopped tasks still 35 of 376 discordant (9%); with an identical declared set 12 of 111 |
| 11 (unscored) | the 33 could be real failures (runs killed mid-task) | 25 of them have `completed_called`; kept as failures in the frozen figures; the sensitivity counts them as missing (and as successes: +0.0195 [−0.015, 0.051]) |
| 12, 13 (`place_order`) | event counting could double-count | event-derived calls and errors equal the frozen `place_order_calls` and `place_order_errors` in all 3091 rows; the requirement comes from the task's `evaluation.py` expected-change set (138 of 417; the literal set is used where the test docstring is silent, and the 3 `30e8586` tasks, whose model-change test is phrased differently, are added by rule); no order is ever placed on a task outside this set |
| 14 (tokens) | regex on `environment_io.md` | counts per arm are stable and the share of never-issued tokens is 98% in all arms |
| all | many looks without adjustment; thresholds of the code classes (8 consecutive, 40%, 30% errors) | the GLM and gpt-oss findings do not depend on them (loop counts barely move for 5 to 12); `cap:other` against `error_heavy` is a descriptive split only |

Not done: re-evaluation of the 33 unscored task-passes (needs the AppWorld evaluator; no model request, only local), and no check of the "first 20 scenarios" difficulty beyond the strata (mean difficulty of the first block was not tested against others).

## 5. Implications for the research question

**Can a per-model policy lower the bill at nearly unchanged accuracy, and why or why not?** [I]
- The accuracy side is decided by two different things. On GLM, by the call protocol: the policy converts a 55% protocol failure into ordinary capability (0.78 against 0.80 where A1 already worked). Accuracy preservation there is trivially satisfied and the bill effect (0.709) is mostly the removal of 66% of A1's spend on looping runs. A "per-model policy" for GLM is a protocol choice (direct declaration) and not a selection of tools.
- On DeepSeek nothing in the accuracy anatomy shows a loss from exposure (H: +0.019, pol: +0.029, scored-only +0.020), and nothing shows a gain beyond what nondeterminism produces (12% discordance in near-identical arms). The loss that can be attributed to a mechanism is the step-and-budget control (−0.343 on the stopped tasks; replay: 7 to 9 successes for 3 to 5% of the bill). Control, when it matters, saves bill by cutting long legitimate tasks.
- On gpt-oss the exposure does lift accuracy (+0.077; +0.117 outside purchases) by reducing friction errors, but gpt-oss has a failure that neither arm touches (payment-card selection, 1 task in 3). The precise stop is the error rule (20 all-error requests; no success among 38 runs that reach it, 3.8% of the pol bill), not the step rule.
- Consequence for the design: the control rules are model-specific in what they catch (GLM: loops, with step rule 44 losing nothing; gpt-oss: all-error requests; DeepSeek: token-fabrication spirals, which only the error and budget rules see). A single parameter set transfers poorly, which supports per-model rules, but the data here cannot give the rule values: they would be set on the same noisy single draws.
- The `place_order` caveat in the frozen note should be revised: the saving on DeepSeek is resolved outside purchase tasks (0.899 [0.840, 0.964]) and the frozen flag mis-defined the excluded set.

## 6. Openings left

1. **Is GLM's wrapper use state-dependent?** Re-run A1 on GLM for scenarios c1-c20 and c81-c100 interleaved with pol, three seeds, 120 task-passes per arm, same day. Settles whether the early 88% and the 0.43 are content or server state.
2. **True accuracy effect of exposure and control on DeepSeek.** With 12% discordance between near-identical arms, 411 pairs cannot show a 0.03 difference. Three draws of H and pol on 40 scenarios would measure the noise floor and the effect of the stop on the same tasks (about 360 task-passes per arm).
3. **Score the 33 unscored task-passes** by running the AppWorld evaluator on the stored databases (local, no model request). Removes the DeepSeek artefact in finding 11.
4. **gpt-oss purchase tasks.** A deterministic card-selection hint (or a check that reads `show_payment_cards` and expiry) tested on the 138 purchase tasks would show whether the 0 gain there is a capability limit or a prompting one.
5. **Wrapper probe.** A 5-task canary that checks whether a model calls `tools__call` after `tools__search` would decide the layout per model before a run; the deployable form of finding 1.
6. **Control thresholds from state, not from outcome.** The replay above uses two arms per model; held-out confirmation of the error rule (20) and of a longer step limit for long-API-call tasks needs fresh runs because the thresholds here were read off the same data.
