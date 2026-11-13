# Main study protocol (AUTH-040, INT-T-066; written 2026-11-13 before any main-study request)

**Status:** a controlled comparison of three tool-access designs on AppWorld dev, following the pilot and its extension (`../pilot/PILOT-RESULTS.md`, `../pilot/EXTENSION-RESULTS.md`). It estimates costs and success counts; it is not a validation of any policy and makes no accuracy-equivalence claim (INT-T-022). Nothing in the pilot was tuned on test_normal and nothing here reads test_normal.

## Arms (as in the pilot harness, `tools/v5_pilot.py`, unchanged for these arms)
- **A1**: the fixed surface (15 core tools + `tools__search` + `tools__call`, BM25 top 3 returned as text), as shipped in the pilot; no surface note.
- **PS**: AppWorld's own API predictor (shipped prompt, its 3 train demo tasks, at most 20 APIs, `supervisor.complete_task` always added), one billed call per task, then the agent with only the predicted APIs declared.
- **CA**: AppWorld's ReAct code agent, no tool block, with the one compatibility fix recorded in `../pilot/EXTENSION-PROTOCOL.md` ("CA amendment").
- **K0 is not run.** It stays the pilot's 15-task reference (limitation).
Same models and settings as the pilot: GLM-5.3 (`z-ai/glm-5.3`, reasoning effort medium) and MiniMax-M3 (`minimax/minimax-m3`, reasoning enabled), OpenRouter pinned to GMICloud, fallbacks off, temperature 0, seed 100, step cap 50, AppWorld prompts as shipped, per-task stop $0.75, `max_tokens` 16384.

## Tasks, passes, schedule
- **Tasks:** all 57 AppWorld dev tasks (19 scenarios of 3), `MAIN-TASKS.json` (scenario order from a seeded shuffle, seed 20261113, fixed before any request). The pilot's 15 tasks are inside; **every cell is a fresh run** and the pilot and extension runs are not pooled with the main study.
- **Passes:** two full passes (same tasks, same settings, fresh runs), to put run-to-run variation (measured in the pilot: bills within about 25% in total, single tasks up to 3 times, 2 to 5 of 15 outcomes flipping) into every interval.
- **Schedule (interleaved against provider drift):** the 19 scenarios are cut into three chunks (7, 6 and 6 scenarios: 21, 18 and 18 tasks). Per pass, per chunk, per model, one process per arm. Arm order is a Latin square over chunks: pass 1 chunk 0: A1, PS, CA; chunk 1: PS, CA, A1; chunk 2: CA, A1, PS; pass 2 reversed: chunk 0: CA, PS, A1; chunk 1: A1, CA, PS; chunk 2: PS, A1, CA. Order of runs: pass 1 (chunk 0 MiniMax, chunk 0 GLM, chunk 1 MiniMax, ...), then pass 2. Tags `m<pass>-<mm|glm>-<a1|ps|ca>-c<chunk>`; a rerun after a provider-side error is `<tag>-r2`.

## Measures (all from the strict ledger and the run records)
Per task: bill under DPR-0006 (fresh, cached, cache-write, output at the model's price), billed `usage.cost`, requests, steps, tool calls, success from `evaluation.json` (never from the "completed" label), capped tasks (`task_cap`, `step_cap`), cache shares, predictor spend (PS), searches and friction (A1), needed APIs shown or named (recall).

## Analysis plan (fixed now)
- **Primary, per model, per pass and pooled over the two passes:** the bill ratio of totals **PS / A1** and **CA / A1** over the 57 tasks, with a bootstrap over **scenarios** (19 clusters; 2,000 resamples, `tools/bill_analysis`). Never pooled across models.
- **Secondary:** success counts per arm and pass; paired outcomes against A1; tasks that flip between passes; cost per passed task (bill / successes) with the same bootstrap; requests per task; the break-even of the cache-read price (repricing sweep r in {0.025, 0.05, 0.1, 0.2, 0.5, 1.0}) and the cold-first-request bound.
- **Sensitivities:** excluding capped tasks (reported together with them, never instead); the 42 tasks that are not in the pilot (the pilot informed the arms' definitions, so these are the fresh evidence); each pass alone.
- **Reading rules (INT-T-022):** estimates with intervals, no thresholds, no "equivalent" claims; a difference smaller than the pass-to-pass spread of the same arm is reported as not distinguishable; looping tasks are reported as failure modes of the arm.

## Validity, invalid runs, reruns
A run is invalid and reported as such (not analysed) if the declared tool count breaks the arm's rule (A1: 17; PS: 1 to 20; CA: 0), the provider is not GMICloud, or billing does not reconcile. Provider-side errors (`finish_reason: "error"` with cost 0 or no usage) are infrastructure: the unfinished tasks of that run are rerun once (`-r2`, the interrupted task included, the original kept and excluded). Tasks cut by a harness stop or an agent crash are dropped with their rows and rerun in that rerun. A second stop in the same run ends the plan (reported).

## Spend and funds (AUTH-040, the lead's limits)
New spend at most **$30.00** by the ledger from the ledger's $17.4034 (cumulative cap 47.40); estimated $23 to 27 [S] (per task: MiniMax A1 $0.027, PS $0.022, CA $0.0135; GLM A1 $0.05, PS $0.07, CA $0.023, each pass 57 tasks, plus 15% contingency). **A run starts only when the account balance and the API key's limit headroom each cover that run's estimate (tasks x per-task estimate x 1.3) plus $1.00;** otherwise the plan waits (polling, no model request) for up to 72 hours, then stops cleanly. The lead does not add funds, raise the key limit or purchase anything. At the time of writing the balance was $2.35 and the key's headroom $12.35: **the study needs about $27 more credit and a key limit raised to about $100.**

## Limitations stated in advance
One benchmark (AppWorld dev, 57 tasks), two open-weight models on one route and one provider; K0 only on the pilot's 15 tasks; PS and CA are the benchmark's shipped methods and PS's 20-API cap and the predictor's demos are as shipped; GLM's cache behaviour on this route is not diagnosed; a code agent removes tool exposure altogether, so a result for CA is a result about a different cost mechanism, not about deferral; no test_normal, no real users, no per-user memory (memory was found not to move the bill at pilot scale and is not in this study).

## Amendment (2026-11-13, after the first three cells, no analysis choice changed): revised cost estimate and funds status
- **First three cells ran** (MiniMax, pass 1, chunk 0, 21 tasks each): A1 $0.476, PS $0.419, CA $0.553, all 20 of 21 passed (these fresh tasks are easier than the pilot's 15). CA cost about twice my per-task estimate ($0.026 against $0.0135); A1 and PS were close to theirs. The per-task estimates in the funds gate stay as written (they only decide when a run may start); the expected total is revised to about **$26 to 27** [S] (MiniMax about $7.8, GLM about $19, the GLM CA per-task cost being the main unknown), of which about $1.45 is spent.
- **Funds:** the account holds $0.90 and the key's headroom is $10.91. The plan is waiting for funds (the gate for the next run, GLM A1 on chunk 0, is $2.37). **To finish the study: add about $27 of credit and raise the API key's limit to about $100** (key usage about $69). The plan starts runs as soon as both cover the next run's estimate plus $1.00 and polls for up to 72 hours from 2026-11-13 02:16 UTC.
- No decision rule, arm, task, schedule or analysis step was changed by looking at these cells. The pilot's CA result (cheapest) did not repeat on chunk 0: that is a result to report, not a reason to change the plan.

