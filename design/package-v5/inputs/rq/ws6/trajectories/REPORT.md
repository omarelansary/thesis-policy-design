# WS6 trajectories: what the agents did, and why exposure and control move the bill and the accuracy

Post hoc and exploratory analysis of the Phase B held-out runs (417 tasks per arm, one pass); nothing here is confirmatory, and no accuracy margin is adopted. Labels: [O] measured, [I] interpreted, oracle = uses outcomes or hindsight, deployable = decidable before the task runs. Intervals are scenario-clustered percentile bootstrap (B = 2000, seed 20261213); ratios use the frozen `ratio_ci`, accuracy the frozen `acc_diff`. Every number refers to matched task-passes (DeepSeek pol/a1 n = 411 from 139 scenarios, gpt-oss and GLM n = 417) unless stated.

## 1. Key findings

1. **GLM: the policy's +0.427 accuracy gain is the removal of a login loop that A1 enters in 59.5% [53.5, 65.0] of task-passes** (policy: 3.4% [1.4, 5.5]); in 55.4% [49.4, 61.2] of GLM A1 task-passes the agent never makes a single non-login, non-supervisor call and all 231 of them fail (policy: 0). On the 169 task-passes in which A1 did not loop, pol/a1 accuracy is 0.793 vs 0.799 (diff −0.006 [−0.075, +0.064]) and the bill ratio 0.916 [0.789, 1.084]; on the 248 looping ones it is 0.774 vs 0.052 and 0.616 [0.539, 0.704]. Meaning: GLM is not "better with exposure"; it fails the search-then-tools__call protocol that A1 requires, and exposure lets it avoid the protocol in 62% [55, 69] of tasks (no search at all, accuracy 0.857).
2. **DeepSeek: the 8.1% saving is a trade of about −17.8k search-turn bill per task-pass [−20.6k, −15.1k] against +8.9k [7.6, 10.3] for the predictor call and +1.7k [0.2, 3.3] extra login/credential-turn bill** (net −12.7k [−21.6k, −3.7k]). Agent turns fall to 0.786 [0.754, 0.822] of A1 and searches to 0.366 [0.320, 0.416], while the bill per remaining turn rises by 9.8% (cached share of prompt 0.853 vs 0.879, diff −0.025 [−0.034, −0.017]; first-request cached share 0.36 vs 0.65). Meaning: the predictor, the extra setup turns and the friction errors return about 64% of the search saving; the lost prefix cache acts through the per-turn bill.
3. **The frozen `place_order` flag measures routing, not purchase behaviour.** In the DeepSeek A1 arm 115 of 416 task-passes (27.6%) call `amazon__place_order` (via `tools__call`, which the flag does not see), against 117 of 412 in the policy; all 92 flagged policy task-passes belong to the 133 tasks whose tests require an order, and no arm attempts a purchase in any of the 279 to 282 tasks that do not require one (0 mistaken purchases in 3,091 task-passes). Meaning: E7 removes the 92 shopping tasks where the predictor seeded `place_order`; the exposure saving there is 0.822 [0.742, 0.909] against 0.944 [0.882, 1.012] elsewhere. By the oracle partition (task requires an order or not) the result is the reverse: 0.961 [0.866, 1.060] on 133 order tasks and 0.895 [0.839, 0.959] on 278 others. E7 is therefore a partition by predictor behaviour, not evidence that the saving depends on purchases.
4. **DeepSeek control: the stops hit trajectories that were already worse than their twins.** The policy stopped 8.7% [5.5, 12.5] of runs; on the 34 stopped tasks matched to both twins the policy bill is 407k per task-pass against 354k for H and 351k for A1, and policy success is 0 of 34 against 16 (H) and 12 (A1). 28 of 36 stops are the 44-request limit, which can cut at most 6 requests; 11 of the 12 A1 successes on these tasks needed at most 44 turns. Meaning: no evidence that the control prevents waste on a doomed run; the pol/H bill ratio 0.973 [0.918, 1.037] is indistinguishable from replicate noise (finding 6).
5. **gpt-oss: exposure removes a serial search detour (turns 0.738 [0.690, 0.787], searches 0.101 [0.073, 0.131], first work call at turn 4.4 vs 10.1), but the saving is eaten by the predictor (+4.5k [4.0, 5.3]) and by more expensive setup and work turns, and the accuracy gain comes from tasks with no purchase.** gpt-oss never batches calls (0 of 417 task-passes in either arm have a turn with two calls), so every search is one full request. Not-direct-tool errors fall by 1.35 per task [−1.48, −1.21]. On tasks that do not require an order the accuracy gain is +0.117 [0.039, 0.199]; on the 135 order tasks it is −0.007 [−0.111, +0.089] (both arms about 0.18).
6. **The noise floor is of the size of the effects.** DeepSeek `pol` and `pol_nocon` differ only by a control that did not fire on 376 of 411 pairs, yet the log bill ratio of the pairs has sd 0.40 (pol/a1 pairs: 0.48), 74% of pairs differ by more than 10%, the predicted tool set is identical in 28% and the sequence of tool names in 6% (25 of 411); success differs in 35 of 376 (9.3%) pairs. Meaning: per-task attribution is unreliable; only aggregates carry information.
7. **gpt-oss forced control: three of the net 8 lost successes are in 11 stopped runs, five are in 49 pairs where the control never acted** (9 losses vs 4 gains). Meaning: at most about 3/8 of the −0.133 [−0.283, 0.017] can be attributed to the control; the rest is replicate variation or a time effect.
8. **Where cost sits:** the top 5% of task-passes hold 12 to 19% of every arm's bill and are mostly capped or stopped runs (6 to 15 of 20 depending on the arm); the expensive ones are of three kinds: bulk list outputs re-sent every turn (email-thread tasks, same families in all arms), perseveration loops (login on GLM A1; an identical API call 40 times in GLM pol 4ac4a8d_3 and 10 to 12 times in three others), and text-only endings (the single most expensive task-pass, 1.0M on DeepSeek A1, ends in 4 text-only turns).
9. **Cheap fix visible in the queries:** 62.5% [55.2, 69.7] of DeepSeek A1 task-passes and 30.8% [24.1, 37.5] of policy ones spend a search turn on "phone get current date and time", although the system prompt requires that tool. The predictor does not reliably seed it.
10. **gpt-oss place_order fails because it guesses ids, not because of the environment:** in the policy arm 354 of its place_order errors say the card "does not belong to you" (202) or "does not exist" (152) over 128 attempting task-passes, against 1 such error over 117 on DeepSeek; every DeepSeek and GLM task-pass that attempted place_order eventually placed an order (115/115, 117/117 for DeepSeek A1 and policy; 49/49, 131/131 for GLM), against 92 of 119 and 83 of 128 for gpt-oss.

