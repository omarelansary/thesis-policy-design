# D6 (per-user memory over time): what AppWorld can and cannot offer (check of 2026-11-24; AUTH-060, INT-T-089)

**Status:** a read-only check of the local AppWorld installation (**train and dev only; the test splits were not opened**), no model request, no spend. Reproduce with `python3 -I design/package-v5/tools/d6_appworld_check.py`. Labels: **[F]** counted from the files, **[I]** inference, **[U]** unknown.

## What AppWorld's users are [F]
- One **shared base world** of about 116 users (`base_dbs/*.db`, for example 116 rows in the phone app's `users` table); each task has its own **small difference file** (`dbs/*.jsonl`, a few KB) applied on that base world. So the **same user has the same persistent data in every task** (contacts, messages, playlists, ...); only the task's own changes differ. Every task starts from that state: **nothing an agent does in one task is carried into another.**
- **Train + dev: 147 tasks, 49 scenarios, 83 distinct users.** Tasks per user: 1 task for 49 users, 2 for 15, 3 for 10, 4 for 7, 5 for 2. **34 users have at least 2 tasks (98 tasks)**; 22 users appear in both train and dev.
- **A scenario's three tasks never share a user:** 49 of 49 scenarios have three different users; **no user ever has two tasks of the same scenario.** (A scenario is a task template: the same job for three different users.)
- **There is no real time order:** 132 of the 147 tasks carry the same fixed date (2023-05-18T12:00:00). A user's tasks are independent runs from the same starting state, not sessions in a sequence.

## How well each kind of memory predicts the tools a task needs [F; ground truth of train and dev, reporting only]
Leave-one-out over all tasks; "memory" = the non-core tools that the other tasks in the group needed.
| Memory source | Tasks | Share of a task's needed tools already in memory | Share of the memory's tools that the task needs |
|---|---|---|---|
| Scenario siblings (same template, other users) | 147 | **0.97** | 0.94 |
| Random tasks, as many as the siblings | 147 | 0.25 | 0.13 |
| **The same user's other tasks (any template)** | 98 | **0.25** | 0.14 |
| Random tasks, as many as the user's others | 98 | 0.27 | 0.13 |

## What this means
- **[F] In AppWorld the task template predicts the tools; the user does not.** The same user's other tasks predict a task's tool needs **exactly as badly as random tasks do** (0.25 against 0.27). The three tasks of a scenario predict it almost completely (0.97).
- **[I] Our "memory seeds on siblings" (group B, part c) and the pilot's role memory are template memory, not per-user memory:** the siblings are the same job for other users. The notes that call a scenario's three tasks "the same user" are wrong at the user level (the other session's WD-107 flagged this; the counts above confirm it: 0 of 49 scenarios share a user). What the sibling result measures is whether knowing the tools of a task template helps; it says nothing about users.
- **[I] D6 cannot be answered positively with AppWorld.** (1) User identity carries no tool-prediction signal; (2) there is no genuine "over time" (a fixed date, independent runs from one state); (3) the only repeat-user material is 34 users with 2 to 5 tasks, a handful of real sequences at best, and an order we would have to impose. A per-user memory experiment on AppWorld would test a mechanism that, on this evidence, has nothing to learn from.
- **[U] The test splits** probably hold more tasks per user (the shared base world has 116 users and the repository's records give 168 test_normal and 417 test_challenge tasks, against 147 train and dev tasks for 83 users [I]), but their task files are covered by the benchmark's usage rule ("do not look into these tasks", see `../d5/D5-INVESTIGATION-2026-11-24.md`): reading their user fields is **not done** and would need the human's explicit decision.
- **What D6 would need instead [I]:** a source of **real multi-session histories per user** (a conversation or agent-log dataset with user ids and time order, for example the persona-based sets listed in the earlier benchmark register `../../17-benchmark-register.md`), plus tool-use annotations; none is in this workspace, and the rule "no manufactured tasks" stands.
- **For the thesis [I]:** the supported statement is narrower and cleaner than "memory helps": **in AppWorld, memory of a task template helps tool calls (0.97 coverage) while memory of a user does not (chance level); whether template memory lowers the bill is group B part (c): below 1 at the real prices, not resolved.**

## Limits
Train and dev only (147 of the benchmark's tasks); required APIs come from ground truth and are used for reporting only; "tools needed" is the benchmark's list of required APIs, not what an agent happened to call; users are synthetic personas.
