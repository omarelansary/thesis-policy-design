# Pilot extension results (AUTH-039, INT-T-063 and INT-T-064; 2026-11-11 and 2026-11-12)

**What this is:** the arms of `COMPETING-ARCHITECTURES.md` that fit the funds, run at pilot scale on the same 15 AppWorld dev tasks, the same two models and settings and the same harness controls as the pilot (`PILOT-RESULTS.md`). Protocol and amendments, all written before the runs they govern: `EXTENSION-PROTOCOL.md`. Numbers: `ext-results.json` (`tools/ext_analyze.py`). One run per cell; **no interval below is reliable** (2 to 5 scenario clusters; the code flags them); no accuracy-equivalence claim; run-to-run variation is **unmeasured** (the repeats were not run). Task text stays local.

## 1. What ran, what did not [O]
- **Ran:** the three missing GLM K0 tasks (the pilot is now 15 pairs per model); KS-N (catalogue of N declared tools: 15 core + the task's required APIs + random distractors) at N = 30, 60, 120, 250 on **MiniMax**; PS (AppWorld's own API predictor, at most 20 APIs, then the agent with only those declared) on both models; A1M (A1 plus seed tools from the same model's earlier sibling tasks) on both models, 10 sibling tasks each; CA (AppWorld's ReAct code agent, **no tool block at all**) on **MiniMax**.
- **Not run:** KS-N on GLM; A1 repeats; CA on GLM. **Why:** the API key's own limit is $60 and had $0.11 left; the account itself still holds about $10.11. Nothing in the table below for these cells is estimated.
- **Spend under AUTH-039:** about $4.67 new by the ledger (of the $12.00 limit); the whole pilot plus extension $9.57 by the ledger, $9.31 by the provider's own usage figure.
- **Incidents, none hidden:** two provider-side errors (`finish_reason: "error"`, cost 0; one in the GLM K0 rerun, one in MiniMax KS-250), each rerun once; one 429 absorbed by AppWorld's retry; a crash in the shipped code agent when the provider returns `reasoning_content: null` (compatibility fix recorded in the protocol; the two crashed tasks, $0.011, dropped and all 14 rerun); the key-limit stops (clean, before a task).

## 2. Results [O]

**MiniMax-M3** (bill ratio = arm bill / baseline bill, ratio of totals on the same tasks; scenario-bootstrap interval in brackets, flagged unreliable throughout: 2 to 5 clusters)

| Arm | Tasks | Bill | Ratio to K0 | Ratio to A1 | Success | Requests per task | Cached share |
|---|---|---|---|---|---|---|---|
| K0, all 469 declared (pilot) | 15 | $1.064 | 1 | 2.70 | 8 / 15 | 10.7 | 0.90 |
| A1, fixed surface (pilot) | 15 | $0.394 | 0.37 | 1 | 8 / 15 | 13.6 | 0.88 |
| KS-30 (oracle-complete, 30 declared) | 15 | $0.375 | 0.35 (0.27 to 0.43) | 0.95 (0.81 to 1.18) | 11 / 15 | 10.7 | 0.86 |
| KS-60 | 15 | $0.352 | 0.33 (0.26 to 0.41) | 0.89 (0.82 to 0.96) | 10 / 15 | 9.7 | 0.86 |
| KS-120 | 15 | $0.495 | 0.47 (0.37 to 0.57) | 1.26 (1.20 to 1.33) | 10 / 15 | 10.7 | 0.88 |
| KS-250 | 15 | $0.729 | 0.69 (0.59 to 0.79) | 1.85 (1.58 to 2.29) | 11 / 15 | 10.6 | 0.89 |
| PS, benchmark predicted subset | 15 | $0.328 | 0.31 (0.24 to 0.38) | 0.83 (0.77 to 0.89) | 10 / 15 | 11.5 | 0.86 |
| A1M, A1 + sibling memory seeds (10 sibling tasks) | 10 | $0.250 | 0.37 (0.28 to 0.46) | 0.96 (0.91 to 1.02) | 6 / 10 | 11.6 | 0.88 |
| CA, benchmark ReAct code agent, no tools | 15 | $0.205 | 0.19 (0.15 to 0.24) | 0.52 (0.37 to 0.77) | 12 / 15 | 14.4 | 0.91 |

**GLM-5.3** (bill ratio = arm bill / baseline bill, ratio of totals on the same tasks; scenario-bootstrap interval in brackets, flagged unreliable throughout: 2 to 5 clusters)

| Arm | Tasks | Bill | Ratio to K0 | Ratio to A1 | Success | Requests per task | Cached share |
|---|---|---|---|---|---|---|---|
| K0, all 469 declared (pilot) | 15 | $2.199 | 1 | 2.98 | 11 / 15 | 8.1 | 0.84 |
| A1, fixed surface (pilot) | 15 | $0.738 | 0.34 | 1 | 11 / 15 | 12.3 | 0.67 |
| PS, benchmark predicted subset | 15 | $1.344 | 0.61 (0.24 to 1.07) | 1.82 (0.92 to 2.81) | 12 / 15 | 12.7 | 0.80 |
| A1M, A1 + sibling memory seeds (10 sibling tasks) | 10 | $0.492 | 0.35 (0.28 to 0.41) | 0.97 (0.85 to 1.15) | 7 / 10 | 9.6 | 0.66 |

