# M2: recurrence parameters for constructed returning users (memory phase, 2026-12-16)

Saved by the MP lead from M2's hand-back (M2 could not write: single-writer guard). Not yet checked by a second reader (M5 will).

Read-only reading of stored written outputs; no raw rows, no model request, no test splits or phase-B material opened. Paths relative to /home/omar/Documents/thesis-policy-design (PKG = design/package-v5, IN = PKG/inputs, LIT = evidence/literature-20261019). Labels: [F] stated in a stored file at the cited line, [I] interpretation or derivation from cited numbers, [U] unknown, [S] guess. "Expl." = exploratory (not preregistered, several looks, usually no clustered interval). Short names: SUIT = IN/d6/D6-SWECHAT-SUITABILITY.md; FEAS = IN/d6/D6-SWECHAT-FEASIBILITY-ASSESSMENT.md; CHAL = IN/d6/D6-SWECHAT-CHALLENGE-RESPONSE.md; R3A3 = IN/d6/D6-SWECHAT-R3A3-ANSWERS-2026-12-05.md; DIR = IN/d6/D6-SWECHAT-DIRECTION-AND-DELEGATION-PROPOSAL.md; APPW = IN/d6/D6-APPWORLD-CHECK-2026-11-24.md; MEM = IN/d6/D6-MEMORY-REVIEW-2026-11-29.md; PREP = IN/p1/P1-PREP.md; P1R = IN/p1/RESULTS-P1.md; R4 = IN/d6-agent/round4/D6-ROUND4-REPORT.md; D6A4 = IN/d6-agent/D6A-04-APPWORLD-STORE.md (+ d6a-appworld-store-output.txt).

## 0. Sources
| Source | Population | Size | Status |
|---|---|---|---|
| SWE-chat v2 (SUIT, FEAS, CHAL, R3A3, DIR) | Claude Code (69%), Codex etc. developers; public repos; early adopters; Jan-Sep 2026 | 17,968 sessions; 591 users with an id; 31% of sessions without a user id (SUIT:13) | Expl.; v2 examined, no valid hold-out (CHAL:5, 29) |
| FreeInference gateway (R4; f2a/q3/q1 outputs) | 267 accounts, free open-weight gateway, 16 weeks | 12,002 top-level sessions, 1,186,582 requests (round4/f2a-recurrence-output.txt:1) | Expl.; self-selected; no outcomes |
| AppWorld train+dev (APPW, PREP, D6A4) | benchmark personas, templated tasks | 147 tasks, 49 templates x 3, 83 supervisors | ground truth, reporting only; no real time (APPW:9) |
| ATRBench | 20 synthetic personas, 74 tools, 6 domains | 284 test + 568 learning sessions (LIT/v5-bm-j14-...ATRBench-main-README.md.md:33-34) | synthetic, recurrence built in (MEM:3) |
| Other stored literature | UserToolBench: 10 profiles, 1,065 turns, 170 tools (LIT/v5-ls-d05-arxiv-pdf-2608.10042.txt:296); VitaBench 2.0: 56 users, 771 subtasks, ~14 per user (LIT/v5-bm-j11-...vitabench-2.0-main-README.md.md:54-57); DolphinBench: 3 personas, 3,400-5,128 messages, ~44 months, 600 tests (LIT/v5-bm-c25-...dolphinbench...txt:96-103); AutoTailor: 106 templated WebArena tasks "to simulate repeated user interaction" (LIT/arxiv-2609.13548.txt:21, 663-669); MemToolAgent: WorkBench 27 tools, 10 queries per template (LIT/arxiv-2606.07909.txt:390-400); Evo-Memory: qualitative only (LIT/v5-bm-c18-...2511.20857v1.txt:947) | simulated | no per-user tool recurrence rate, gap distribution or cold-start share found in these files by keyword search ("not found in the stated places") |

So the only real-user recurrence numbers are SWE-chat and FreeInference. [I]

