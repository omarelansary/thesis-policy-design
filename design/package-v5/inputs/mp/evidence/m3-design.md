# M3: construction design for the memory test (question M-A), offline (2026-12-16)

Saved by the MP lead from M3's hand-back (M3 could not write: single-writer guard). Unchecked by a second reader; M5 will review. Scripts/results by M3: `mp/m3/{load.py,sim.py,report.py,report2.py,disjoint.py,explore.py,feasibility.json,feasibility_B2.json,feasibility_B2sweep.json}`.
Status: proposal. No model request; train and dev only; nothing from aw-root-tn, phase B outputs or test splits was opened. Labels: [F] file:line (PKG = design/package-v5), [I] interpretation, [U] unknown, [N] computed this session (development, in-sample; ground-truth required APIs as proxy for executed tools, scoring only).

## 0. Bottom line [I]
1. Primary scheme B2 (personal workflow habit); secondary A (role memory only); diagnostics C (template memory) and null.
2. Recurrence is a dial; report against realised recurrence (B2 beta 0,2,4,8 gives store recall 0.32 to 0.58 [N]).
3. Cache-safe form: seeds as a text block at the end of the first user message; A1's tools array byte-identical everywhere.
4. Own seeds (m=3) exceed the K=3, T=10, r=0.1 client h* (0.20) at B2 beta>=4, A eps<=0.25, C p>=0.25; never exceed server K=1 T=30 (0.72).
5. Popularity alone gives h 0.16 to 0.17 (null); own-minus-placebo is the contrast that means "memory of this user".

## 1. What the data allows
- [F] Train+dev: 147 tasks, 49 scenarios x 3 tasks, 83 supervisors; a scenario's 3 tasks never share a user; 132/147 same date; same user's other tasks predict needs at chance (0.25 vs 0.27), siblings 0.97 (PKG/inputs/d6/D6-APPWORLD-CHECK-2026-11-24.md:7-9,15-17,21). AppWorld users cannot be the returning users; users must be constructed labels over tasks.
- [N] Only 5 non-core apps (spotify 78 tasks, phone 69, venmo 42, file_system 21, simple_note 15); 64 distinct non-core APIs; 28 in one scenario only, 6 in >=10 scenarios; 69% of scenario pairs share no API; 85% of a scenario's APIs occur in another scenario; 22 scenarios spotify-only, 12 phone+venmo; 2 to 7 non-core tools per task (mean 3.8, corrected by M5). Hence a popularity floor and coarse families.
- [F] ShopWorld was a tautology: the target was built from the same attributes as the history file, the placebo could not share a preference, and the leakage check never asked whether memory contained the answer (PKG/inputs/d6/D6-AGENT-AUDIT-3-2026-12-05.md:38). Rule [I]: a session's need is the benchmark's (fixed before assignment, never edited); assignment may depend on a user trait but never on the store; the store is built only from what an A1 run executed.
- [F] P1 role memory h=0.27, bill unresolved (PKG/inputs/p1/RESULTS-P1.md); ATRBench own-minus-others +0.09 on test, about 0 prequential (D6-MEMORY-REVIEW-2026-11-29.md:67-69); SWE-chat naive own top-3 h=0.17, gated 35% h=0.38 in 32% of sessions (D6-SWECHAT-FEASIBILITY-ASSESSMENT.md:30-31).
- [I] Constructed users carry tool history only (no persona facts, no model-written summary: V5-R13, PKG/04-design.md:98). The "user" is a tool-habit profile, not a person with data.

