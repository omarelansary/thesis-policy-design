---
type: "intake-text"
id: "INT-T-152"
authorization: "AUTH-082"
supplied_by: "human (user), pasted as the first message of the lead session"
supplied_utc: "2026-12-16"
form: "message (pasted text written by the evidence auditor agent; byte-identical to /tmp/claude-1000/s/917952554576/scratchpad/mp/BUILD-PLAN-P-2026-12-16.md, sha256 5f318e89e102...)"
stated_nature: "Build plan for pilot P (seeded-memory harness), a proposal by the evidence auditor; it states the human's chat approvals of 2026-12-16."
caveats: "The text is an agent's; the approvals it reports were confirmed by the human in INT-T-153. The sources it cites live in a session scratchpad, not in the workspace."
body_sha256: "0cacda5aa9d3487954e09f3ebf5a1550a29a20b9f112854dd01e5fe7d1096ea9"
---
<<<BEGIN-VERBATIM
# Build plan for pilot P (paste as the first message of a session started in /home/omar/Documents/thesis-memory)
From the evidence auditor, 2026-12-16. Proposal; it authorises nothing by itself. The human accepted (in chat, 2026-12-16): building the harness now; running P later on OpenRouter; a price cap of $15 hard with a stop and report at $10. These chat approvals are not yet recorded in `ops/AUTHORIZATIONS.md` (the lead's job). Sources: `m1-inventory.md`, `m3-design.md` (+ errata section 10), `m3b-feasibility-corrected.md`, `probe/PROBE-RESULTS.md`, `DECISION-BRIEF-2026-12-16.md` (all under `/tmp/claude-1000/s/917952554576/scratchpad/mp/`).

## Hard rules for the build session
1. Build only. No model request, no spend, no network call to any model API during the build. Mock agent only.
2. New files only, inside the worktree. Do not edit `tools/v5_policy.py`, `tools/rq/**`, `inputs/rq/freeze/**`, `ops/`, `requirements/`, `config/` or `tools/fixed_surface/` (subclass it instead). A new arm name needs a harness copy, as group B did with `v5_pilot_gb.py` (m1:78).
3. Do not read phase B outcomes, test_challenge or test_normal task content, or `~/r3-work/aw-root-tn/`.
4. Use at most 1 worker for tests. Phase B is using about 8 GB of 11 GB (measured 2026-12-16 18:57); do not start parallel jobs.
5. Never print or log the API key. Do not run `pip install`, `git push/pull/fetch/clone/remote/config`.
6. One owner per file; list every new file in `BUILD-LOG.md` with its test.

## Components (m3:91-93, m1:75-80), each with an acceptance test
| # | Component | Acceptance test (no model) |
|---|---|---|
| 1 | Assignment generator: schemes B2 (personal habit, dial beta in {0,4,8}), A (app-family owner), null; task-disjoint solver; manifest plus SHA-256; seed and hash fixed before any run | Re-running with the same seed gives the same manifest hash. U=20, n=7 from the 147 train+dev tasks is feasible (m3 section 2). No scenario appears twice for a user, and the target scenario is never in a donor store. |
| 2 | Store builder from A1 run logs (events with route == "run"); open loop; gate sweep (any executed tool / success only) | Rebuilding from the same logs gives identical stores. Fixtures only; no real run data. |
| 3 | Seed rules: own_naive, own_gate (theta 0.35 / 0.5), own_task, plc_other (pool-wide earlier-sessions popularity top-m, per M3b), rand_same_apps, oracle | Rule outputs match the offline simulator `mp/m3b/sim_b.py` on a fixed fixture. |
| 4 | `SeededSurface(FixedSurface)`: tools array identical to A1's (15 core + `tools__search` + `tools__call`), seeds rendered as one text block in the first user message, names registered as shown so `tools__call` on them is not counted undiscovered | `tools_sha` equals A1's for every arm and task. |
| 5 | Run-driver copy that injects the block (a copy of `PilotAgent.initialize`, after `super().initialize(world)`) and logs per request: prompt, cached and completion tokens, seed tokens, searches, seeds called | Mock run: request 1 body under a seeded arm equals A1's body up to the block. Block goes immediately BEFORE the instruction text (the probe showed block-before-task is cacheable and block-after is not; in AppWorld the persona is in the per-task system message, so cross-session reuse is near zero either way; the placement is therefore a pre-registered choice, not a performance claim). |
| 6 | OpenRouter transport: base URL and key from the environment, provider pinned with fallbacks off, usage and cost logged, request counter and a hard stop at the dollar cap ($10 stop and report, $15 hard) | Unit test of the budget guard with fake costs. A dry run with the mock agent sends nothing. |
| 7 | Pre-run tautology report (m3:30): A1 success without memory; own and placebo reader scores; share of sessions with the scenario in history (0 outside scheme C); donor-store assertion; A1 success and bill by realised-recurrence band | Report generated from fixtures. The run is rejected automatically if the own reader is at ceiling and the placebo at floor. |
| 8 | Analysis wrapper: paired bill ratios and success differences by user cluster, with the smallest resolvable effect printed beside every estimate; estimation only, no pass/fail rule | Runs on synthetic results. |

## Pre-registration (written before any live run, hashed with the manifest)
- Arms: a1, m_own, m_gate, m_plc (pool-wide popularity placebo), m_rand, m_orac. Seeds go on A1 (not on H).
- Primary cell: m=3, K=3, theta 0.35. Primary contrasts: m_own/a1 and m_own/m_plc; the pilot reports estimates and the smallest resolvable effect, not a verdict (m3b: 13.8% / 21.5% / 29.0% at U=20, n=7).
- Labelled pilot and mechanism-level (E9): the habit is stipulated; realised recurrence is reported.

## Checkpoints
1. Components 1-3 with tests, then an independent auditor reads them against m3.
2. Components 4-6 with the mock byte-stability test, then the auditor.
3. Components 7-8, a mock end-to-end dry run at 1 worker, and a request-count and cost estimate with the real prompt sizes (price estimate currently $4-10; to be re-priced).
4. Stop. Hand the human the BUILD-LOG, test output and the estimate. The live run starts only after (a) phase B has finished (memory) and (b) the human gives a written go and the lead records an AUTH.

## Open items for the human (not blocking the build)
- B2 versus A as the primary scheme (m3:97 Q2): the build implements both.
- OpenRouter's `deepseek/deepseek-v4.1-flash-1214` is a dated version and may differ from phase B's model on the university route; results are labelled accordingly.
- Population: train+dev (designer-seen). A confirmatory pool does not exist; do not use test_challenge.
END-VERBATIM>>>