## 1. Measured numeric parameters (task 1)
### 1.1 Reuse of tool names across a user's sessions
| # | Quantity | Value | Population / n / interval | Where | Expl.? |
|---|---|---|---|---|---|
| R1 | Coverage by user's own 3 most frequent earlier loaded names | all 0.433; MCP 0.461 | SWE-chat CC, 2,425 later sessions, 220 users (MCP 650, 90); no interval | SUIT:34 | expl.; partly superseded (conditional on sessions that load, SUIT:39) |
| R2 | repo top-3 / everyone's top-3 / other user's top-3 placebo | all 0.412 / 0.263 / 0.139; MCP 0.434 / 0.123 / 0.008 | same | SUIT:35-37 | expl. |
| R3 | own name seen earlier by same user / by anyone | 0.81 / 0.96 (all); 0.76 / 0.85 (MCP) | same | SUIT:38 | expl. |
| R4 | MCP use seen earlier by same user / same repo / anyone; user-not-repo, repo-not-user | 0.63 / 0.61 / 0.78; 3% / 1% | 4,033 session-tool instances | SUIT:38 | expl. |
| R5 | frozen time split (cut 50%): own, global, own-minus-global | all 0.28, 0.34, -0.06 (-0.14 to +0.03); MCP 0.25, 0.02, +0.23 (+0.13 to +0.34) | user-clustered | FEAS:32 | expl. |
| R6 | own minus another user's placebo | +0.14 (all), +0.24 (MCP) | same | FEAS:32 | expl. |
| R7 | own / global by gap since previous qualifying session | <1h 0.47/0.24; 1h-1d 0.45/0.26; 1-7d 0.41/0.31; >7d 0.28/0.27 (MCP >7d 0.29/0.05) | sequential, no interval | FEAS:33 | expl. |
| R8 | own minus repository; own minus colleagues in same repo | +0.017 (+0.003 to +0.033); +0.144 (+0.043 to +0.249), 40 users (MCP +0.177, 15 users) | clustered | FEAS:33 | expl. |
| R9 | account's top-k earlier tools cover share of tools later called and exposed vs size-matched random | k=3 40% vs 17%; k=5 57% vs 26% (+31, +29 to +34); k=10 80% vs 47%; k=20 92% vs 74%; account-equal k=3 45/21, k=5 61/33 | FreeInference 11,506 sessions, 236 accounts | round4/f2a-recurrence-output.txt:11-15; R4:80 | expl. |
| R10 | within-session reuse | 94.7% of calls repeat a tool already called; median 5 distinct tools (mean 5.4) | 12,002 sessions | f2a-recurrence-output.txt:5 | expl. |

### 1.2 Seed precision h and coverage
| # | Quantity | Value | Where |
|---|---|---|---|
| H1 | naive own top-3, all later sessions (6,510) | h 0.17 (MCP 0.11) | FEAS:30 |
| H2 | by session length (calls <=5, 6-15, 16-60, >60; labelled 3/10/30/100) | 0.04, 0.06, 0.13, 0.30 (FEAS:30) vs 0.04, 0.07, 0.14, 0.31 (CHAL:22): small unreconciled difference | FEAS:30; CHAL:22 |
| H3 | habit-gated (offer only if used in >= share of earlier sessions, up to 3 names; thresholds chosen after looking) | 35%: h 0.38, seeds in 32% of sessions, covers 16%; 50%: 0.42, 20%, 11%; 70%: 0.50, 7.5%, 4.6%; by length (35%) 0.12, 0.16, 0.31, 0.52 | FEAS:31; CHAL:22 |
| H4 | own text-kNN (sim >= 0.3) / pooled other-user neighbours | h 0.31, seeds in 27%, covers 13% / h 0.14, covers 6% | CHAL:23 |
| H5 | session-level net bill effect, 5,190 later sessions | naive +0.09% / -0.10% / -0.37%; gated-35% +0.06% / +0.01% / -0.05% at definition 150 / 400 / 750 tokens; 63-84% of seeded sessions lose; "about 0 +- 0.5%" | DIR:6, 15-22; R3A3:28 |
| H6 | AppWorld natural users (34 returning users, 64 returning sessions), seeds = all non-core used before | recall mean 0.19 (quartiles 0/0/0.33; zero in 36/64); h mean 0.14 (0/0/0.25); seed set median 6 | PREP:25-27 (reproduced PREP:84-86) |
| H7 | rules on gold: used in >=2 earlier sessions / most recent only / pop6 (6 APIs most needed by others) | seeds in 15/64 sessions, h 0.30, recall 0.02 / h 0.14 / h 0.24, recall 0.38, h>=h* in 36/64 (K=3,T=8) | PREP:118-124 |
| H8 | live GLM-5.3, 33 sessions of 16 users: share of pop6 seeds called | 57/210 = 0.271; 53/198 = 0.268 | P1R:32-33 |
| H9 | ATRBench (synthetic), m=3, test: own domain-conditioned 0.532; own text 0.461; own plain frequency 0.099; random inside domain 0.238; other users' same-domain equal history 0.440; own minus equal-size others +0.092 (+0.048 to +0.139) test, about 0 prequential; ceiling of own history 0.715 | | MEM:54-67, 70 |
| H10 | live seed pilot (DeepSeek, ATRBench): share of offered seeds named | own domain 0.314, text store 0.390, placebo 0.292, naive list 0.102 | IN/d6-agent/D6A-05-SEED-PILOT-DEEPSEEK.md ("Measured seed use") |
| H11 | break-even h* (arithmetic, not data) | K=3 client 0.15 (T=3) to 0.46 (T=100) at r 0.1; K=1 client 0.21 to 0.94; server up to "never"; approximate for vendor deferral, not applicable to OpenAI hosted search | PKG/calc/memory_seed.stdout.txt:3-21; CHAL:21 |

