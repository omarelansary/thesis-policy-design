# Research map (canonical, living; a view over the records, not a record)

Last full reconciliation 2026-12-19 (lead, INT-T-165, INT-T-166). **Nothing here authorizes, decides or approves anything.** Every node points to the record that holds the evidence; if a node and its record disagree, the record wins and the node is corrected. Not yet independently audited (the consultant's audit is pending).

## How to read it (the tree is the file: open and fold the blocks)
- **Fold = `<details>` blocks** (GitHub, VS Code preview and most Markdown viewers fold them; the raw text is also a plain nested list). There is no second copy and nothing to regenerate: whatever is committed is what you see.
- **Node line** = `- [x|space] **Name (id)** · N: need · S: scientific status · O: operational status · → evidence`.
  - `[x]` operationally closed, `[ ]` not closed (active, blocked or not started: said in `O:`).
  - `N:` **core** = needed for the agreed plan or the initial answer; **opt** = optional investigation; **scope** = need depends on the open decisions G0a and G0b, so not countable yet; **cond** = conditionally promising: evidence points to a possible gain, reopen on the stated condition (named in the node); **defer** = unresolved and parked, never abandoned: evidence kept, reopening condition stated.
  - `S:` uses the roadmap's four words: *established* (within stated limits), *unresolved* (interval stated), *contradicted*, *open* (not tested). "No loss observed" is never "maintained" (`ops/RESEARCH-PRINCIPLES.md` rule 5). Closed is not "settled" (rules 2 and 8).
  - `→` paths are from the repository root, or from `design/package-v5/` when they start with a file or folder of it. `20 §4.1` = roadmap section 4.1. `mem:` = a path in the memory worktree (branch `v5-memory-phase`), checked there.
- **Ids are the existing ones** (`W-` ledger of `design/package-v5/20-research-roadmap.md` §4, `ER`, `WS`, `AUTH`, `INT-T`, `HYP`). This file adds none; a node's bold name is its key.

## How it stays current (the rules; the check enforces them)
1. **Same commit.** Whoever changes the record behind a node changes the node in that commit. Nothing is regenerated and nobody syncs by hand.
2. **Owners.** The file is cut into blocks `<!-- BEGIN owner=X -->` to `<!-- END owner=X -->`. `lead` owns the blocks of branch `v5-roadmap`; `memory` owns the memory-phase block, edited on `v5-memory-phase`. Edit only blocks with your owner name. Workstream subagents do not edit it: their hand-back names the status of each investigation (`S:`, `O:`) and the lead enters it.
3. **One line per node; never reflow.** New nodes go at the end of a block. Disjoint blocks and single lines are what make two branches merge without conflict; two owners never edit the same line.
4. **Check before commit:** `python3 -I ops/tests/map_cases.py` (structure, balanced blocks, unique names, status fields present, pointers exist, no conflict markers). Latest copy of another owner's block, without merging their branch: `python3 -I ops/tests/map_cases.py --pull memory v5-memory-phase` (add `--dry` to see the difference first). **The check itself warns when the memory block here differs from the committed copy on that branch**, so a stale block shows at every check; the lead pulls at the start of each session, whenever the check warns, and when the pilot ends. Live counts of a running job do not belong in a node: the node names the command that prints them.
5. Numbers here are only headline numbers already in a record, each with its pointer. If a node needs more, the record gets it.

<!-- BEGIN owner=lead -->
## Where we stand (read this if nothing else)
1. **Held-out result (RQ programme).** Exposing a model-predicted tool subset instead of search-on-demand: bill ratio against the default (A1) DeepSeek 0.919 [0.868, 0.975] (resolved cheaper), gpt-oss 0.904 [0.817, 1.006] (not resolved), GLM 0.709 [0.634, 0.792] (resolved cheaper). The frozen place-order check (E7) was mis-measured; with the corrected check DeepSeek is 0.897 [0.840, 0.959], still resolved, and the frozen statement that it did not survive E7 is withdrawn (post hoc amendment, both versions on record: `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md` section 8.1). No accuracy loss observed (lowest lower limit −0.012). No margin adopted, no non-inferiority claim. The frozen decision rule (per-model *selection* beats the default and exposure alone) was **not met**; that means its conditions are unmet, not that the policy failed. → C.
2. **Follow-ups of 19 Dec (AUTH-082):** a reasoning-off predictor is much cheaper per call but left the whole bill about unchanged on DeepSeek; the same configuration cost differently on two days (day-to-day drift is large); on GLM a static tool list against a same-day default is unresolved on the bill and modestly better on success, and the default itself drifted. → C.
3. **Memory pilot P (separate worktree)** is running under AUTH-089 and AUTH-090 (progress: the status command named in M); at 20 users × 7 sessions it can only report "unresolved" unless the effect is large. Offline, the room for any extra seed source on top of the policy is about 5 to 13% of its bill (analysis note 16.6, with the pilot's oracle arm as a second method). → M.
4. **Not tested at all:** real returning-user memory, long tool results, large catalogues, another benchmark, an end-to-end built mechanism. Most wait for two decisions: the accuracy standard (G0a) and the object of the claim (G0b). → D, E.
5. **Writing:** a first draft of candidate contributions and the claims each can bear exists for supervisor discussion, now with a novelty audit (`23-candidate-contributions-draft.md`, v3, challenged by the consultant); thesis chapters have not started. → F.
6. **Necessary, conditional, deferred (nothing abandoned).** Necessary: the held-out result and its limits (C), the pilot's audited result when it ends (M), your decisions G0a and G0b (E). Conditional (`N: cond`): memory seeds on top of the policy, predictor misses on gpt-oss. Deferred (`N: defer`): execution control, strategy memory, per-step history-aware lists as cache-safe appends. Each node says what would reopen it. → C, D.
<!-- END owner=lead -->

<!-- BEGIN owner=lead -->
<details open><summary><b>A. Foundations: the question, the bill, what exists (ER1)</b> · owner lead</summary>

- [x] **Programme question (root)** · N: core · S: question entered from the supervisor's spoken wording (no written wording from the professor in the workspace); working form for the RQ programme: can mechanisms be selected or combined by strength to cut total agent cost while keeping accuracy, and how; a simpler answer is acceptable · O: entered 2026-11-07 · → `requirements/THESIS_QUESTION.md`; `inputs/rq/PROGRAMME-2026-12-13.md`
- [x] **Bill equation and price ranges (DPR-0006)** · N: core · S: established: fresh + r × cached + 4 × output, r = 0.08 reference, swept · O: closed · → `11-price-ranges.md`; `13-literature-verification.md`
- [x] **W-15 Literature, landscape, benchmark register; W-12 SWE-chat; W-11 trace and power; W-31 null semantics** · N: core · S: landscape established; prior art for joint pre-execution selection *not found* in 6 searches (not "does not exist"); AppWorld chosen (469 tools) · O: closed (answered, or no consequential decision depends on it) · → `20 §4.1`; `15-landscape-memory-and-tool-loading.md`; `17-benchmark-register.md`
- [x] **W-01 Cost-side observational programme (D6 rounds 1 to 3d; round 4 W-17)** · N: core · S: established within its population (definitions about 5.4% of the pooled bill, 4.1 to 7.1, 267 free-gateway accounts); not established: the bill under a deferral harness, any accuracy effect · O: closed, answered; branch `v5-d6` merged 2026-12-06 · → `20 §4.1`; `inputs/d6/`
- [x] **W-03 University API reading (P0)** · N: core · S: no cache discount observable on six models (HYP-0020) · O: closed, answered · → `10-p0-university-api-reading.md`
- [x] **W-04 Probes R1 to R3 (all 469 tools against a subset)** · N: core · S: all tools cost 2.2 to 2.6 times the subset on MiniMax, about 1.5 on GLM; accuracy difference not visible in four runs, small ones not excluded · O: closed, answered for the cost ratio only · → `17-benchmark-register.md`
- [ ] **W-28 Behavioural response to menu size, large catalogue (ER4)** · N: scope · S: unresolved (logs bound effects only above about 50% per tenfold change of D) · O: blocked by G0b; a dossier item, not parked for cost · → `20 §4.4`

</details>
<!-- END owner=lead -->

<!-- BEGIN owner=lead -->
<details><summary><b>B. Mechanisms on AppWorld development tasks (ER2, ER3)</b> · owner lead</summary>

- [x] **W-05 P3 uninstructed search and stop rule** · N: core · S: models search unprompted; stop rule cut wasted requests 32 to 48% in-sample; the tools-array form untested · O: closed, answered · → `20 §4.1`
- [x] **W-06 P2 and P2b fixed-prefix offering** · N: core · S: no difference detected for most arms; HYP-0018 stays `proposed` · O: closed, answered for what was run · → `20 §4.1`
- [x] **W-08 P4 clearing old tool results (short tasks)** · N: core · S: ×2.06 on short tasks; accuracy difference not detected; long results untested · O: closed for short tasks (long results: D) · → `20 §4.1`
- [x] **Stage 0, A and C (cache layout; cost on dev tasks)** · N: core · S: text-appended definitions keep the cache, tool-array changes lose it; never-capped tasks at r = 0.08: H/A1 0.97 (DeepSeek) and 0.85 (gpt-oss), not resolved; DeepSeek whole-bill ratios are tail-driven (D5: capped tasks carry 51% of A1's bill) · O: Stage C closed 2026-12-13, audited · → `inputs/stagec/STAGE-C-CLOSURE-2026-12-13.md`; `inputs/e0e1a/`; `inputs/d5/D5-RESULTS.md`
- [x] **W-10 A0 stand-in H on DeepSeek** · N: core · S: bill 0.82 (0.69 to 1.01); accuracy +0.061 (+0.009 to +0.123), no loss shown, exploratory · O: closed, answered; replication is W-24 · → `inputs/a0/A0-RESULTS.md`
- [ ] **W-09 Comparative studies (main, DeepSeek, group B, D4, D5, K0 on GLM)** · N: scope · S: unresolved (designs 0.16 to 0.41 of all tools; PS, CA and the stand-in against A1 not resolved; K0 comparison depends on the cached price) · O: parked with a trigger, blocked by G0b · → `20 §4.1`; `inputs/main/MAIN-RESULTS.md`; `inputs/deepseek/DEEPSEEK-RESULTS.md`; `inputs/groupb/GROUPB-RESULTS.md`; `inputs/d4/D4-RESULTS.md`
- [ ] **W-34 and W-27 Catalogue size (60 and 120 tools; 33 KS-120 tasks missing)** · N: scope · S: dose-response partly measured, large-D corner not run · O: execution route lost (provider left); the requirement persists · → `20 §4.3`; `inputs/groupb/CHECKPOINT-2026-11-21.md`
- [ ] **W-13 ReAct re-send (call-count lever)** · N: scope · S: open (prefix re-read was 66% of all-tools bills; lever never analysed) · O: assessment finished on branch `v5-react-resend-assessment`; question blocked by scope question S8 · → `20 §4.1`

</details>
<!-- END owner=lead -->

<!-- BEGIN owner=lead -->
<details open><summary><b>C. The selection policy and its held-out test (RQ programme, AUTH-078 to 082; R1 to R6)</b> · owner lead</summary>

- [x] **Policy v0 built (WS1 control, WS2 exposure, WS3 configuration, WS4 protocol, WS5 harness)** · N: core · S: development evidence only (57 designer-seen tasks): control saves 14.8% out of fold on DeepSeek only, no safe rule on gpt-oss; no layout switching beats always-H; exposure = the predictor as run; v0 = DeepSeek exposure plus guard-safe control, gpt-oss and GLM exposure with control off · O: closed 2026-12-13 · → `inputs/rq/POLICY-V0-2026-12-13.md`; `inputs/rq/ws1/README.md`; `inputs/rq/ws5/README.md`
- [x] **Pilot on train tasks (AUTH-079, AUTH-080)** · N: core · S: implementation check and variance for sizing; the pre-freeze projection underestimated interval widths for gpt-oss and the policy-against-H contrast · O: closed · → `inputs/rq/PHASE-B-REQUEST-2026-12-13.md`; `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`
- [x] **Phase B held-out evaluation (AUTH-081; 139 scenarios, 417 tasks, one pass, frozen)** · N: core · S: see "Where we stand" 1; policy against exposure alone (DeepSeek) 0.973 [0.918, 1.037], not resolved; frozen rule not met · O: closed 2026-12-18, independently audited · → `inputs/rq/results/HELDOUT-RESULTS-2026-12-18.md`
- [x] **Corrections after unblinding (place_order flag; 33 ungraded tasks)** · N: core · S: DeepSeek accuracy +0.022 [−0.012, 0.054], gpt-oss +0.074 [0.012, 0.137], GLM +0.432 [0.360, 0.504]; post hoc, both versions reported · O: closed · → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`
- [x] **Deep analysis of the held-out runs (INT-T-161)** · N: core · S: the saving comes from removed turns (search turns on the design models, login loops on GLM) paid for by a predictor call; accuracy gains are rescues from a protocol failure of the default; control not shown to matter; 50 scenarios would not have resolved the design-model contrasts · O: closed, audited (sections 13 to 15 added afterwards, not audited) · → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`
- [x] **WS7 predictor recall screen (train and dev; predictor calls only)** · N: opt · S: reasoning-off DeepSeek recall 0.902 against 0.949 with reasoning, at about a quarter of the units per call; chosen · O: closed · → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`
- [x] **WS7 day-to-day drift (DeepSeek, same configuration on two days)** · N: opt · S: bill ratio 1.399 [1.103, 1.813], success −0.067 [−0.178, 0.056]; requests per task 13.5 to 21.0; same-time contrasts are trustworthy, cross-day ones are not · O: closed · → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`
- [x] **WS7 cheaper predictor on DeepSeek (90 tasks, same-day control)** · N: opt · S: unresolved: predictor bill 1,242 against 6,415 per task, whole bill 1.023 [0.942, 1.111]; the predictor is 3.9% of the bill that day; the agent-side rise is not explained by the dropped tools · O: closed as a run; scientifically unresolved, not needed by any decision named; closure is the human's decision · → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`
- [ ] **Execution control (the runaway guard): deferred, not abandoned** · N: defer · S: unresolved, not contradicted. Development: saves 14.8% [2.6, 27.1] out of fold on DeepSeek, 0 of 660 successes lost, when the default's capped tasks were 43% of its bill (51% in November, D5). Held-out: policy over exposure alone 0.973 [0.918, 1.037], accuracy +0.007 [−0.029, 0.044]; the rule fired on 36 of 412 tasks; a replay on the control-off runs saves 3.75% [2.1, 5.6] and cuts 9 of 339 successes; the held-out capped share was 24%. Not shown to matter in this period and route · O: parked, evidence kept. **Reopen if** (a) a same-day default shows a heavy runaway tail again, (b) a model or route shows a documented loop failure that exposure does not remove, or (c) an offline replay of a revised guard on logged runs loses no success; the error-loop signal (20 all-error requests; 0 of 38 gpt-oss runs that reached it succeeded) is the candidate to replay first · → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`; `inputs/rq/POLICY-V0-2026-12-13.md`; `inputs/d5/D5-RESULTS.md`
- [x] **WS7 static tool list on GLM (20 scenarios, 60 tasks) against a same-day default** · N: opt · S: unresolved: static against the same-day default bill 1.09 [0.83, 1.38], success +0.18 [+0.05, +0.32]; the default itself drifted between 14 and 19 Dec (bill 1.27 [1.09, 1.47]); predictor against static, each against its own same-day default: bill ratio of ratios 0.57 [0.40, 0.81], cost per solved task 0.27 [0.17, 0.40]; supported on GLM and unseen apps; a replay of a fixed list on the held-out logs gives 1.03 to 1.04 of the default (conservative, partly validated); open on apps the history covers · O: closed 2026-12-19, audit pending (AUTH-082 expires 2026-12-21) · → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`; `inputs/rq/ws7/README.md`
- [ ] **Does the DeepSeek saving depend on the period (default's runaway rate, route)? (WS7 deep, part A)** · N: core · S: open: policy/default bill 0.98, 0.92, 0.87 across thirds of the run (typical tasks alone 1.03, 0.91, 0.94); slope −0.26 [−0.42, −0.10], post hoc; cause not identified · O: not closed; the decisive check is the default and the policy on the same tasks on a second day, not authorized · → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`
- [ ] **Further follow-ups after the held-out result (repeat pass on DeepSeek; more passes on gpt-oss, about 300 scenarios' worth; an error-loop-only guard; a same-day policy arm on GLM)** · N: opt · S: open · O: not authorized; each needs its own authorization · → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`
- [ ] **R6 Condition dependence (route price, cache state, model)** · N: core · S: partly established: development-set sweeps and a held-out price sweep on one route; no second route · O: not started beyond the sweeps · → `inputs/rq/PROGRAMME-2026-12-13.md`; `inputs/rq/results/HELDOUT-RESULTS-2026-12-18.md`

</details>
<!-- END owner=lead -->

<!-- BEGIN owner=lead -->
<details><summary><b>D. Mechanisms and questions not yet tested (ER5 to ER8)</b> · owner lead</summary>

- [ ] **W-18 F3-lite: the simple rule and break-even reconciliation (ER5)** · N: scope · S: open (10 to 30 tools against 63 to 74 tools break-even difference) · O: not started · → `20 §4.2`
- [ ] **W-19 Term-resolved evidence memo (F2a to F2c)** · N: scope · S: open · O: waits for G0b · → `20 §4.2`
- [x] **W-07 P1 role memory** · N: core · S: about one search saved; bill estimates −16%, −5%, +16%, intervals include 0; falsifier undecided · O: closed, answered (not decided) · → `20 §4.1`
- [ ] **W-22 Seeds with real returning users (ER6; HYP-0016, HYP-0017)** · N: scope · S: open; adaptive seeding not falsified · O: blocked by G0b and real data (your logging holds n = 1); pilot P (section M) is the constructed-user substitute · → `20 §4.3`
- [ ] **W-21 Tool-result storage, recovery, compaction (ER7)** · N: scope · S: open (ceilings only) · O: blocked by G0b; test bed not chosen or piloted · → `20 §4.3`; `17-benchmark-register.md`
- [ ] **W-20, W-24, W-25, W-33 End-to-end built mechanism; contemporaneous re-runs; cache-mutation probe; full paired study** · N: scope · S: open · O: blocked by G0a and G0b · → `20 §4.3`; `21-controlled-experiments-conditional-designs.md`
- [ ] **W-23 A population for a tighter accuracy standard (ER3)** · N: scope · S: n/a until a standard exists · O: blocked by G0a · → `20 §4.3`
- [ ] **ER8 Generality (another benchmark, vendor-hosted deferral, real users)** · N: scope · S: open; one benchmark and one serving route so far · O: not authorized (commercial expenditure is not authorized for this programme) · → `20 §2.1`
- [ ] **W-29 and W-30 SWE-chat direction B, large-catalogue environments, thinking-level test and others** · N: scope · S: open · O: blocked by G0b · → `20 §4.4`
- [ ] **Memory seeds on top of the predictor (union of memory and predictor seeds)** · N: cond · S: open; room about 5 to 13% of the policy's bill (remaining search cost 12.8% DeepSeek, 4.9% gpt-oss, 5.8% GLM; the pilot's oracle arm 1.021 and 0.950 against the plain default); the three commonest missed tools added to every list: no gain · O: not run; a descriptive union is possible only for the 57 development tasks with stored stand-in predictor outputs. **Reopen if** the audited pilot P primary result excludes 1 for the strong-habit users, or real returning-user data beat the break-even hit rate in a catalogue where search and definitions weigh much more than about 13% of the bill · → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`; `20 §4.3`
- [ ] **Predictor misses and failures (gpt-oss)** · N: cond · S: unresolved: 80% of gpt-oss policy tasks have a missed tool; success 0.33 with a miss against 0.78 without; the policy's success advantage over the default is +0.26 without a miss and +0.03 with one (not causal; most of the gap on the other models is task difficulty) · O: offline cut done (16.7); reopen if a seed source is proposed that raises recall without raising the bill · → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`
- [ ] **Strategy memory (distilled lessons from past runs, the text-insight type of 2610.21571)** · N: defer · S: open; aimed at tasks that end without completing (about a third of the pilot default's bill per the consultant's interim look, not checked here; GLM's default loops in 55% of held-out tasks) · O: deferred; outside the memory scope as agreed (tool and call memory); reopen if the scope decision G0b includes history and result management · → `mem:design/package-v5/inputs/mp/evidence/lit/L1.md`
- [ ] **Per-step history-aware tool lists done as cache-safe text appends (TRACER type)** · N: defer · S: open; recomputing a tool array per step loses the cache (Stage A), a text-append version has not been priced by anyone we found; the published method reports tokens and accuracy, not bills · O: positioning and future work; no experiment proposed · → `inputs/e0e1a/STAGE-A-RESULTS-E0-E1A-2026-12-07.md`

</details>
<!-- END owner=lead -->

<!-- BEGIN owner=memory -->
<details open><summary><b>M. Memory phase, pilot P: does remembering a user's tools cut the bill? (worktree `thesis-memory`, branch `v5-memory-phase`)</b> · owner memory</summary>

Status set by the lead on 2026-12-19 from the memory worktree's records; corrected by the memory session on 2026-12-19 (19:40Z reading: `mp_driver.py status`, read-only).

- [x] **Offline study of what exists (M1 inventory to M5 challenge)** · N: core · S: established offline: AppWorld has no per-user signal (same user's earlier tasks 0.25 against random 0.27); simulated net bill effect of own history over the popularity list about −3% to +2% of the A1 bill (−6.6% to +3.3% under the measured-credit assumption); smallest effect a 20 × 7 pilot can resolve 13.8%, 21.5%, 29.0% (low, mid, high variance), so the pilot can only report "unresolved" unless the effect is large · O: closed; the M1 to M5 notes are in the consultant's scratchpad only, not in a repository (see G) · → `mem:design/package-v5/inputs/mp/evidence/DECISION-BRIEF-2026-12-16.md`; `inputs/d6/D6-APPWORLD-CHECK-2026-11-24.md`
- [x] **Decision brief and its audit; the human's choices (INT-T-152 to INT-T-169 there, before renumbering)** · N: core · S: n/a (decisions) · O: closed · → `mem:design/package-v5/inputs/mp/evidence/DECISION-BRIEF-AUDIT.md`
- [x] **Build of pilot P, five checkpoints (CP2 to CP5 audited, fixes applied)** · N: core · S: n/a (instrument) · O: closed · → `mem:design/package-v5/inputs/mp/BUILD-LOG.md`; `mem:design/package-v5/inputs/mp/evidence/BUILD-PLAN-P-2026-12-16.md`
- [x] **Smoke 1 and smoke 2 (plumbing only, no result), changes after them audited (859ed81, 94171e3)** · N: core · S: no scientific result by design · O: closed (AUTH-084, AUTH-085, AUTH-086) · → `mem:design/package-v5/inputs/mp/evidence/AUDIT-SMOKE2-2026-12-18.md`; `mem:design/package-v5/inputs/mp/evidence/AUDIT-94171e3-2026-12-19.md`
- [x] **Provider and price check (Inferact price rose; two cheaper providers failed the pre-set rule; stay on Inferact)** · N: core · S: n/a · O: closed (AUTH-088) · → `mem:design/package-v5/inputs/mp/evidence/PRICE-CHECK-2026-12-19.md`
- [ ] **Full run (plan sha 7f0a9c20, 3,107 task-runs, cap $35, report $20; confirmatory contrast m_own against m_plc; all others exploratory)** · N: core · S: no result yet · O: RUNNING under AUTH-089 and AUTH-090 (rows committed, d0d51c4): at 19:40Z step a1 done (147 of 147), primary-b8 245 of 480, 392 of 3,107 task-runs valid, $5.88 of the $35 cap, holds 0 of 8; the plan projects about $47, so the cap is expected to bite in the opt2 group (the human may raise it); one more stop for the b0 seed-plan hash. ID CLASH: AUTH-082 and INT-T-152 to 166 are used for different records on both branches; the memory ids are renumbered after the run ends, because tools and the pinned plan cite them · → `mem:design/package-v5/inputs/mp/full/OFFICIAL-PLAN-2026-12-19.md`; `mem:design/package-v5/inputs/mp/full/RUN-IN-PAUSES.md`
- [ ] **Pilot P analysis and the memory claim** · N: core · S: open · O: not started; interim looks read-only and labelled · → `mem:design/package-v5/inputs/mp/PREREGISTRATION-DRAFT.md`
- [ ] **Memory with real returning users; search ranked toward the user's earlier tools (L2 idea)** · N: scope · S: open · O: parked (INT-T-158 there) · → `20 §4.3`

</details>
<!-- END owner=memory -->

<!-- BEGIN owner=lead -->
<details open><summary><b>E. Decisions and blockers waiting on you (not the lead's to make)</b> · owner lead</summary>

Taken from roadmap §11 (2026-12-06); later answers were not re-checked, except that the RQ programme has run on estimation only with no margin adopted.
- [ ] **G0a, you alone: H1 the accuracy standard (routes J1 to J3; none recommended); H2 the timeline; H5 local logging start** · N: core · S: n/a · O: waiting for you; gates ER3 precision targets and every item marked scope · → `20 §11`
- [ ] **G0b, you with the supervisors: S1 to S10 scope questions; H7 a default if they do not answer; H8 the call-count lever** · N: core · S: n/a · O: waiting; you send the questions, the lead does not contact supervisors · → `inputs/supervisors/SUPERVISOR-SCOPE-QUESTIONS-2026-12-06.md`; `20 §11`
- [ ] **Your review of the held-out result: which claim to make (the lead's wording is a proposal), and which follow-ups, if any** · N: core · S: n/a · O: waiting for you · → `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md`
- [ ] **H10 pushes** · N: core · S: n/a · O: waiting; nothing pushed; the guard allows only the `v5-audit` push; the general review cycle of the roadmap was closed by you · → `ops/STATE.md`
- [ ] **Merging `v5-memory-phase` into the research branch** · N: core · S: n/a · O: not decided; the branch is 11 commits ahead and 34 behind `v5-roadmap`; id collisions to renumber then (AUTH-082, INT-T-161 to 165) · → `ops/AUTHORIZATIONS.md`

</details>
<!-- END owner=lead -->

<!-- BEGIN owner=lead -->
<details><summary><b>F. Writing and publication</b> · owner lead</summary>

- [ ] **Thesis text (chapters, figures, final analysis)** · N: core · S: n/a · O: not started in the repository; raw material: results notes, roadmap, design documents; scope fixed only after G0a and G0b · → `20 §6`
- [ ] **Supervisor material (deck, canonical page, one-pager)** · N: opt · S: n/a · O: exists as private artifacts per the consultant; not verified here; an untracked folder design/canon-proposal/ exists in this tree and is not a record · → (none committed)
- [ ] **Paper plan for ARR January 2027 (submission 4 Jan): A long (cost of dynamic loading once caching is billed, plus held-out policy), B short (runaway guard), C memory (later cycle)** · N: opt · S: n/a · O: not decided; the consultant's rule: policy resolved cheaper with accuracy loss bounded gives A, guard only gives B, nothing gives B or skip; requirements Limitations section, Responsible NLP checklist, OpenReview and ORCID for all authors · → `mem:design/package-v5/inputs/mp/evidence/PUBLISHING-PLAN-2026-12-18.md`
- [x] **Novelty check (consultant, 2026-12-18)** · N: opt · S: real-bill accounting not new; "changing tools breaks the cache" partly new as a controlled comparison; runaway guard weak; frozen held-out practice not new · O: closed; file is an uncommitted copy in the memory worktree · → `mem:design/package-v5/inputs/mp/evidence/NOVELTY-CHECK-2026-12-18.md`
- [x] **Novelty audit of the candidate contributions (lead, primary reading of six papers, 2026-12-20)** · N: core · S: unresolved: the idea of pre-selecting a tool list is published (Tool-Prune, CacheRouter, TRACER); our weight sits in the evidence grade (frozen, executable multi-step checker, three open-weight models, billed with cache, decomposition, bounds); the consultant's earlier notes corrected on TRACER cold start, ETAPP history and CacheRouter; the consultant's challenge found the audit too generous in six places and missing the K0 comparison (loading every tool, not an arm of the held-out test), all applied · O: closed 2026-12-20 (draft v3); sections 13 to 16 of the analysis note were spot-checked by the consultant (request ratios, predictor shares, premium, capped shares, replay 3.75%) but not fully audited · → `23-candidate-contributions-draft.md`; `inputs/advisor/convergence-2026-12-20/PRIMARY-READING-NOVELTY-2026-12-20.md`; `inputs/advisor/convergence-2026-12-20/CHALLENGE-OF-NOVELTY-AUDIT-3166f4c-2026-12-20.md`

</details>
<!-- END owner=lead -->

<!-- BEGIN owner=lead -->
<details><summary><b>G. Parallel worktrees and elsewhere (one line each; detail in their own records)</b> · owner lead</summary>

- [ ] **Worktree thesis-policy-design, branch v5-roadmap (this tree; mirrored by thesis-v5-audit after each commit)** · N: core · S: n/a · O: active (RQ programme, sections A to F) · → `ops/STATE.md`
- [ ] **Worktree thesis-memory, branch v5-memory-phase** · N: core · S: see M · O: active, owned by another session · → `ops/RESEARCH-MAP.md`
- [x] **Worktree thesis-d6, branch v5-d6** · N: core · S: see W-01 · O: closed; rounds 1 to 3d merged 2026-12-06; one later commit (round 4 addendum) not merged here · → `20 §4.2`
- [x] **Worktree thesis-react-resend, branch v5-react-resend-assessment** · N: scope · S: see W-13 · O: assessment finished 2026-11-10; no commits beyond v5-audit · → `20 §4.1`
- [x] **Side branches v5-slides and worktree-plan-review-fixes (under .claude/worktrees)** · N: opt · S: n/a · O: not active (AUTH-032; canonical-plan fixes of 2026-11-16) · → `ops/STATE.md`
- [ ] **Consultant sources not in any repository (M1 to M5 notes, M6 synthesis, decision-brief working files, literature folder)** · N: opt · S: n/a · O: open; they live in the consultant's session scratchpad and can be lost; the consultant makes no repository changes by role · → `ops/RESEARCH-MAP.md`

</details>
<!-- END owner=lead -->