## 2. Method (exact scripts, all in `inputs/rq/ws6/trajectories/`, stdlib only, `python3 -I`)
- `extract.py` parses every `environment_io.md` (3,091 task-passes; 0 missing) into blocks (call, search, friction, empty, error), joins `calls.jsonl` (request level) and `queries.jsonl`, writes `behaviour.jsonl`. Checks: the sum of request bills reproduces `taskpasses.jsonl` bill exactly in 3,091 of 3,091; environment turns align with requests in 100% of tool-bearing requests.
- `analyze.py` -> `tables.md`, `metrics.json`: paired differences (mean over matched pairs, scenario-clustered CI), ratios of sums, bill by turn type, within-arm and pair-level rank correlations.
- `loops.py` -> `loops.md`, `loops.json` (runs of >= 4 consecutive turns with the identical call). `strata.py` -> `strata.md`. `place_order.py` -> `place_order.md` (audit of the flag; `requires_order` is derived from the evaluation requirement strings, oracle). `po_errors.py` (messages of place_order calls). `textturns.py` -> `textturns.md`.
- Cases: `cases_select.py` (stratified candidates, seeded hash), `view.py` (condensed trajectory with file:line), `cards.py`, `cases_build.py` -> `cases.json`, `cases.md`.
- Definitions. Agent turn = an ok request with a tool array. Error = environment output beginning "Execution failed" or "error:". Setup = calls to `supervisor__*` and `*__login`. Work = every other call. Loop run = >= 4 consecutive turns with identical calls. Turn type of a request = type of the turn it produced (complete, text-only, friction, error, search, setup, work); the request bill is attributed to it (first-order: it ignores that removing a turn also shortens later contexts).
- Observation that differs from the brief: A1's tool array holds 17 tools (logins, supervisor tools, `tools__search`, `tools__call`); the apps' other tools exist only in the catalogue, reached by search (`lm_calls.jsonl` line 1 of any A1 task). Bill per request and the request-level ledger are exact.

