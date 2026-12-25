# Our limitations, and which other fields already solved the same problem (2026-12-25, INT-T-203)

By the lead. The limitations were written before the searches, so that each search starts from a problem and not from a method. The running comparison (WS14) was not looked at.

## 1. Limitations of the policy (what is unsolved)
| | Limitation | Evidence so far |
|---|---|---|
| L1 | **No agreed objective.** Bill and solved tasks are two numbers; how much a failed task costs is unknown, and every fixed weight is ours | simple total not approved (INT-T-197) |
| L2 | **Silent wrong finish.** The agent says it is done and is wrong; checking everything costs more than it gives | +35 to 92% bill for at most about 1 task in 100 (WS12) |
| L3 | **When to trust something saved.** One example is too few; outcomes of old sessions are not verified | 2 silent wrong payments; 1 to 10 failed sessions in the memory (WS11) |
| L4 | **When to give up.** The stop sees exact repeats only, not a search that leads nowhere | DeepSeek and GLM 1 to 2% of runs, 5 to 7% of the bill (WS10); gpt-oss 22% and 39% (WS8, WS9), mostly one item at a time |
| L5 | **Modules were chosen one after another.** Whether they help or hinder each other was hardly measured | A, B alone and A+B+C only (WS10) |

## 2. Limitations of the evidence
| | Limitation |
|---|---|
| E1 | The modules were built on the tasks they are measured on; no held-out test of version 2 or 3 |
| E2 | One run per task; the same program solved 6 of 8 tasks it had failed before (WS13) |
| E3 | One benchmark (AppWorld, simulated apps), 46 kinds of practice tasks, three open models, one form of the bill |
| E4 | No users: how often tasks repeat, and what a failure costs them, is not known |

## 3. Which field already has the same problem
Reading depth: **(full)** main text read to the end; **(part)** abstract, method or limits; **(search)** search summary only, to be opened before citing.

