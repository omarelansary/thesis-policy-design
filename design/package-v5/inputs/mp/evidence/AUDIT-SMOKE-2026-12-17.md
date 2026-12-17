# Audit: pilot P smoke run (17 Dec 2026, commit aa808d6)

Auditor: evidence auditor (memory phase). No repo change. Recomputed from the raw ledger (`~/r3-work/mp-pilot/ledger.jsonl`) and the call traces (`runs/*/trace/calls.jsonl`). The tests are run separately (`cp6-tests.log`).

## 1. The build's smoke reading: CONFIRMED by recomputation
| Item | Build report | Recomputed | Note |
|---|---|---|---|
| Requests ok / failed | 2,007 / 3 (503) | 2,007 / 3, all HTTP 503 "workers overloaded" | no 429 |
| Ledger spend | $0.6387 | $0.6387 | includes a pessimistic $0.027 for the 3 failed requests |
| Billed = computed | equal | $0.6121 = $0.6121; largest per-request difference 4e-9 (rounding) | provider = Inferact vLLM on all 2,007 |
| Ledger checksum | ledger.sha256 | matches (c8d24c32...) | 4,021 rows |
| Latency | mean 2.3, median 1.5, p90 4.2, max 25.4 s | 2.30 / 1.52 / 4.22 / 25.4 | |
| Cached share | 0.93 to 0.94 | 0.926 to 0.943 per arm | |
| Request-1 cached share | A1 0.27, seeded 0.68 to 0.985 | A1 0.267; seeded 0.683 to 0.985 | handled by R1 (request 1 priced uncached) |
| tools_sha | one value | one value (9c9544714de2) | the tool list never changed |
| Seeds | m_own 3.0; m_all 10.7 (max 22) | same | |
| Zero-seed arms | 5 placebos and m_gate70c2: 0 of 6; m_task 3 of 6 | m_plc, m_plc_own, m_plc_gate, m_plc_task, m_plc_all, m_gate70c2: 0 seeds in 6 of 6 sessions; m_task 0 in 3 of 6 | see 3 |

## 2. Safety checks
- No key-like string in the committed tree at aa808d6, in the run folders, or in the backup (count 0). No "authorization" or "cookie" in the traces.
- The stray file `tools/mp/key present (long)` is absent from the tree and from the history of every branch (`git log --all` on the path: none). It was 3 bytes.
- No file changed outside `inputs/mp`, `tools/mp`, `ops/` and `requirements/` since f661bf4.

## 3. Findings
- **S1 (important): the primary placebo was never live-tested with seeds.** With one user there are no donors, so `m_plc` (the primary control) and all the pool placebos offered 0 tools: in the smoke they behaved as A1 re-runs. Their offline tests pass, and m_own's block path ran live (shared renderer) [I], but the placebo seed source never ran against the live provider. Recommendation: a small second smoke with 2 users, limited to the zero-seed arms (5 placebos, m_gate70c2, m_task) plus the A1 they need. Rough size [I, from this smoke's $0.0081 and 77 s per task-run]: about 100 task-runs, about $0.8, about 2 h.
- **S2 (estimate): requests per task-run 25.4, against 13.6 assumed; cost per task-run in line.** The smoke cost $0.0081 per task-run against the plan's $0.0089 [computed from $0.6387 / 79 and $0.70 / 79]. The request count in the plan (42,150) is therefore too low by about 1.9 times [I]; the dollar estimate holds as far as 7 tasks can show.
- **S3 (time): about 2.8 days, not 5.4.** 77 s per task-run x 3,107 = 66 h [computed]. This assumes the same latency as on 17 Dec.
- **S4 (no effect reading):** with 1 user and 6 sessions, the per-arm request counts in this smoke are not evidence for or against memory. Do not quote them as a result.
- **S5 (code):** mp_driver.py make-plan gained --hard-cap and --report-at with a test. The full suite was not rerun by the build; the auditor reran it: see cp6-tests.log.
