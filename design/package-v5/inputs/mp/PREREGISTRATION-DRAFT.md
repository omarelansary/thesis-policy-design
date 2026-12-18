---
type: "design-draft"
status: "DRAFT: nothing here is decided, approved or registered; the human decides every open item and the registration itself"
authorization: "AUTH-082 (build, offline); rules R1 and R2 and logging L1 to L4 come from the human's chat approvals, INT-T-156; the decisions of section 3 from INT-T-157 and the sections 5 to 7 from INT-T-158 and INT-T-159 (relayed by the auditor)"
---
# Pilot P: pre-registration draft (rules and open items), 2026-12-17

Label: pilot, mechanism level (E9). The habit of each constructed user is stipulated, not observed; realised recurrence is reported. Estimation only: no pass/fail rule,
no accuracy margin and no verdict is applied by any tool built for this pilot (INT-T-022; `tools/mp/mp_analysis.py`).

## 1. Rules the human approved (INT-T-156, "yes to the two fairness rules")
**R1. Cold start for every arm.** The primary bill prices the first successful request of every task as fully uncached (cached = 0), in every arm, because a real session
starts cold (AppWorld's persona is in each task's system message; probe: 12-13% cross-user reuse) and because the arm that runs later would otherwise get a warm first
request (RV-0030 S10; roughly up to 9% of an A1 task bill [N, auditor], against a simulated memory effect of -3% to +2%). Later requests use the measured cached tokens.
The raw measured figures are reported as secondary (`raw@r`). The order of the seeded arms is randomised per task, seeded and recorded (`tools/mp/mp_schedule.py`,
hash `schedule_sha256`); A1 runs first because the open-loop store needs it (recorded as `a1_first`). The request-1 cached share of every arm is printed beside every bill ratio.
**R2. Bill from tokens, one price list.** Primary bill per request = (prompt - cached) + r x cached + 4 x completion (DPR-0006), r = 0.08; r = 0.02 and r = 0.23 are
also reported (0.23 = Inferact as billed on 16 Dec, $0.0134 / $0.058; it stays a FIXED pre-registered value although the 17 Dec list gives 0.26; 0.02 about DeepSeek's own API). Completion tokens as the provider reports them; reasoning
tokens are recorded separately and not added. Provider dollars serve the budget guard and are reported beside, never as the primary bill.

## 2. Data kept for later (INT-T-156, "i would rather save data even if we wont use it now than loosing it")
- L1: every request in `trace/calls.jsonl` carries the provider's `usage` object verbatim, beside the extracted fields (built; test `test_l1_...`).
- L2: after a run, OpenRouter's own per-request record of every generation id is fetched into `trace/generations.jsonl` (`tools/mp/mp_genlookup.py`). It is a network call
  without a model request and without spend; it belongs to the live phase, needs the go file, and is not run in the build (tested with a fake response).
- L3: **the run folder `~/r3-work/mp-pilot` is backed up after each step of the run order** by the driver itself (`mp_backup.py`: incremental, never deletes, lock files skipped; the ledger, `stats.json`, `trace/`, `events.jsonl`, `evaluation.json`, the generation file, the driver state).
- L4: two stale comments of the source harness are corrected in the generated copy (provider name, old cap).

## 3. Decided after checkpoint 3 (INT-T-157, the human's words as relayed by the auditor; the table there is the auditor's reading)
| Item | Decision | Built as |
|---|---|---|
| Habit setting | scheme B2, beta 8 (strong) and beta 0 (none), two populations | `mp_driver.py` populations; manifests from `mp_assign.py` |
| Provider | NOT chosen now; chosen at go time after a fresh OpenRouter check (free listing and a small cache probe) | the go file names it; the harness refuses a different one |
| Block mode | full definitions | `--block-mode defs` |
| Store gate | "any normal end" | `mp_store.py` gate |
| Placebo header | the same header in all arms | `mp_surface.py` |
| m | 3 seeds OFFERED per session, NOT a limit on the tools a task may use (the tools array stays A1's two wrappers; the agent finds other tools by search). Saved: seeds offered, seeds called, tools found by search beyond the seeds, tools used beyond the seeds, distinct non-core tools used (task records) | `SeededSurface.discovery_report`; offline report of what other m would have covered (k = 1 to all): `mp_msweep.py`, reporting only |
| Optional arms | the six usable with B2: m_gate, m_task, m_gate70c2, m_plc_gate, m_plc_task, m_plc_own (m_plc_fam needs scheme A: not run); and, added on the human's yes (INT-T-158), `m_all` (every earlier tool of the user, no cap, own_naive's order) and `m_plc_all` (the pool placebo with the same number of seeds per session from other users' tools; shorter when the pool has fewer distinct tools, counted in the report); both run right after the m_gate pair, beta 8 before beta 0 | `mp_seed_rules.OPTIONAL_ARMS`, `UNCAPPED_ARMS`; driver step `optall-<pop>` |
| Request limit | none (`max_requests_total` 0, `--max-calls` 0); the dollar cap and AppWorld's 50-step task cap stay | `mp_budget.guard` |
| Seed that cannot be placed | record it and continue; the task counts as missing in that arm and is listed in the report | `SeedUnplaceable`; `mp_analysis` lists them |
| Dollar caps | HARD cap $35, the only stop; at $20 a spend report is written (`spend-report-20.json`) and the run CONTINUES | `mp_budget.report_level` |
| Run order | 0 smoke (1 user, all arms: `SMOKE-PROCEDURE.md`); 1 A1 once on all 147 train+dev tasks (shared by both populations); 2 beta 8 primary arms (report, continue); 3 beta 0 primary arms; 4 optional arms in the order revised 2026-12-18 (section 8, T1): m_all and m_plc_all; then m_task, m_gate70c2, m_plc_task, m_plc_own; then m_gate and m_plc_gate LAST; beta 8 before beta 0 within each group | `mp_driver.py` steps |
| Resources | resumable code and runs, little RAM: one harness process at a time (lock file), memory floor before every task, chunks of at most 5 tasks, retry of throttled requests, a hold and a clean exit after a long streak | `mp_resume.py`, `mp_resources.py`, harness hunks |

**Which record counts (analysis rule, fixed before any data):** per task and arm, the first complete record in order of run start: **an exception-free end (`mp_resume.VALID_EXC`: no exception, or the task cap) that has an entry in `evaluation.json`**. This includes a task ended by the agent without completing it, and a task ended by a provider HTTP 400 (scored as it ended, a failed task; section 8, T4); later complete records are listed as unused and never averaged. A task whose seeds could not be placed counts as missing in that arm and is listed; a task given up after three failed attempts is listed. The shared A1 serves both populations and the stores of both.
**Seed-plan hashes:** they exist only after the shared A1 run, so the go file cannot carry them at the start: the driver pauses (exit 10, `AWAITING-GO.json`) until the lead adds them to the go file. This is a go-file step, not a change of design.

## 4. Still open (the human decides; each is also in `BUILD-LOG.md`)
1. The written go, the new AUTH row, the provider (after the auditor's check), and whether the smoke may start before phase B ends.
2. The official generator seed(s), the pre-registered manifest hashes, and the model and price lines of the go file.
3. B2 vs A as the primary scheme is settled for this run (B2); scheme A and `m_plc_fam` are not run.
4. The L2 idea (search results ranked toward the user's earlier tools, no added tokens; ceiling from A0, `A0-RESULTS.md:20`) is a HYPOTHESIS for an OFFLINE replay on the pilot's search logs after the run; it is not built or run in pilot P, and whether it becomes a HYP record is the lead's and the human's call (INT-T-158).

## 5. Search log (INT-T-158, "save searches"; data kept, nothing about the search changes)
For every `tools__search` call in every arm (A1 included) the harness appends one row to `trace/searches.jsonl`: the task, the arm, the request index, the step, the query as sent (not truncated), the ranked list exactly as returned to the model (name and the ranker's BM25 score, in order), the number of matches and the hash of the result text. The ranker is the benchmark's BM25 computed by a subclass with identical order and ties (tested); the tools array and every result text are A1's.

## 6. Contrasts named before any data (F1, CP4 audit; INT-T-159)
Computed by default, each with the realised seed counts of both arms printed beside it: every arm against A1 (`x/a1`), and the matched pairs **m_own/m_plc** (the plan's primary pair), **m_own/m_plc_own** (count-matched), **m_gate/m_plc_gate**, **m_all/m_plc_all** (m_plc_all can come up shorter than m_all when the pool has fewer distinct tools) and **m_task/m_plc_task**. A pair is computed only when both arms ran. The own-versus-placebo pairs run in the same step with a random arm order per task, so provider drift between steps does not enter them; the arm-versus-A1 contrasts of later steps do, which is what section 7 measures.

## 7. A1 drift control (F2, CP4 audit; the human said yes, INT-T-159) and retry waits (F3)
- **Fixed control set:** 20 train+dev tasks drawn once by a seeded random draw from the 147 (`mp_driver.draw_control`; the draw reads no outcome; seed **20261217, final** (the human accepted it, 2026-12-18, INT-T-162; not chosen on outcomes); the list and its hash are part of the plan hash `plan_sha256`).
- **Control runs:** A1 re-run on exactly these tasks four times, after `primary-b0` (both primary populations done), after `optall-b0`, after `opt2-b0` and after `optgate-b0` (the end; order revised 2026-12-18): steps `ctl1` to `ctl4`, run directories `ctl<j>-NNN`, same harness, settings and provider as the main A1, resumable like every step. They are NEVER the A1 baseline of any store, seed plan or contrast. Not in the smoke (one control costs about $0.17 at the 17 Dec list).
- **Analysis:** per control j, control_j / original A1 on the same tasks (R1 cold start primary, the r sweep beside, task-level bootstrap interval), the request counts, cached shares, 429 share of attempts and tasks with a retry wait; printed beside every arm-vs-A1 contrast of the arms that ran before control j. Estimation only: no correction is applied and no threshold is used. If the hard cap ends the run first, the controls not reached are listed as not run.
- **Retry waits:** the harness records `waits_before` and `waited_s` on the first good request after a retry wait. The analysis prints per arm the number of tasks with a wait and gives every bill ratio also without the pairs in which either side waited (sensitivity, secondary). A wait of 70 to 600 s can let the provider's cache expire, so the next request of that task is billed uncached in that arm only; rule R1 covers request 1, not this.
- **Cap:** hard cap $35, report at $20. **Decided 2026-12-18 (INT-T-162): the cap may cut the LAST optional group, now the m_gate pair (m_gate, m_plc_gate)**, whose seeds equal m_own's (section 8, T1); ctl4 follows it and is listed as not run if the cap comes first. At the rate measured in smoke 2 the whole plan costs about $33.2 (section 8).

## 8. Changes after the audit of smoke 2 (INT-T-162, AUTH-086; the human: "Accept all four (Recommended)"; the evidence auditor's findings T1 to T6 are in `evidence/AUDIT-SMOKE2-2026-12-18.md`)
Decided from the deterministic seed plan and the smoke's records of what each arm offered, **before any outcome of the full run**; none of them is decided by results.
- **T1, run order.** In all 12 of 12 measured sessions of smoke 2, `m_gate` offered exactly the tools of `m_own` (theta 0.35 is "not a gate", `mp_seed_rules.py:8`), and `m_plc_gate` equalled `m_plc_own` in 12 of 12 (`m_plc_own` equalled `m_plc` in 11 of 12). The m_gate pair therefore mostly repeats the primary pair; its one use is a same-seeds rerun, which measures run noise. It moves from the first optional group to the **last**. New order: A1; primary b8, primary b0; ctl1; m_all + m_plc_all (b8, b0); ctl2; m_task, m_gate70c2, m_plc_task, m_plc_own (b8, b0); ctl3; m_gate + m_plc_gate (b8, b0); ctl4. Step ids: `a1`, `primary-<pop>`, `ctl1`, `optall-<pop>`, `ctl2`, `opt2-<pop>`, `ctl3`, `optgate-<pop>`, `ctl4`. Analysis contrasts are unchanged (all matched pairs are computed whether or not the last group is reached).
- **T2, the placebo is unchanged** (`plc_pool`: the most popular tools in other users' earlier sessions of other scenarios). In smoke 2 the placebo seeds were all from the other user, but 27 of 35 `m_plc` seeds were tools the user had also used. That is what a non-personalised "most popular" baseline is (the standard comparator in top-N recommendation: Cremonesi, Koren and Turrin, RecSys 2010, doi 10.1145/1864708.1864721); excluding the user's own tools would make the placebo unable to share a habit, the ShopWorld tautology the design rejected (`ref/m3-design.md:16`). **The analysis prints, per arm, the share of the seeds offered that are tools the user also used in an earlier included session** (`mp_analysis.own_tool_overlap`; descriptive; from the seed plan and the store, no outcome).
- **T3, `m_plc_all` shortfall:** with 2 users the pool was one other user and `m_plc_all` offered 38% fewer tools than `m_all`; the full plan has 20 users per population (pool of 19). The analysis prints both seed counts per pair (F1). No change.
- **T4, tasks ended by a provider 400.** A provider HTTP 400 as the last request of a task (smoke 2: a dangling tool call after the model's malformed call; 1 in 6,316 requests over both smokes, 0 seeds) ends the task as a failed task; it is a valid record by the rule above and stays in the primary ratio. **The analysis lists these tasks per arm and gives every contrast ratio also without the pairs in which either side ended so** (sensitivity, secondary), as for retry waits. The harness is unchanged.
- **Control seed:** 20261217, final.
- **Cap:** hard cap $35, report-only level $20; the m_gate pair is the group the cap may cut.
- **Estimate.** At the rates measured in smoke 2 ($0.0107 per task-run on the ledger, 81 s per task-run at one process, 27.2 requests per task-run; the DeepSeek study's 13.6 requests underlies the earlier model) the 3,107 task-runs cost about $33.2 and take about 2.9 days; this is below the $35 cap by $1.8, so the cap is likely to bind near the last group if prices or requests per task rise. Smoke 1 (1 user) gave $0.0081 and 77 s.
- **Tests (audit S5 of smoke 1).** The tests no longer require `~/r3-work/mp-pilot` to be absent; they require that a mock run leaves the folder, if it exists, unchanged (list with sizes and modification times before and after, `mp_livecheck.py`).
- **Folders.** Smoke 1's state folder is `~/r3-work/mp-pilot-smoke1`, smoke 2's is `~/r3-work/mp-pilot-smoke2` (ledger sha256 9de081d7...44d38), their backups `mp-smoke-backup` and `mp-smoke2-backup`; the full run starts in an empty `~/r3-work/mp-pilot`.
- **Start.** The full run starts after phase B has ended (the human's answer) and after the auditor's audit of these changes; it needs the human's go and a new AUTH.
