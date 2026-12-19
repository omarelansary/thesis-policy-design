---
type: "design-draft"
status: "DRAFT, NOT A GO: the commands and the pause points of the full run of pilot P, prepared offline on 2026-12-19. Nothing here starts a run; the run needs the human's written go in the build session and a new AUTH row newer than AUTH-087"
authorization: "AUTH-087; INT-T-163 (the pause table is the evidence auditor's)"
---
# Pilot P, the full run in pauses (prepared 2026-12-19, not run)

All commands run from `design/package-v5/tools/mp`. The key stays in `~/r3-work/.env` and is never printed. `$PLAN` is the official plan, `$GO` the go file the lead completes from `GO-FULL-DRAFT-2026-12-19.json`.

## Before the start (checked offline on 2026-12-19; to be checked again at the go)
- `~/r3-work/mp-pilot` does not exist (checked 19 Dec); the smoke folders are `mp-pilot-smoke1` and `mp-pilot-smoke2`.
- Memory: available memory on 19 Dec was about 1.6 GB, below the plan's floor of 2,000 MB and below the 3 GB the tests need; jobs of another worktree (v5_policy.py, ws7 plans) were running. Not started by the build session; not touched. The driver waits (exit 6 after six hours) when memory is below the floor.
- The official plan exists since 19 Dec (`OFFICIAL-PLAN-2026-12-19.md`: generator seeds 20261219 and 20261220, plan sha256 `49d8df81...`); its task-file hashes are in the go-file draft. Still to do at go time: the auditor's fresh provider and price check (a change makes a new plan), the lead completes the go file (phase, auth, expires).
- No harness process of the build session is running.

## Order of commands
1. (Done offline on 19 Dec; repeat only if the provider or price change.) `python3 -B -I mp_driver.py make-plan --population b8=$HOME/r3-work/mp-full-manifest-b8.json --population b0=$HOME/r3-work/mp-full-manifest-b0.json --model deepseek/deepseek-v4.1-flash-1214 --provider "Inferact vLLM" --price 0.034,0.009,0.46 --chunk-tasks 5 --mem-floor-mb 2000 --backup-dir $HOME/r3-work/mp-pilot-backup --hard-cap 35 --report-at 20 --out $PLAN` (provider and price as the auditor's check at go time decides; the control seed 20261217 is the default).
2. `python3 -B -I mp_driver.py prepare --plan $PLAN --state-dir $HOME/r3-work/mp-pilot` prints the task-file and harness hashes (they must equal those already in the go-file draft; it writes task files under `mp-pilot/work`, so it belongs to the go, not to the dry checks).
3. `python3 -B -I mp_driver.py init-ledger --plan $PLAN --go-file $GO` (`--print-only` first).
4. Run one group at a time: `nice -n 10 python3 -B -I mp_driver.py run --plan $PLAN --state-dir $HOME/r3-work/mp-pilot --go-file $GO --stop-after-step <step>`; the driver ends with exit code 0 and `PAUSE: step <step> done`; the same command with the next step resumes.

| Pause | `--stop-after-step` | Why (health only) |
|---|---|---|
| P1 | `a1` | baseline complete; cost per task-run against the estimate ($0.0107, 27.2 requests, 81 s) |
| P2 | `primary-b8` | first memory arm; seed counts, cache, errors (the next start meets exit 10 until the seed-plan hashes are in the go file: that is a go-file step) |
| P3 | `ctl1` | primary pair finished; first drift control |
| P4 | `ctl2` | optional group 1 (m_all, m_plc_all) |
| P5 | `ctl3` | optional group 2 (m_task, m_gate70c2, m_plc_task, m_plc_own) |
| P6 | `ctl4` (or the cap) | the m_gate pair and the last control; end |

## At every pause (and nothing else)
`python3 -B -I mp_driver.py status --plan $PLAN --state-dir $HOME/r3-work/mp-pilot` and `python3 -B -I mp_smoke_report.py --plan $PLAN --state-dir $HOME/r3-work/mp-pilot --out <file>`; paste both. No `mp_analysis.py`, no bill ratio, no success rate. Report: dollars spent and projected total, task-runs done, failed requests by HTTP code, tasks ended by a provider 400, holds and memory pauses, cached share, one `tools_sha`, any exit code other than 0. Then wait for "continue". Nothing in the run folder is moved, renamed or cleaned while paused (the auditor reads it).

## Stop and tell the human at once
Any exit code other than 0 or PAUSE; ledger and provider differ by more than a few cents; more than 3 holds in a row (the plan ends the driver at 8; `status` shows the count); `tools_sha` changes; a task has two valid records; memory pauses repeat; the model, provider or price differ from the go file.

## Fallback (if the option is not wanted)
Start the driver without `--stop-after-step`, watch `driver.log` for the step end, press Ctrl-C once at a chunk boundary (the harness finishes its task, the driver exits with code 7), and start it again later (`SMOKE-PROCEDURE.md`, step 6).