## 3. Results in detail
### 3.1 Behavioural metrics, pol minus a1 (paired mean difference [95% CI]; full tables in `tables.md`)
| metric | DeepSeek (n 411) | gpt-oss (n 417) | GLM (n 417) |
|---|---|---|---|
| agent turns | −5.22 [−6.13, −4.33] (ratio 0.786) | −7.58 [−9.05, −6.11] (0.738) | −21.88 [−24.06, −19.60] (0.375) |
| tools__search calls | −5.65 [−6.11, −5.20] (a1 8.9, pol 3.3) | −7.33 [−7.90, −6.80] (8.2, 0.8) | −3.21 [−3.84, −2.66] (4.2, 1.0) |
| search no-match | −0.002 [−0.015, 0.010] | −0.079 [−0.118, −0.046] | −0.120 [−0.300, −0.022] (53 of 1,770 queries are empty strings) |
| API calls | −0.71 [−1.92, 0.64] | +1.65 [0.40, 2.93] | −27.15 [−31.52, −22.79] |
| repeated identical calls | −0.15 [−0.35, 0.06] | −0.20 [−0.41, 0.02] | −35.51 [−40.11, −30.72] |
| environment errors per task / share of outputs | −0.51 [−0.96, −0.00] / −0.019 [−0.028, −0.009] | −1.16 [−1.87, −0.45] / −0.017 [−0.036, 0.001] | −0.53 [−1.29, 0.15] / −0.008 [−0.020, 0.004] |
| not-a-direct-tool errors | −0.30 [−0.55, −0.00] | −1.35 [−1.48, −1.21] | 0.00 |
| API exceptions (non-401) | −0.17 [−0.29, −0.05] | +0.83 [0.26, 1.38] | −0.25 [−0.84, 0.34] |
| text-only turns | 0.000 [−0.017, 0.019] | −0.27 [−0.43, −0.12] | +0.01 [−0.12, 0.20] |
| first work-call turn | −2.39 [−2.56, −2.22] | −5.67 [−6.12, −5.21] (n 402) | −3.48 [−4.04, −2.97] (n 186) |
| login calls per task | −0.32 [−0.52, −0.11] | −0.39 [−0.59, −0.19] | −37.18 [−41.94, −32.41] |
| complete_task called (share) | 0.915 vs 0.915 | +0.058 [0.017, 0.096] | +0.520 [0.456, 0.585] (0.436 to 0.957) |
| complete_task turn (called in both) | −5.06 [−5.79, −4.30] | −7.46 [−8.78, −6.12] | −6.05 [−7.24, −4.95] |
| calls per turn | +0.127 [0.081, 0.174] | +0.065 [0.056, 0.075] | +0.366 [0.239, 0.507] |
| reasoning tokens per turn | +22.4 [8.7, 39.0] | +34.1 [16.5, 46.3] | +109.5 [74.1, 156.8] |
| cached share of prompt | −0.025 [−0.034, −0.017] | −0.022 [−0.030, −0.014] | −0.092 [−0.105, −0.079] |
| predictor bill per task | +8,916 [7,624, 10,333] | +4,545 [4,005, 5,256] | +3,499 [3,182, 3,900] |
| bill per task | −12,700 [−21,594, −3,686] | −6,688 [−13,095, 474] | −29,072 [−37,152, −20,690] |

