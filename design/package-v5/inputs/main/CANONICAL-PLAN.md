# Canonical plan: from the pilot to a defensible result (one plan, tick the boxes)

Written 2026-11-16 by the lead (AUTH-043 allows audit agents; this plan is gate AU1). **This is the only plan.** If anything else (a chat message, an older note) disagrees with it, this file wins until it is changed here, with an entry in the change log (section 9). It is a plan, not an authorization: what may run is decided by `ops/AUTHORIZATIONS.md` and the human's words.

<!--PROGRESS-->
**Progress (core scope): 27.9%** (55 of 197 effort points; 28 of 75 items). **With the conditional items: 15.7%** (55 of 351 points; 28 of 86 items).

| Phase (all items, core and conditional) | Done / items | Points done / total |
|---|---|---|
| P0 | 7 / 7 | 7 / 7 (100%) |
| P1 | 5 / 5 | 10 / 10 (100%) |
| P2 | 5 / 40 | 13 / 115 (11%) |
| P3 | 1 / 3 | 2 / 21 (10%) |
| P4 | 10 / 11 | 23 / 24 (96%) |
| P5 | 0 / 7 | 0 / 17 (0%) |
| P6 | 0 / 8 | 0 / 84 (0%) |
| P7 | 0 / 3 | 0 / 70 (0%) |
| P8 | 0 / 2 | 0 / 3 (0%) |
<!--/PROGRESS-->

How to read: each item is `- [ ] ID | what | w=effort points | scope=core or cond | who=L lead, A audit agent, H human | done-when: the test that must be true`. `[x]` = done and checked. Weights are effort points fixed when written (core cells 3, DeepSeek and sweep cells 2, other work 1 to 4); **no item is removed or re-weighted to raise the percentage**. `cond` items wait for a decision of the human and join `core` only when that decision is recorded (logged in section 9). Check the arithmetic and the file paths any time: `python3 -I design/package-v5/tools/plan_progress.py --write --check`.

## 1. Goal and what "done" means
**Goal:** a defensible estimate of what each way of giving tools to an agent costs and how often tasks still succeed, on AppWorld dev, for two models, with run-to-run noise measured, plus a third-model pilot, written up with honest limits. **Done** = every `core` item ticked, the results file audited (AU6), the records updated, `tools/verify_workspace.py` showing only the known failures, everything committed locally (no push), and the human holds a short report with the open decisions.