## 2. Assignment schemes
Common rules: one task per session; no two tasks of one scenario per user except in C; tasks used at most once across the population when U x n <= 147 (U=20, n=7 = 140 tasks feasible 30/30 draws [N]; recall about 0.09 lower than with reuse at beta 4); donor stores for placebos exclude every session of the target's scenario; generator, seed and manifest hashed before any run; session 1 builds history, sessions 2..n are measured.
| Scheme | Construction | Dial | Can show | Cannot show / confounds |
|---|---|---|---|---|
| **B2 personal habit (recommended)** | F = union of required tools of 2 random scenarios; each session picks an unused scenario with weight exp(beta x share of its tools in F) | beta | own vs equal-size other history when habits differ by person; dose-response on realised recurrence | habit stipulated, not observed; no drift/bursts; difficulty may covary with habit (check A1 success by recurrence band); popularity floor |
| A app-family owner | home family (natural app signature); each session from home with prob 1-eps | eps | role/app-family memory | own = same-family-other placebo by construction (0.38 vs 0.37 at eps 0 [N]); only 2 large families, small U per family; cannot separate person from role |
| C template siblings | R=3 routine scenarios; with prob p the next unused sibling | p | template memory (the 0.97), labelled | not per-user memory (D6-APPWORLD-CHECK:21); max 2 repeats per routine; siblings are other personas |
| null | random distinct scenarios | none | popularity floor, placebo calibration, A1 noise | no recurrence |
| rejected: tool-level random F (6 random APIs) | like B2 | beta<=8 | nothing: recall 0.32 to 0.36 = null [N] | recurrence must come from workflows, not random tool lists |
Calibration [I]: choose dials so realised naive own top-3 h and gated coverage bracket real values (SWE-chat 0.17 naive; 0.38 to 0.50 gated covering 5 to 16%, D6-SWECHAT-FEASIBILITY-ASSESSMENT.md:30-31): null/B2 beta 1 reproduce the naive 0.16 to 0.18; B2 beta 4 to 8 and A eps 0 reproduce the gated range. Matching of marginals only; populations differ (long Claude Code sessions vs short AppWorld runs).
**Pre-run tautology report (mandatory):** per scheme/dial (1) A1 success without memory; (2) programmatic own-store reader score, placebo reader score, chance within the same apps; (3) share of sessions with a scenario in the history (must be 0 outside C); (4) assertion that donor stores contain no session of the target scenario; (5) A1 success and bill by realised-recurrence band. Own reader at ceiling and placebo at floor means reject (ShopWorld pattern).