[O] Reading across rows: the per-turn means in the policy arm are higher in reasoning and completion tokens because the trivial search turns that diluted them are gone (composition), not necessarily because the agent thinks harder. [I]

### 3.2 Bill by turn type (mean per task-pass; paired difference pol minus a1, [95% CI])
| contrast | predictor | work | search | setup (login, credentials) | error | friction | text-only | complete_task |
|---|---|---|---|---|---|---|---|---|
| DeepSeek pol−a1 | +8,916 [7,624, 10,333] | −4,778 [−10,461, 693] | −17,794 [−20,605, −15,067] | +1,707 [197, 3,288] | −1,203 [−3,436, 919] | +835 [36, 1,781] | −21 [−1,332, 1,523] | −361 [−1,080, 353] |
| DeepSeek pol−H | −1,091 [−2,375, 176] | −2,385 [−7,503, 2,540] | −1,175 [−3,484, 879] | +725 [−685, 2,219] | +357 [−2,681, 2,639] | +71 [−583, 794] | −92 [−2,134, 2,379] | −474 [−1,245, 258] |
| gpt-oss pol−a1 | +4,545 [4,005, 5,256] | +4,492 [425, 9,146] | −15,517 [−17,161, −13,943] | +4,192 [3,651, 4,820] | +630 [−1,786, 3,085] | −2,383 [−2,756, −2,014] | −1,721 [−4,533, −60] | −926 [−1,649, −249] |
| GLM pol−a1 | +3,499 [3,182, 3,900] | +26,784 [20,424, 33,830] | −4,772 [−6,037, −3,527] | −55,493 [−62,510, −48,074] | −1,313 [−3,396, 496] | 0 | +98 [−860, 1,221] | +2,125 [1,626, 2,608] |

[O] Exact decomposition of the ratio of sums (agent requests only): DeepSeek turns ratio 0.786 × bill-per-turn ratio 1.098 = 0.863, with predictor bill added 0.919; gpt-oss 0.738 × 1.137 = 0.839, total 0.904; GLM 0.375 × 1.797 = 0.674, total 0.709. In GLM A1 the setup turns carry 66.9k of the 100.0k mean bill (a login loop), in the policy 11.4k. Predictor share of the bill (ratio of sums): DeepSeek 6.1%, gpt-oss 7.2%, GLM 4.9%; predictor reasoning 1,935 / 558 / 550 tokens per call; 2.2% of DeepSeek predictor calls exceed 10k reasoning tokens (mean predictor bill 64k in those). First agent request, cached share (A1 to policy): DeepSeek 0.65 to 0.36, gpt-oss 0.25 to 0.14, GLM 0.43 to 0.08; first-request bill 2.4k to 4.9k (DeepSeek), 3.8k to 6.1k, 3.1k to 6.2k: the task-specific tool array fragments the prefix cache.

### 3.3 How well does each behaviour predict the bill and the success? (Spearman, task level; scenario-clustered 95% CI in `tables.md`)
| arm | agent turns: rho with bill / success | searches | repeated identical calls | environment errors | reasoning per turn |
|---|---|---|---|---|---|
| DeepSeek a1 | 0.90 [0.85, 0.92] / −0.41 [−0.51, −0.30] | 0.76 / −0.35 | 0.36 / −0.08 | 0.23 / −0.23 | 0.71 / −0.28 |
| gpt-oss a1 | 0.94 [0.92, 0.96] / −0.35 [−0.45, −0.25] | 0.64 / −0.41 | 0.50 / −0.23 | 0.68 / −0.30 | 0.55 / −0.29 |
| GLM a1 | 0.62 [0.51, 0.70] / −0.87 [−0.91, −0.82] | 0.03 / +0.45 | 0.60 / −0.74 | −0.07 / +0.35 | 0.17 / +0.47 |
Pair level (pol minus a1): the change in agent turns tracks the change in bill (DeepSeek 0.70 [0.64, 0.76], gpt-oss 0.89 [0.85, 0.92], GLM 0.66 [0.58, 0.72]) and, on GLM only, the change in success (−0.70 [−0.77, −0.62]); on GLM the change in searches correlates positively with success (+0.38 [0.28, 0.47]) because searching is what the looping runs failed to do. The change in reasoning per turn correlates with the change in success on gpt-oss (−0.31 [−0.38, −0.21]), the sign being expected if long reasoning marks hard or failing tasks.