## 2. Authority (what is allowed now) and what is not
| Work | Covered by | Not covered (needs the human's words and a new AUTH) |
|---|---|---|
| Core runs: A1, PS, CA on 57 dev tasks, GLM-5.3 and MiniMax-M3, two passes, OpenRouter | AUTH-040 (new spend at most $30.00 from ledger $17.4034; cap 47.40; funds gate) | K0 on all tasks, the hybrid arm, the size sweep at scale, memory arms |
| DeepSeek-V4.1-Flash pilot on ScaDS, 15 pilot tasks, one pass, K0/A1/PS/CA | AUTH-042 (starts only after the human says the cap is increased; at most 900 requests, 10 per minute) | A full DeepSeek study; any other ScaDS model |
| Audit agents | AUTH-043 (at most 8 launches, read-only, context packets) | any agent that runs experiments |
| ScaDS limit probe | AUTH-041 (done) | more probing |

**Start rule (gate G0), binding on every later session.** **No run that spends money or calls ScaDS starts, and the paused driver is not restarted, until the human's own message that the cap is increased has been recorded as an intake file in `requirements/intake/` and its words appear in `ops/AUTHORIZATIONS.md`.** **How it is enforced:** the lead records the human's message as an intake file and writes the file `G0.json` (in `design/package-v5/inputs/main/`, created by the lead at G0) (naming that file); `design/package-v5/tools/run_scripts/main_plan.sh` refuses to start without it, and also without matching hashes in `design/package-v5/inputs/main/PINS.json` (the harness, the task file and the resume helper are pinned; a change in the middle of the study needs a written amendment and `plan_preflight.py pins-update`). A funds check (`--funds`) shows that money is there; it is never permission. After G0, runs start only in the order of this plan and only after the preconditions written above the phase.

## 3. Human actions and decisions (the lead cannot do these)
- **H1** Raise the OpenRouter credit and the API key's limit, then tell the lead (gate G0). Needed for the core runs (A1, PS, CA): about **$27 more credit** (the remaining estimate is $22 to 25 plus a margin) and the key limit raised to at least **$100** (key usage is about $69 of $80; headroom must cover the same $27). If D1 is yes: about **$39 of credit** in all and a key limit of at least **$110**.
- **D1** K0 in the core study? Recommended **yes** (the required all-tools baseline; the headline comparison rests on 15 tasks without it): about $12 more (one pass, both models, about 6 hours); AUTH-040 must be amended with the human's words.
- **D2** Group B after the core results: the staged hybrid arm H (about $10), the size sweep at scale (about $10), memory seeds on sibling tasks (about $5).
- **D3** A full DeepSeek study after the pilot. **D4** GLM-5.3 on ScaDS (free, 1 to 3 days). **D5** Held-out tasks (test_normal, about $75). **D6** Per-user memory over time: needs a source with real users; no manufactured tasks.
- Also open for the human: whether the local settings file in `.claude/` was put there deliberately (the verifier flags it; the lead may not touch it); every push (the lead never pushes).

## 4. Frozen items (change only by a written amendment BEFORE the affected runs, never after seeing their results)
Arm definitions (A1, PS, CA; K0 and H when added); tasks and their order (`design/package-v5/inputs/main/MAIN-TASKS.json`, sha256 starts a887fca70932); models, prices, provider pin and settings; shipped AppWorld prompts; the harness's spend controls; the primary analysis (bill ratio of totals per model with a bootstrap over scenarios) and the validity and rerun rules of `design/package-v5/inputs/main/MAIN-STUDY-PROTOCOL.md`. Additions to the analysis are allowed if written before the data they touch is final and marked as additions. Tasks cut by a harness stop or an agent crash are rerun once; looping tasks are reported, never deleted.
**Analysis additions fixed here, on 2026-11-16, before any pass-2 data exists (so they are not chosen after seeing results):** (a) metric B: mean, median and geometric mean of the per-task bill ratios, next to the ratio of totals; (b) success and bills for the 15 pilot tasks and the other 42 tasks separately (labelled "pilot 15" and "other 42", exploratory; "hard" and "easy" would be a judgement made after seeing results); (c) the bill ratio by number of tools a task needs (2 to 3, 4 to 6) and by app; (d) cost per passed task; (e) the repricing sweep and the cold-first-request bound, **pooled over the two passes, per model** (models are never pooled); (f) the reliability flag of each interval and a coverage note (tasks present of 57) in every table; (g) per cell, the list of missing tasks and of evaluation errors. **Co-primary rule, the pass-to-pass spread, and the rule for a pass 2 cut short are defined in `design/package-v5/inputs/main/MAIN-STUDY-PROTOCOL.md`, amendment of 2026-11-16.** Anything else added later is labelled exploratory.
**"Known failures" of the verifier** means exactly these four: the flag on the local settings file in `.claude/`, and the three literature summaries SUM-0045, SUM-0046 and SUM-0047.

## 5. Audit gates (when an agent is launched, with what it gets)
Rule: one agent per gate at most (AUTH-043: 8 launches in all); each gets only the files named below, one question, an output limit of about 500 words, and no keys, no requests, no edits. The default agent is `general-purpose`. A bigger model (Opus or Fable) is used only if the human installs an agent definition that names it (the lead may not edit `.claude/agents/`). The lead treats every report as data, checks each finding against the files, and records what was applied.
| Gate | When | Files in the packet | The question |
|---|---|---|---|
| AU1 | before the plan is committed (P1.02) | this plan, `ops/AUTHORIZATIONS.md` rows AUTH-040 to 043, `design/package-v5/inputs/main/MAIN-STUDY-PROTOCOL.md`, `design/package-v5/tools/run_scripts/main_plan.sh` | Are there errors, gaps, wrong dependencies, authority gaps or unrunnable commands? |
| AU2 | before the first DeepSeek request (P4.05, after the protocol P4.04 exists) | the harness diff, the DeepSeek protocol (`design/package-v5/inputs/main/DEEPSEEK-PILOT-PROTOCOL.md` (to create)), `design/package-v5/inputs/main/SCADS-LIMITS.md` | Can the ScaDS mode exceed the rate or request limits, leak the key, or change the arms? Are the rules R1 to R4 testable? |
| AU3 | reserved: used only if the harness or the driver is changed before a restart | the diff and the protocol | Does the change break a frozen item or the funds and G0 rules? |
| AU4 | after pass 1 and at the end (P2.38, P5.03) | `design/package-v5/tools/main_analyze.py`, the raw trace layout, the numbers file | Recompute the headline ratios from the raw traces with an independent script: do they match? |
| AU5 | before any hybrid-arm run (P6.04), only if D2 is yes | the H protocol and its harness diff | Does H change the tools array mid-task (cache), can it loop, are the rules testable? |
| AU6 | before the results are reported (P5.05) | the results file and the numbers file | Is every sentence supported by a number, and is any claim made that the protocol forbids (equivalence, pooling models)? |

## 6. The plan
**Phase map (what each phase is for).**
| Phase | Purpose | Needs first | Produces | Who |
|---|---|---|---|---|
| P0 Authority | Every instruction of the human is recorded and every start is permitted | the human's words | intake files, AUTH rows, the start rule G0 | lead, human |
| P1 This plan | One checked plan with a progress figure | P0 | this file, the audit report, the commit | lead, audit agent |
| P2 Core runs | Cost and success of A1, PS and CA on 57 dev tasks, two models, two passes (the main study) | G0, funds | 36 finished cells, the raw run records | lead |
| P3 K0 reference | The all-tools baseline on the same 57 tasks (only if D1 is yes) | D1, P2 pass 1 | 6 finished cells | lead |
| P4 DeepSeek pilot | Can a third model, on the free university API, run the four designs at all? | G0, ScaDS mode, its audit | 4 cells on 15 tasks, a pass or fail against rules R1 to R4 | lead |
| P5 Analysis and write-up | Turn the runs into estimates with honest error bars, audited | P2 (and P3 if chosen) | the numbers file, the results note, updated records | lead, audit agents |
| P6 Group B | When does each design work, and does a staged memory-aware policy beat them? | D2, P5 | hybrid, size sweep at scale, memory seeds on siblings | lead (cond) |
| P7 Group C | Is the pattern special to these models, this route, these tasks? | D3 to D5 | full DeepSeek study, GLM on ScaDS, held-out tasks | lead (cond) |
| P8 Close | Everything checked, committed, reported | all core items | the final report | lead |
Order: P0 and P1 now; P2 and P4 run side by side after G0 (P4 needs its harness mode and audit first); P3 after pass 1 of P2; P5 starts when pass 1 is complete and finishes after pass 2; P6 and P7 only on the human's decisions.

### Phase 0. Authority and records
- [x] P0.01 | AUTH-040 recorded (INT-T-066, the main study) | w=1 | scope=core | who=L | done-when: row and verbatim text in `ops/AUTHORIZATIONS.md`
- [x] P0.02 | AUTH-041 recorded and the ScaDS probe run (INT-T-067); limits note written | w=1 | scope=core | who=L | done-when: `design/package-v5/inputs/main/SCADS-LIMITS.md` exists
- [x] P0.03 | AUTH-042 recorded (INT-T-068, DeepSeek pilot) | w=1 | scope=core | who=L | done-when: row and intake file exist
- [x] P0.04 | AUTH-043 recorded (INT-T-069, audit agents) | w=1 | scope=core | who=L | done-when: row and intake file exist
- [x] P0.05 | H1: the human raises credit and key limit and says so (gate G0) | w=1 | scope=core | who=H | done-when: the human's message is recorded as an intake file and in `ops/AUTHORIZATIONS.md`, the file `G0.json` (in `design/package-v5/inputs/main/`, created by the lead at G0) is written by the lead, **and** `design/package-v5/tools/run_scripts/pilot_run.sh --funds` shows balance and headroom that cover the next cell plus $1 (the driver's gate); any shortfall against the whole remaining estimate is stated to the human with its amount (changed 2026-11-16, see the change log)
- [x] P0.06 | D1 decided by the human (K0 in the core: yes or no), words recorded as an intake | w=1 | scope=core | who=H | done-when: intake file exists
- [x] P0.07 | If D1 is yes: AUTH-040 amended with the human's words (K0 cells; new-spend limit $30.00 to $45.00 from ledger $17.4034, so cumulative cap 62.40) and **both** cap constants changed to match: the hard limit in `design/package-v5/tools/v5_pilot.py` (now 47.40, becomes 62.40) and `CAP` in `design/package-v5/tools/run_scripts/main_plan.sh` (now 47.00, a deliberate 0.40 below the hard limit, becomes 62.00) | w=1 | scope=core | who=L | done-when: amendment text in `ops/AUTHORIZATIONS.md`; both files changed, compiled, and `main_plan.sh <file> print` runs

