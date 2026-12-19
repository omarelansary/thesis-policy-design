# Research map (living, human-facing; a view over the records, not a record)

Last updated 2026-12-19 by the lead (INT-T-165). **Nothing here authorizes, decides or approves anything.** Every line points to the record that holds the evidence; if this file and a record disagree, the record wins and this file is corrected. Not audited.

## How to read it
- **Tree = indentation.** Four levels: programme question, then branch (A to F), then investigation, then (where one exists) its open sub-question. Stable ids are the existing ones (`W-` roadmap ledger, `ER` evidence requirements, `WS` workstreams, `AUTH`, `INT-T`). This file adds no ids of its own.
- **Checkbox = operational status.** `[x]` closed (reason given); `[ ]` not closed (active, blocked, or not started, said on the line). Closed is not "settled" (`ops/RESEARCH-PRINCIPLES.md` rules 2 and 8).
- **`S:` = scientific status** in the roadmap's four words: *established* (within stated limits), *unresolved* (interval stated), *contradicted*, *open* (not tested). "No loss observed" is never written as "maintained" (rule 5).
- **`→` = where the evidence is.** Paths are from the repository root; `20 §4.1` means `design/package-v5/20-research-roadmap.md` section 4.1.

## How to keep it alive (the only rule)
Change a line in the same commit that changes the record behind it, and nowhere else. One line per node; if a node needs more, the record gets the more, not this file. Check pointers: `grep -o '`[^`]*\.\(md\|json\|py\)`' ops/RESEARCH-MAP.md | tr -d '`' | sort -u | while read p; do [ -e "$p" ] || [ -e "design/package-v5/$p" ] || echo "MISSING $p"; done`

## Where we stand (read this if nothing else)
1. **One mechanism has been tested on held-out tasks:** exposing a model-predicted tool subset instead of search-on-demand. Bill ratio against the default (A1): DeepSeek 0.919 [0.868, 0.975] (resolved cheaper), gpt-oss 0.904 [0.817, 1.006] (not resolved), GLM 0.709 [0.634, 0.792] (resolved cheaper). No accuracy loss observed (lowest lower limit −0.012). No accuracy margin is adopted; no non-inferiority claim is made. → C below.
2. **The frozen decision rule was not met:** per-model *selection* (exposure plus a per-model control) did not beat exposure alone, and the control has no demonstrated function on held-out tasks. That means the rule's conditions are unmet, not that the policy failed. → `inputs/rq/results/HELDOUT-RESULTS-2026-12-18.md` §4.
3. **Follow-ups of 19 December (AUTH-082):** a reasoning-off predictor is much cheaper per call but left the whole bill about unchanged on DeepSeek; the same configuration cost differently on two days (day-to-day drift is large); the GLM static-list result is interim until its same-day control finishes. → C.4.
4. **Not tested at all:** memory and seeds with real returning users, long tool results, large catalogues, another benchmark, an end-to-end built mechanism. Most wait for two decisions that are yours and the supervisors' (G0a, G0b). → D, E.

## 0. Programme question
Can tool-access mechanisms be selected or combined according to their strengths to reduce total agent cost while maintaining accuracy, and how? A simpler answer (one configuration, or none better than the default) is an acceptable outcome. Working form, the owner's words. → `inputs/rq/PROGRAMME-2026-12-13.md` (head); `requirements/THESIS_QUESTION.md`; roadmap `20 §2` (what evidence would answer it, ER1 to ER9).

### A. Foundations: where the bill goes (ER1)
- [x] **W-01 Cost-side observational programme (D6 rounds 1 to 3d)**. S: established within its population (definitions about 5.4% of the pooled bill, 4.1 to 7.1, 267 free-gateway accounts); *not* established: the bill under a deferral harness, any accuracy effect. O: closed, answered. → `20 §4.1`; `inputs/d6/`
- [x] **W-03 University API reading (P0)**. S: no cache discount observable on six models (HYP-0020). O: closed, answered. → `10-p0-university-api-reading.md`
- [x] **W-04 Probes R1 to R3 (all 469 tools against a subset)**. S: all tools cost 2.2 to 2.6 times the subset on MiniMax, about 1.5 on GLM; accuracy difference not visible in four runs (small ones not excluded). O: closed, answered for the cost ratio only. → `17 §5`
- [x] **W-15 Literature, landscape, benchmarks; W-12 SWE-chat; W-11 trace and power; W-31 null semantics**. S: landscape established; prior art for joint pre-execution selection *not found* in 6 searches (not "does not exist"). O: closed (answered, or no consequential decision depends on it, named in the ledger). → `20 §4.1`; `15-landscape-memory-and-tool-loading.md`
- [ ] **W-28 Behavioural response to menu size, large catalogue (ER4)**. S: unresolved (logs bound effects only above about 50% per tenfold change of D). O: blocked by G0b; a dossier item, not parked for cost. → `20 §4.4`

### B. Mechanisms on AppWorld development tasks (ER2, ER3)
- [x] **W-05 P3 uninstructed search and stop rule**. S: models search unprompted; stop rule cut wasted requests 32 to 48% in-sample; the tools-array form untested. O: closed, answered. → `20 §4.1`
- [x] **W-06 P2 and P2b fixed-prefix offering**. S: no difference detected for most arms; HYP-0018 stays `proposed`. O: closed, answered for what was run. → `20 §4.1`
- [x] **W-08 P4 clearing old tool results (short tasks)**. S: ×2.06 on short tasks; accuracy difference not detected; long results untested. O: closed for short tasks (long results: D). → `20 §4.1`
- [x] **Stage 0, A and C (cache layout; cost on dev tasks)**. S: text-appended definitions keep the cache, tool-array changes lose it; never-capped tasks at r = 0.08: H/A1 0.97 (DeepSeek) and 0.85 (gpt-oss), not resolved; whole-bill ratios on DeepSeek are tail-driven. O: Stage C closed 2026-12-13, audited. → `inputs/stagec/STAGE-C-CLOSURE-2026-12-13.md`; `inputs/e0e1a/`
- [x] **W-10 A0 stand-in H on DeepSeek**. S: bill 0.82 (0.69 to 1.01); accuracy +0.061 (+0.009 to +0.123), no loss shown, exploratory. O: closed, answered; replication is W-24. → `inputs/a0/A0-RESULTS.md`
- [ ] **W-09 Comparative studies (main, DeepSeek, group B, D4, D5, K0 on GLM)**. S: unresolved (designs 0.16 to 0.41 of all tools; PS, CA, stand-in against A1 not resolved; K0 comparison depends on the cached price). O: parked with a trigger, blocked by G0b. → `20 §4.1`; `inputs/main/MAIN-RESULTS.md`; `inputs/deepseek/DEEPSEEK-RESULTS.md`; `inputs/groupb/GROUPB-RESULTS.md`; `inputs/d4/D4-RESULTS.md`; `inputs/d5/D5-RESULTS.md`
  - [ ] **W-34 / W-27 Catalogue size (60 and 120 tools; 33 KS-120 tasks missing)**. S: dose-response partly measured, large-D corner not run. O: execution route lost (provider left); the requirement persists. → `20 §4.3, §4.4`
- [ ] **W-13 ReAct re-send (call-count lever)**. S: open (prefix re-read was 66% of all-tools bills; lever never analysed). O: blocked by scope question S8. → `20 §4.1`

### C. The selection policy and its held-out test (RQ programme; AUTH-078 to 082) (R1 to R6)
- [x] **Policy v0 built (WS1 control, WS2 exposure, WS3 configuration, WS4 protocol, WS5 harness)**. S: development evidence only (57 designer-seen tasks): control saves 14.8% out of fold on DeepSeek with no safe rule on gpt-oss; no layout switching beats always-H; exposure = the predictor as run. O: closed 2026-12-13. → `inputs/rq/POLICY-V0-2026-12-13.md`; `inputs/rq/ws1/README.md`, `inputs/rq/ws5/README.md` (and ws2 to ws4 beside them)
- [x] **Pilot on train tasks (AUTH-079, 080)**. S: implementation check and variance for sizing; the pre-freeze projection underestimated interval widths for gpt-oss and the policy-against-H contrast. O: closed. → `inputs/rq/PHASE-B-REQUEST-2026-12-13.md` §1; analysis §13
- [x] **Phase B held-out evaluation (AUTH-081; 139 scenarios, 417 tasks, one pass; frozen)**. S: see "Where we stand" 1 and 2; policy against exposure alone (DeepSeek) 0.973 [0.918, 1.037], not resolved; frozen rule not met. O: closed 2026-12-18, independently audited. → `inputs/rq/results/HELDOUT-RESULTS-2026-12-18.md`
  - [x] **Corrections after unblinding** (place_order flag; 33 ungraded tasks): DeepSeek accuracy +0.022 [−0.012, 0.054], gpt-oss +0.074 [0.012, 0.137], GLM +0.432 [0.360, 0.504]. Post hoc, both versions reported. → analysis §8
- [x] **Deep analysis of the held-out runs (INT-T-161)**. S: the saving comes from removed turns (search turns on the design models, login loops on GLM) paid for by a predictor call; gains in accuracy are rescues from a protocol failure of the default; control not shown to matter; 50 scenarios would not have resolved the design-model contrasts. O: closed, audited (sections 13 to 15 added afterwards, not audited). → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`
- [ ] **WS7 follow-up runs (AUTH-082, expires 2026-12-21)**. O: one run still going (GLM same-day control). → analysis §15; `inputs/rq/ws7/README.md`
  - [x] **Predictor recall screen (train and dev; predictor calls only)**. S: reasoning-off DeepSeek recall 0.902 against 0.949 with reasoning, at about a quarter of the units per call; chosen. → analysis §15.1
  - [x] **Day-to-day drift (DeepSeek, same configuration, two days)**. S: bill ratio 1.399 [1.103, 1.813], success −0.067 [−0.178, 0.056]; requests per task rose from 13.5 to 21.0. Same-time contrasts are trustworthy, cross-day ones are not. → analysis §15.2
  - [x] **Cheaper predictor on DeepSeek (90 tasks, same-day control)**. S: predictor bill 1,242 against 6,415 per task, whole bill 1.023 [0.942, 1.111] against the same-day policy, unresolved: fewer seeds kept (71%) bought back by more search turns. → analysis §15.3
  - [ ] **Static tool list on GLM (20 scenarios, 60 tasks) against a same-day default**. S: interim; static is dearer than the earlier-day default (1.388 [1.016, 1.844]) with success 0.45 against 0.10 and below the policy's 0.77; the same-day control separates the effect from drift. O: active, control at chunk 19 of 20. → analysis §15.4
  - [ ] **Openings not yet authorized** (each needs your authorization): repeat pass of A1 and policy on DeepSeek; more passes on gpt-oss (about 300 scenarios' worth needed); an error-loop-only guard. → analysis §11, §13.3
- [ ] **Thesis statement for held-out evidence**. S: the lead's wording is a proposal ("exposure lowers the bill with no observed accuracy loss on every model tested; per-model selection not shown to add value"). O: waiting for your judgement. → analysis §9

### D. Mechanisms and questions not yet tested (ER5 to ER8)
- [ ] **W-18 F3-lite: the simple rule and break-even reconciliation (ER5)**. S: open (the 10 to 30 against 63 to 74 tool break-even difference). O: not started. → `20 §4.2`
- [ ] **W-19 Term-resolved evidence memo (F2a to F2c)**. S: open. O: waits for G0b. → `20 §4.2`
- [x] **W-07 P1 role memory**. S: about one search saved; bill estimates −16%, −5%, +16%, intervals include 0; falsifier undecided. O: closed, answered (not decided). → `20 §4.1`
  - [ ] **W-22 Seeds with real returning users (ER6)**. S: open; adaptive seeding not falsified. O: blocked by G0b and by real data (your logging holds n = 1). → `20 §4.3`
- [ ] **W-21 Tool-result storage, recovery, compaction (ER7)**. S: open (ceilings only). O: blocked by G0b; test bed not chosen or piloted. → `20 §4.3`; `17-benchmark-register.md`
- [ ] **W-20, W-24, W-25, W-33 End-to-end built mechanism; contemporaneous re-runs; cache-mutation probe; full paired study**. S: open. O: blocked by G0a and G0b. → `20 §4.3`; `21-controlled-experiments-conditional-designs.md`
- [ ] **W-23 A population for a tighter accuracy standard (ER3)**. S: n/a until a standard exists. O: blocked by G0a. → `20 §4.3`
- [ ] **ER8 Generality (another benchmark, vendor-hosted deferral, real users)**. S: open; one benchmark and one serving route so far. O: not authorized (commercial expenditure is not authorized for this programme). → `20 §2.1`; analysis §10
- [ ] **W-29, W-30 SWE-chat direction B, large-catalogue environments, thinking-level test and others**. S: open. O: blocked by G0b. → `20 §4.4`

### E. Decisions waiting on you (not the lead's to make)
Taken from roadmap §11 (2026-12-06); later answers were not re-checked here, except that the RQ programme has run on estimation only, with no margin adopted.
- [ ] **G0a, you alone:** H1 the accuracy standard (routes J1 to J3; no margin adopted, none recommended); H2 the timeline; H3 the ledger; H5 local logging start. → `20 §11`
- [ ] **G0b, you with the supervisors:** S1 to S10 scope questions (you send them; the lead does not contact supervisors); H7 a default if they do not answer; H8 call-count lever. → `inputs/supervisors/SUPERVISOR-SCOPE-QUESTIONS-2026-12-06.md`; `20 §11`
- [ ] **H10 pushes** (nothing pushed; the guard allows only the `v5-audit` push). The general review cycle of the roadmap was closed by you (`ops/STATE.md`). → `20 §11`
- [ ] **Which follow-up runs, if any, after the held-out result** (the openings in C). Each needs its own authorization. → analysis §11

### F. Elsewhere (not tracked here)
- **Memory phase (branch `v5-memory-phase`, pilot P):** owned by another session in another worktree. Its status is in its own `ops/STATE.md`. AUTH-082 is used on both branches for different things and needs reconciling at merge.
- **Housekeeping:** `ops/OPEN-TASKS.md`; known verifier FAILs are listed in `ops/STATE.md`.

## Why this form (the evaluation asked for)
- **Expandable HTML tree or app:** best for clicking, but a second copy that goes stale unless generated, is not diffable, and cannot be read in a terminal. Rejected.
- **Spreadsheet or tracker:** needs infrastructure, and the roadmap already is the ledger. Rejected.
- **Gantt or kanban:** status here is scientific, not schedule. Rejected.
- **Nested Markdown checklist (this file):** renders in the editor, in GitHub and in a terminal; diffs line by line; reuses the roadmap's ids and its two statuses. Chosen. If you want it clickable, any Markdown viewer folds the nested lists; no new file is needed.
