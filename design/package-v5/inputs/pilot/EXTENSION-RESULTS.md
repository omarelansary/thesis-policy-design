# Pilot extension results (AUTH-039, INT-T-063 and INT-T-064; 2026-11-11 and 2026-11-12)

**What this is:** the arms of `COMPETING-ARCHITECTURES.md` that fit the funds, run at pilot scale on the same 15 AppWorld dev tasks, the same two models and settings and the same harness controls as the pilot (`PILOT-RESULTS.md`). Protocol and amendments, all written before the runs they govern: `EXTENSION-PROTOCOL.md`. Numbers: `ext-results.json` (`tools/ext_analyze.py`, tables by `tools/ext_tables.py`). One run per cell except the repeats below; **no interval below is reliable** (2 to 5 scenario clusters; the code flags them); no accuracy-equivalence claim. Task text stays local.

## 1. What ran, what did not [O]
- **Ran:** the three missing GLM K0 tasks (the pilot is 15 pairs per model); KS-N (catalogue of N declared tools: 15 core + the task's required APIs + random distractors) at N = 30, 60, 120, 250 on **MiniMax** and N = 30, 60, 120 on **GLM**; PS (AppWorld's own API predictor, at most 20 APIs, then the agent with only those declared) on both models; A1M (A1 plus seed tools from the same model's earlier sibling tasks) on both models, 10 sibling tasks each; CA (AppWorld's ReAct code agent, **no tool block at all**) on both models; **repeats** of A1, CA, PS and A1M on both models; and (A1X) A1 with seeds from **earlier scenarios only**, the low-recurrence end of the memory question, on scenarios 2 to 5 (12 tasks).
- **Not run:** KS-250 on GLM (dropped on purpose: bracketed by KS-120 and K0 and about $2.4). Oracle A1 (search returns the exact required APIs) and matches per search were offered and not asked for; they are not run.
- **Spend under AUTH-039:** about $13.29 new by the ledger (limit $12.00, raised to $14.00 by the human's "yes both", INT-T-065). The first plan was stopped by the API key's own $60 limit (clean stop; the human raised it to $80 and the rest ran). The account holds about $2.35 at the end (the main study would need more credit).
- **Incidents, none hidden:** three provider-side errors in the extension (`finish_reason: "error"`, cost 0; GLM K0 rerun, MiniMax KS-250, GLM KS-60; each unfinished task rerun once; plus one empty response in the pilot) and the stop on the key limit; one more provider-side error in the MiniMax cross-scenario run (usage missing; the two unfinished tasks rerun once); one 429 absorbed by AppWorld's retry; the credit display of the harness was quadratic in the ledger length and slowed down (fixed, display only); a crash in the shipped code agent when the provider returns `reasoning_content: null` (compatibility fix recorded in the protocol; the two crashed tasks, $0.011, dropped and all 14 rerun).

## 2. Results [O]
<!--TABLES-->
**MiniMax-M3** (ratio = arm bill / baseline bill, ratio of totals on the same tasks; scenario-bootstrap interval in brackets, flagged unreliable throughout: 2 to 5 clusters)

| Arm | Tasks | Bill | Ratio to K0 | Ratio to A1 | Success | Requests per task | Cached share |
|---|---|---|---|---|---|---|---|
| K0, all 469 declared (pilot) | 15 | $1.064 | 1 | 2.70 | 8 / 15 | 10.7 | 0.90 |
| A1, fixed surface (pilot, first run) | 15 | $0.394 | 0.37 | 1 | 8 / 15 | 13.6 | 0.88 |
| KS-30 (30 declared, oracle-complete) | 15 | $0.375 | 0.35 (0.27 to 0.43) | 0.95 (0.81 to 1.18) | 11 / 15 | 10.7 | 0.86 |
| KS-60 | 15 | $0.352 | 0.33 (0.26 to 0.41) | 0.89 (0.82 to 0.96) | 10 / 15 | 9.7 | 0.86 |
| KS-120 | 15 | $0.495 | 0.47 (0.37 to 0.57) | 1.26 (1.20 to 1.33) | 10 / 15 | 10.7 | 0.88 |
| KS-250 | 15 | $0.729 | 0.69 (0.59 to 0.79) | 1.85 (1.58 to 2.29) | 11 / 15 | 10.6 | 0.89 |
| PS, benchmark predicted subset | 15 | $0.328 | 0.31 (0.24 to 0.38) | 0.83 (0.77 to 0.89) | 10 / 15 | 11.5 | 0.86 |
| A1M, A1 + sibling memory seeds (10 sibling tasks) | 10 | $0.250 | 0.37 (0.28 to 0.46) | 0.96 (0.91 to 1.02) | 6 / 10 | 11.6 | 0.88 |
| CA, benchmark ReAct code agent, no tools | 15 | $0.205 | 0.19 (0.15 to 0.24) | 0.52 (0.37 to 0.77) | 12 / 15 | 14.4 | 0.91 |
| A1, repeat run | 15 | $0.418 | 0.39 (0.28 to 0.51) | 1.06 (0.98 to 1.16) | 9 / 15 | 12.6 | 0.89 |
| CA, repeat run | 15 | $0.200 | 0.19 (0.15 to 0.23) | 0.51 (0.35 to 0.77) | 12 / 15 | 15.1 | 0.92 |
| PS, repeat run | 15 | $0.322 | 0.30 (0.24 to 0.38) | 0.82 (0.65 to 0.92) | 9 / 15 | 10.3 | 0.79 |
| A1M, repeat run | 10 | $0.265 | 0.39 (0.24 to 0.56) | 1.02 (0.82 to 1.21) | 9 / 10 | 11.5 | 0.87 |
| A1M, cross-scenario seeds (12 tasks of scenarios 2 to 5) | 12 | $0.328 | 0.37 (0.28 to 0.47) | 1.00 (0.91 to 1.11) | 8 / 12 | 12.5 | 0.87 |

Run-to-run variation (the repeat against the first run, same tasks):

| Arm | Success first / repeat | Tasks that flipped | Bill ratio repeat / first | Per-task bill ratio range |
|---|---|---|---|---|
| A1 | 8 / 9 | 3 of 15 | 1.06 | 0.57 to 1.76 |
| CA | 12 / 12 | 2 of 15 | 0.97 | 0.77 to 1.49 |
| PS | 10 / 9 | 3 of 15 | 0.98 | 0.53 to 2.62 |
| A1M | 6 / 9 | 3 of 10 | 1.06 | 0.55 to 2.81 |

KS sweep, bill of KS-N over A1's: 30 tools 0.95, 60 tools 0.89, 120 tools 1.26, 250 tools 1.85, 469 tools 2.70; interpolated crossing of 1: 73.5 tools.

**GLM-5.3** (ratio = arm bill / baseline bill, ratio of totals on the same tasks; scenario-bootstrap interval in brackets, flagged unreliable throughout: 2 to 5 clusters)

| Arm | Tasks | Bill | Ratio to K0 | Ratio to A1 | Success | Requests per task | Cached share |
|---|---|---|---|---|---|---|---|
| K0, all 469 declared (pilot) | 15 | $2.199 | 1 | 2.98 | 11 / 15 | 8.1 | 0.84 |
| A1, fixed surface (pilot, first run) | 15 | $0.738 | 0.34 | 1 | 11 / 15 | 12.3 | 0.67 |
| KS-30 (30 declared, oracle-complete) | 15 | $0.604 | 0.28 (0.24 to 0.31) | 0.82 (0.71 to 1.01) | 11 / 15 | 7.6 | 0.65 |
| KS-60 | 15 | $0.711 | 0.32 (0.27 to 0.38) | 0.96 (0.90 to 1.06) | 12 / 15 | 7.6 | 0.70 |
| KS-120 | 15 | $1.167 | 0.53 (0.41 to 0.65) | 1.58 (1.39 to 1.84) | 10 / 15 | 7.6 | 0.61 |
| PS, benchmark predicted subset | 15 | $1.344 | 0.61 (0.24 to 1.07) | 1.82 (0.92 to 2.81) | 12 / 15 | 12.7 | 0.80 |
| A1M, A1 + sibling memory seeds (10 sibling tasks) | 10 | $0.492 | 0.35 (0.28 to 0.41) | 0.97 (0.85 to 1.15) | 7 / 10 | 9.6 | 0.66 |
| CA, benchmark ReAct code agent, no tools | 15 | $0.348 | 0.16 (0.10 to 0.23) | 0.47 (0.28 to 0.74) | 13 / 15 | 13.1 | 0.84 |
| A1, repeat run | 15 | $0.800 | 0.36 (0.24 to 0.48) | 1.08 (0.92 to 1.19) | 10 / 15 | 11.1 | 0.57 |
| CA, repeat run | 15 | $0.405 | 0.18 (0.12 to 0.27) | 0.55 (0.32 to 0.91) | 13 / 15 | 12.1 | 0.74 |
| PS, repeat run | 15 | $1.002 | 0.46 (0.24 to 0.73) | 1.36 (0.79 to 1.92) | 13 / 15 | 12.4 | 0.68 |
| A1M, repeat run | 10 | $0.556 | 0.40 (0.26 to 0.55) | 1.10 (0.76 to 1.41) | 6 / 10 | 12.3 | 0.73 |
| A1M, cross-scenario seeds (12 tasks of scenarios 2 to 5) | 12 | $0.598 | 0.32 (0.25 to 0.37) | 0.94 (0.83 to 1.12) | 9 / 12 | 11.4 | 0.75 |

Run-to-run variation (the repeat against the first run, same tasks):

| Arm | Success first / repeat | Tasks that flipped | Bill ratio repeat / first | Per-task bill ratio range |
|---|---|---|---|---|
| A1 | 11 / 10 | 5 of 15 | 1.08 | 0.71 to 1.66 |
| CA | 13 / 13 | 2 of 15 | 1.16 | 0.69 to 1.52 |
| PS | 12 / 13 | 3 of 15 | 0.75 | 0.59 to 1.41 |
| A1M | 7 / 6 | 3 of 10 | 1.13 | 0.58 to 3.20 |

KS sweep, bill of KS-N over A1's: 30 tools 0.82, 60 tools 0.96, 120 tools 1.58, 469 tools 2.98; interpolated crossing of 1: 62.6 tools.
<!--/TABLES-->

**PS (two runs per model):** the bill against A1's is 0.83 and 0.82 on MiniMax. On GLM it is 1.82 and 1.36, **because one task (`6c2c621_1`) loops under PS in both runs** (152 tool calls and the per-task stop at $0.70 in the first run; the 50-step limit at $0.43 in the repeat) although the declared set held the needed APIs; without that task PS/A1 is 0.99 and 0.89 and PS/K0 0.33 and 0.29. **Selector recall** (needed APIs inside the predicted set): 62 and 63 of 63 on MiniMax, 62 and 59 of 63 on GLM (three tasks missing an API in the repeat); mean predicted-set size 10 to 12; the predictor call cost $0.026 to $0.035 over 15 tasks.
**A1M, sibling seeds (two runs per model):** searches per task fell from A1's 4.4 to 1.2 and 0.8 (MiniMax) and from 2.9 to 0.9 and 1.7 (GLM); the **bill did not move: 0.96 and 1.02 of A1's (MiniMax), 0.97 and 1.10 (GLM)**. Of 66 seeds on MiniMax 44 and 47 were called and 36 were needed (36 of the 42 needed APIs seeded); GLM 40 seeds, 32 and 31 called, 30 needed.
**A1X, cross-scenario seeds (one run per model):** the seeds are mostly wasted (MiniMax 141 seeds, 9 called, 15 needed; GLM 108 seeds, 9 called, 6 needed) and **cost nothing measurable: 1.00 (MiniMax) and 0.94 (GLM) of A1 on the same 12 tasks**; searches per task 3.5 (A1 4.7) on MiniMax and 3.7 (A1 2.9) on GLM.
**CA:** first request about 3,300 prompt tokens (K0's 73,000 to 76,000), largest 25,000; 50 to 53 of 63 needed APIs named in the code; the per-task stop never fired. Success counted from the evaluator only (the "completed" label is a text proxy).

## 3. What this supports and does not [I]
- **K0 is the outlier.** Every alternative costs 0.16 to 0.69 of K0 on MiniMax and GLM alike.
- **Run-to-run variation is not small:** repeating A1 changed the bill by 6% (MiniMax) and 8% (GLM) in total, single-task bills by a factor of 0.57 to 1.76, and the pass/fail outcome of 3 of 15 (MiniMax) and 5 of 15 (GLM) tasks. The repeats of CA (bill 0.97 and 1.16, 2 flips on each model), PS (0.98 and 0.75, 3 flips on each) and A1M (1.06 and 1.13, 3 of 10 flips; single tasks up to 3 times) say the same. So **differences of about 10% in the bill and of 3 to 5 tasks in success between single runs are inside the noise**: the bills of A1, A1M, PS (without its looping task) and KS-30/60 (0.82 to 1.0 of A1's first run) are mostly not distinguishable from each other (the lowest, GLM KS-30 at 0.82, is about 25% under A1's repeat); K0, KS-120/250 and the code agent are.
- **Catalogue size matters as the cost equation says.** Declaring all tools stops paying against the constant fixed surface near **74 tools on MiniMax and 63 on GLM** (log-linear interpolation between measured sizes; oracle-complete catalogues, so real selection error would raise the K-N bills and lower these figures). P5 found a break-even between 10 and 30 tools on another route; not reconciled (different route, caching and tool sizes).
- **The benchmark's own selector is a serious rival to A1, and on one model a cheaper one.** It kept 94 to 100% of the needed APIs and its bill was 0.82 to 0.83 of A1's on MiniMax in both runs (A1's own repeat moves by 6%). On GLM it is about equal to A1 (0.89 to 0.99) on 14 tasks and far above it (1.36 to 1.82) because one task loops under PS in both runs: a repeatable failure mode, not noise. A1's advantage over predicting the subset up front is **not shown**; it may exist where a task's needs cannot be predicted from the instruction (not tested).
- **Memory seeds do not move the bill; they remove searches.** Sibling seeds (the high-recurrence end) cut searches by about two thirds on both models, but the bill was 0.96 and 1.02 (MiniMax), 0.97 and 1.10 (GLM) of A1's, i.e. no measurable change (my earlier "3 to 4%" came from the first runs alone and did not repeat). Cross-scenario seeds (the low-recurrence end), 94 to 96% wasted, cost nothing measurable either (1.00 and 0.94). The seeds are declared tool definitions that sit in the cached prefix, so a wrong seed is cheap and a right one saves a search, not a bill. This fits the memory ceiling analysis (14.9% of the bill at most) and says the memory lever is small on this route at both ends of the recurrence range, at pilot scale.
- **The code agent is the cheapest arm on both models and repeated on both:** 0.47 to 0.55 of A1 and 0.16 to 0.19 of K0 across its four runs. Its success counts (12 and 12 on MiniMax, 13 and 13 on GLM) are above A1's (8 and 9; 11 and 10) and K0's (8; 11) in every run. On MiniMax the lead (3 to 4 tasks) is larger than A1's own run-to-run flips (3 of 15); on GLM (2 to 3 tasks, against 5 A1 flips) it is within them, although it points the same way in both runs. **Consistent in direction on both models, large enough to stand out of the noise on one: suggestive, not shown.** It removes tool exposure altogether, so **tool exposure is one cost mechanism and not the only one**; this bears on how the thesis frames its contribution. 15 tasks, one benchmark; the ReAct format on other open-weight models was an undiagnosed risk (it worked here).
- **GLM's cached share is low for every small-prompt arm** (A1 0.57 to 0.67, KS 0.61 to 0.70, against 0.84 for K0): the route's cache behaviour for short prefixes with growing history is a candidate [S]; not diagnosed. It lowers the saving of every arm with a small prompt on this route.
- **Validity notes:** KS uses the reference solution to guarantee the required APIs are declared (an oracle diagnostic, not a deployable policy); A1M seeds come from the model's own earlier A1 runs, not gold; PS and CA are the benchmark's shipped methods run through the same harness (CA with the one compatibility fix); no arm was tuned; no test_normal outcome was read.

## 4. Next step (the decision boundary; for the human)
No further paid run is queued; the pilot matrix is closed. **Recommendation:** a main study of **A1, PS and CA** (the three live competitors) with K0 as the reference, on the 57 AppWorld dev tasks, both models, **two passes** so that run-to-run variation enters the interval. **Memory is dropped as a bill lever** (it saves searches, not dollars, at both ends of the recurrence range) and kept only as a cheap diagnostic of searches per task if the human wants it. **PS needs a decision on its looping task** (`6c2c621_1` loops under PS on GLM in both runs): report it as a PS failure mode, not remove it. Estimated from the per-task bills (about run averages) [S]: per task, MiniMax K0 $0.07, A1 $0.027, PS $0.022, CA $0.0135 and GLM K0 $0.15, A1 $0.05, PS $0.05 to 0.09, CA $0.023; one pass of A1, PS and CA over 57 tasks about **$13**, two passes about **$26**, K0 once about **$12** more: **about $38 in all.** Alternatives: (a) **A1 against CA only**, two passes, about $13; PS then stays a stated limitation; (b) **stop at the pilot** and write the thesis around the catalogue-size result, the competing-architectures table and the pilot-scale numbers (a conditional result, defensible, narrower); (c) a cheaper intermediate: the same three arms on 30 dev tasks, two passes, about $14 to 18 (K0 excluded).
**Decision for you:** the main-study arms, size and budget (and, if you agree, a new AUTH), and the framing question that the code agent raises: is the contribution "when does deferring tool definitions pay" (established here for large catalogues, with the break-even near 60 to 75 tools) or "which tool-access design minimises the bill" (which needs the main study)? The research record (INT-T-062) frames the second.
