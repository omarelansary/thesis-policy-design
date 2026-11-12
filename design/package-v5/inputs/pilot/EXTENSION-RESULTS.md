# Pilot extension results (AUTH-039, INT-T-063 and INT-T-064; 2026-11-11 and 2026-11-12)

**What this is:** the arms of `COMPETING-ARCHITECTURES.md` that fit the funds, run at pilot scale on the same 15 AppWorld dev tasks, the same two models and settings and the same harness controls as the pilot (`PILOT-RESULTS.md`). Protocol and amendments, all written before the runs they govern: `EXTENSION-PROTOCOL.md`. Numbers: `ext-results.json` (`tools/ext_analyze.py`, tables by `tools/ext_tables.py`). One run per cell except the repeats below; **no interval below is reliable** (2 to 5 scenario clusters; the code flags them); no accuracy-equivalence claim. Task text stays local.

## 1. What ran, what did not [O]
- **Ran:** the three missing GLM K0 tasks (the pilot is 15 pairs per model); KS-N (catalogue of N declared tools: 15 core + the task's required APIs + random distractors) at N = 30, 60, 120, 250 on **MiniMax** and N = 30, 60, 120 on **GLM**; PS (AppWorld's own API predictor, at most 20 APIs, then the agent with only those declared) on both models; A1M (A1 plus seed tools from the same model's earlier sibling tasks) on both models, 10 sibling tasks each; CA (AppWorld's ReAct code agent, **no tool block at all**) on both models; **repeats** of A1 and CA on both models.
- **Not run:** KS-250 on GLM (dropped on purpose: bracketed by KS-120 and K0, about $2.4, and it would have taken new spend past AUTH-039's $12.00 limit; recorded before the next run). Nothing else is outstanding.
- **Spend under AUTH-039:** about $10.18 new by the ledger (limit $12.00). The first plan was stopped by the API key's own $60 limit (clean stop; the human raised it to $80 and the rest ran). The account holds about $5.4 at the end.
- **Incidents, none hidden:** three provider-side errors in the extension (`finish_reason: "error"`, cost 0; GLM K0 rerun, MiniMax KS-250, GLM KS-60; each unfinished task rerun once; plus one empty response in the pilot) and the stop on the key limit; one 429 absorbed by AppWorld's retry; a crash in the shipped code agent when the provider returns `reasoning_content: null` (compatibility fix recorded in the protocol; the two crashed tasks, $0.011, dropped and all 14 rerun).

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

Run-to-run variation (the repeat against the first run, same tasks):

| Arm | Success first / repeat | Tasks that flipped | Bill ratio repeat / first | Per-task bill ratio range |
|---|---|---|---|---|
| A1 | 8 / 9 | 3 of 15 | 1.06 | 0.57 to 1.76 |
| CA | 12 / 12 | 2 of 15 | 0.97 | 0.77 to 1.49 |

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

Run-to-run variation (the repeat against the first run, same tasks):

| Arm | Success first / repeat | Tasks that flipped | Bill ratio repeat / first | Per-task bill ratio range |
|---|---|---|---|---|
| A1 | 11 / 10 | 5 of 15 | 1.08 | 0.71 to 1.66 |
| CA | 13 / 13 | 2 of 15 | 1.16 | 0.69 to 1.52 |

KS sweep, bill of KS-N over A1's: 30 tools 0.82, 60 tools 0.96, 120 tools 1.58, 469 tools 2.98; interpolated crossing of 1: 62.6 tools.
<!--/TABLES-->

**PS:** one GLM task (`6c2c621_1`) looped (152 tool calls, 44 requests, $0.70, the per-task stop) although all 3 needed APIs were declared; without it PS/A1 is **0.99** (PS/K0 0.33); with it 1.82 (interval 0.92 to 2.81). **Selector recall** (needed APIs inside the predicted set): 62 of 63 on both models (one task missing one API each); mean predicted-set size 11.7 (MiniMax) and 9.8 (GLM); the predictor call itself cost $0.028 and $0.030 over 15 tasks.
**A1M:** searches per task 1.2 against A1's 4.4 on the same tasks (MiniMax) and 0.9 against 2.9 (GLM); the bill 0.96 and 0.97 of A1's. Seeds: 66 on MiniMax, of which 44 were called and 36 were needed (36 of the 42 needed APIs of those tasks were seeded; 41 of 42 were seeded or shown by search); GLM 40 seeds, 32 called, 30 needed (30 of 42 seeded; 39 of 42 seeded or shown).
**CA:** first request about 3,300 prompt tokens (K0's 73,000 to 76,000), largest 25,000; 50 of 63 needed APIs named in the code on MiniMax, 53 on GLM; the per-task stop never fired. Success counted from the evaluator only (the "completed" label is a text proxy).

## 3. What this supports and does not [I]
- **K0 is the outlier.** Every alternative costs 0.16 to 0.69 of K0 on MiniMax and GLM alike.
- **Run-to-run variation is not small** (new): repeating A1 changed the bill by 6% (MiniMax) and 8% (GLM) in total, single-task bills by a factor of 0.57 to 1.76, and the pass/fail outcome of 3 of 15 (MiniMax) and 5 of 15 (GLM) tasks. The CA repeats: bill 0.97 (MiniMax) and 1.16 (GLM), 2 of 15 tasks flipped on each model. So **differences of about 10% in the bill and of 3 to 5 tasks in success between single runs are inside the noise**: the bills of A1, A1M, PS (without its looping task) and KS-30/60 (0.82 to 1.0 of A1's first run) are mostly not distinguishable from each other (the lowest, GLM KS-30 at 0.82, is about 25% under A1's repeat); K0, KS-120/250 and the code agent are.
- **Catalogue size matters as the cost equation says.** Declaring all tools stops paying against the constant fixed surface near **74 tools on MiniMax and 63 on GLM** (log-linear interpolation between measured sizes; oracle-complete catalogues, so real selection error would raise the K-N bills and lower these figures). P5 found a break-even between 10 and 30 tools on another route; not reconciled (different route, caching and tool sizes).
- **The benchmark's own selector is a serious rival to A1.** It kept 98% of needed APIs and cost about the same as A1. A1's advantage over predicting the subset up front is **not shown**; it may exist where a task's needs cannot be predicted from the instruction (not tested).
- **Sibling memory saves searches, not dollars.** Searches fell by about two thirds, the bill by 3 to 4% (10 pairs; inside the noise), consistent with the memory ceiling analysis (14.9% of the bill at most). This is the high-recurrence end (siblings of one scenario, memory built from the same model's own earlier runs); the cross-scenario end (recurrence 0.20) was not tested and would be smaller.
- **The code agent is the cheapest arm on both models and repeated on both:** 0.47 to 0.55 of A1 and 0.16 to 0.19 of K0 across its four runs. Its success counts (12 and 12 on MiniMax, 13 and 13 on GLM) are above A1's (8 and 9; 11 and 10) and K0's (8; 11) in every run. On MiniMax the lead (3 to 4 tasks) is larger than A1's own run-to-run flips (3 of 15); on GLM (2 to 3 tasks, against 5 A1 flips) it is within them, although it points the same way in both runs. **Consistent in direction on both models, large enough to stand out of the noise on one: suggestive, not shown.** It removes tool exposure altogether, so **tool exposure is one cost mechanism and not the only one**; this bears on how the thesis frames its contribution. 15 tasks, one benchmark; the ReAct format on other open-weight models was an undiagnosed risk (it worked here).
- **GLM's cached share is low for every small-prompt arm** (A1 0.57 to 0.67, KS 0.61 to 0.70, against 0.84 for K0): the route's cache behaviour for short prefixes with growing history is a candidate [S]; not diagnosed. It lowers the saving of every arm with a small prompt on this route.
- **Validity notes:** KS uses the reference solution to guarantee the required APIs are declared (an oracle diagnostic, not a deployable policy); A1M seeds come from the model's own earlier A1 runs, not gold; PS and CA are the benchmark's shipped methods run through the same harness (CA with the one compatibility fix); no arm was tuned; no test_normal outcome was read.

## 4. Next step (the decision boundary; for the human)
No further paid run is queued; the pilot matrix is closed. **Recommendation:** a main study of **A1, PS and CA** (the three live competitors) with K0 as the reference, on the 57 AppWorld dev tasks, both models, **two passes** so that run-to-run variation enters the interval, plus A1 and CA with sibling memory on the sibling-recurrence subset. Estimated from the per-task bills above (about two-run averages) [S]: per task, MiniMax K0 $0.07, A1 $0.027, PS $0.022, CA $0.0135 and GLM K0 $0.15, A1 $0.05, PS $0.05 to 0.09, CA $0.023; one pass of A1, PS and CA over 57 tasks about **$13**, two passes about **$26**, K0 once about **$12** more, the memory variants about **$5**: **about $35 to 45 in all.** Alternatives: (a) **A1 against CA only**, two passes, about $13; PS then stays a stated limitation; (b) **stop at the pilot** and write the thesis around the catalogue-size result, the competing-architectures table and the pilot-scale numbers (a conditional result, defensible, narrower); (c) a cheaper intermediate: the same three arms on 30 dev tasks, two passes, about $14 to 18.
**Decision for you:** the main-study arms, size and budget (and, if you agree, a new AUTH), and the framing question that the code agent raises: is the contribution "when does deferring tool definitions pay" (established here for large catalogues, with the break-even near 60 to 75 tools) or "which tool-access design minimises the bill" (which needs the main study)? The research record (INT-T-062) frames the second.