### 3.4 Loops, text turns, parallel calls ([O]; `loops.md`, `textturns.md`)
| model, arm | tasks with a run of >= 4 identical turns | login runs | success with / without a run | tasks with a text-only turn (n) | text-only turns that are... |
|---|---|---|---|---|---|
| GLM a1 | 250 of 417 (0.60); 232 have a run longer than 20 turns, none succeeds | 263 | 14/250 / 134/167 | 9 | 30 turns: tool call written as text 21, other 8, empty 1 |
| GLM pol | 24 of 417 (0.06) | 14 (+11 API-call runs) | 6/24 / 320/393 | 4 | 36 turns: tool call as text 34, empty 2 |
| gpt-oss a1 | 6 of 417 | 0 | 3/6 / 129/411 | 244 (0.585 [0.532, 0.638]) | 395 turns: fail/give-up text 116, "done" text without complete_task 194, empty 44 |
| gpt-oss pol | 0 | 0 | n/a | 184 (0.441 [0.386, 0.496]) | 281 turns: 75, 137, 38 |
| DeepSeek a1, pol | 0 / 1 | 0 / 1 | n/a | 5 / 4 | 10 of 10 empty text |
Parallel calls: DeepSeek and GLM batch (1.7 and 1.7 calls per turn in A1, 1.8 and 2.0 in the policy); gpt-oss never does. GLM A1 login loops begin after a search turn in 189 of 263 cases (mean start turn 4.8) and before any work call in 246 of 248 tasks; the looped call is a login (phone 105 runs, amazon 60, gmail 55). The policy reproduces the loop when it must search: GLM pol login loops occur in 8.8% of the 159 task-passes that searched and 0 of 258 that did not (A1: 58.7% of 409 that searched).

### 3.5 Strata of pol/a1 (bill ratio [95%]; accuracy diff [95%]; `strata.md`)
| stratum | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| all | 0.919 [0.868, 0.975]; +0.029 [−0.005, 0.063] | 0.904 [0.817, 1.006]; +0.077 [0.014, 0.139] | 0.709 [0.634, 0.791]; +0.427 [0.357, 0.496] |
| predictor seeded place_order (flag) | 0.822 [0.742, 0.909] (n 92) | 0.889 [0.783, 0.998] (128); acc +0.000 | 0.756 [0.658, 0.859] (113); acc +0.460 |
| not seeded | 0.944 [0.882, 1.012] (319) | 0.913 [0.796, 1.060] (289); acc +0.111 [0.037, 0.189] | 0.692 [0.602, 0.801] (304) |
| task requires an order (oracle) | 0.961 [0.866, 1.060] (133) | 0.885 [0.779, 0.997] (135); acc −0.007 | 0.812 [0.719, 0.907] (135); acc +0.467 |
| task does not | 0.895 [0.839, 0.959] (278) | 0.916 [0.792, 1.072] (282); acc +0.117 | 0.657 [0.561, 0.771] (282); acc +0.408 |
| 1 app / 2+ apps | 0.853 [0.764, 0.958] / 0.948 [0.886, 1.014] | 1.089 [0.960, 1.256] / 0.827 [0.726, 0.954] | 0.651 / 0.735 |
| both arms before 08:41Z / after | 0.952 [0.879, 1.034] (237) / 0.877 [0.809, 0.954] (174) | 0.905 [0.806, 1.020] (371) / 0.901 [0.768, 1.033] (46) | all before |
| GLM: A1 loops / does not | | | 0.616 [0.539, 0.704] (248); acc 0.774 vs 0.052 / 0.916 [0.789, 1.084] (169); acc 0.793 vs 0.799 |
[O] Agent-turn ratio is stable across strata (DeepSeek 0.70 to 0.82, gpt-oss 0.69 to 0.84); the bill ratio varies more because the predictor and cache costs are fixed per task. gpt-oss 1-app tasks are not cheaper at all (1.089 [0.960, 1.256]): the predictor and cold start cost more than the few searches a one-app task needs.