### 1.3 AppWorld template-sibling and user structure
| # | Quantity | Value | Where |
|---|---|---|---|
| A1 | share of a task's needed non-core tools already in memory: siblings / random same size / same user's other tasks / random same size | 0.97 / 0.25 / 0.25 / 0.27 (memory that is needed 0.94 / 0.13 / 0.14 / 0.13) | APPW:14-18 |
| A2 | tasks per user: 1 for 49 users, 2 for 15, 3 for 10, 4 for 7, 5 for 2; 34 users >=2 tasks (98 tasks); 22 users in both splits | | APPW:7 |
| A3 | each template has three different users; 132 of 147 tasks share one timestamp | | APPW:8-9 |
| A4 | online store, random order, 20 orders, cluster = template: sibling stratum (67% of task-order pairs) nn3 coverage 0.76, h 0.90 at m=3 (0.93, 0.70 at m=5); cold stratum (33%) 0.29, 0.37; user frequency 0.06 / h 0.09 (below random placebo 0.10 / 0.12; 56% of tasks have no earlier task of same supervisor) | | d6-agent/d6a-appworld-store-output.txt:4-66; D6A4 "What this says" 1-2, 4 |
| A5 | 41 of 49 templates have identical non-core required sets across their 3 tasks; mean set 3.8 APIs | | D6A4 "What this says" 4 |
| A6 | non-core APIs needed per task: train 2-7 (median 3.5), dev 2-6 (median 4); about half exceed 3; 64 distinct non-core APIs across 147 tasks; catalogue = 15 core + 458 others | | MEM:7, 25; D6A4 set-up; P1R:16 |
| A7 | AppWorld run length: P2 median 8 requests (cited); P1 about 12 and 11.6 calls per session (division of 535/44, 405/35, [I]) | | PREP:90; P1R:30-31 |

