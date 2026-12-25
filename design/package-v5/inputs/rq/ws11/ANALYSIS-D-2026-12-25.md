# Module D after the test: why it failed, what it costs, what published work does (2026-12-25)

Asked by the human (INT-T-191). Offline: logs, saved programs, benchmark judge. No model request. **Everything in sections 2 and 4 was computed after the results were seen: ideas to test, not evidence that a safeguard works.** Script: `tools/rq/ws11_safeguards.py`.

## 1. Correction: why program 530b157 (DeepSeek) paid the wrong amount [F]
`RESULTS-FIT-2026-12-24.md` said it searches the amount by a pattern and guesses. Replayed, the cause is more exact.

| Task | The friend's message | The user's own later message, about an older debt | Paid |
|---|---|---|---|
| Kristin (program written from this one) | "It was $54." | "I owe you $25 from the last time" | 54, right |
| Joseph | "It was $98." | "I owe you $37 from the last time" | **37, wrong** |
| Robert | "It was $72." | "I owe you $37 from the last time" | **37, wrong** |

The program takes the newest amount in the conversation, unless an amount also appears in recent Venmo transactions. In Kristin's task a received transaction of 54 happened to exist, so the building check passed **by coincidence**. One example could not show the fault. GLM's program for the same kind failed the building check and was never saved.

## 2. Safeguards replayed on the 92 tasks [F for arithmetic; post hoc]
Bill against version 2; "with building" adds the cost of all 45 programs.

| | DeepSeek: wrong / solved (version 2: 90) / bill / with building | GLM: wrong / solved (84) / bill / with building |
|---|---|---|
| model decides (as tested) | 2 / 88 / 0.506 / 0.70 | 0 / 86 / 0.564 / 1.08 |
| no program that reads an amount from text and moves money | 0 / 90 / 0.576 / 0.77 | 0 / 86 / 0.575 / 1.09 |
| no program that moves money | 0 / 90 / 0.619 / 0.81 | 0 / 86 / 0.610 / 1.12 |
| trial first: the agent still does the second task, the program is trusted from the third | 0 / 90 / 0.829 / 1.02 | 0 / 86 / 0.897 / 1.41 |

"Trial first" uses the benchmark's judgement in place of a comparison with the agent's own changes.

## 3. Building cost and coding ability [F; I where marked]
| | DeepSeek | GLM |
|---|---|---|
| kept | 41 of 45 | 39 of 45 |
| kept at the first draft / after one repair | 37 / 4 | 35 / 4 |
| mean building bill | 21,859 | 35,147 |
| share of it that is written output | 80% | 90% |
| share spent on programs that were not kept | 19% | 40% |
| programs that paid back within two later tasks | 30 of 45 | 25 of 45 |

- Four kinds were kept only by DeepSeek, two only by GLM (exact test p = 0.69): no difference in ability can be shown here. The visible difference is the price of writing.
- [I] Coding ability is a real extra dimension of D: v1 needs a model that chooses tools, D also needs one that writes a general program. Two models of similar strength cannot test this. gpt-oss was not tried.
- Wrong without an error, GLM: 0 of 54, which still allows up to 6.6% (95%).
- The "missed chances" are mostly good refusals. 22cc237_2: the program looks for coworkers first, the task is about friends; it came out right in this case only. 4ec8de5_3 (both models): "before this year" works only by listing 150 to 200 earlier years.

## 4. Published work [O; read by a helper, long papers partly through summaries: check the original before citing]
| Problem | What others do | Source |
|---|---|---|
| Judgement on free text | the program is code, but keeps a small bounded model call at that step | Garcia-Carrasco et al. 2611.36322 (AppWorld) |
| Action that cannot be undone and is not fully determined | does not build it, or hands over to the agent | TraceCompiler 2608.02680 (AppWorld) |
| One example is not enough | build from three runs, all three must pass; or a held-out set | PACE 2610.02932; Skill-DisCo 2606.26669 |
| Faulty programs enter the store | run again from a clean state before storing; without this, repeated runs got worse | PreAct 2606.17929 |
| Building does not pay back | build only after a kind has been seen three times and the expected saving exceeds the cost | PACE |
| Strong writer, weaker user | result depends on both models | 2611.14019, 2611.18624 (search summaries only) |

Pay-back: 31 to 50 runs (2611.36322), about 1.4 to 15.5 uses (PACE). Wrong without an error is measured by some: on repeated tasks (PreAct), under changed screens (PACE appendix), for skills on the same task (2608.28638). In the papers read, none measures it for a saved program on a **differently worded** request; TraceCompiler says it does not evaluate this, 2611.36322 leaves it as future work. This is no statement about work not read. **Saving repeated tasks as programs is therefore not new; the measurement may be.**

## 5. The hypotheses [I]
| Hypothesis | Verdict |
|---|---|
| The model can tell when a saved program fits | mostly supported: yes was right 51 of 53 and 54 of 55 (one stopped with an error) |
| A wrong program shows itself by an error | refuted: 14 of 14 without arguments, and both wrong payments, gave none |
| Passing on the first task is enough of a check | refuted by 530b157 |
| D lowers the bill | yes once the programs exist; with building and two later tasks: DeepSeek yes, GLM no (estimate, not an agent run) |
| D depends on coding ability | open |

## 6. Proposal, not approved
D stays outside version 2. An improved D: (1) build only when a kind returns, from two finished sessions, and check on both; (2) a small model call where text must be interpreted; (3) an amount or receiver that is not certain goes to the agent. The third task of each kind is then the test.