### 3.6 place_order audit ([O]; `place_order.md`)
| model arm | attempted among the 135 order tasks | attempted among ~282 other tasks | frozen flag (direct call) | attempts that went through tools__call only |
|---|---|---|---|---|
| DeepSeek a1 / H / policy | 115 / 124 / 117 (of 133) | 0 / 0 / 0 | 0 / 96 / 92 | 115 / 28 / 25 |
| gpt-oss a1 / policy | 119 / 128 | 0 / 0 | 20 / 128 | 99 / 0 |
| GLM a1 / policy | 49 / 131 | 0 / 0 | 0 / 113 | 49 / 18 |
Order placed in order tasks: DeepSeek a1 115 (85%), H 124 (92%), policy 117 (88%) with success in 106, 110, 106 of them; gpt-oss a1 92 (68%) and policy 83 (61%) with success in 25 and 24; GLM a1 49 (36%) and policy 131 (97%) with success in 25 and 88. Without an attempt no order task succeeds in any arm (0 of 20, 11, 16, 16, 7, 86, 4). Place_order messages: DeepSeek 12 to 16 "card expired" and 15 to 17 "not enough balance" per arm; a workaround exists in which the agent adds a new card (DeepSeek 4 to 6 task-passes per arm, all succeed).

## 4. Mechanism codebook from the cases (58 task-passes; `cases.json`, `cases.md`)
Selection: stratified by the six strata of the charge (GLM a1-fail/pol-success 11 and the reverse 3; gpt-oss discordant 6; DeepSeek stops 9; expensive 29; place_order 4; forced control 3; a case can sit in two strata). 10 were read call by call with their twin (`view.py`), 48 through cards (header, outcome, last calls, loop flags, failed tests; I did not read those line by line). Counts below describe the selected cases and are not prevalences; prevalences are in section 3.
| code | mechanism | cases | evidence line (file, line) |
|---|---|---|---|
| L1 | catalogue-protocol failure and login perseveration | 12 (11 GLM a1, 1 GLM pol) | `scgl-c1-a1-p1-c12/.../e775c78_2/logs/environment_io.md` L115-L647: 44 identical `gmail__login` turns after three searches; `lm_calls.jsonl` line 6 reasoning "Let me start by listing all read inbox threads", then login; line 7 onward no reasoning; c35/8a13317_2 line 8 and 30: the same sentence "I notice the tokens keep regenerating" before each of 46 logins |
| L2 | search detour | 13 | gpt-oss a1 `scgp-c1-a1-p1-c43` 0d22252_2: seven turns of search before the first credential call; DeepSeek a1 f6936d4_2 11 searches |
| L3 | bulk output re-sent | 18 | `scgp-c1-a1-p1-c16` ec655df_1 L115-L1461 and L1461-L2786: two `gmail__show_inbox_threads` outputs of about 1,300 lines each; email-thread families f37e804 and 0de03ad cost 290k to 800k in every arm |
| L4 | id guessing, place_order cascades | 7 | `scgp-c1-pol-p1-c43` 0d22252_2 L464-L576: place_order with `address_id` 0, 1 and "Home" before `show_addresses` at L684; `scgp-c1-a1-p1-c15` b0934aa_1 L824-L1016: 13 consecutive `add_payment_card` 422 errors to the step cap |
| L5 | text-protocol failure | 9 | gpt-oss text turns `{"status": "success"}` instead of `complete_task` (194 turns in A1, 137 in pol); GLM tool call written as text (55 of 66 text-only turns); DeepSeek a1 f6936d4_2 ends with 4 empty-text turns |
| L6 | logic or precision error with right tools | 21 | `scgp-c1-pol-p1-c63` 66b7899_1 L2465 requested 878.78, the A1 twin 9.4 (L545 of c63 a1); 69ba40f_3: 7 drafts against 8; GLM a1 d9987f6_3 ordered into a cart that already held items, pol used `clear_cart_first` |
| L7 | exposure miss in the policy arm | 5 | GLM pol 82d2e01_3: three searches then 40 `file_system__login` turns |
| L8 | predictor overhead >= 25% of the bill | 2 | DeepSeek pol a8f302f_1: 32.4k of 90.2k; c8f5f44_3: 38.9k of 673k |
| L9 | same-configuration divergence | 4 | DeepSeek pol b68eb83_1: 390k and a stop, H twin 214k success, A1 twin 78k success |
| L10 | control stop | 10 | DeepSeek stops above; gpt-oss forced control f86d850_2 (20 all-error requests) |
| L11 | place_order is the correct action | 6 | DeepSeek a8f302f_1 (tests require a new `amazon.Order`); GLM d9987f6_3; gpt-oss b0934aa_1: all correct, no mistaken purchase among cases |
| L12 | non-login identical-call loop | 4 | GLM pol 4ac4a8d_3: `gmail__show_draft` 40 times, 805k |
Short case notes (all 58, with sources and twins) are in `cases.json`; the ones that carry the argument:
- **GLM, a1 fails, pol succeeds (11 cases):** 8 login loops (turn 4 to 6 onwards, zero work calls, 41 to 97 setup calls), 3 completed-and-wrong runs (stale cart, wrong product, order contents). Reverse (3 cases): one pol login loop after three searches, two precision errors; a1 had succeeded after 6 to 8 searches.
- **gpt-oss discordant (4 up, 2 down):** up cases are a1 detours and wrapper errors (a7179fa_3: "error: arguments must be a JSON object" from turn 20, at least 11 times) or card cascades; down cases are selection errors with identical tools (66b7899_1, 69ba40f_3). The policy finished sooner in both down cases (12 against 20 and 12 against 16 turns), with less verification.
- **DeepSeek stops (9 read, 35 in total):** the stopped runs differ from the others: 11.1 searches vs 2.6, 18% of outputs are errors vs 3.6%, one call repeated 4.1 times (max) vs 1.7, one in which the predictor alone cost 38.9k. On the 34 stops matched to both twins, the A1 or the H twin succeeded in 18 and both in 10; in the one case read where the twin capped (f6936d4_2) the policy bill is 557k against 1,005k, but that twin also ended in text-only turns.
- **Place_order (4 + the gpt-oss and GLM purchase cases):** all attempts are in tasks that require an order (0 attempts in the other ~282 tasks of every arm), so every attempt is a correct action. The failures are in the payment: expired or empty cards (DeepSeek, GLM) and guessed ids (gpt-oss).