## 3. Store, write rule, seed rules, sweeps
- **Store** (V5-R13, 04-design.md:98): append-only record per user of non-core tools executed through tools__call (name, schema hash, session index, timestamp). No model call, no summary. Built from the A1 run of earlier sessions (open loop): A1 of session j is both comparator for j and history for later sessions, so all memory arms share history and the contrast is paired. Closed loop (history from the arm's own runs) tests V5-R14 renewal; keep as a small secondary check.
- **Gate:** no runaway, harness exception or step cap; sweep {any executed tools, success only}. Gold overstates store precision [U]; the live store comes from logs.
- **Expiry** (V5-R14, :99): offer only tools whose name and schema hash exist in the current catalogue; expiry E in {inf,5,3} sessions. [N] with n=8 and a mid-run habit switch a 3-session window does not beat the full store (0.25 vs 0.26): not testable; needs n>=12 and strong drift; sensitivity only.
- **Seed rules:** (1) own_naive top-m by frequency, ties by recency; (2) own_gate tools used in >=theta of earlier sessions, theta in {0.35,0.5} (thresholds came from looking at SWE-chat; not tuned further); (3) own_task tf-idf cosine >=0.2 to earlier own instructions, votes by similarity, top m (acts at first task turn, V5 M2); (4) plc_other: another user's store with the same history length, rule 1, donor sessions of the target scenario removed (variants: random other user, same-home-family other user); (5) rand_same_apps: m random tools from the apps in the user's store; (6) oracle: target's required tools, first m; (7) sib (C only): seeds from siblings only.
- **Sweeps:** m {1,3,5}; K {1,3}; theta; history length 1..7; cache state, r, premium. Primary cell m=3, K=3 (live harness k; tools/v5_policy.py:695), theta 0.35.

## 4. Cache-safe placement
[F] Today arm a1m and the policy exposure build FS.FixedSurface(cleaned, core + seeds, ...) (tools/v5_policy.py:678,695) and FixedSurface serialises core (including seeds) into the tools array (tools/fixed_surface/fixed_surface.py:100,107). Seeds are in the array: constant within a task, different per task and user, so the shared prefix is lost where tools come first (18-e2e-readiness.md:195 B3; 04-design.md:35 says "after the shared prefix"). New class needed.
Proposed message (subclass of FixedSurface in a new file):
- Tools array = A1's: 15 core sorted, tools__search, tools__call (fixed_surface.py:107). Identical for every user, arm, session. System prompt, demos and the optional surface note (v5_policy.py:38-41) unchanged.
- First user message = A1's task message unchanged, then one appended block after the instruction: "Tools you used in earlier sessions (definitions follow; run any of them with tools__call(name=..., arguments=...)):" plus the m definitions in the JSON text a search returns (json.dumps sort_keys), ordered by name. Empty store or no seed passing the rules: no block (the request equals A1's).
- Byte-stability: every byte before the block is the A1 request for the same task. Check without a model: build request bodies for the same task under a1 and the seeded arm (mock agent) and assert body_a1 == body_seed[:len(body_a1)] for request 1, plus assert_request_tools on every request (V5-R12). Across users the shared part is tools+system+demos; task text and block are session-specific in every arm.
- Definition access: the definition is in the block; the harness registers the names as shown (new mark_shown) so tools__call on them is not counted as undiscovered (fixed_surface.py:110). Search still works for all else and appends results as text.
- Variant names-only stub (secondary): name + one-line description (about 25 tokens); the model must search by name. Tests whether carry or avoided search matters.
- Definition size [N]: median about 555 JSON chars, about 140 tokens by chars/4 (rough) vs d=250 in the calculator; report h* at d=150 and 250 (about 0.05 to 0.15 lower at 150).
- Not done: summary call (V5-R16 C_W), mid-session reseeding, any array edit.
- MP lead note [I]: M1 (m1-inventory.md) independently describes the same insertion point (append to `self.messages[-1]["content"]` in a copy of `PilotAgent.initialize`, v5_policy.py:574-578). M1 also notes the system message carries the user's name, email and phone, so the shared prefix is per user. **Neither M1 nor M3 can say whether a block in the first user message of a later session is cache-read across sessions: Stage A tested mid-conversation appends, not this.** [U]