| Our limitation | Field with the same problem | What it does | Does it transfer? |
|---|---|---|---|
| L1 objective | **Health economics**: a treatment costs more and helps more, and nobody knows the price of a year of life. Net monetary benefit = L x effect - cost, shown for a whole range of L with intervals (Spieker et al. [1912.00039](https://arxiv.org/abs/1912.00039), full) | never picks L; shows for which L a treatment is better, and how sure that is | **Yes, directly.** Section 4 |
| L2 checking | **Quality control**: inspect everything if the share of bad parts is above (cost of inspecting) / (cost of a bad part), otherwise nothing ([Deming's rule](https://spcforexcel.com/knowledge/basic-statistics/inspecting-supplier-material), search) | a break-even instead of a feeling | **Yes, with one correction.** Inspectors do not break good parts, our check does (gpt-oss lost right answers). [2602.03338](https://arxiv.org/abs/2602.03338) (part) has that form for agents: helps only if p·r > (1 - p)·d (p = share failing, r = repaired, d = broken). It explains WS12: with few failures there is little to gain |
| L3 trusting saved work | **Databases**: a new query plan is stored but not used until it was tried against the accepted one ([Oracle](https://docs.oracle.com/en/database/oracle/oracle-database/21/tgsql/managing-sql-plan-baselines.html), search) | store first, trust later | **Only half.** Two query plans give the same answer and differ in speed; two agent programs can differ in the answer, and nobody tells us which is right. Agent papers that admit only checked skills need graded tasks (GRASP [2605.29668](https://arxiv.org/abs/2605.29668), search) |
| L3 cost of remembering | **Early machine learning, "utility problem"**: learned rules cost more to look up than they saved (Minton 1988, search) | keep a rule only if saving x use > cost of carrying it | **Yes, already our situation:** it is the pay-back count for programs |
| L4 giving up | **Foraging and restarts**: leave when the gain falls below the average (search); for agents, trained monitors: [2608.03222](https://arxiv.org/abs/2608.03222) saves 15 to 20% of the tokens at a 5% false-alarm target, [2607.06503](https://arxiv.org/abs/2607.06503) needs the model's inner states (both part) | stop runs that look lost | **Not worth it for DeepSeek and GLM:** capped runs are 5 to 7% of the bill, the upper limit of any saving, and a trained monitor is needed. gpt-oss would be the case, not pursued (INT-T-202) |
| L5 modules together | **Database index choice**: the worth of one index depends on the others, so choosing one by one can fail (Schnaitter et al., VLDB 2009, part). For agents all 32 combinations of five parts were tried; the full set was never better than the best smaller one ([2605.05716](https://arxiv.org/abs/2605.05716), part) | measure combinations, not only parts | **Yes, and checkable now.** Section 5 |

## 4. The objective: net benefit over a range, not one number
**Net benefit of a version = share of the bill it saves - L x extra failed tasks per task**, with L = what one failed task costs, counted in average task bills.

**This is the same total that the human found too simple (WD-201).** What the other field adds is how to use it:
1. **L is never chosen.** The result is a curve: from which cost of a failure on is a version no longer worth it.
2. **Every point has an interval.** A saving is known much better than a difference in failures, and the curve shows that.
3. **Several versions at once:** for each L, which one is best.
4. **Decisions inside the policy follow from the same L:** check only if L x (p·r - (1 - p)·d) > cost of the check; keep something only if saving x expected uses > cost of building it.
5. **Two kinds of failure can have two prices:** the agent gives up (visible, can be repeated) or says it is done and is wrong (silent). 2507.03834 prices errors and abstentions apart; the same form fits here.

### Trial on stored runs (WS10, version 2 against v0, 92 repeated practice tasks; `tools/rq/net_benefit.py`; no request)
| If one failed task costs | DeepSeek: net benefit | GLM: net benefit |
|---|---|---|
| nothing | +0.36 [+0.24, +0.45] | +0.34 [+0.25, +0.42] |
| 3 task bills | +0.45 [+0.24, +0.69] | +0.24 [-0.01, +0.48] |
| 10 task bills | +0.68 [+0.14, +1.34] | +0.02 [-0.74, +0.71] |
| 100 task bills | +3.62 [-1.77, +10.15] | -2.92 [-10.51, +3.64] |
| break-even | none: it also failed less often (2 against 5) | **10.5 task bills** (failed 8 against 5) |

- [F] At $0.20 per million new input tokens (the price in our run settings) a GLM task costs about 1 cent, so 10.5 task bills are **about 11 cents**.
- [I] **This is the uncomfortable part.** Almost any real failure costs a person more than 11 cents. If the three extra GLM failures are real, version 2 is not worth it there; if they are chance (WS13 suggests much of it is), it is. The saving does not decide the matter, the failures do. This is E2: more runs per task would tell more than another module.
- 2507.03834 comes to the same view for choosing models: the cost of errors soon outweighs the bill.
- Tasks here were partly used to build the modules (E1).

## 5. Do our modules get in each other's way? (stored WS10 runs, after the fact)
Bill against v0; "expected" = product of the two alone. A+B+C stands for A+B, since C acted in few runs.
| | names alone | Gather alone | together | expected if independent | ratio |
|---|---|---|---|---|---|
| DeepSeek | 0.869 | 0.843 | 0.739 | 0.732 | 1.01 [0.87, 1.19] |
| GLM | 0.774 | 0.859 | 0.731 | 0.665 | 1.10 [0.98, 1.22] |

[I] On DeepSeek the savings simply add up; on GLM they may overlap a little. No sign that one ruins the other. Recall with Check was tested only on top of the others, so its interplay is still open.

## Prior art
- **Strongest published alternative:** Economic Evaluation of LLMs ([2507.03834](https://arxiv.org/abs/2507.03834), full): cost + price of latency x latency + price of error x error + price of abstention, swept over prices from $0.0001 to $10,000, with the price where the winner changes. Same objective and same sweep. Models and cascades on mathematics, not agents; its reward curves are shown without intervals.
- **Second:** Cost-of-Pass ([2504.13359](https://arxiv.org/abs/2504.13359), ICLR 2026, main text and limits): cost per solved task. It assumes that a failure is noticed and tried again, and leaves out penalties for failures and variance (its own appendix). Our main failure is silent, so it does not fit as the main measure.
- **Method:** Spieker et al. say how to show it: the net benefit with intervals over L, instead of only the "probability of being better" curve, which hides the size.
- **Critics:** acceptability curves can mislead because very different results give the same curve (Groot Koerkamp et al. 2007, search). Hence the net benefit itself, not the probability, is reported.
- **Agents:** [2608.05519](https://arxiv.org/abs/2608.05519) (part) scores success minus L x cost for one L and cost per success. In four searches no paper was found that shows an agent policy's net benefit over L with intervals. That is "not found in these searches", **not a claim to be first**, and every part is published.
- **Why not simply use theirs:** we do. What is ours is the application: a tool and memory policy under a bill with cached input, with intervals over kinds of tasks.

## 6. Decision (INT-T-205)
**Approved by the human as an evaluation metric, one curve per model, never averaged over models. It is not the thesis objective,** and nothing in the thesis has to prove that it is the right goal. The aim stays: lower the average bill with accuracy nearly the same. Where sections 1 and 4 say "objective", read "metric".
1. The curve is cited to 2507.03834 and health economics; no weight is chosen, bill and solved tasks stay visible beside it.
2. Use its two rules for checking and for keeping things. No new module comes from this search.
3. Spend further effort on failures (more runs per task) before more savings.

## 7. The metric on every finished test (2026-12-25, after the fact)
`tools/rq/net_benefit_all.py`; numbers `inputs/rq/net-benefit-2026-12-25.json`. No request; the running comparison was not read. Net benefit in average task bills per task [95% interval]. "Worth it" uses the point estimates; the intervals say how sure it is.

**v0 against the default agent, held-out tasks** (runs reported on 2026-12-18, only described with the new metric)
| Model | bill saved | failed | worth it | failure costs 0 | 10 task bills | 100 task bills |
|---|---|---|---|---|---|---|
| DeepSeek (408) | 5.8% | 71 vs 77 | always | +0.06 [+0.01, +0.11] | +0.21 [-0.18, +0.58] | +1.53 [-2.16, +5.21] |
| GLM (411) | 28.9% | 86 vs 264 | always, sure | +0.29 [+0.21, +0.37] | +4.62 [+3.91, +5.33] | +43.6 [+36.7, +50.5] |
| gpt-oss (403) | 9.1% | 241 vs 272 | always, sure from 3 task bills on | +0.09 [-0.01, +0.18] | +0.86 [+0.19, +1.52] | +7.78 [+1.26, +14.20] |

GLM's gain is mostly rescue from a breakdown of its default agent (WD-207).

**Variants against v0, 92 repeated practice tasks (WS10)**
| Variant | DeepSeek: saved, failed (v0: 5), worth it | GLM: saved, failed (v0: 5), worth it |
|---|---|---|
| names (A) | 13.1%, 2, always | 22.6%, **11, only below 3.5 task bills** |
| Gather (B) | 15.7%, 2, always | 14.1%, 5, always |
| A + B + C | 26.1%, 1, always | 26.9%, 8, below 8.3 |
| version 2 | **35.6%**, 2, always | **34.1%**, 8, below 10.5 |

At 10 task bills per failure all four are above zero with their whole interval on DeepSeek; on GLM no interval at 3 task bills or more excludes zero.

**Memory variants against v0 (WS8):** remembered tools saved 11.0% [3, 20] on DeepSeek with equal failures; on GLM (-2.2%) and gpt-oss (+7.8%) the interval contains zero. Lessons written by the model never saved anything. Remembered tools and steps on gpt-oss: 43 against 51 failures, positive only if a failure costs 30 task bills or more, and only just.

[I] 1. On DeepSeek version 2 is the best variant unless failures are very expensive. 2. On GLM the names cause the doubt; Gather alone saves less, without extra failures. This is a reading after the fact on tasks the modules were built on, and WS13 showed that many single GLM failures do not come back. It is no reason to change version 3 before the running comparison is read. 3. Versions 1 and 3 have no curve against v0 on all tasks yet: version 3 comes from WS14; version 1 only on 46 tasks per model (`pol_full`: DeepSeek +6.2% [-16, 21], GLM -12.2% [-62, 13]), too few to say.
