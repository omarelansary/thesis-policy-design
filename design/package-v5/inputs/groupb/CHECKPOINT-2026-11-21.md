# Group B checkpoint: paused on an external infrastructure dependency (2026-11-21; AUTH-047)

**Status: PAUSED, not failed.** 28 of 30 cells are complete. The remaining work cannot run because OpenRouter no longer routes to the pinned provider (GMICloud) for either model. **Nothing is finalized: no results note, no audit, no conclusion.** The human decides when and how to resume (INT after this checkpoint: "I will explicitly authorize resumption or a change of approach"). No provider, model, price or setting was changed; no credit is being spent.

## What is complete (verified from the run records, 2026-11-21)
| Part | Cells | Tasks | State |
|---|---|---|---|
| H (hybrid), pass 1 and pass 2, both models | 12 | 57 per model and pass | complete |
| Memory seeds (M), both models | 6 | 38 sibling tasks per model | complete |
| KS-60, both models | 6 | 57 per model | complete |
| KS-120, chunks 0 and 1, both models | 4 | 39 per model | complete |
| KS-120, chunk 2, MiniMax | 1 | 3 of 18 done | **incomplete: 15 tasks not run** |
| KS-120, chunk 2, GLM | 1 | 0 of 18 done | **not run: 18 tasks** |

**The 33 unexecuted tasks (identifiable and resumable).** MiniMax, `g1-mm-ks120-c2`: `6c2c621_1 6c2c621_2 6c2c621_3 6171bbc_1 6171bbc_2 6171bbc_3 396c5a2_1 396c5a2_2 396c5a2_3 0d8a4ee_1 0d8a4ee_2 0d8a4ee_3 3ab5b8b_1 3ab5b8b_2 3ab5b8b_3` (the list is also in `local/gb-done/g1-mm-ks120-c2.missing`). GLM, `g1-glm-ks120-c2`: all 18 tasks of chunk 2 of `MAIN-TASKS.json`. Coverage if nothing more is run: KS-120 covers 42 of 57 tasks for MiniMax and 39 for GLM.

## The interruption, as an external dependency (not an experimental failure)
- **What happened:** from about 19:50 on 2026-11-20 every request to `minimax/minimax-m3` and `z-ai/glm-5.3` with the pinned provider returned HTTP 404 `No endpoints found` (OpenRouter's routing funnel lists the model's initial endpoints and GMICloud is not among them; for MiniMax 8 endpoints, for GLM 47). The cell before it (`g1-mm-ks120-c1`) had run normally minutes earlier. Whether an endpoint was removed or an account-level provider setting changed is **not known and not investigated** (the human handles it).
- **Incomplete tasks are not failures.** Six task attempts ended with an exception `NotFoundError` because the provider was unavailable (MiniMax chunk 2: two tasks in the first attempt, two in the rerun `-r2`; GLM chunk 2: two). They are **excluded from every count** with all their rows, like every stopped or crashed attempt in the earlier studies; none is a result about a design. Their billed requests (about $0.05 in all, MiniMax first attempt) stay in the ledger and out of the analysis.
- **Handling (protocol amendments of 2026-11-21 in `GROUPB-PROTOCOL.md`):** the failure class was added to the group B resume helper (`tools/ext_resume_gb.py`, two stop shapes), the MiniMax cell was closed as incomplete with its 15 tasks listed, no other provider was used, the driver stopped (`STOP PLAN`) and **no process or retry loop is running**.

## Data integrity (checked 2026-11-21)
- 31 group B run folders (30 cells plus one failed rerun attempt); **every run's recorded conditions equal the pinned ones**: harness hash, fixed-surface code hash, task file hash, prices (MiniMax 0.24/0.048/0.96, GLM 0.70/0.13/2.2), provider pin (GMICloud, no fallback), temperature 0, seed 100. **No run differs.**
- **No duplicated counted task**, no counted task outside its cell's list, the only missing tasks are the 33 above.
- Ledger (done lines) **$60.9666**; AUTH-047's new-spend limit is $30.00 from $44.1873: **$16.78 used, $13.22 remaining**. Balance $14.83, key headroom $19.84 (read-only call; no spend).
- **Preserved:** all work is committed on branch `v5-groupb`; the raw run records, logs and metadata (git-ignored, local) are archived: `~/Documents/thesis-run-backups/runs-20261121T101322Z.tar.gz` (410 MB, 72,192 files, sha256 `9d1c88a79a24...`, checksum verified). The numbers file `groupb-results.json` in this folder is a **local interim output** (partial data), not a result.

## Exact conditions for a safe resumption
1. **Routing restored:** `minimax/minimax-m3` and `z-ai/glm-5.3` route to GMICloud again for this account, **with no change** of provider, model, prices, settings or code (the preflight refuses a changed pinned file: harness, task file, helper, surface code, driver, preflight, both seed files).
2. **The human authorizes resumption** explicitly (spend: about $2 for the 33 tasks, within the remaining $13.22 of AUTH-047 and the account's balance).
3. **Remove the two marker files** of the MiniMax cell, and only these: `design/package-v5/inputs/pilot/local/gb-done/g1-mm-ks120-c2` and `.../g1-mm-ks120-c2.missing`. Do not touch the other markers; the 28 completed cells are skipped.
4. **Restart the driver:** `nohup design/package-v5/tools/run_scripts/groupb_plan.sh <progress file> > <stdout file> &` (it checks the gate and the pins first). It reruns only unfinished tasks: MiniMax chunk 2 as `-r3` after a 10-minute wait (its `-r2` attempt exists), GLM chunk 2 as `-r2`; a completed task is never rerun, a failed attempt stays excluded, and a task's rows are counted once (the analysis counts a task only from a run where it completed).
5. **After the cells finish:** verify 57 or 42 unique tasks as stated, then run `tools/groupb_analyze.py` (self-test first), finish `tools/groupb_results_note.py` (its sections 3 to 7 are not written), and run the two remaining audits of AUTH-047 (a recomputation and a claims audit). None of this has been done.

## Note of 2026-11-24 (AUTH-059): oversized logs compressed
31 files (`console.log` and `lm_calls.jsonl` above 4.5 MB in the group B run folders) were compressed losslessly (`gzip`; each checked by checksum against its original before the original was removed; 0 problems). Nothing the driver, the helper or the analysis reads was touched (`stats.json`, `evaluation.json`, `trace/calls.jsonl`, run metadata, markers). The active ledger `local/ledger.jsonl` (6.3 MB) stays uncompressed because the harness appends to it. The raw archive of 2026-11-21 holds the uncompressed originals.