## 5. Arms, contrasts, accounting
Names follow phase B (PROTOCOL-ADDENDUM.md section 2; prefix e.g. scds-m1): a1, m_own, m_gate, m_task, m_plc, m_rand, m_orac, m_sib (C only), m_names (optional). Arms differ only in the appended block.
| Contrast | Reads as |
|---|---|
| m_own/a1, m_gate/a1, m_task/a1 | M-A primary: bill ratio and paired success difference per scheme and dial |
| m_own/m_plc, m_gate/m_plc | personal vs generic memory (the only route to "memory of this user") |
| m_plc/a1 | generic seeds at equal load |
| m_rand/a1 | carry plus naming effect, no content |
| m_orac/a1 | ceiling in this layout |
| m_sib/m_own (C) and the 2x2 {sibling, non-sibling sessions} x {own, other} store [offline-computable] | template vs user separation |
| optional m_own/pol_nocon (H) | can seeds replace the predictor call (H costs 0.68 to 0.97 of A1; POLICY-V0-2026-12-13.md section 1) |
Reading rules as phase B (bill ratio r=0.08, o=4, 95% interval, resolved cheaper/dearer/not resolved; accuracy paired difference with interval and descriptive m in {0.05,0.075,0.10}; no margin; PROTOCOL-ADDENDUM.md section 4). Cluster user with scenario as second cluster (two-way; leave-one-scenario-out sensitivity). Primary averaging total bill over total turns, per-session mean beside it (DPR-0006 section 4). The "fairly shown negative" rule is M4's.
**Accounting** (DPR-0006 sections 2-3): C_r = F + rR + (p-1)W + oO per request (no write fee on ScaDS, p=1; sweep p {1,1.25,2} as WS3, inputs/rq/ws3/README.md:17); B_s = sum over all requests (store write adds no request). Sweep r {0.025,0.05,0.08,0.1,0.15,0.25,0.5,1.0}, o {1,4,5}; reference r=0.08, o=4 (tools/rq/eval_analyze.py:19); bill recomputed from usage rows with bill(x, r, out_w, cold_first) (eval_analyze.py:66).
- Gaps and lifetime states: each constructed session has a gap g_k from a schedule (minutes, hours, days); warm if g_k < L (ScaDS: warm after 2 h on all probed models, cold after 4 h on gpt-oss-120b, about 5 h MiniMax-M3: 04-design.md:107), else cold. Runs go back to back, so state is imposed in analysis (cold = first request, and a predictor request if any, fully fresh). Report all-warm, all-cold and the schedule's mixture. [I] Both arms pay the same cold penalty on tools+system+demos, so the contrast is to first order state-independent. [U] Block-wise partial caching on ScaDS (59 to 99.7%): a block starting mid cache-block is read only to the boundary; log cached share per request and compare to A1.
- Per-seed accounting (D6-SWECHAT-DIRECTION section 2, :14-22): used and needed seed charged the extra carry from start to the load request A1 shows for the same task and credited the avoided search measured from request counts; unused seed charged the full carry d(w+(T-1)r); a search is credited only if all its matches were seeded. calc/memory_seed.py h* (L29-33; saving L17-19) is the analytic yardstick; the live bill is the measurement, decomposed into seed-carry tokens, searches avoided, behaviour change.
- h* [N, replicating calc/memory_seed.py, client unless stated]: K=3,T=10: 0.19 to 0.20; K=1,T=10: 0.29; K=3,T=30: 0.26 to 0.30; K=1,T=30: 0.43 to 0.50; server K=1,T=30: 0.54 to 0.72; about 0.05 to 0.15 lower at d=150. AppWorld session T about 8 to 12 (P1: 405 calls / 35 sessions) so T=10 primary.

