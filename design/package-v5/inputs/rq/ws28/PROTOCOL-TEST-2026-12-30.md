# The real Executor on the 168 tasks of the second test
AUTH-123 (INT-T-260). Written on 30 December before the first request of this part. Tasks, bill, the three measures, intervals and rules during the test are those of the second test (`../ws25/PROTOCOL-2026-12-28.md`). Setup and fairness rules: `SETUP-2026-12-29.md`.

## What runs
**Executor 1.6.13**, the released program, unchanged (sha256 of the program begins 2195e562), its reports off, over MCP, with the worked examples that suited it best on practice tasks (`RESULTS-LESSONS-2026-12-30.md`). Exactly the agent of the 90 practice runs; the loader differs only in the guard that names the allowed tasks. 168 tasks x 3 models = **504 runs**, one per task. The texts of the 469 tools are the same files in the practice and the test world (compared by hash).

At most eight runs at a time (3 DeepSeek, 2 GLM, 3 gpt-oss), nine copies of Executor.

## Comparisons, each model apart
1. **v5 + programs against Executor** (first question);
2. **v5 against Executor**;
3. Executor against strong search; 4. against normal search; 5. against the code-only agent.

**Also named before the runs this time:** comparison 1 on the first task of each kind apart from the later ones. On practice tasks our advantage showed on later tasks only. All are in addition to the earlier comparisons and not corrected for their number.

## What the outcomes mean, decided now
| Outcome, per model | Then the thesis says |
|---|---|
| our agent's bill interval wholly below Executor's, no clear loss of solved tasks | cheaper than a released product of this kind on these tasks |
| interval includes zero | no difference shown; never "equal" |
| Executor's bill wholly below ours, or clearly more solved | **Executor is better here; said in the first sentence**, and no text calls our agent the cheapest |
| advantage on later tasks of a kind only | the advantage is owed to reuse of an earlier similar task; said beside the number |

Reported whatever it shows. If v5 and v5 + programs differ against Executor, both are reported; the choice of the main policy is the human's.

## Predictions
| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| Executor solved of 168 | 150 to 163 | 138 to 157 | 70 to 115 |
| v5 + programs against Executor, bill | -30 to +10% | -40 to +15% | -40 to -5% |
| v5 against Executor, bill | -10 to +35% | -20 to +80% | -45 to -5% |
| Executor against strong search, bill | -55 to -20% | -65 to -20% | -40 to +15% |

First tasks of a kind, v5 + programs against Executor: no difference shown on any model.
Reasons: the practice result (+18, +21, +33% for Executor), pulled towards zero because on the second test the code-only agent was as dear as v5 + programs, while it was much cheaper on practice tasks.

## Rules
- Nothing is read before all 504 runs are finished; counts of finished runs and faults only. No test task is looked at.
- Runs cut off by the network or stopped are started again from the beginning. **A run in which the model was never asked is no result;** the analysis refuses it. If a fault of our connection is found, everything it touched runs again and this is written down.
- Executor's own errors, time limits and refusals count as its results.
- Nothing is changed after the first request.

## Weak points, known now
- Not side by side: the other agents ran on 28 and 29 December.
- Our agents were developed on practice tasks and have a history of them; Executor has none. That is part of our method, but it is said beside the figures.
- Executor's search is by keywords only, as released.
- The examples were chosen for Executor on nine practice tasks; our agents were tuned far longer.

## Correction before the first request, 30 December
The first start (10:04) refused itself: the loader lacked the second test's lock (its own task list, only its two frozen task files), which the loaders of the other agents have. The same lines were added. No task had been opened and no request sent. Agent, tasks, predictions and reading are unchanged; the plan was frozen again.

## Faster pace, 30 December, 10:15, no result read
The second start (10:07) hung when the VPN was renewed (10:12). It is set aside unread (10 finished tasks; `runs-ws28-test-slow-start`), and all 504 runs start again from zero. At the human's request the pace is raised: each run waits 2 s between its own requests instead of 8 s, and the allowed requests per minute go up, still 30% below the limits the server reports (180, 60, 60 per minute). The pause was the lead's own; it is no part of any agent. The bill is counted from tokens with nothing carried over, so the pace does not enter it. Everything else is unchanged.

## Prior art
As in `PROTOCOL-PRACTICE-2026-12-29.md`: no independent test of Executor and none on AppWorld was found (two web searches, not a full search).

## Comparable runs
`compare_check.py` for the pairs before any figure is read; bill with nothing carried over; different days are named.
