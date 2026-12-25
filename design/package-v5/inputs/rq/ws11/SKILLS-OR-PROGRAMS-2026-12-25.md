# Text skill, program or nothing? Hermes, published work and our own runs (2026-12-25, INT-T-193)

Read by five Sonnet agents (complete paper texts; Hermes source at commit 2b3c112b); the lead read 2612.38590 in full and checked the numbers marked ✓ in the text. A sixth Sonnet agent was to attack the draft; it reached its turn limit without a report, so **there is no independent review**. The lead then checked the draft against the sources and corrected it. Preprints. No model request, no change to version 2.

## 1. Hermes [F]
- **When it saves:** after 15 rounds of tool use since the last review a copy of the agent rereads the conversation ("creation_nudge_interval: 15" ✓); or the model decides during a task ("When you work out a non-trivial workflow, record it with skill_manage for future reuse." ✓); or the user asks. **Repeats of a task are not counted** in the files read; use counts serve only cleaning up (stale after 14 days, archived after 30).
- **Success** is judged by the model from the conversation; there is no outside check. **Fit** is judged by the model from short descriptions, with the instruction to load when "even partially relevant".
- **Both forms:** text skills; small scripts inside a skill for "statically re-runnable actions"; one-time programs (`execute_code`) for "3+ tool calls with logic between them", no path to a saved skill found; scheduled scripts without any model when the content "is fully determined by the script" ✓.
- **Why text:** no reason for text instead of saved programs is stated, and no comparison was found. The stated rule is skill or built-in tool.
- [I] The dividing line is the need for judgement, not the number of repeats.

## 2. When do programs pay? [F]
- **Examples needed** (2611.36322, AppWorld, 10 held-out tasks per family) ✓: from one trace 10, 4 and 2 of 10 solved; from three traces 10, 10 and 10. With one trace "the compiler writes a parser for the phrasing of the single trace it has".
- **Pay-back:** 31 to 50 runs with the traces counted (2611.36322 ✓); 1.4 to 15.5 uses, building only (PACE 2610.02932); "a request performed a handful of times is cheaper to leave to the agent" ✓.
- **Same content as text or program** (ASI 2504.06821, one website) ✓: verified text in memory 39.0% solved, verified program as an action 40.1%; no interval. No paper read compares their token cost for the same content.
- **Where programs saved much** ✓: SkillCraft 2603.00718, 11 to 79% fewer tokens for five of the models, but the repeats were inside one task; its one-time programs used fewer tokens still (0.16M against 0.34M, Claude, 48 tasks) with 46 against 43 solved. SpeedRunner 2608.11338, output about one eighth of the plain agent on one game-like benchmark after 200 training runs; with stronger models it solved fewer tasks than text in several settings.

## 3. Do self-written text skills lower the bill? [F]
- MUSE 2605.27366 ✓, reuse on the *same* task, medians: 499K tokens against 579K without skill; Claude Code 352K against 503K; Codex **922K against 325K**. Writing one: 364K to 557K. The stated pay-back of about three uses is against human skills; against no skill about 4.5 [I].
- FinSkillBench 2608.18099 ✓, written inside the same task: tokens doubled (median 40,034 against 19,952), accuracy unchanged.
- SkillLens 2605.23899 ✓: 25% of combinations got worse; a model reading two skills picked the better one 46.4% of the time.
- None of the six text-skill papers prices cached input lower. **Others do:** PACE uses the same form of bill as we do, (input − cached) + r_c · cached + r_o · output ✓; 2611.36322 and SpeedRunner also price cached input. Our bill equation is therefore not new and PACE should be cited for it.

## 4. Our own test of text (WS8, 92 returning tasks per model) [F]
| | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| bill, remembered tools **and steps** against remembered tools only | 0.951 [0.833, 1.086] | 1.086 [0.952, 1.260] | 0.924 [0.710, 1.230] |

The steps were taken from the log by a script, so writing them cost nothing. General lessons written by the model saved nothing on any model (1.005, 1.096, 1.047 against v0).

## 5. Judge Before You Reuse, 2612.38590 (EMA) [F] ✓
- AppWorld, 168 tasks: solved 59.5% without experience, 72.0% with EMA; total cost per task 0.025 against 0.266 dollars, the judge's own cost not counted; executor alone 0.025 against 0.040.
- On SkillFlow the cost *per solved task* fell (2.89 to between 0.94 and 2.46 dollars), because far more tasks were solved.
- It uses pass/fail results of earlier attempts. That is not true of every method: ACE 2510.04618 reports gains on AppWorld without labels, from execution feedback alone. No version without the judge was tested, so the judge's own effect is not known.
- 2611.14326: replacing real checks by a model's judgement lowered AppWorld from 78.8 to 74.1.
- Our Recall chose an earlier task of the right kind in 90 of 90 cases of the bill test (92 tasks, 2 without memory). In the compact run it fired wrongly on 1 of 24 new tasks.

## 6. Conclusions [I]
1. **Writing a program for every kind of task after one example is not justified.** One example failed for two of three families in 2611.36322 and for our payment program. Against this: our own estimate still shows a saving on DeepSeek with building counted (0.70 of version 2's bill, two later tasks per kind), not on GLM (1.08). D stays out by the rule set before its test, not because programs never pay.
2. **If programs are used later:** more than one finished task, many expected repeats, and no step that needs judgement. "Three" is what sufficed in three families of one paper and what PACE chose; it is not a general threshold.
3. **Self-written text skills are not a safe way to lower the bill.** Evidence is mixed: tokens fell for two agents of MUSE and rose nearly threefold for the third. Our remembered steps show no extra saving over remembered tools on any model; the intervals are wide, so none is excluded.
4. **EMA does not fix a problem we measured** on DeepSeek and GLM, which solve about 88 of 92 of these tasks. By its AppWorld numbers a lower bill is not to be expected. It is aimed at raising success; gpt-oss solves only 40 of 92, so there it could matter. Not tested by us, and it needs pass/fail results.
5. **Version 2 holds a cheap form of both ideas:** Recall (memory without writing cost) and Gather (many calls in one step, nothing saved, like Hermes' and SkillCraft's one-time programs).
6. No new module for version 2.
