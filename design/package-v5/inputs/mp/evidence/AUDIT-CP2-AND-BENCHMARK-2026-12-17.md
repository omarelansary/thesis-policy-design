# Evidence auditor: checkpoint-2 audit of pilot P (commit 67e2c97) and benchmark reconsideration, 2026-12-17
Labels: [F] file or page; [N] run or computed by me; [I] interpretation. Worktree: /home/omar/Documents/thesis-memory (read-only for me).

## 1. What I checked myself
| Check | Result |
|---|---|
| All six test files, one process each, no bytecode written | 87 of 87 pass (assign 9, store 8, seed rules 11, surface 13, budget 21, harness 25; harness 167 s) [N] |
| `make_harness.py --check` | "v5_pilot_mp.py matches its generator" [N] |
| Frozen and protected files (v5_policy.py, tools/rq, inputs/rq, fixed_surface, v5_pilot_gb.py, config, REGISTER) between e6a7055 and 67e2c97 | unchanged [N] |
| Working tree after the tests | clean [N] |
| `mp_surface.py` read in full | tools array checked equal to A1's at construction; block = header + definitions (sorted names) at the start of the final user message; per-request check that only the block differs [F] |
| Not done by me | a line-by-line read of the 793-line generated harness and of every checkpoint-2 fix; the reviewer (RV-0030) read the hunks; the fixes are covered by the passing tests only |

## 2. Science issues to settle in the pre-registration (none is a code bug)
1. **Cross-arm cache warming (RV-0030 S10, left open).** All arms of one task share the head (tools, system, demos; about 5,000 tokens per RV-0030). A1 runs first, so a seeded arm's first request can be warm. Size [N, rough]: 5,000 x (1 - 0.23) = about 3,850 bill units, about 9% of an A1 task bill of about 42k (m6 errata); the simulated memory effect is -3% to +2%. **Proposed rule:** primary bill prices request 1 as fully uncached in every arm (a session starts cold in deployment, because the persona is in each task's system message: probe, 12-13% cross-user reuse); arm order randomised per task; raw cached figures reported as secondary. Later requests are warmed by the task's own request 1 in every arm, so only request 1 needs this.
2. **Price ratio of the provider.** Inferact vLLM: cached 1.34e-8 / uncached 5.8e-8 = 0.23 per token [F, OpenRouter endpoints list 2026-12-16]; reference r = 0.08 (DPR-0006); DeepSeek's own API about 0.02 (lit). Seeds stay in the cached part of every request, so a high r penalises seeding. **Proposed rule:** the bill is computed from logged tokens with the DPR-0006 equation at r = 0.08, with a sweep r in {0.02, 0.08, 0.23}; provider dollars are for the budget guard only.
3. **Store gate** (checkpoint-1 S4, still open): "any normal end" vs "success". Proposed: any normal end, because a deployed system does not know success (RV-0029 N2).
4. **Block mode:** defs as primary (plan); names only as an optional arm.
5. **Placebo header** says "Tools you used in earlier sessions" in placebo arms too (RV-0030 N10). Needed for a clean contrast; state it in the pre-registration.
6. **HTTP body test (S8):** a loopback test of the real JSON body is still worth building before the live run; low cost.
7. **Number of habit settings:** the plan's estimate ($4-10, about 8,400 requests) is for ONE population (one beta). Three betas would be about $12-30, above the $15 cap. See section 3.

## 3. Benchmark reconsideration
The question needs three things at once: (a) a returning-user habit not set by us; (b) executable tasks with automatic success scoring; (c) a large catalogue, so that on-demand search has a real cost.
| Benchmark | (a) habit not ours | (b) executable, automatic | (c) large catalogue | Source |
|---|---|---|---|---|
| AppWorld (current) | no: we construct it | yes | yes, 469 | m3, D6-APPWORLD-CHECK |
| VehicleMemBench | yes (natural); measured own 0.286 vs popularity 0.335 | yes, state match | medium, 111 behind a module meta-tool | RECURRENCE-RESULTS, BENCH-CHECK |
| PraxisMemBench | partly: 20 users x 25 ordered sessions; domains recur by design, rate unmeasured | partly: programmatic plus GLM-5 judge | no: about 8 tools per domain in examples; total not stated | BENCH-CHECK-2 |
| ATRBench | built in by its generator | no: one scored label per session | no: 74 tools | D6 review |
| MCP-Persona | no returning users | partly: LLM judge | yes, 139 | BENCH-CHECK |
| MemoryArena | no persistent users | unclear | no: 4-6 tools | BENCH-CHECK-2 |
| Real logs (SWE-chat, FreeInference) | yes, real | no outcomes | n/a | m2 |
[I] No candidate has all three; switching trades one missing piece for another. PraxisMemBench is the closest on (a) but fails (c), so "seed versus search" is not a meaningful contrast there.

**Recommendation [I]: keep AppWorld, change the framing, not the benchmark.** Two parts:
1. AppWorld measures the mechanism as a function of the habit strength we set (realised recurrence rho reported per user).
2. Real recurrence is taken from real logs (SWE-chat own top-3 coverage 0.43; FreeInference own 0.580 vs others 0.283), and the expected real-world effect is read off the AppWorld curve at that recurrence.
This turns "we built the habit" from a hidden weakness into the controlled variable. Within the $15 cap this needs a choice: one population at beta 8 (the only setting that matches SWE-chat's gated range and the only one where own history beats popularity in simulation, m3b and m3 errata), or two populations (beta 0 and beta 8) with a cap of about $25-30. That is the human's decision.
VehicleMemBench stays the one candidate for a later natural-recurrence replication; its offline numbers already predict no personal edge.
