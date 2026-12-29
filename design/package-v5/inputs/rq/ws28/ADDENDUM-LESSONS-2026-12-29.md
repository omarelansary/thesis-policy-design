# Which form of the worked examples Executor gets (addendum to the practice protocol, AUTH-122)
Written 29 December, 23:15, before the first run of the two other forms. Known at this time: the fault check with the translated examples, finished on DeepSeek (9 tasks) and 6 of 9 tasks on gpt-oss.

**Why.** No fault of the connection was found. But gpt-oss called tools under invented names (over 100 answers "tool not found" in 6 tasks) and hardly searched. The lead's translated examples show calls without a search before them. They may teach guessing, and that would be our doing, not Executor's.

| Form | What the model reads before the task |
|---|---|
| translated | the three examples as programs, no search (done) |
| none | no examples; Executor's own texts only |
| with search | each example begins with a program that finds its tools by Executor's own search; answers are Executor's real ones, stored in `lookups.json` |

Same 9 development tasks, same models, one run each: 2 x 9 x 3 = 54 runs. Everything else is unchanged.

**Rule, fixed now.** Executor gets the form with the most solved tasks over all 27 runs (three models together); with equal numbers, the one with the lowest average bill over the three models' ratios to "translated". One form for all models. This tunes the competitor in its own favour, on nine practice tasks, once; our agents are not touched. The nine tasks are not part of the 30.

**Also for the text:** normal search and strong search read the examples in AppWorld's own form, which also show no search. They are not changed: they were tested so, as AppWorld gives them.
Prediction: "with search" solves most; gain mainly on gpt-oss.
