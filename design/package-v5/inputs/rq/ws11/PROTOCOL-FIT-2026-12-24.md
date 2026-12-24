# Can the model tell when a saved program fits? (module D, WS11), rules written before any request (2026-12-24)

Authority: the human's yes of 2026-12-24 to correcting C and to "one small test of saved programs on DeepSeek and GLM" (INT-T-190); AUTH-093 as extended. Free university route, train and dev tasks, no held-out task, no agent run.

**Question.** Given a new task and the most similar saved program, does the model say correctly whether the program fits, and does it fill in the right values?

## Setup
- Tasks: the 92 later tasks of the bill test, on DeepSeek and GLM. Programs: the kept ones of the same model (41 and 39), each built from the first session of its kind.
- For each task the most similar saved program is taken by the wording of the task (word overlap as in WS8, `Sim`), without knowing the kind. So a task whose own kind has no program gets a program of another kind; "does not fit" is right there.
- One request per task (184 in all): the new task, the task the program was written for, what it does, its arguments, the values used then, and the program text. The model answers: fits yes or no, one sentence why, and the best values, also when it says no.
- Every program is then run with those values in a fresh copy of the new task, also when the model said no, and the benchmark judges the result. The model does not see this.
- No second try and no change of the wording of the request after the first answer has been read. Requests lost to the connection are repeated and counted.

## What is reported
1. The four cells: said yes / no against right / wrong, for tasks with the same wording and with other wording; separately programs that stopped with an error.
2. **Silent mistakes**: said yes, ran without an error, wrong.
3. Missed chances: said no, would have been right.
4. Estimated bill and solved tasks when D is put in front of version 2: the request, plus nothing more if the program is used, plus the measured bill of v1+A+B+C otherwise or after an error. This is an estimate, not a measured agent run. Building cost is shown separately.

## Reading rule
D is proposed for version 2 only if, on **both** models, the tasks for which the model said yes and the program ran without an error are solved at least as often as v1+A+B+C solved the same tasks in the bill test. Otherwise D is proposed for tasks with the same wording only, or not at all. Counts and intervals are shown either way; no margin is used and "no difference seen" is not written as "no difference".