### 1.4 Gaps, cold start, sessions per user, length, loads
| # | Quantity | Value | Where |
|---|---|---|---|
| G1 | gap between consecutive sessions of a user (SWE-chat) | 56% start within 1 h, 29% in 1-24 h, 15% later (share under 5 min [U]) | SUIT:46 |
| G2 | median span of a user's sessions | 12 days (quartiles 1 and 47.5, longest 242) | SUIT:13 |
| G3 | idle gaps inside sessions (SWE-chat CC, 12,104 sessions) | sessions with a gap >300 s 0.605; >3,600 s 0.255; gaps >300 s 0.0385 of gaps; cached share after gap: <30 s 0.986, 30-300 s 0.972, 300-3,600 s 0.871, >3,600 s 0.065 | R3A3:22-24 |
| G4 | FreeInference | requests after idle >=300 s 14.88 per 1,000 (41.3% of sessions, cached share after 0.61); >=3,600 s 2.54 per 1,000 (13.8%, 0.19); >=86,400 s 0.07 per 1,000 (0.5%, 0.08) | round4/q3-recovery-output.txt:2-4 |
| G5 | cache lifetimes on routes in play | Anthropic 5 min default, 1 h at 2x write; Alibaba explicit 5 min; Groq 2 h; university API warm at 75 min on all models, gpt-oss between 2 and 4 h, MiniMax 4-5 h, GLM warm at 5.5 h | LIT/v5-anthropic-prompt-caching-20261022.md:213, 263-264, 479; PKG/11-price-ranges.md:11-12, 28; PKG/10-p0-university-api-reading.md:77, 102, 122-126 |
| C1 | SWE-chat sessions with no resolved user id | 31% (5,591 of 17,968); unattributable, not "first sessions" | SUIT:13 |
| C2 | users with >=2 / >=5 / >=10 / >=50 sessions | 462 / 317 / 219 / 58 of 591; median 6 sessions per user | SUIT:13 |
| C3 | later sessions (after a 50% time cut) of users with no earlier history | 48% (all), 81% (MCP); user-base growth artefact | FEAS:32 |
| C4 | first sessions of identified users | 591 of about 12,377 sessions with an id = about 4.8% [I] | derived from SUIT:13 |
| C5 | FreeInference: accounts with a same-harness earlier session at some point | 236 of 267; 11,506 of 12,002 sessions scored, so about 4% lack an earlier same-harness session [I] | R4:24; f2a-recurrence-output.txt:1, 11 |
| C6 | AppWorld natural: 83 of 147 tasks (56%) are a supervisor's first; 64 returning (44%) | | APPW:7; PREP:17-18 |
| S1 | sessions per user: ATRBench 14.2 test + 28.4 learning [I]; VitaBench 2.0 about 13.8 subtasks per user; FreeInference about 45 per account [I], 109 accounts with >=20 sessions | | R4:119; LIT as in section 0 |
| L1 | SWE-chat CC session length by API calls: 1-15: 24.5% of sessions, 1.8% of bill; 16-60: 40.1%, 10.9%; >=61: 35.4%, 87.3%; median 36 calls | | R3A3:5-11; SUIT:45 |
| L2 | FreeInference: mean about 99 requests per session [I]; distribution not printed [U]; length not predictable at start (R2 about 0 from harness/first request; 0.13-0.16 from account history; 80% interval 15-19x wide) | | round4/q1-start-predictability-output.txt:3-25; R4:42 |
| N1 | SWE-chat: median 5 distinct tools per tool-using session (p90 11), median 50 calls; loaded names per loading session median 3 (31% of instances MCP) | | SUIT:27, 31 |
| N2 | sessions needing any non-core tool: 27% of tool-using sessions use a search-tool load (4,282/16,107, [I]); 11% make an MCP call | | SUIT:27; DIR:28 |
| N3 | real catalogue around observed use: median user footprint 5 MCP tools (p90 20); public server median 11 tools; 28 matched servers median 9.5, p90 118 | | FEAS:19, 34 |
| N4 | definition changes: 19.2% of sessions have >=1; 85.1% constant definition tokens | | round4/q1-start-predictability-output.txt:2 |
| N5 | resume summaries: 8% of sessions contain a compaction continuation, median 14,366 chars (~3,600 tokens) | | SUIT:42 |

