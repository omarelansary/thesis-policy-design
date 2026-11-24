# Open tasks (the lead's to-do list; not a record, not an authorization)

Started 2026-11-07 by the lead, after the human asked to save the waiting work "in a long term place" (chat message; no intake record). Read it at the start of a session, next to
`ops/STATE.md`. **When an item is finished, delete its line in the same commit as the work**, and say which commit did it in the
commit message. Nothing here authorizes anything: each item names the AUTH or decision that covers it, or says it waits for one.

Kept on `v5-p5-break-even`, with the records (WD-082 moved them here from the Linux branch, which now holds only the
Windows/Linux switch). `ops/STATE.md` section A points here.

## 1. Waiting on a condition (the lead does these when the condition is met)
- [ ] **End-to-end study, from P3 and the preparation** (`05` section 3; V5-R17 open items a-c; `inputs/e2e/E2E-TASKS-DESIGN.md`):
      instruction-only arm; the stop's treatment of the tools array (V5-R02); model differences as an input to model choice; the
      run without "The task is doable" on the unchanged tasks. Waits for the end-to-end authorization.

## 2. Waiting on the human (or Windows)
- [ ] **Still open from Stage 0 (rewritten 2026-11-19: the old text used the readiness document's own D1 to D7, which events have mostly settled; `design/package-v5/18-e2e-readiness.md` sections 0a, 12, 13.2):** (1) the supervisor's questions S1 to S5 (draft in `inputs/e2e-readiness/SUPERVISOR-NOTE-DRAFT.md`; the human sends them, the lead does not contact him); (2) the test_normal data download and, if wanted, an sqlmodel pin below 0.0.45 (a network pull and an environment change: the human authorizes; this is the new D5, held-out tasks); (3) readiness-D4: RQ-C and RQ-D stay reported as gaps until the supervisor answers S5. **Settled since:** the pilot authorization (AUTH-038, done), readiness-D1 AppWorld only (AUTH-040, the main study ran on AppWorld), readiness-D6 an r sweep beside the as-run ratio (both studies report one), readiness-D7 diagnostic arms (the predictor arm ran as PS in both studies; an A1-oracle arm is in neither).
- [ ] **Study follow-ups for the human (WD-102, WD-104, WD-105, WD-109):** decide D4 (GLM on ScaDS), D5 (held-out tasks: needs a new pinned OpenRouter provider and therefore a bridge to the GMICloud data, about $5 to 7), D6 (per-user memory source) and the thesis framing ("when does deferring tool definitions pay" against "which design minimises the bill"). Done: main study, DeepSeek study, **D2 (group B, closed complete-case 2026-11-24)**, backups (latest `~/Documents/thesis-run-backups/runs-20261121T101322Z.tar.gz`).
- [ ] **Group B addendum (only if GMICloud returns):** the 33 missing KS-120 tasks, conditions in `design/package-v5/inputs/groupb/CHECKPOINT-2026-11-21.md` (remove the two marker files of the MiniMax cell, restart `groupb_plan.sh`; about $2 to 3), on the human's word.
- [ ] **Housekeeping for the human:** **restore the truncated working copy of `ops/AUTHORIZATIONS.md`** with `git checkout -- ops/AUTHORIZATIONS.md` (a lead script emptied it on 2026-11-23; the committed file is intact and holds AUTH-057 and AUTH-058) and have the other session re-add its uncommitted AUTH-048 to AUTH-056; the API keys in `~/r3-work/.env` can be emptied or revoked now that the studies are done (the file's own note says so); the unused OpenRouter balance can be reviewed; the local settings file that the verifier flags (its first FAIL) is for the human to inspect or remove; the untracked `.claude/worktrees/` folder is not part of the work.
- [ ] **Push** (the human's; WD-106): `v5-audit` (merged from `v5-e2e-readiness` on 2026-11-19) is about 51 commits ahead of `origin/v5-audit`; the rebased Linux branch needs a force-push (origin's copy differs); the Windows tests of the Linux switch (WD-059) come before that branch is merged into `v5-audit`.
- [ ] **End-to-end and P1 decisions** (`E2E-TASKS-DESIGN.md` section 5; `P1-PREP.md` section 3): whether the bill and accuracy arms
      keep AppWorld's prompt as shipped; which tasks; the form of "removed"; P1's construction, arms and measures.
- [ ] Workbook entries listed in `design/ledger/notes/ANSWERS-20261107.md` (no openpyxl here; the human or a Windows session).
- [ ] `design/package-v5/17` section 9 (postponed by the human, INT-T-023 on `v5-audit`: "leave them as is ... postpone").
- [ ] `design/package-v5/08` section 5 proposals (rechecked without changes, as asked).
- [ ] Q-U15, Q-U25, Q-U27 (open in `design/ledger/notes/QUESTIONS-FOR-YOU-20261107.md`).

## 3. Belongs to the other agent (listed so it is not lost; the lead does not act on it)
- (nothing open; GLM B2 finished 2026-11-08, WD-071)