## 5. Threats and checks
- **Selection of cases.** Strata, not random; two thirds are read through cards. Codes are mine and unvalidated by a second coder. Checked: the codes that carry findings (L1, L4, L5, L12) are re-derived from the whole set (`loops.md`, `po_errors.py`, `textturns.md`), not from the cases.
- **Loop definition.** A run needs >= 4 identical consecutive turns (identical code string, tokens excluded because they are not in the call). Reducing to >= 3 or 6 was not run; the GLM A1 login-loop runs have mean length 42.5, so the 59.5% is insensitive, but DeepSeek and gpt-oss counts (0 to 6 tasks) are not.
- **Turn-type attribution of the bill** is first-order: dropping a search turn also shortens later prompts, so "search" savings are probably understated by the cache effect and the exact decomposition holds only for the turns-times-bill-per-turn form. The sum of the types reproduces the paired bill difference exactly (DeepSeek −12,699.9).
- **Selection on a post-treatment variable.** The GLM split "A1 loops / does not loop" conditions on an A1 behaviour; the policy outcome is an independent run, and policy accuracy on the looping tasks (0.774) equals its overall 0.782, but this is not a causal estimate of what a non-looping A1 would score. The DeepSeek split by "policy stop" or "non-stop" conditions on the policy outcome and was used only descriptively (the pol-minus-H non-stop saving of −3.39M is not interpretable because the stops are the arm's own bad draws).
- **Network switch and time.** DeepSeek bill ratio 0.952 [0.879, 1.034] on the 237 pairs wholly before 2026-12-18 08:41Z and 0.877 [0.809, 0.954] after; the turn ratio is 0.796 and 0.773. The intervals overlap, but the DeepSeek saving is not resolved on the earlier subset; gpt-oss after the switch has n = 46. GLM ran before it.
- **place_order.** The 92 flagged tasks all require an order; my `requires_order` regex flags 135 tasks (45 scenarios), consistent with the 133 to 135 matched; a task that needed an order but whose tests do not mention one would be missed (not seen).
- **Missing cells.** 7 DeepSeek task-passes are missing; all analyses are over matched pairs (n 411 for pol/a1). The effect on the behavioural findings was not re-run under the bound readings.
- **Temperature 0 does not give replicates** (finding 6): the same prompt and seed produce different predictor outputs and trajectories on the university server, so "control did not fire" pairs are replicates, not identical runs.
- **Not checked:** whether GLM's text-written tool calls ("Tool call: ...", `<invoke ...>`) are executed or ignored by the harness (the 63 turns); the effect of context length on the loops; the second coder.

## 6. Implications for the research question
Whether a per-model policy can lower the bill at nearly unchanged accuracy is answered here by what each module does on each model, not by the aggregate:
- **Exposure is a protocol workaround, and its value depends on how badly the model handles the catalogue protocol.** GLM fails it most (loop in 59.5%), gpt-oss has format and id-guessing problems that exposure only partly removes, and DeepSeek handles the protocol and gets a modest saving that the predictor and cache fragmentation absorb. The per-model ordering of effects (GLM 0.709, gpt-oss 0.904, DeepSeek 0.919) follows the per-model failure of A1, not the policy's own sophistication.
- **The thesis' "select by strengths" claim looks more like "select by A1's weakness".** On GLM, A1 is the weak default, not a strong competitor; a baseline that declares the needed tools (or a repaired search protocol) would have no loop to cure. [I]
- **Control has no demonstrated function on these runs.** DeepSeek stops cost more than the twins and lose all successes; the forced control on gpt-oss costs 3 of the net 8 successes when it acts and nothing is attributable elsewhere. A control would have to catch the loops, and the loops that exist (GLM A1) are catchable by a repeat rule that no tested control uses: 232 of the 250 GLM A1 task-passes with a run repeat one call for more than 20 turns, and none of those 232 succeeds.
- **Cheap, deployable improvements visible in the traces** (hypotheses, untested): seed `phone__get_current_date_and_time`, `supervisor__*`, and the login of the apps in the instruction without a predictor call (1 search turn in 62.5% of A1 tasks); declare payment-card and address listing tools whenever `place_order` is declared (gpt-oss id guessing); stop rule on `>= 4` identical consecutive calls; keep the tool array constant to keep the prefix cache.

## 7. Openings left
- Is the GLM loop a property of the search protocol or of tool-array size? Minimal experiment: GLM on the first 60 held-out scenarios in A1 with the three seeds `phone__get_current_date_and_time`, the app login and one app tool declared, versus A1; plus A1 with a repeat-call guard. Outcome: loop share and accuracy.
- Replicate noise: rerun 60 tasks of pol twice on DeepSeek to separate arm effects from run noise per task (the noise sd 0.40 here is estimated from a control-idle pair, not a designed replicate).
- Is the DeepSeek saving carried by tasks where the predictor was right? This needs the needed-tool set per task, which this data lacks (`recall` is empty); a labelled set from ground-truth API calls would give seed recall and precision per task.
- GLM writes tool calls as text in 55 of its 66 text-only turns, and gpt-oss writes "done" text instead of calling `complete_task` in 331 of its 676 text-only turns (A1 + policy) and give-up text in 191. It is unknown whether the harness executes any of them; the "No code available" reply could be tested against a variant that asks for `complete_task`.
- Does a second coder agree with the 12 codes? A blind recode of 20 cases would settle the codebook reliability.