## 6. Offline feasibility [N] (development in-sample; 60 users, 8 sessions, 7 returning each, 30 draws, seed 1; m=3)
h = needed seeds/seeds offered (pooled); cov = share of need offered; s = share of sessions receiving any seed.
| Scheme (dial) | store recall/prec | own_naive h (cov) | own_gate35 h (s) | own_task h (s) | plc_other h | same-family plc h |
|---|---|---|---|---|---|---|
| null | 0.32/0.11 | 0.16 (0.12) | 0.17 (0.85) | 0.38 (0.11) | 0.17 | - |
| B2 beta 1 | 0.34/0.11 | 0.18 (0.14) | 0.20 (0.87) | 0.43 (0.12) | 0.17 | - |
| B2 beta 2 | 0.38/0.13 | 0.21 (0.16) | 0.24 (0.90) | 0.47 (0.14) | 0.18 | - |
| B2 beta 4 | 0.48/0.20 | 0.31 (0.24) | 0.33 (0.96) | 0.54 (0.19) | 0.20 | - |
| B2 beta 8 | 0.58/0.27 | 0.40 (0.32) | 0.42 (0.99) | 0.60 (0.26) | 0.20 | - |
| A eps 0 | 0.54/0.23 | 0.38 (0.32) | 0.44 (0.97) | 0.47 (0.25) | 0.19 | 0.37 |
| A eps 0.25 | 0.42/0.15 | 0.28 (0.23) | 0.33 (0.91) | 0.46 (0.17) | 0.20 | 0.28 |
| A eps 0.5 | 0.35/0.12 | 0.20 (0.16) | 0.24 (0.88) | 0.43 (0.11) | 0.20 | 0.22 |
| C p 0.25 (template) | 0.42/0.16 | 0.22 (0.17) | 0.24 (0.91) | 0.79 (0.27) | 0.15 | - |
| C p 0.5 (template) | 0.48/0.22 | 0.28 (0.22) | 0.29 (0.95) | 0.86 (0.36) | 0.14 | - |
| C p 0.75 (template) | 0.49/0.26 | 0.32 (0.26) | 0.33 (0.97) | 0.87 (0.38) | 0.13 | - |
A and C rows: feasibility.json; B2: feasibility_B2sweep.json. Random same-app seeds: h 0.06 to 0.09. Oracle (first 3 needed): h=1, cov 0.81 to 0.84. Drift variant (B2 beta 4, switch after 4 sessions): own_naive 0.26, last-3 window 0.25, other-user 0.19.
Reading against h* (K=3,T=10,r=0.1 client 0.20; K=1 0.29; T=30,K=3 0.30; server K=1,T=30 0.72):
- Own seeds clear the primary break-even at B2 beta>=4, A eps<=0.25, C p>=0.25; clear K=1 (0.29) only at B2 beta 8, A eps 0, C p>=0.75; do not clear T=30 or server cells except gated/task rules in the strongest cells. Net per returning session (fresh-token equivalents, D-02 per-seed credit, primary cell): B2 beta 4 +0.9k (+4% of a lower-bound A1 bill), beta 8 +1.6k (+7.6%); A eps 0 +1.5k (+7%); C p 0.5 +0.65k own, +1.9k task (+8.7%); null -0.3k (-1.5%); placebo about 0 (-1.7% to +0.2%); oracle +6.2k (+29%). At server K=1 T=30 r=0.05 every non-oracle rule is negative (-0.4k to -1.5k). (Sign convention: "+" here is a saving.)
- Coverage is the weak point: share of sessions whose whole need is within the 3 seeds is 0.00 to 0.03 for own_naive in null/A/B2 (0.09 in C p 0.75; 0.13 for task rule); even the full store covers the whole need in only 0.17 to 0.21 of sessions at B2 beta 4 to 8. D-02's one-search-per-needed-seed credit (calc/memory_seed.py:17) is an upper bound.
- own_task has h 0.4 to 0.6 but seeds only 10 to 26% of sessions outside C and acts as a template detector in C (0.8 to 0.9), echoing D6-APPWORLD-CHECK:21.
- Popularity floor (null own 0.16, placebo 0.17): any "own beats none" result without m_plc is uninterpretable here.
- Limits [I]: ground truth overstates store precision; tf-idf fitted on all 147 instructions (mild look-ahead); simulation reuses tasks across users, live assignment is task-disjoint (about 0.09 lower recall at beta 4); property of 5 apps and 49 scenarios; the dial is M3's; no variance across the 60-user draws claimed.