## 2. Usability for constructed users on AppWorld, and transfer problem (task 2)
Common transfer problem [I]: SWE-chat and FreeInference are developers' long coding sessions (median 36 calls; mean about 99 requests), mostly built-in deferred tools shared by everyone (69% of loaded names, SUIT:31), in a vendor-deferral harness where the logged agent never saw our offering. AppWorld runs are about 8-12 calls, one-off, with 2-7 non-core needs in every task (100% against 27% / 11% of real sessions), a 15-core + 458 catalogue, open-weight models, no real users or times. Real numbers transfer as ranges for generator parameters, not as effect sizes.
| Param | Usable? | Transfer problem |
|---|---|---|
| R1-R3, R9 | with caveat: anchors for "share of a task's non-core needs present in the user's history" | measured on loads not needs (SUIT:39); built-in deferred tools dominate; R9 is a free gateway; frozen split (R5) shows sequential figures overstate (own minus global negative for all names) |
| R5-R6, R8 | with caveat: anchors for personal share | user, repository, project confounded; AppWorld has no personal habit by construction (APPW:21; D6A4), so any personal share is imposed by us and the generator, not data, decides (CHAL:15; MEM:73) |
| R7 | with caveat | no interval; mostly same-project same-day; AppWorld has no gaps, so a gap is only a priced cache state |
| H1-H5 | yes as targets to reproduce and comparison for h* | rule chosen after looking (H3); one harness; no accuracy; net about 0 is for a baseline that already loads on demand |
| H6-H8 | yes (same task world) | recall zero in 36/64 returns; "returning" is task-id order in 25 of 33 analysed sessions (PREP:170); pop6 looks ahead (P1R:82) |
| A1, A4-A5 | yes as role/template channel and upper bound (0.97, h 0.90) | templates are a benchmark property (copy-of-a-twin ceiling); real sibling share [U] (D6A4 item 2); user axis empty |
| A6 | yes, fixed by benchmark | cannot be swept freely; real median about 3 loaded names; AppWorld's 100% non-core demand must be diluted to 27%/11% when quoting an "average bill" [I] |
| G1-G4 | with caveat | SWE-chat gaps are developers' rhythm; FreeInference gaps are within-session; cache lifetime is per route (R3A3:25), so convert gaps to "cache state at start" and price, do not run |
| C1-C6, S1 | with caveat | SWE-chat cold share dominated by growth (C3) and unresolved ids (C1); steady-state deployment value [U]; AppWorld 56% is benchmark design |
| L1-L2 | measured, not swept | AppWorld length is whatever the agent does; real is 5-10x longer, which moves h* from 0.15-0.21 to 0.46-0.94 (H11) |
| N4 | with caveat | harness-driven changes only; V5-R14 expiry not measured on any real source |
| UserToolBench, VitaBench 2.0, DolphinBench, AutoTailor, MemToolAgent, Evo-Memory | no as recurrence anchors | simulated or templated; give structure only |

