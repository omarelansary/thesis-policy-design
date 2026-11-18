# Open tasks (the lead's to-do list; not a record, not an authorization)

Started 2026-11-07 by the lead, after the human asked to save the waiting work "in a long term place" (chat message; no intake record). Read it at the start of a session, next to
`ops/STATE.md`. **When an item is finished, delete its line in the same commit as the work**, and say which commit did it in the
commit message. Nothing here authorizes anything: each item names the AUTH or decision that covers it, or says it waits for one.

Kept on `v5-p5-break-even`, with the records (WD-082 moved them here from the Linux branch, which now holds only the
Windows/Linux switch). `ops/STATE.md` section A points here.

## 1. Waiting on a condition (the lead does these when the condition is met)
- [ ] **Main study driver paused at the human's request (2026-11-13; 3 of 36 cells done):** the human is asking ScaDS for a rate range (`design/package-v5/inputs/main/SCADS-RATE-NOTES.md`). Restart: `design/package-v5/tools/run_scripts/main_plan.sh <progress file>` (done markers resume it).
- [ ] **Fund the main study** (the human's; AUTH-040, `design/package-v5/inputs/main/MAIN-STUDY-PROTOCOL.md`): about $27 of credit and the API key's limit raised to about $100; `main_plan.sh` (running, polling) then continues by itself, or restart it by hand (done markers make it resume). When all 36 cells are done: `tools/main_analyze.py`, write `inputs/main/MAIN-RESULTS.md`, and bring the result and the thesis-framing question to the human.
- [ ] **End-to-end study, from P3 and the preparation** (`05` section 3; V5-R17 open items a-c; `inputs/e2e/E2E-TASKS-DESIGN.md`):
      instruction-only arm; the stop's treatment of the tools array (V5-R02); model differences as an input to model choice; the
      run without "The task is doable" on the unchanged tasks. Waits for the end-to-end authorization.

## 2. Waiting on the human (or Windows)
- [ ] **After Stage 0 (AUTH-037, WD-091, WD-092; `design/package-v5/18-e2e-readiness.md` sections 0a, 12, 13.2):** (1) send the supervisor questions, draft in `inputs/e2e-readiness/SUPERVISOR-NOTE-DRAFT.md` (S1 to S5, S7; the lead does not contact him); (2) authorize the test_normal data download (a network pull) and, if wanted, an sqlmodel pin below 0.0.45; (3) authorize the pilot only, about $7.3 to 8 with a hard cap (D5); (4) decide D1 (AppWorld only), D4 (the stop and memory as gaps), D6, D7. Nothing runs before. Reading copy: https://claude.ai/artifact/31aPNzwuTrvLtWbbdyUPHb.
- [ ] **Main study follow-ups for the human (WD-102):** name a backup folder for the raw run records (`design/package-v5/tools/run_scripts/backup_runs.sh <folder>`); decide D2 (staged hybrid, size sweep at scale, memory seeds on siblings), D4 (GLM on ScaDS; D3, the DeepSeek study, is done: WD-104), a price for DeepSeek on ScaDS (optional), and a fresh backup of the run records, D5 (held-out tasks), D6 (per-user memory source) and the thesis framing.
- [ ] **Push** (INT-T-047, WD-082): `v5-p5-break-even` (the research records now live here, with the P5, P3 and P2 work), and
      force-push the Linux branch, reset to 5abc9ac (administrative only; origin has d5ae226). Its rebase onto `v5-audit` 77357c1 is
      still to do (WD-072). The human pushes.
- [ ] **End-to-end and P1 decisions** (`E2E-TASKS-DESIGN.md` section 5; `P1-PREP.md` section 3): whether the bill and accuracy arms
      keep AppWorld's prompt as shipped; which tasks; the form of "removed"; P1's construction, arms and measures.
- [ ] Workbook entries listed in `design/ledger/notes/ANSWERS-20261107.md` (no openpyxl here; the human or a Windows session).
- [ ] `design/package-v5/17` section 9 (postponed by the human, INT-T-023 on `v5-audit`: "leave them as is ... postpone").
- [ ] `design/package-v5/08` section 5 proposals (rechecked without changes, as asked).
- [ ] Q-U15, Q-U25, Q-U27 (open in `design/ledger/notes/QUESTIONS-FOR-YOU-20261107.md`).

## 3. Belongs to the other agent (listed so it is not lost; the lead does not act on it)
- (nothing open; GLM B2 finished 2026-11-08, WD-071)