**KS sweep, MiniMax (bill of KS-N over A1's):** 30 tools 0.95, 60 tools 0.89, 120 tools 1.26, 250 tools 1.85, all 469 tools 2.70. By linear interpolation in log N the ratio crosses 1 at **about 74 tools** (descriptive; between 60 and 120 measured; no GLM sweep).
**PS, GLM:** one task (`6c2c621_1`) looped (152 tool calls, 44 requests, $0.70, the per-task stop) although all 3 needed APIs were declared; without it PS/A1 is **0.99** (and PS/K0 0.33). With it 1.82 (interval 0.92 to 2.81). **Selector recall** (needed APIs inside the predicted set): 62 of 63 on both models (one task missing one API each); mean predicted-set size 11.7 (MiniMax) and 9.8 (GLM); the predictor call itself cost $0.028 and $0.030 over 15 tasks.
**A1M:** searches per task 1.2 against A1's 4.4 on the same tasks (MiniMax) and 0.9 against 2.9 (GLM); the bill 0.96 and 0.97 of A1's. Seeds: 66 on MiniMax, of which 44 were called and 36 were needed (36 of the 42 needed APIs of those tasks were seeded; 41 of 42 were seeded or shown by search); GLM 40 seeds, 32 called, 30 needed (30 of 42 seeded; 39 of 42 seeded or shown).
**CA, MiniMax:** 14.4 requests per task, first request 3,300 prompt tokens (K0's 73,000 to 76,000), largest 25,000; 50 of 63 needed APIs named in the code; cached share 0.91. Success counted from the evaluator only (the "completed" label is a text proxy). The per-task stop never fired.

## 3. What this supports and does not [I]
- **K0 is the outlier.** Every alternative costs 0.19 to 0.69 of K0 on MiniMax. Among the alternatives that still declare tools (A1, PS, A1M, KS-30/60), the bills sit within about 5 to 17% of each other (0.83 to 1.0 of A1's): at this scale the difference between them is small compared with the single-run noise that was not measured.
- **Catalogue size matters in the way the equation says.** Declaring all tools stops paying against the constant fixed surface somewhere around 74 tools on MiniMax (oracle-complete catalogues; real selection error would raise the K-N bills). P5 found the break-even between 10 and 30 tools on another route; the two are not reconciled (different route, caching and tool sizes).
- **The benchmark's own selector is a serious rival to A1.** It kept 98% of needed APIs and cost about the same as A1 (0.83 on MiniMax; 0.99 on GLM without one looping task). A1's advantage over predicting the subset up front is **not shown** here; it may exist where a task's needs cannot be predicted from the instruction (not tested).
- **Sibling memory saves searches, not dollars.** Searches fell by about two thirds, the bill by 3 to 4% (10 pairs), consistent with the memory ceiling analysis (14.9% of the bill at most). This is the high-recurrence end (siblings of one scenario, the memory built from the same model's own earlier runs); the cross-scenario end (recurrence 0.20) was not tested and would be smaller.
- **The code agent is the cheapest arm and, on one run, the most successful (12 of 15; the others 8 to 11 of 15, A1M 6 of 10).** It removes tool exposure altogether, so **tool exposure is one cost mechanism and not the only one**: this matters for how the thesis frames its contribution. The success difference is one run of 15 tasks on one model; it may be noise, and the code agent has **not** been run on GLM (open-weight behaviour of the ReAct format was an undiagnosed risk; one study's collapse is undiagnosed).
- **Success counts across arms** (8 to 12 of 15 on MiniMax; 11 to 12 of 15 on GLM) cannot be ranked: no repeats, no intervals, no equivalence claim.
- **Validity notes:** KS uses the reference solution to guarantee the required APIs are declared (an oracle diagnostic, not a deployable policy); A1M seeds come from the model's own earlier A1 runs, not gold; PS and CA are the benchmark's shipped methods run through the same harness (CA with the one compatibility fix); PS and CA were not tuned; no test_normal outcome was read.

## 4. Next step (the decision boundary; for the human)
1. **Raise the API key's limit** ($60 now, $0.11 headroom; the account holds about $10.11, so no purchase is needed). A waiter is polling the key's limit and will start `ext_plan2.sh` by itself if the limit is raised to at least $2.00 of headroom (it stops at $16.00 cumulative on the ledger, the AUTH-039 ceiling; expected cost about $5 to 7): A1 and CA repeats on MiniMax, CA on GLM, A1 repeat on GLM, the GLM sweep. These close the pilot matrix and measure run-to-run variation, **which every comparison above needs**. Equivalent manual command: `design/package-v5/tools/run_scripts/ext_plan2.sh <progress file>`.
2. **Then the main-study decision (needs your authority; not started):** the evidence points to a controlled comparison of **K0 (reference), A1, PS and CA** (and A1M/CA with memory at sibling recurrence), with repeats, on the 57 dev tasks, both models. Estimated cost from the per-task bills above: about $25 to 30 for one pass of four arms on both models, GLM being about three quarters of it [S]; dropping K0 (the pilot already shows its cost) saves about $10 [S]. Alternatives: (a) stop at the pilot and write the thesis around the pilot, the sweep and the competing-architectures table (a narrower, defensible result; a conditional or negative result is still a thesis); (b) run CA and A1 only (cheapest, about $5 to 8 [S]) and treat PS as a limitation.
3. **A thesis-framing question the data raises, for the human and not the supervisor:** with a code agent as the cheapest arm, is the contribution "when does deferring tool definitions pay" (a cost-mechanism result, established here for large catalogues) or "which tool-access design minimises the bill" (which needs the code agent and the repeats before any claim)? The research record (INT-T-062) frames the second; the evidence so far supports a conditional answer to the first.