## 3. Proposed sensitivity-sweep table (task 3)
Design logic [I]: construct each user by a habit set H_u of non-core tools and sessions whose non-core needs are drawn from H_u with probability p, else from the rest; report derived coverage and h as outputs beside the h* band. Every level also needs an equal-size placebo history (other users') so "history helps" is not confused with "any extra tools help" (D6A-05: placebo seeds also raise hit). [S] = guess.
| Parameter | Low | Mid | High | Source of each value | Status |
|---|---|---|---|---|---|
| Recurrence rho: share of a session's non-core needs present in the user's earlier sessions | 0.2 | 0.45 | 0.8 (+0 placebo; 0.97 template ceiling) | low AppWorld natural recall 0.19 (PREP:25); mid SWE-chat own top-3 0.43 (SUIT:34), FreeInference k=3 0.45 (f2a:12); high seen-before 0.81 (SUIT:38), FreeInference k=10 0.80; ceiling sibling 0.97 (APPW:16) | anchors [F] expl.; three-level choice [I]; transfer [U] |
| Derived seed precision h of the rule, vs h* 0.15-0.5 (K=3, T 3-30) up to 0.94 (K=1, T=100) | about 0.14 | about 0.30 | about 0.50 (0.9 template) | 0.14 AppWorld all-used-before (PREP:26), SWE-chat short sessions (FEAS:30); 0.30 SWE-chat length 100 naive and >=2-session rule (PREP:121; CHAL:22); 0.50 gated 70% (FEAS:31); 0.90 nn1 sibling (D6A4) | [F] observed; used as targets [I] |
| Habit-set size abs(H_u) | 3 | 6 | 12 | mid AppWorld seed set median 6 (PREP:27), SWE-chat MCP footprint median 5 (FEAS:19); high toward p90 20 (FEAS:19), capped by 64 distinct needed non-core tools (D6A4) | low [S] |
| Non-core tools needed per task | 2 | 4 | 7 | AppWorld train/dev 2-7, median 3.5-4 (MEM:25); real median 3 loaded names (SUIT:31) | [F]; fixed by task choice |
| Share of sessions needing any non-core tool (dilution of reported average) | 0.11 | 0.27 | 1.0 | MCP 11%, search-load 27% (SUIT:27; DIR:28); AppWorld 100% by design | [F] expl.; post-hoc dilution only [I] |
| Personal share Delta (own-history coverage minus equal-size others') | 0 | +0.10 | +0.24 | 0: AppWorld user axis (APPW:18, A4), ATRBench prequential (MEM:67); +0.09-0.11 ATRBench test (MEM:67), +0.14 SWE-chat (FEAS:32); +0.24 SWE-chat MCP (FEAS:32), +0.144 inside repos (FEAS:33) | [F] expl.; imposed in generator, so [I] |
| Template/role-shared recurrence | 0 | pop6-like h 0.24-0.27 | sibling-like h 0.90 | PREP:124; P1R:32-33; D6A4 | [F]; real counterpart [U] |
| Sessions per user N | 3 | 6 | 15 | mid SWE-chat median 6 (SUIT:13); high ~ATRBench/VitaBench 14; AppWorld natural max 5 (APPW:7); feasibility: 147 train+dev tasks give ~24 users at N=6, ~9 at N=15 with no task reuse [I] | low [S]; mid [F]; feasibility [I] |
| Cold-start share | 5% | 17% (=1/6) | 50% | low: SWE-chat sequential ~4.8% (C4), FreeInference ~4% (C5); mid 1/N at N=6; high: AppWorld natural 56% (C6), SWE-chat time-split 48% (C3) | derived [I]; real steady state [U] |
| Gap mixture at return (<1 h / 1-24 h / >24 h), priced as cache state | 80/15/5 | 56/29/15 | 20/30/50 | mid SWE-chat (SUIT:46); low/high [S]; first-class split at 5 min [U] | mid [F] expl.; others [S] |
| Cache lifetime at a return | 300 s | 3,600 s | 2-5 h (and no discount r=1) | Anthropic/Alibaba 300 s; Anthropic 1 h; university API 75 min to >5.5 h; Groq 2 h (G5) | [F] per route; target route is a decision |
| Within-session idle (requests after >=300 s) | 0 | 1.5% (14.9 per 1,000) | 41% of sessions have one; 2.5 per 1,000 after >=1 h | FreeInference (G4); SWE-chat 3.85% of gaps (G3) | [F]; AppWorld runs last minutes, so low is realistic [I] |
| Habit-gate threshold (offer if used in >= g of earlier sessions) | >=2 earlier sessions | 35% | 70% (50% between) | PREP:121 (h 0.30, seeds in 15/64); FEAS:31 (h 0.38/0.42/0.50; seeds in 32/20/7.5%) | values [F]; thresholds chosen after looking, not tested rules |
| Seed cap m | 1 | 3 | 10 | FEAS:30; D6A4 m=3,5,10; calc K=1 | [F] |
| Catalogue churn (share of sessions where a seeded tool's definition changed) | 0 | 0.1 | 0.19 | high FreeInference 19.2% (N4); mid [S] | high [F]; mid [S] |
| Billing side (not recurrence): K 1/3; definition size 150/400/750; r 0.025/0.05/0.1 and 1.0 | | | | calc/memory_seed.stdout.txt:3-21; CHAL:22; PKG/11-price-ranges.md | [F] |
Guesses [S]: abs(H_u) low; all low and high gap mixtures; churn mid; sessions per user low and the 15-session feasibility; grid spacing of rho, Delta and gates. Constraints rather than parameters: session length T (measured per run) and n_need (benchmark). Order of dominance [I]: h* moves more with T and searches avoided than with r (CHAL:21); SWE-chat accounting gives about 0 for every rule (H5); so the sweep should read off the empirical break-even recurrence on executable tasks (CHAL:15, "A1-prime") rather than one effect.

## 4. Not obtainable from stored material (task 4; no live run proposed)
| Missing | Why | Needed (data / access / decision) |
|---|---|---|
| recurrence of needs (not loads) of non-core tools for real users with a recorded catalogue | SWE-chat records no catalogue (SUIT:16); loads are a proxy (FEAS:19); FreeInference/Copilot have no outcomes | decision on target population; own prospective logging with catalogue (needs logger and human authorisation; n=1 now, PKG/20-research-roadmap.md W-22); later SWE-chat release as hold-out (not before ~Feb-Apr 2027 [S], CHAL:29) |
| confirmatory recurrence estimates with clustered intervals | v2 examined many times (FEAS:66); all numbers exploratory | hashed plan on new data (v3 or post-2026-09-04 crawl needing an AUTH and remote-access rule change; or Copilot traces without user ids, CHAL:29) |
| steady-state cold-start share and arrival process | SWE-chat 48% growth artefact (C3), 31% unattributable (C1); AppWorld 56% by design | target deployment's arrival/return rates, or decision to sweep 5-50% |
| gap distribution with known cache state at next session | SWE-chat first bin "<1 h" not split at 5 min (G1); no per-session cache lifetime; FreeInference gaps are within-session | aggregate re-query of already-downloaded SWE-chat tables (bins at 5 min and 1 h); needs a decision since M2 may not open raw tables |
| FreeInference session-length median/quartiles | only log-scale R2 and widths printed (L2) | aggregate query on local session table (local/d6r4/, git-ignored) or use SWE-chat L1 |
| attainable rho range of constructed users on AppWorld train+dev (pairwise overlap of non-core required sets; how many users of N sessions at rho 0.2/0.45/0.8 without reusing a task) | needs ground-truth required APIs; M2 may not open the tasks folder; only aggregates exist (A1, A4, A6) | M3 or lead runs offline overlap computation on train+dev only (reporting use), after confirming folder rules; test splits closed (APPW:24) |
| personal-vs-role share on non-coding service workloads | AppWorld none by construction; ATRBench built in; SWE-chat is coding | decision whether the claim covers a service-agent regime; otherwise report sweep as conditional |
| accuracy and bill under seeding at real recurrence | no log has outcomes under a changed offering (SUIT:54-55); SWE-chat net about 0 is accounting only | executable runs on constructed users (needs the human's live authorisation) |
| staleness impact on seeded tools | only harness-driven definition changes (N4); expiry tested on ShopWorld only (CHAL:26) | designed run, or a source with per-tool version history (public catalogue snapshots, FEAS:7) |
| real h for pooled/role memory outside AppWorld | only pop6 on AppWorld (H7-H8) and SWE-chat pooled kNN 0.14 (H4) | decision whether role memory belongs to M-A; multi-user data on a shared role |

## 5. Caveats on the numbers
- SUIT:34-37 coverage figures are partly superseded by FEAS/CHAL (conditional on sessions that load a tool; under a frozen split own does not beat global for built-in deferred tools, FEAS:32).
- FEAS:30 "below break-even in every length class" was withdrawn (CHAL:6-7, 32); H5 says net about 0 whatever the rule.
- h* ranges are stated three ways in the repo (MEM:16); use calc/memory_seed.stdout.txt:3-21.
- Two precision-by-length series differ slightly (H2). "16-21% ceiling in sessions up to 15 responses" (FEAS:29) and R3A3:20's 1.77% use different definitions; do not mix.
- FreeInference "reuse" counts tools both called and exposed, same harness and account; accounts may share people or keys [U].
- Nothing here has been checked by a second reader.

## 6. MP lead's answers to M2's questions
- (a) Target regime (coding agent vs service agent): **a decision for the human**. AppWorld is service-agent-like; the real recurrence data is coding. Until decided, every result is stated as conditional on the sweep, not as a claim about one regime.
- (b) Offline train+dev ground-truth overlap computation: **yes, M3 has it** (train and dev only; reporting use). An aggregate re-query of stored SWE-chat or FreeInference tables: **not done**; it needs the human's decision because it reopens downloaded real-user tables and falls outside AUTH-078's stored-run scope.
- (c) Reporting: **primary = conditional on a session needing non-core tools** (what AppWorld measures); dilution to 27% and 11% only as a labelled post-hoc sensitivity, never the headline.
- (d) Writers: the lead session and the human; agents return reports in their messages and the lead saves them.

## 7. ERRATA from M5 (applied 2026-12-16)
- H5: naive bill effect is +0.09% / -0.11% / -0.38% (DIRECTION:18), not -0.10 / -0.37.
- G5: cache lifetime bracket used elsewhere is warm at 2 h (04-design.md:107, 10-p0:126) on the probed models (gpt-oss-120b, MiniMax-M3, GLM-5.3); DeepSeek-V4.1-Flash and GLM-5.3-Flash were never probed (10-p0 has no DeepSeek; Stage A gaps <= 300 s).
- Sweep levels rho 0.8 and h 0.5 are NOT reachable by user-habit schemes on AppWorld (M3 max store recall 0.58, own h 0.40-0.44); only the template-sibling channel reaches them, and that is template memory (A1/A4).
- M3's null (store recall 0.32) equals AppWorld's random baseline (0.27), not natural recurrence (0.19-0.20).
- Principle 3 (ops/RESEARCH-PRINCIPLES.md): the lead's reading "primary = conditional on a session needing non-core tools" narrows AppWorld's 100% demand to a real 11-27%; it must be recorded as a deliberate limit.
