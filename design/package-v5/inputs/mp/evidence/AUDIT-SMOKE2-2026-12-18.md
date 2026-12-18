# Audit of smoke 2 (pilot P, commit dff3adc on v5-memory-phase) - evidence auditor, 2026-12-18

Read-only. Recomputed from raw files: ~/r3-work/mp-pilot/ledger.jsonl, runs/smoke2-*/trace/calls.jsonl, runs/*/stats.json,
inputs/mp/smoke2/{seed-plan.json, analysis-seeds-blocks.txt, SMOKE2-RESULTS-2026-12-17.md, driver.log}, tools/mp/{mp_seed_rules.py, mp_resume.py, mp_estimate.py}.
No phase B file read. Labels: [F] recomputed/read, [I] interpretation.

## 1. Confirmed [F]
| Claim | Recomputed |
|---|---|
| No code change | dff3adc touches only records (inputs/mp/smoke2, evidence, ops, intake); no tools/ file |
| Ledger sha256 9de081d7...44d38, 8,613 rows | match |
| 4,300 ok + 6 failed, all pending resolved, only smoke2- ids | match (0 open pendings, 0 foreign ids) |
| $1.6925 ledger; billed = computed $1.6506 | match; max per-request diff 4e-9; difference = pessimistic estimates for 5x503 + 1x400 |
| Provider | Inferact vLLM on 4,300 of 4,300 |
| tools_sha | 9c9544714de2 with 17 tools on all 4,306 trace rows |
| Seeds per arm, shortfalls, placebo/own overlap, donor check 0 violations | match the seed plan |
| 400 not a seed effect | task 60d0b5b_3 in m_plc_task had 0 seeds; model emitted a second tool call named " string="; the harness answered only the first; provider refused the next request (unanswered tool_call_id); recorded exception None, terminated ended_without_complete, evaluated -> a valid failed record |
| Exit-1 start smoke2-m_all-w0-001 | empty console.log, empty trace, 0 ledger rows: no spend; tasks re-run in w0-002 |
| Smoke 1 data intact | mp-pilot-smoke1 and mp-smoke-backup ledgers both c8d24c32 |

## 2. Findings
- **T1 m_gate is a copy of m_own [F].** Same offers in 12 of 12 sessions; m_plc_gate = m_plc_own in 12 of 12; m_plc_own = m_plc in 11 of 12. Already stated in code: theta 0.35 "not a gate" (mp_seed_rules.py:8). Consequence [I]: the first optional group (m_gate, m_plc_gate) largely re-runs the primary pair; under a tight cap it spends money before m_all/m_plc_all and m_gate70c2. Value it does have: a same-seeds rerun measures run noise (roadmap W-31: same design twice, median |log| 0.078).
- **T2 placebo may offer the user's own tools [F]; recommendation keep [I].** plc_pool = the most popular tools in OTHER users' earlier sessions (mp_seed_rules.py:133-136). Overlap with the user's own tools is what a non-personalised "most popular" baseline does; that baseline is the standard comparator in top-N recommendation (Cremonesi, Koren, Turrin, RecSys 2010, doi 10.1145/1864708.1864721). Excluding the user's own tools would make the placebo unable to share a habit - the ShopWorld tautology the design itself rejected (m3-design.md:16). Report the overlap share per arm as a descriptive.
- **T3 m_plc_all 38% short [F]; smoke artefact [I].** With U = 2 the donor pool is one other user; the full plan has U = 20 per population (mp_estimate.full_plan default), pool = 19 users. The analysis already prints both seed counts per pair. No action.
- **T4 provider-400 ends score as task failures [F].** Rate 1 in 6,316 requests over both smokes; seen with 0 seeds. Pre-registration says "normal end or step cap, and an evaluation"; code counts any exception-free end (mp_resume.py:4). Recommend: list tasks ended by a provider 400 per arm and give each ratio with and without them (as F3 does for waits); align the pre-registration wording with the code. No harness change.
- **T5 cost [F/I].** Per task-run $0.0107 (smoke 1 $0.0081); full plan 3,107 task-runs (BUILD-LOG:133) -> about $33 at the smoke-2 rate, against the $35 hard cap: the cap is likely to bind near the last optional group.
- **T6 memory [F].** 5 memory-floor pauses with phase B running, no task lost. Full run after phase B, as already ruled.
- **S5 (from smoke 1) still open:** 5 tests assert ~/r3-work/mp-pilot does not exist; replace with "mock run does not change the live folder".

## 3. Verdict
PASS for safety, money and records. Full run may start after phase B, once T1/T4/S5 are handled and the human gives the go.