## 7. What the design needs
From the human: (1) accept or refuse a constructed returning-user workload for M-A (DC-11/INT-T-106), wording "conditional on a stipulated recurrence, realised recurrence reported"; (2) population: train/dev is development and designer-seen (POLICY-V0 section 1); a confirmatory pool needs another source (test_normal used once in D5; test_challenge reserved) and assignment there cannot use ground-truth need lists [U]; M4 decides; (3) size: proposal U=20, n=7 (120 measured sessions per arm from 140 tasks), dials beta 0/4/8 minimum, schemes live (B2; A and C optional), model (DeepSeek-V4.1-Flash first), gap classes; (4) whether C and the H-interplay arm may appear in the thesis, whether open-loop history is acceptable as primary, the accuracy margin (not decided here); (5) any live run and budget.
From the harness (new files only; tools/rq/**, tools/v5_policy.py, inputs/rq/freeze/** untouched; tools/fixed_surface/ read-only, subclassed): assignment generator (schemes, dials, task-disjoint solver, manifest+hash, pre-run tautology report); store_build from A1 traces and seed_rules (rules 1 to 7); SeededSurface(FixedSurface) with mark_shown, block renderer, prefix-hash assertion; a copy of the run driver injecting the block into the first user message; mock-mode byte-stability test for all requests; logging per request (cached tokens, seed tokens, searches, seeds called/needed offline, gap and state labels); analysis wrapper over eval_analyze with the arm names above, user x scenario clustering, warm/cold recomputation; offline price/gap sweep and fake-executor unit tests.

## 8. Open questions for the lead (M3)
1. Open-loop history (A1 logs) as primary, closed loop as a small R14 check?
2. B2 vs A as primary: is a stipulated person-level habit acceptable to the supervisors, or only A plus C?
3. Seeds on A1 (recommended) or on pol_nocon/H?
4. n>=12 for expiry strains the 49-scenario pool; accept expiry as offline-only sensitivity?
5. Held-out pool without ground-truth need lists: assignment from A1 logs of the pool (post hoc) or from app-level metadata only; depends on M4 and phase B being finished.
6. Gate: success only or any completed session.
7. d=150 or 250 for the pre-declared h*; measure on the real tokenizer first.

## 9. MP lead cross-check notes (before M5)
- M3's own sizing (U=20, n=7, 120 measured sessions per arm) is far below M4's N for any delta below about 12% (M4 table (b)/(e)). M3 and M4 are consistent only if the aim is a mechanism/pilot result and the rule's verdict is INCONCLUSIVE at tight deltas. To be resolved in the synthesis.
- M3's headroom number: oracle ceiling +29% of an A1 bill vs M4's 10-26%. Different definitions (M3 uses a D-02 per-seed credit with "lower-bound A1 bill"); M5 to check.
- M3's net-saving figures use the D-02 credit that M3 itself calls an upper bound.

## 10. ERRATA from M5 (applied 2026-12-16; items marked PENDING are being recomputed by M3b in mp/m3b/)
- Applied inline: mean non-core tools 3.8 (not 3.9); own_task h at beta 1/2/4 = 0.43/0.47/0.54.
- PENDING (M3b): all "net %" and "+29% oracle" figures use H=5,000 (denominator 21.6k units). With the measured prompt (14.5k; A1 bill about 42k) M5 recomputed: oracle +21.3%, B2 b4 placebo +1.3%, own-minus-placebo +2.9% (b4) / +5.3% (b8). h* for K=3,T=10 at H=14.5k is 0.14-0.16, not 0.20.
- PENDING (M3b): the placebo is ONE other user's first k sessions (thin). A pool-wide popularity top-3 gave h about 0.31 in M5's look-ahead version, equal to own at B2 beta 4 (0.31); the realistic earlier-sessions version is between 0.17-0.20 and 0.31. "Popularity floor 0.16-0.17" is NOT the popularity floor.
- WRONG as written: "placebo about 0 (-1.7% to +0.2%)" (down to -2.5% at C p 0.75); "at server K=1,T=30,r=.05 every non-oracle rule is negative" (task rule is positive in C p>=0.25, +55 at B2 b8); "clear K=1 (0.29) only at B2 beta 8, A eps 0, C p>=0.75" (own_naive 0.31 at beta 4 also clears); calibration "B2 beta 4 to 8 reproduce gated range 0.38-0.50" (only beta 8 and A eps 0; gated 0.33 at beta 4).
- Reframe: U=20, n=7 (N=120, 20 user clusters) is PILOT grade; it fails M4's G-N (30 clusters) and cannot resolve better than about +/-12% (L) to +/-30% (H, DEFF 2.25).
- Caveats to carry: break-even yardstick was withdrawn as a verdict (CHAL:7,22); D-02 per-seed credit is an upper bound; DeepSeek cache lifetime beyond 300 s never probed; each AppWorld task has its own supervisor persona in the system message, so a "user" shares only the tools array between sessions (cross-session cache reuse of the seed block unsupported); open-loop store biases toward memory (no pollution, no expiry test, survivorship).
- B2 is a mechanism test: the need-process depends on F which the store samples; M3's tautology report cannot catch this (own 0.31 vs placebo 0.20 passes it).
