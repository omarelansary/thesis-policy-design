# WS15 (draft): version 3 alone on the first third of the held-out tasks (INT-T-207, INT-T-208)

By the lead, 2026-12-25, written before gpt-oss of WS14 was finished and before any run of version 2 or later on a held-out task. **Not started. Starts only after the human has seen the WS14 results and said yes.** If WS14 leads to version 2 or to a fix, that version takes version 3's place here and this file is amended before the start.

## Question
Does version 3 save on tasks it was not built on, and does it fail much more often there? This decides whether it is a candidate to lock, not how large its effect is.

## Prior art
No new idea is recommended, so no new search was made. The policy, the bill and the metric are those of WS14 (`ws14/PROTOCOL-2026-12-25.md`, `OTHER-FIELDS-2026-12-25.md`). Looking at held-out data in stages uses it up: a part that led to a change counts as practice from then on.

## Design
- **Tasks:** 139 held-out kinds with three tasks each, cut into parts of 47, 46 and 46 kinds by a hash of the kind's id (`tools/rq/ws15_split.py`). Here: part 1, 141 tasks. Parts 2 and 3 stay untouched by version 2 and later.
- **Run now:** version 3 (`m3_rabk`), one run per task, DeepSeek, GLM and gpt-oss: 423 task runs.
- **Compared with:** the stored runs of the default agent and v0 of 13 to 18 December on the same tasks.
- **Memory:** the tools that worked in the stored v0 session of the kind's first task, if that session ended by its own completion; no grade is used (`tools/rq/ws15_memory.py`; the rule reproduces all 252 practice entries). Later tasks with memory: DeepSeek 90 of 94, GLM 94, gpt-oss 84.
- **Locks in our own harness that need the human's yes:** version 2's loader refuses held-out tasks, and the harness refuses a memory file there. Nothing was unlocked.

## Limits known beforehand
- **Different days.** A change of the server or a model looks like an effect of version 3. GLM's default agent is known to change between days, so for GLM the comparison with v0 leads.
- **Seen before by us:** v0's and the default agent's results on these tasks were analysed in December. They are new to version 3, not to the lead.
- 141 tasks: small differences in solved tasks cannot be seen.

## What is reported
As in WS14: for each model apart, first tasks and later tasks apart, bill and solved tasks side by side, 95% intervals from resampling whole kinds, the net benefit curve, refusals, every task that v0 or the default agent solved and version 3 did not.

## Rules for reading
1. Version 3 stays a candidate if its bill is below v0's on all three models and reading the lost tasks shows no cause in one of its modules. Otherwise the cause is reported and the human decides on a fix.
2. No claim of equal accuracy from an interval that contains zero.
3. The result is a check across days, not the thesis' final number. That comes from all versions side by side on untouched parts, once a version is locked.
4. If anything is changed because of this run, part 1 counts as practice.