### Phase 1. This plan
- [x] P1.01 | Plan and progress script written | w=2 | scope=core | who=L | done-when: this file and `design/package-v5/tools/plan_progress.py` exist, the arithmetic runs
- [x] P1.02 | AU1: independent audit of this plan | w=2 | scope=core | who=A | done-when: the report is read and every finding is applied or answered in section 9
- [x] P1.03 | Findings of AU1 applied; plan re-checked with `plan_progress.py --check` | w=1 | scope=core | who=L | done-when: no missing paths, arithmetic matches
- [x] P1.04 | Plan committed | w=1 | scope=core | who=L | done-when: `git log` shows the commit
- [x] P1.05 | Outside review of the plan (pasted by the human, 2026-11-16) checked claim by claim against the files; accepted findings applied: driver rewritten (G0 and pins refusal, lock, whole-script read, crashed-task rerun, ledger pre-check, pass-1 sanity gate), preflight and backup scripts, offline tests of the driver (10 tests), protocol amendment | w=4 | scope=core | who=L | done-when: `python3 -I design/package-v5/tools/tests/test_main_plan.py` prints ALL PASSED and the verifier shows only the known failures

### Phase 2. Core runs on OpenRouter (AUTH-040). Schedule fixed in `design/package-v5/tools/run_scripts/main_plan.sh` (restartable, funds-gated, one rerun after a provider error)
**Preconditions for every cell P2.02 to P2.37: P0.05 (gate G0) and P2.01 are ticked.** The driver is currently paused (stopped by process id at the human's request, 2026-11-13); only the lead restarts it, with `design/package-v5/tools/run_scripts/main_plan.sh <progress file>`, and only after G0. A `STOP PLAN` line in the progress file is not ignored: the lead reads its cause, writes it in the change log, and restarts only if the cause is infrastructure (a provider error) or has been fixed and the fix recorded.
- [x] P2.01 | Preflight: `python3 -I design/package-v5/tools/plan_preflight.py all <estimate> 47.00` passes (G0, pins, ledger), `--funds` ok, no stray process, `main_plan.sh <file> print` shows 42 cells (36 core and 6 K0), `python3 -I design/package-v5/tools/tests/test_main_plan.py` prints ALL PASSED | w=1 | scope=core | who=L | done-when: all of these pass
- [x] P2.02 | `m1-mm-a1-c0`: pass 1, chunk 0 (21 tasks), MiniMax-M3, A1 | w=3 | scope=core | who=L | done-when: `runs/m1-mm-a1-c0` finished, `main-done/m1-mm-a1-c0` marker exists, 0 tasks missing
- [x] P2.03 | `m1-mm-ps-c0`: pass 1, chunk 0 (21 tasks), MiniMax-M3, PS | w=3 | scope=core | who=L | done-when: `runs/m1-mm-ps-c0` finished, `main-done/m1-mm-ps-c0` marker exists, 0 tasks missing
- [x] P2.04 | `m1-mm-ca-c0`: pass 1, chunk 0 (21 tasks), MiniMax-M3, CA | w=3 | scope=core | who=L | done-when: `runs/m1-mm-ca-c0` finished, `main-done/m1-mm-ca-c0` marker exists, 0 tasks missing
- [ ] P2.05 | `m1-glm-a1-c0`: pass 1, chunk 0 (21 tasks), GLM-5.3, A1 | w=3 | scope=core | who=L | done-when: `runs/m1-glm-a1-c0` finished, `main-done/m1-glm-a1-c0` marker exists, 0 tasks missing
- [ ] P2.06 | `m1-glm-ps-c0`: pass 1, chunk 0 (21 tasks), GLM-5.3, PS | w=3 | scope=core | who=L | done-when: `runs/m1-glm-ps-c0` finished, `main-done/m1-glm-ps-c0` marker exists, 0 tasks missing
- [ ] P2.07 | `m1-glm-ca-c0`: pass 1, chunk 0 (21 tasks), GLM-5.3, CA | w=3 | scope=core | who=L | done-when: `runs/m1-glm-ca-c0` finished, `main-done/m1-glm-ca-c0` marker exists, 0 tasks missing
- [ ] P2.08 | `m1-mm-ps-c1`: pass 1, chunk 1 (18 tasks), MiniMax-M3, PS | w=3 | scope=core | who=L | done-when: `runs/m1-mm-ps-c1` finished, `main-done/m1-mm-ps-c1` marker exists, 0 tasks missing
- [ ] P2.09 | `m1-mm-ca-c1`: pass 1, chunk 1 (18 tasks), MiniMax-M3, CA | w=3 | scope=core | who=L | done-when: `runs/m1-mm-ca-c1` finished, `main-done/m1-mm-ca-c1` marker exists, 0 tasks missing
- [ ] P2.10 | `m1-mm-a1-c1`: pass 1, chunk 1 (18 tasks), MiniMax-M3, A1 | w=3 | scope=core | who=L | done-when: `runs/m1-mm-a1-c1` finished, `main-done/m1-mm-a1-c1` marker exists, 0 tasks missing
- [ ] P2.11 | `m1-glm-ps-c1`: pass 1, chunk 1 (18 tasks), GLM-5.3, PS | w=3 | scope=core | who=L | done-when: `runs/m1-glm-ps-c1` finished, `main-done/m1-glm-ps-c1` marker exists, 0 tasks missing
- [ ] P2.12 | `m1-glm-ca-c1`: pass 1, chunk 1 (18 tasks), GLM-5.3, CA | w=3 | scope=core | who=L | done-when: `runs/m1-glm-ca-c1` finished, `main-done/m1-glm-ca-c1` marker exists, 0 tasks missing
- [ ] P2.13 | `m1-glm-a1-c1`: pass 1, chunk 1 (18 tasks), GLM-5.3, A1 | w=3 | scope=core | who=L | done-when: `runs/m1-glm-a1-c1` finished, `main-done/m1-glm-a1-c1` marker exists, 0 tasks missing
- [ ] P2.14 | `m1-mm-ca-c2`: pass 1, chunk 2 (18 tasks), MiniMax-M3, CA | w=3 | scope=core | who=L | done-when: `runs/m1-mm-ca-c2` finished, `main-done/m1-mm-ca-c2` marker exists, 0 tasks missing
- [ ] P2.15 | `m1-mm-a1-c2`: pass 1, chunk 2 (18 tasks), MiniMax-M3, A1 | w=3 | scope=core | who=L | done-when: `runs/m1-mm-a1-c2` finished, `main-done/m1-mm-a1-c2` marker exists, 0 tasks missing
- [ ] P2.16 | `m1-mm-ps-c2`: pass 1, chunk 2 (18 tasks), MiniMax-M3, PS | w=3 | scope=core | who=L | done-when: `runs/m1-mm-ps-c2` finished, `main-done/m1-mm-ps-c2` marker exists, 0 tasks missing
- [ ] P2.17 | `m1-glm-ca-c2`: pass 1, chunk 2 (18 tasks), GLM-5.3, CA | w=3 | scope=core | who=L | done-when: `runs/m1-glm-ca-c2` finished, `main-done/m1-glm-ca-c2` marker exists, 0 tasks missing
- [ ] P2.18 | `m1-glm-a1-c2`: pass 1, chunk 2 (18 tasks), GLM-5.3, A1 | w=3 | scope=core | who=L | done-when: `runs/m1-glm-a1-c2` finished, `main-done/m1-glm-a1-c2` marker exists, 0 tasks missing
- [ ] P2.19 | `m1-glm-ps-c2`: pass 1, chunk 2 (18 tasks), GLM-5.3, PS | w=3 | scope=core | who=L | done-when: `runs/m1-glm-ps-c2` finished, `main-done/m1-glm-ps-c2` marker exists, 0 tasks missing
- [ ] P2.20 | `m2-mm-ca-c0`: pass 2, chunk 0 (21 tasks), MiniMax-M3, CA | w=3 | scope=core | who=L | done-when: `runs/m2-mm-ca-c0` finished, `main-done/m2-mm-ca-c0` marker exists, 0 tasks missing
- [ ] P2.21 | `m2-mm-ps-c0`: pass 2, chunk 0 (21 tasks), MiniMax-M3, PS | w=3 | scope=core | who=L | done-when: `runs/m2-mm-ps-c0` finished, `main-done/m2-mm-ps-c0` marker exists, 0 tasks missing
- [ ] P2.22 | `m2-mm-a1-c0`: pass 2, chunk 0 (21 tasks), MiniMax-M3, A1 | w=3 | scope=core | who=L | done-when: `runs/m2-mm-a1-c0` finished, `main-done/m2-mm-a1-c0` marker exists, 0 tasks missing
- [ ] P2.23 | `m2-glm-ca-c0`: pass 2, chunk 0 (21 tasks), GLM-5.3, CA | w=3 | scope=core | who=L | done-when: `runs/m2-glm-ca-c0` finished, `main-done/m2-glm-ca-c0` marker exists, 0 tasks missing
- [ ] P2.24 | `m2-glm-ps-c0`: pass 2, chunk 0 (21 tasks), GLM-5.3, PS | w=3 | scope=core | who=L | done-when: `runs/m2-glm-ps-c0` finished, `main-done/m2-glm-ps-c0` marker exists, 0 tasks missing
- [ ] P2.25 | `m2-glm-a1-c0`: pass 2, chunk 0 (21 tasks), GLM-5.3, A1 | w=3 | scope=core | who=L | done-when: `runs/m2-glm-a1-c0` finished, `main-done/m2-glm-a1-c0` marker exists, 0 tasks missing
- [ ] P2.26 | `m2-mm-a1-c1`: pass 2, chunk 1 (18 tasks), MiniMax-M3, A1 | w=3 | scope=core | who=L | done-when: `runs/m2-mm-a1-c1` finished, `main-done/m2-mm-a1-c1` marker exists, 0 tasks missing
- [ ] P2.27 | `m2-mm-ca-c1`: pass 2, chunk 1 (18 tasks), MiniMax-M3, CA | w=3 | scope=core | who=L | done-when: `runs/m2-mm-ca-c1` finished, `main-done/m2-mm-ca-c1` marker exists, 0 tasks missing
- [ ] P2.28 | `m2-mm-ps-c1`: pass 2, chunk 1 (18 tasks), MiniMax-M3, PS | w=3 | scope=core | who=L | done-when: `runs/m2-mm-ps-c1` finished, `main-done/m2-mm-ps-c1` marker exists, 0 tasks missing
- [ ] P2.29 | `m2-glm-a1-c1`: pass 2, chunk 1 (18 tasks), GLM-5.3, A1 | w=3 | scope=core | who=L | done-when: `runs/m2-glm-a1-c1` finished, `main-done/m2-glm-a1-c1` marker exists, 0 tasks missing
- [ ] P2.30 | `m2-glm-ca-c1`: pass 2, chunk 1 (18 tasks), GLM-5.3, CA | w=3 | scope=core | who=L | done-when: `runs/m2-glm-ca-c1` finished, `main-done/m2-glm-ca-c1` marker exists, 0 tasks missing
- [ ] P2.31 | `m2-glm-ps-c1`: pass 2, chunk 1 (18 tasks), GLM-5.3, PS | w=3 | scope=core | who=L | done-when: `runs/m2-glm-ps-c1` finished, `main-done/m2-glm-ps-c1` marker exists, 0 tasks missing
- [ ] P2.32 | `m2-mm-ps-c2`: pass 2, chunk 2 (18 tasks), MiniMax-M3, PS | w=3 | scope=core | who=L | done-when: `runs/m2-mm-ps-c2` finished, `main-done/m2-mm-ps-c2` marker exists, 0 tasks missing
- [ ] P2.33 | `m2-mm-a1-c2`: pass 2, chunk 2 (18 tasks), MiniMax-M3, A1 | w=3 | scope=core | who=L | done-when: `runs/m2-mm-a1-c2` finished, `main-done/m2-mm-a1-c2` marker exists, 0 tasks missing
- [ ] P2.34 | `m2-mm-ca-c2`: pass 2, chunk 2 (18 tasks), MiniMax-M3, CA | w=3 | scope=core | who=L | done-when: `runs/m2-mm-ca-c2` finished, `main-done/m2-mm-ca-c2` marker exists, 0 tasks missing
- [ ] P2.35 | `m2-glm-ps-c2`: pass 2, chunk 2 (18 tasks), GLM-5.3, PS | w=3 | scope=core | who=L | done-when: `runs/m2-glm-ps-c2` finished, `main-done/m2-glm-ps-c2` marker exists, 0 tasks missing
- [ ] P2.36 | `m2-glm-a1-c2`: pass 2, chunk 2 (18 tasks), GLM-5.3, A1 | w=3 | scope=core | who=L | done-when: `runs/m2-glm-a1-c2` finished, `main-done/m2-glm-a1-c2` marker exists, 0 tasks missing
- [ ] P2.37 | `m2-glm-ca-c2`: pass 2, chunk 2 (18 tasks), GLM-5.3, CA | w=3 | scope=core | who=L | done-when: `runs/m2-glm-ca-c2` finished, `main-done/m2-glm-ca-c2` marker exists, 0 tasks missing
- [x] P2.38 | Pass 1 checkpoint: all pass-1 cells done; `main_analyze.py` run on pass 1; per arm and model 57 tasks, no invalid run, caps listed; AU4 recomputation matches | w=3 | scope=core | who=A | done-when: the driver's automatic pass-1 sanity check passed before the first pass-2 cell (it gates pass 2); AU4 runs beside pass 2 and is advisory for starting it, but a failure it finds stops the driver and is recorded as an amendment; the AU4 report says the headline ratios match to 3 decimals, or each difference is explained
- [ ] P2.40 | Raw run records archived outside the repository to a folder the human names, with a hash manifest (`design/package-v5/tools/run_scripts/backup_runs.sh <folder>`), after pass 1 and at the end | w=1 | scope=core | who=H | done-when: archive and `.sha256` file exist and `sha256sum -c` passes
- [ ] P2.39 | Pass 2 complete: same checks; every `-r2` rerun resolved; list of excluded tasks written | w=2 | scope=core | who=L | done-when: per arm, model and pass either 57 tasks are present, or each missing task is listed with its reason (a task that still fails after its one rerun stays in with its spend and is marked, it is not hidden)

### Phase 3. K0 reference (D1 is yes, 2026-11-16: now core; the six K0 cells are in the driver's pass-1 blocks: `m1-<mm|glm>-k0-c<chunk>`)
- [x] P3.01 | `main_plan.sh` extended with K0 cells (one pass; funds estimates MiniMax $0.071 and GLM $0.147 per task) **interleaved into the pass-1 blocks of every chunk not yet started** (four arms per block, order rotated) so K0 and A1 are not run at different times of day; if D1 comes after the driver has passed a chunk, that chunk's K0 runs later and the time-drift confound is stated; the offline tests extended and passing; pins updated and recorded | w=2 | scope=core | who=L | done-when: `print` lists 6 K0 cells, mock run exits 0 with 469 tools
- [ ] P3.02 | K0 cells `m1-mm-k0-c0`, `m1-glm-k0-c0`, `m1-mm-k0-c1`, `m1-glm-k0-c1`, `m1-mm-k0-c2`, `m1-glm-k0-c2` (21, 18, 18 tasks each; inside the pass-1 blocks where possible, see P3.01) | w=18 | scope=core | who=L | done-when: six done markers; 57 tasks per model
- [ ] P3.03 | K0 data check and join into the analysis (extension of P5.01) | w=1 | scope=core | who=L | done-when: ratios to K0 appear in the numbers file

### Phase 4. DeepSeek-V4.1-Flash pilot on ScaDS (AUTH-042; free; may run beside Phase 2 after G0)
- [x] P4.01 | Price rule decided without a web search and written into the protocol draft (P4.04): the pilot **always** reports tokens and cached share; a dollar bill is reported **only** if the human names a price or accepts the API's own cost headers (`x-litellm-response-cost-*`) as the reference, which is asked in the pilot report; otherwise no dollar figure is given (AUTH-042) | w=2 | scope=core | who=L | done-when: the rule is in the draft protocol
- [x] P4.02 | ScaDS mode in a **separate** harness file `design/package-v5/tools/v5_pilot_scads.py` (to create) (a copy of `v5_pilot.py` with the changes; `v5_pilot.py` itself stays untouched and pinned) with its own runs folder and ledger: base URL and key from the environment, no provider pin or OpenRouter-only fields, `--min-interval` pacing (at most 10 requests per minute; the harness is sequential, so one request is in flight and the limit of 2 holds), its own ledger (reference dollars, not money), a hard request cap of 900 (at the cap the run stops cleanly and unfinished tasks are reported, not looped), the main study's stop rules (401, 402, 403, two failed calls in a row, two task exceptions, per-task cap in reference dollars) | w=4 | scope=core | who=L | done-when: compiles; `design/package-v5/tools/v5_pilot.py` still has the sha256 in `PINS.json`; the arms' mock outputs equal those of the OpenRouter harness for K0, A1, PS, CA
- [x] P4.03 | Mock tests of the ScaDS mode on all four arms plus faults (429, 401, missing usage) | w=2 | scope=core | who=L | done-when: all exit as designed, 0 real requests
- [x] P4.04 | The DeepSeek pilot protocol, `design/package-v5/inputs/main/DEEPSEEK-PILOT-PROTOCOL.md` (to create), written and committed before the first request: arms K0, A1, PS, CA; the 15 pilot tasks; one pass; pacing; the pass rules R1 (at least 90% of the 60 task-runs finish after one rerun), R2 (usage and cached tokens on every request), R3 (A1 wrong-call share under 20%, PS list readable in 90% of tasks, CA code runs in 90%), R4 (no arm at the cap on more than 20% of tasks); the price rule of P4.01; the stop rules and the request cap of P4.02; at most 10 requests per minute and one in flight | w=2 | scope=core | who=L | done-when: written (committed together with the audit fixes before the first request), sha recorded
- [x] P4.05 | AU2: audit of the harness diff and the protocol of P4.04 (see section 5) | w=2 | scope=core | who=A | done-when: report read, findings applied
- [x] P4.06 | DeepSeek pilot cell K0 (15 tasks); **preconditions: P0.05 (G0), P4.04 committed and P4.05 findings applied** | w=2 | scope=core | who=L | done-when: run finished, evaluation present
- [x] P4.07 | DeepSeek pilot cell A1 | w=2 | scope=core | who=L | done-when: same
- [x] P4.08 | DeepSeek pilot cell PS | w=2 | scope=core | who=L | done-when: same
- [x] P4.09 | DeepSeek pilot cell CA | w=2 | scope=core | who=L | done-when: same
- [x] P4.10 | Pilot analysed against R1 to R4; the pilot results note `design/package-v5/inputs/main/DEEPSEEK-PILOT-RESULTS.md` with counts only; the full-study decision D3 prepared | w=3 | scope=core | who=L | done-when: each rule has a number and a verdict
- [ ] P4.11 | D3 decided by the human | w=1 | scope=core | who=H | done-when: words recorded

### Phase 5. Analysis and write-up of the core study
- [ ] P5.01 | `main_analyze.py` extended with the additions (a) to (g) fixed in section 4 (nothing else): metric B, easy versus hard split, breakdown by tools needed and by app, cost per passed task, repricing sweep pooled over passes per model | w=4 | scope=core | who=L | done-when: runs on pass-1 data without error
- [ ] P5.02 | Extension tested on pass-1 data; no plan change from looking at results | w=1 | scope=core | who=L | done-when: output checked by eye against the cells
- [ ] P5.03 | AU4 (final): independent recomputation of the headline numbers | w=3 | scope=core | who=A | done-when: matches or explained
- [ ] P5.04 | The main results note (to create) with estimates and intervals per model, noise, loops, what is not claimed, and the limits of `design/package-v5/inputs/main/MAIN-STUDY-PROTOCOL.md` | w=4 | scope=core | who=L | done-when: every number traces to the numbers file
- [ ] P5.05 | AU6: claims audit | w=2 | scope=core | who=A | done-when: findings applied
- [ ] P5.06 | Records: `design/package-v5/18-e2e-readiness.md` status, `ops/STATE.md` (under 6 KB), `ops/DESIGN-DECISIONS.md`, `ops/OPEN-TASKS.md`; `tools/verify_workspace.py` shows only the known failures; large logs compressed; committed locally | w=2 | scope=core | who=L | done-when: the verifier summary is in the commit message
- [ ] P5.07 | Report to the human with the open decisions D2, D4, D5, D6 | w=1 | scope=core | who=L | done-when: report sent

### Phase 6. Group B: conditions and the thesis's own policy (only after D2; needs new words and a new AUTH; expand into cells then)
- [ ] P6.01 | D2 decided by the human; AUTH written | w=1 | scope=cond | who=H | done-when: row exists
- [ ] P6.02 | Hybrid H designed and its protocol committed (stage 1 predicts up to 20 tools; stage 2 lets the agent search for what is missing; **the tools array must not change during a task**, so found tools are returned as text and run through the call wrapper as in A1; loop and failure rules) | w=3 | scope=cond | who=L | done-when: committed before any run
- [ ] P6.03 | H implemented as a harness arm; mock-tested | w=4 | scope=cond | who=L | done-when: all faults pass
- [ ] P6.04 | AU5 audit | w=2 | scope=cond | who=A | done-when: findings applied
- [ ] P6.05 | H runs: two passes x three chunks x two models (12 cells) | w=36 | scope=cond | who=L | done-when: 12 done markers
- [ ] P6.06 | Size sweep at scale: tool sets of 60 and 120, one pass, both models (12 cells) | w=24 | scope=cond | who=L | done-when: 12 done markers
- [ ] P6.07 | Memory seeds on sibling tasks (tasks 2 and 3 of each scenario, 38 tasks per model) for A1 and, once defined, the code agent | w=8 | scope=cond | who=L | done-when: done markers
- [ ] P6.08 | Group B analysis, write-up and audit | w=6 | scope=cond | who=L | done-when: results note audited

### Phase 7. Group C: generality (each needs the named decision)
- [ ] P7.01 | Full DeepSeek study on ScaDS (only if D3 is yes; needs a new AUTH) | w=20 | scope=cond | who=L | done-when: protocol, runs, analysis
- [ ] P7.02 | GLM-5.3 on ScaDS, 2 requests per minute, reported as a separate route (only if D4 is yes) | w=20 | scope=cond | who=L | done-when: protocol, runs, analysis
- [ ] P7.03 | Held-out tasks (test_normal; only if D5 is yes; new AUTH; nothing from test_normal has been read so far) | w=30 | scope=cond | who=L | done-when: protocol, runs, analysis

### Phase 8. Close
- [ ] P8.01 | All other core items ticked; final `plan_progress.py --check`; final verifier run (only the four known failures); final commit (no push) | w=2 | scope=core | who=L | done-when: all checks pass
- [ ] P8.02 | Final report to the human (what was done, what is open, what is not claimed) | w=1 | scope=core | who=L | done-when: sent

## 7. Money, time and funds (estimates [S] from our own per-task bills)
Core runs left: **$22 to 25** (MiniMax about $6, GLM about $16 to 19; the GLM code-agent cost is the main unknown); credit asked for: $27. The driver runs cells one after another, so the wall time is about **18 hours** (about 9 per model at the observed single-stream rates; two drivers, one per model, could halve it, not planned). K0 (if D1): about $12, 6 hours. Group B: about $25 and some days of design and checking. DeepSeek pilot: free; about 700 requests (15 tasks x about 47 requests per task over the four arms, from the pilot's observed requests per task), against the cap of 900; 2 to 3 hours at 10 requests per minute or less. The driver starts a run only when the balance and the key's headroom each cover that run's estimate plus $1.00, so a run should not stop for lack of funds mid-way except by estimate error.

## 8. Risks and what we do
- **A provider error mid-run** (seen about once per large run): the unfinished tasks are rerun once, the first attempt is kept and excluded.
- **A looping task** (PS on GLM, `6c2c621_1`): reported as a failure mode, shown with and without it.
- **Noise**: two passes; differences smaller than the pass-to-pass spread are reported as not distinguishable.
- **Tasks everything passes**: success cannot separate arms where every arm passes; the "pilot 15" are reported alone (exploratory).
- **A change of the provider or a model being withdrawn** (MiniMax-M3 is already gone from ScaDS): a run is stopped, recorded, and the human told.
- **Spend**: ledger before every request, a stop at $0.75 per task, funds gate, hard caps in code; none of them is lifted without the human.

## 9. Change log (every edit of this plan that changes scope, weights or order)
- 2026-11-16: created. Scope changes and weights are fixed here.
- 2026-11-16 (later): **D1 = yes and G0 met** (INT-T-070: "yes add K0, I increased the cap"). Scope changes: P0.07, P3.01, P3.02, P3.03 moved from cond to core (weights unchanged: core is now 3 points per K0 cell, 18 for the six, plus the three small items). AUTH-040 amended: K0 added, new-spend limit $45.00 from ledger $17.4034 (hard cap 62.40, driver cap 62.00); the harness's cap constant was the only change in `v5_pilot.py` (the three finished cells ran with the earlier cap constant; no behaviour differs); pins updated; driver order now A1, PS, CA, K0 rotated in pass 1 (42 cells); K0 added to the pass-1 sanity gate (469 tools); offline tests updated (24 cells in pass 1) and ALL PASSED; `G0.json` written. **Honest note on funds:** the balance when the study was started was $35.90 (headroom $50.91), below the $38 target I wrote for K0 in the core: the estimate of what is left is $34 to 37, so the margin is thin and the driver may wait for more credit near the end; the amount of any shortfall will be told to the human. The done-when of P0.05 was rewritten for this reason (shown above), not left unmet.
- 2026-11-16: an outside review (pasted by the human) was checked against the files: its claims about the guard, the worktree and the driver bug (a cell marked done although a task crashed) were true. Applied: driver rewrite with offline tests (which also caught my own bug: a variable overwritten by a helper function), preflight, pins, backup script, protocol amendment, a separate harness file for the ScaDS mode, the relabelled "pilot 15 / other 42" split, K0 interleaving, items P1.05 and P2.40 (weights fixed now). Not applied as proposed: a manual pass-1 checkpoint file that stops pass 2 (replaced by an automatic sanity gate plus an advisory audit, so the study does not idle while nobody is present). The 42-task question is decided in the protocol as co-primary.
- 2026-11-16: AU1 (one audit agent, read-only) reported nine findings; all checked against the files and applied before the first commit: AU2 moved after the protocol it audits (P4.04 and P4.05 swapped); start rule G0 added (the human's message recorded as an intake; funds are never permission) and preconditions added to the cells; cap constants of both files named in P0.07; money figures made consistent ($27 credit, key limit $100, $110 with K0); analysis additions fixed in section 4 before pass-2 data exists; the price fallback aligned with AUTH-042; done-when tests for missing tasks and STOP PLAN handling written; P8.01 made non-circular; wording fixed (AU3 reserved, wall time, known failures defined, progress label).
- 2026-11-16 (later): AU2 reported ten findings on the ScaDS harness; all checked and applied before any request (cached-field record for R2, live clamps and a run lock, reference prices lowered, HTTP 400 stops the run, token-window pacing, usage-empty anomaly, base URL not stored, exact commands pinned in the protocol). Mock tests of the four arms and the 400, 402 and usage-missing faults pass. 2 of 8 audit launches used under AUTH-043 (AU1, AU2).
- 2026-11-16 (later): the first DeepSeek A1 attempt stalled for 30 minutes because the pacing used the wall clock, which AppWorld freezes inside a task (the OpenRouter harness already used the unfrozen harness clock). Found by checking the process (one long sleep, zero wake-ups), fixed in the ScaDS harness (harness clock, bounded waits), recorded in the protocol; the aborted attempt is kept aside. The audit AU2 did not catch it (it could not run the code); lesson recorded: the ScaDS pacing is now tested with a frozen clock.
- 2026-11-16 (later): the first K0 cell stopped after 20 of 21 tasks on an empty provider answer (no usage, no finish reason, 125 s): the resume helper only knew `finish_reason: error`, so the driver stopped instead of rerunning once. Widened (pinned file `ext_resume.py` changed, pins updated, offline test added, protocol amendment written); the key limit was raised to 120 by the human in the meantime (headroom $49).
- 2026-11-16 (later): the GLM code-agent cell stopped on two HTTP 502 errors in a row (provider). Helper widened for 5xx pairs (pins updated, offline test added, protocol amendment). Third provider-side variant seen in this study (error flag, empty answer, 5xx pair): the pattern is stable, so the driver restarts are routine and recorded each time.
- 2026-11-16 (later): a false alarm in the driver: after a rerun of two or more tasks it reported them "MISSING" (the task list was passed to the helper as one quoted string). The rerun itself had completed both tasks (checked in the run's records: no exception, 26 ok requests); the cell is complete (21 tasks) and was correctly marked done. Fixed in `main_plan.sh` (unquoted list), new offline test (two crashed tasks; 13 tests pass), the false `.missing` marker removed. The copy of the driver now running still has the cosmetic bug until its next restart; no data is affected. I had told the human the cell was complete before checking the rerun's records; it was, but the check should come first.
- 2026-11-16 (later): the DeepSeek pilot is finished: four cells, 60 of 60 task-runs finished, rules R1 to R4 all pass (results note written; counts only). Decision D3 (a full DeepSeek study) is the human's and is not started.
- 2026-11-17: **pass 1 is complete (24 of 24 cells, both models, A1, PS, CA and K0).** The automatic pass-1 gate refused to start pass 2 on one row: the known empty answer of the first K0 cell (a stopped task that was rerun and excluded from the analysis). The gate looked at rows of excluded tasks, which the analysis ignores: a false positive of my own check (`plan_preflight.py`, not a pinned file). Fixed to ignore rows of stopped or crashed tasks, an offline test added (14 tests pass), the real check now passes; the driver is restarted and starts pass 2. The gate otherwise did what it was built for.
- 2026-11-17 (later): pass-1 checkpoint (P2.38) done. The automatic gate passed; AU4 (an independent recomputation by an audit agent from the raw traces, its own script) matched all six model-arm cells on tasks (57), passed counts, bills, ratios to A1 and capped-task lists; I checked that exactly two tasks were excluded in pass 1 (both provider-side stops, both rerun and replaced). Pass-1 numbers are a checkpoint, not a result: the plan pools both passes. 3 of 8 audit launches used (AU1, AU2, AU4).
- 2026-11-17 (later): the GLM endpoint degraded during `m2-glm-ps-c0` (an error-flagged answer, then an empty answer inside the rerun) and the rule "rerun once" ended the plan. Rule extended (protocol amendment): a rerun stopped by a provider failure gets one more rerun after a 10-minute wait; a third stop ends the plan. Driver rewritten as an attempt loop, 16 offline tests pass. The driver was restarted and resumes the cell from its records (8 unfinished tasks).

