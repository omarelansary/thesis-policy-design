---
type: "design-draft"
status: "DRAFT, NOT RUN: a procedure for step 0 of the human's run order. It is not a go. The smoke makes real model requests and needs the human's separate written go, a new AUTH row, a chosen provider and the key; none exists yet"
authorization: "AUTH-082 (build, offline); INT-T-157"
---
# Pilot P step 0, the smoke: procedure (written 2026-12-17, not run)

**Who and when.** [F, INT-T-157 section 4, the auditor's list] The auditor checks the provider on OpenRouter (free listing and a small cache probe) just before the go; the human gives the written go; the lead writes the new AUTH row and the go file; the build session (or the lead) then starts the commands below. [U] The smoke may start before phase B ends only if the human allows it: it needs about 750 MB for one harness process, and phase B is running six drivers.

**What it is.** One constructed user, 7 sessions (B2, beta 8), every arm (A1 and the twelve seeded arms: m_own, m_plc, m_rand, m_orac, m_gate, m_plc_gate, m_all, m_plc_all, m_task, m_gate70c2, m_plc_task, m_plc_own), with its own A1 (run folders `smoke-a1-*`, never mixed with the main A1). 7 A1 tasks + 12 arms x 6 measured sessions = 79 task-runs, about 1,070 requests, about 3.3 hours at one process (`python3 -B -I mp_estimate.py` arithmetic: 13.6 requests per task, 11 s per request). Expected cost at the three price rows: study list $1.11 [I]; Inferact as billed 16 Dec $0.97; as listed 17 Dec $0.70 (heavier pass up to $1.27, the m_all blocks add a little more; the hard cap of the smoke is set to $3 in its go file).

## Commands (run from `design/package-v5/tools/mp`; the key stays in `~/r3-work/.env`, never printed)
1. Manifest, one user: `python3 -B mp_assign.py --scheme B2 --beta 8 --nseed 2 --U 1 --n 7 --seed <the generator seed the human pre-registers> --out ~/r3-work/mp-smoke-manifest.json`
2. Plan: `python3 -B mp_driver.py make-plan --population smoke=$HOME/r3-work/mp-smoke-manifest.json --model <model> --provider "<provider chosen at go time>" --price <fresh,cached,output> --preset smoke --a1-scope manifests --chunk-tasks 3 --backup-dir $HOME/r3-work/mp-smoke-backup --out $HOME/r3-work/mp-smoke-plan.json`
3. The lead writes the go file (`phase` true, the new AUTH id, `report_at`, `hard_cap` 3, model, provider, base_url, arms, `task_file_sha256` from `prepare`, `m` 3, `block_mode` "defs", `max_requests_total` 0, price, harness sha256, expiry) and runs `mp_driver.py prepare --plan ... --state-dir $HOME/r3-work/mp-pilot` to print the hashes it needs.
4. Ledger and baseline (one GET /key): `python3 -B mp_driver.py init-ledger --plan ... --go-file ...` (`--print-only` shows the command first).
5. Run: `nice -n 10 python3 -B mp_driver.py run --plan ... --state-dir $HOME/r3-work/mp-pilot --go-file ...`. After the smoke's A1 the driver builds the store and the seed plan, writes `AWAITING-GO.json` and exits with code 10; the lead adds the plan's hash to the go file; start the same command again.
6. Forced stop and resume (the check that matters most): (a) during the first seeded wave press Ctrl-C once in the driver's terminal (the harness finishes its task, the driver exits with code 7), start step 5 again; (b) once, from another terminal `kill -9 <harness pid>` while a task is running, start step 5 again. The driver must run only the tasks with no valid record.
7. Reading: `python3 -B mp_smoke_report.py --plan ... --state-dir $HOME/r3-work/mp-pilot --out $HOME/r3-work/mp-smoke-reading.json`. Also run `python3 -B mp_genlookup.py --runs-root $HOME/r3-work/mp-pilot/runs --go-file ...` for the smoke generation ids (a network call without a model request; it belongs to the go).

## What the smoke checks (numbers for the human; no pass/fail threshold is applied by any tool)
- **Real cache share** of all prompt tokens and of request 1 per arm (the cold start of rule R1); a request-1 share far from 0 in the seeded arms but not in A1 means the seed block changes caching of the head; the audit expects 12-13% cross-user reuse of the persona [F, probe].
- **Latency** per request (mean, median, 90th percentile, maximum) against the 11 s assumed, and the share of 429s (the throttle). These set the real days of the full run.
- **Cost per task** from the provider's own `cost`, and billed over computed (the token-based bill R2): a ratio far from 1 means the price list in the harness is wrong.
- **Mechanical invariants:** one `tools_sha` in every request of every arm (the tools array is A1's); every ok request has `usage` and the pinned provider; no task has two valid records; every task settled or listed (valid, unplaceable seeds, given up).
- **Resume:** the report lists the driver's attempts with exit codes (7 after Ctrl-C; the kill shows as a run folder without evaluation) and that the final set has no duplicates.
- **Search log (INT-T-158):** `trace/searches.jsonl` has one row per `tools__search` call in every arm including A1: query as sent, the ranked list returned with the ranker's scores, the number of matches, the request index and the arm. Check that the row count equals the number of search events and that nothing in the results differs from what the model saw.
- **Many-tool arms:** the real size of the `m_all` and `m_plc_all` blocks in prompt tokens (request 1 of a seeded task against A1's) replaces the estimate of 3.5 characters per token used in `mp_blocks.py`.
- **Discovery:** `used_beyond_seeds`, `found_beyond_seeds`, `distinct_noncore_used` per task (the seeds are not a limit on the tools).
- **One harness process:** peak RSS from `stats.json` (744 to 758 MB in the mock runs) against the memory the machine has left.

## Not in the smoke
The A1 drift controls (INT-T-159) are not in the smoke: one control costs about $0.17 at the 17 Dec list, above the limit of $0.10 the auditor set. The smoke does check the retry-wait fields (`waits_before`, `waited_s` in `trace/calls.jsonl`) when a 429 happens.

## Stops that are not failures
Exit code 3 (hard cap, anomaly, wrong provider) stops the driver and goes to the human; a hold (5) waits and resumes; memory (6) waits. Nothing here picks a model, a provider or a threshold.
