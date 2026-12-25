# Can the model tell when a saved program fits? Results, 2026-12-24

> Corrected 2026-12-25: the cause of the two silent mistakes is more exact in `ANALYSIS-D-2026-12-25.md` section 1 (the program took the user's own later message about an older debt). Counts unchanged.

Rules: `PROTOCOL-FIT-2026-12-24.md` (committed before the first request). Tables: `fit-table.txt`, `fit-results.json`; answers and outcomes per task: `fit-dsflash.json`, `fit-glmflash.json`. 184 requests, none lost, all readable; 184 programs run offline.

## 1. The answers [F]
| | DeepSeek | GLM |
|---|---|---|
| said yes: right | 51 | 54 |
| said yes: **wrong without an error** | **2** | 0 |
| said yes: stopped with an error | 0 | 1 |
| said no: would have been wrong or stopped | 37 | 36 |
| said no: would have been right (missed chance) | 2 | 1 |

- Same wording: 17 of 17 right on both models. Programs of another kind: refused 10 of 10 and 14 of 14.
- All seven tasks of the earlier check (oldest / newest and the like) were refused by both models.
- Both silent mistakes come from one DeepSeek program (530b157: pay someone back the amount named in a phone conversation). The model judged the condition correctly, but the program searches the amount in free text by a pattern and then guesses. The outcome is a payment that is wrong. Reading the program did not reveal this to the model.

## 2. The rule [F]
On the tasks where the program was used: DeepSeek 51 solved against 53 with v1+A+B+C; GLM 54 against 52. **The rule asked for "at least as often" on both models, so D with the model's decision is not proposed for version 2.** One program decides this; it is one kind of task, not two independent failures.

## 3. The bill (estimate, no agent run) [F for the arithmetic, I for the use]
D in front of version 2, against version 2, all 92 tasks; two later tasks per kind.

| | DeepSeek | GLM |
|---|---|---|
| model decides, building not counted | 0.506 [0.335, 0.668] | 0.564 [0.414, 0.706] |
| model decides, building of all programs counted | 0.70 | 1.08 |
| same wording only, building not counted | 0.844 [0.723, 0.941] | 0.843 [0.729, 0.937] |
| same wording only, building of all programs counted | 1.04 | 1.36 |

With the model's decision the building pays back after about 0.8 (DeepSeek) and 2.3 (GLM) later tasks per kind. With the same wording only it does not pay back at two later tasks per kind. How often tasks return for real users is not known.

## 4. Conclusion [I]
D is promising and stays outside version 2: a silent mistake is an action nobody notices, and the gain depends on how often tasks return. What would be needed later: a check at building time on more than one example of the task, or a way for the program to stop instead of guessing.

Limits: development tasks; the later tasks are variants made by the benchmark; one request per task; the bill is computed, not measured in an agent run; the check of a program needs a test copy of the apps.
