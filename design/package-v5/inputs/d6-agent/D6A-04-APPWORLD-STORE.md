# D6A-04: a task-keyed store learning as we go on AppWorld train and dev (Phase D, second source; 2026-11-29)

Code `tools/d6a_appworld_store.py` (self-test passes; one run; output `d6a-appworld-store-output.txt`). **AppWorld train and dev only (147 tasks, 49 templates of 3 tasks, 83 supervisors); the test splits were not opened.** Required APIs (ground truth) score the store and are never shown to an agent; aggregate numbers only (the benchmark rule). No model request. Estimation only. Labels as in `README.md`. Predictions: none written before this run (it is an extension of the lead's `D6-APPWORLD-CHECK` to the m-seed measures; the 0.97 sibling coverage and the 0.25 user figure were already known: **not blind**).

## Set-up [F]
20 random orders of the 147 tasks; for each task the store holds only the tasks earlier in the order. Seeds = non-core APIs (core = `supervisor.*` and `*.login`), m = 3, 5, 10. Policies: nn1 / nn3 (APIs of the 1 / 3 nearest earlier tasks by TF-IDF of the instruction), user_freq (the same supervisor's earlier tasks), global_freq (all earlier tasks), rand1 (placebo: one random earlier task), chance (m random APIs of the 64 non-core APIs the 147 tasks need: **generous: AppWorld has many more APIs; the real catalogue is larger and chance lower**). Strata: **sibling** = at least one earlier task of the same template (67% of task-order pairs), **cold** = none (33%). Cluster = template (49); 2,000 resamples. h = needed offered / m.

## Results [F] (coverage / seed precision h; m = 3)
| Policy | sibling stratum: coverage | h | cold stratum: coverage | h |
|---|---|---|---|---|
| chance (64-API vocabulary) | 0.047 | 0.060 | 0.047 | 0.060 |
| **nn1** (nearest earlier task by text) | **0.759** (0.697 to 0.820) | **0.901** (0.845 to 0.950) | 0.254 (0.212 to 0.297) | 0.317 (0.266 to 0.370) |
| nn3 | 0.761 (0.702 to 0.821) | 0.904 | 0.290 (0.248 to 0.336) | 0.365 (0.312 to 0.421) |
| the same user's earlier tasks | 0.063 (0.039 to 0.090) | 0.086 (0.053 to 0.123) | 0.028 | 0.039 |
| global counts | 0.234 | 0.305 | 0.186 | 0.244 |
| placebo (one random earlier task) | 0.098 | 0.123 | 0.075 | 0.101 |
At m = 5 (nn3): sibling coverage 0.928, h 0.702; cold 0.386, 0.292. At m = 10: sibling 0.971, h 0.374; cold 0.482, 0.186. Precision per API actually offered, nn1 (offers 2.9 APIs at m = 3): sibling 0.940, cold 0.334.

## What this says [I]
1. **AppWorld agrees with ATRBench and Momento: the task kind predicts the tools; the user axis is not testable here** (user store 0.06 coverage and h 0.09: **below** the random-earlier placebo, 0.098 to 0.123 sibling and 0.075 to 0.101 cold; the cause is an empty store: 56% of tasks have no earlier task of the same supervisor, and with a non-empty store h is 0.16 against the placebo's 0.12; every template has three different supervisors, so **AppWorld has no personal habit by construction and cannot test a user axis**; it only shows that task text predicts APIs). It is the cleanest of the three: once a task of the same template has been seen, 3 text-matched seeds cover 0.76 of the needed APIs with h about 0.90, **far above every h\* in `calc/memory_seed.py` (0.15 to 0.72)**; on a first occurrence (cold) h is 0.32 to 0.37 (above the K = 3 h\* 0.15 to 0.37 at its low end, not above the K = 1 and server cases).
2. **The recurrence is built into the benchmark** (3 tasks per template; 67% of task-order pairs have an earlier sibling): the sibling share is a property of the benchmark, not an estimate of real use. A real deployment's sibling share is [U]; the bill effect scales with it: expected h = share_sibling x 0.90 + share_cold x 0.32.
3. **This is the "template memory" the main studies already tested end to end** (group B part c; D4 and D5): [U] whether h was high there too was not checked against those results; and the bill effect was "below 1, not resolved" (`ops/STATE.md`). So **a high h does not by itself give a visible bill reduction**; what limits the bill is the saving per avoided search against the cost of the seed block, not h (see `calc/memory_seed.py`: needed seeds save one search only).
4. **User-keyed stores are empty or placebo-level on AppWorld (no habit-bearing users by construction); text-keyed stores work where templates repeat.** Caveat [F, audit]: 41 of 49 templates have identical non-core required-API sets across their 3 tasks, and the mean set is 3.8 APIs against m = 3, so sibling coverage 0.76 and h 0.90 are close to a copy-of-a-twin ceiling; the cold stratum also includes one empty-store task per order (about 2%). The only open question for D6's user axis is whether real users' tasks repeat in kind across sessions (the supervisor's data decide; AppWorld cannot, ATRBench builds it in).

## Limits
Synthetic tasks generated from templates; order is random (no real time); catalogue vocabulary 64 (understates the search problem); required APIs are the benchmark's list, not what an agent called; one TF-IDF setting; no model; the first occurrence of each template is the only genuine "new user need". Not audited.
