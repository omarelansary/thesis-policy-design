# Closing our area, and what kind of objective the thesis needs (2026-12-25, INT-T-198)

By the lead, not audited. No model request. **Reading depth:** full texts were downloaded; definitions, method passages and result tables were read by searching in them, not every page or appendix. The search gate (rule 11) asks for more: before anything below is built, its rival is read in full. All papers are preprints. The running check test (WS12) had not been looked at.

## 1. The objective: the total is standard, the missing part is the decision
Published forms:
| Paper | What is optimised |
|---|---|
| 2605.07042 | expected success − λ · sum of the costs of the actions |
| 2606.24453 | value of a correct result − all costs so far; reward set to 100 by the authors |
| 2610.17544 | steps saved + L · correctness gained |
| 2610.36570 | remaining risk + λ · compute + μ · asking a human |

- [I] The total has nearly the form that the human found too simple (INT-T-197). Each leaves a weight open or sets it by hand. What it lacked is what these papers add: **a rule for each decision, from what is known at that moment: act only if the expected saving or gain is larger than the cost.**
- [F] More refined is not always better: in 2610.36570 a simple product of risk and consequence reached similar harm; in 2606.24453 simple rules win when checking is cheap or candidates are mostly right.
- [O] None of the papers read joins start list, reuse, checking and stopping under a bill with cached input. "Not found" in these searches; no claim of novelty.

## 2. First trial of such a rule: the start list
Rule: add a tool if P(needed | predicted list) x cost of finding it later > cost of carrying it. Probabilities from logs of half of the task kinds, judged on the other half (`tools/rq/v3_declare_rule.py`, `ws11/declare-rule.txt`; stored v0 runs, behaviour held fixed).
| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| Expected change of the bill, kinds not used for fitting | -1.0% | -0.2% | +0.3% |
| Lists complete for the task, before and after | 0.83, 0.94 | 0.81, 0.84 | 0.52, 0.57 |
| **All requests that only search, share of the bill** | **5.5%** | **0.6%** | **1.4%** |

[I] **The start list is nearly used up as a source of savings**: a perfect list could remove about these shares. More work on it for the bill is closed. Whether fuller lists raise success is a separate question (it matters most for gpt-oss, where this rule hardly helps).

## 3. Module by module
| Module | Strongest rivals read | What they show | Decision |
|---|---|---|---|
| Predict | 2608.19993, 2602.17046, 2610.41905 | choose the set, not single tools; sets must be complete | **keep**, closed for savings |
| Recall | 2610.17544, 2505.16067, 2608.22339 | counting successes trusts stale memories too long; safe trust needs checked results | **keep as a hint of tools**, never as steps to follow blindly; no checked results exist in use |
| Gather | 2606.13663, 2608.22237, 2612.38798 | same idea works elsewhere; two need a trained model | **keep**; not compared head to head |
| Login names | 2607.17147 | type labels 20 to 38% solved, values that look real 89 to 100%, raw 94 to 100% (another kind of task) | **replace the label by a short value that looks like a login** |
| Stop | 2605.07042, 2608.23651, 2610.19376 | a rule in code beats asking the model; telling a small model not to repeat did not clearly reduce repeats (-17 points [-44, +12]), blocking did (-23 [-38, -10]) without raising success | **replace the message by refusing the repeated call** |
| Programs | 2605.14237, 2611.36322, PACE | replay works for the same periodic task; ours vary in wording and need several examples | **stay out** |
| Check | 2611.02950, 2610.30284, 2610.36570 | refuting checks repair but cost 8 to 9 times; checking 4% of the steps gave +1.7 points at 1.09 times the cost, with a trained checker, on code | **wait for WS12** |

## 4. What follows
Version 3 is version 2 with two repairs (login value, refusing stop) and perhaps the check. No new module. Both repairs are cheap to try on stored cases first. Not tried yet: a decision rule for reuse and one for checking; the second can use the WS12 data.
