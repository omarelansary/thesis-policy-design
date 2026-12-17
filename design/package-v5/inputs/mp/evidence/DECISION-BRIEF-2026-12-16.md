# Memory phase: decision brief (one page), 2026-12-16 (v2, after independent audit)
Written by the evidence auditor for the human. Proposal only; nothing here is authorised or approved. The audit report is `DECISION-BRIEF-AUDIT.md` (an independent agent checked every number; its 12 corrections are applied). Labels: [F] stated in a stored file or fetched page; [N] measured or computed by us; [I] interpretation. Paths are inside `/tmp/claude-1000/s/917952554576/scratchpad/mp/` unless marked REPO (= `/home/omar/Documents/thesis-policy-design`). m6 = `m6-synthesis-and-authority-draft.md`.

## The question
Can the thesis say something sound about memory (offering a returning user's earlier tools up front), and does anything more have to be run first? ("Decision 3" below is the number we used in chat for the stop-here statement; it is not numbered in the files.)

## What the evidence says
| # | Finding | Source | Label |
|---|---|---|---|
| 1 | On real developer sessions (SWE-chat), seeding earlier-loaded tools changes the bill by about 0 ± 0.5%. Claude Code-like harness, deferred-tool loads; the source says the accounting is itself uncertain at this size. | REPO `ops/DESIGN-DECISIONS.md:1001`; m6:11 | [F], exploratory |
| 2 | In AppWorld a user's other tasks predict their needs about as badly as random tasks (0.25 vs 0.27). Only template siblings (other people) match, at 0.97. | m6:9; REPO `design/package-v5/inputs/d6/D6-APPWORLD-CHECK-2026-11-24.md:15-18` | [F] |
| 3 | In a simulation of constructed users (stipulated habit strength), a popularity list built from all earlier sessions covers 0.29 to 0.34 of needs. A user's own history matches it at moderate habit and beats it only at strong habit (+0.06 to +0.07) or with a gated rule at low coverage. | `m3b-feasibility-corrected.md:25,114`; re-checked by an independent reimplementation (`m5b/`) | [N], simulation |
| 4 | Simulated net bill effect of own history over the popularity list: about −3% to +2% of the A1 bill (up to +4% at best; −6.6% to +3.3% under the measured-credit assumption). Smallest effect a 20-user × 7-session pilot can detect: 13.8% / 21.5% / 29.0% (low/mid/high assumed variance). With 147 tasks, 11–12% only under the low-variance assumption (18–25% mid/high). | `m3b:77,82,85,118`; `m4-power-population.md:81` | [N], simulation; variances are assumptions |
| 5 | VehicleMemBench (the only one of the two benchmarks with a returning-user structure): own sibling queries cover 0.286 of a query's tools, random 0.225, popularity list 0.335. MCP-Persona has no returning-user design, so it adds no recurrence test. Gold calls only; the gold answers were read. | `recur/RECURRENCE-RESULTS.md:9-12` (re-run by the auditor) | [N] |
| 6 | Cache probe (OpenRouter, one provider, synthetic): a seed block placed before the task text is cached for the same user's next task (98%); after the task text only the roughly 770 block tokens are uncached (88% reused). With the persona in the system message, a different user reuses 12–13% of the prompt. Same-user steps were about 3 s apart (lifetime over real session gaps untested); cells have 1–4 readings. | `probe/PROBE-RESULTS.md:16-26` (recomputed from the raw logs) | [N] |
| 7 | The earlier AppWorld live memory tests (P1, group B) put seeds in the tools array, which can lose the cache (not for end-of-array seeds in our probe, finding 6). So the group B memory result is not a clean test of the intended design. Other earlier pilots (name list in the prompt, D6 notes) were not AppWorld live tests. | m6:8; `v5_policy.py:678,695`; `p1_memory.py:194` | [F] |

## What the evidence cannot say
- No fair negative or positive has been shown. No rule for "fairly shown negative" exists, and the earlier P1 pilot had 33 of 64 planned sessions (m6:10).
- Own history cannot be separated from popularity or role memory in AppWorld, because AppWorld has no per-user habit (m6:9, m3b:24). Any test there needs a constructed habit and tests the mechanism only.
- No memory-seeding result exists for the seed-block-in-user-message layout on the university route; the cache probe and SWE-chat come from other stacks.
- No source found in the literature search supports a dollar saving of about 80% from offloading tool results with the cache counted and accuracy kept. The 80% figure is the provider's prompt-cache effect (`lit/00-EVIDENCE-SUMMARY.md:29,43`).

## Decision 3 (yours): options
| Option | What it means | Cost | What it gives |
|---|---|---|---|
| S: stop here | The thesis states that memory was estimated offline and not tested live, with the evidence above and the smallest effect that could have been resolved. (The charter already says the initial answer states memory is untested either way.) | None | Honest and complete on what is known. Weakest on REQ-J22-01: "memory must not stay switched off, it must be tested properly in the right place" (REPO `requirements/REGISTER.md:136,175`; a student answer given for the supervisor). |
| P0: real-route cache check only | A small cache measurement on the route phase B uses; no seeds, no accuracy. Needs your authorisation. | Small; to be priced | Closes the one question the probe could not (cache on the real route). m6:33 calls it the cheapest informative step. |
| P: small labelled mechanism pilot | Constructed users, 20 × 7 sessions, starting with P0. Needs your authorisation, a route and a quota. Whether it counts as "the right place" is also open. | About a quarter of 32,000 requests (m6:38, to be priced) | A tested harness, the real-route cache fact and the variance. |
| L: larger design | 460 to 2,000 sessions; needs a new task pool. | Large | Can rule out only effects well above those expected. m6:40 records that M5 doubts it is worth it (not found in `m5-challenge.md` itself). |

Auditor's reading [I]: findings 1–4 say a live pilot of the proposed size is unlikely to resolve an effect of the simulated size, under assumed variances that only a pilot could revise (the own-minus-placebo variance could be far lower than assumed; m3b errata). That is the case for S. Against it: REQ-J22-01, and the real-route cache check and mechanism test that only P0 and P deliver. The lead's draft (m6:38) recommends P. The evidence does not choose between them; that is your decision.

## What is still open
Whether a second environment is in scope (my advice: no); the population for any live run; the accuracy margin (undecided); recording my chat-only authorisations (literature, probe) in the repo, which is for you or the other lead.
