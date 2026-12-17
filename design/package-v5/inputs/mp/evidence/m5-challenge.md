# M5 challenge report on M1 to M4 (memory phase, 2026-12-16)

Saved by the MP lead from M5's hand-back (M5 could not write files). M5's scratch (copies of M3 scripts, recheck.py, pop.py, nreq.py) is in `/tmp/claude-1000/s/917952554576/scratchpad/m5/` if it exists. Labels: [F] file:line, [I] inference, [U] unknown. PKG = design/package-v5.
Scope kept by M5: read-only on the repo; M3's scripts read only train/dev ground truth; no aw-root-tn, runs-rq-heldout, inputs/rq/results, test split, .env, ~/.claude, origin repo; no model request.

## 1. FACT CHECK (57 claims; CONFIRMED unless marked)
| # | Claim (note) | Check | Result |
|---|---|---|---|
| 1 | Seeds go into the array: `v5_policy.py:678,695` (M3, M1) | 678 `FS.FixedSurface(cleaned, core + extra…)` (arm h); 695 `…core + seeds…` | CONFIRMED |
| 2 | `fixed_surface.py:100,107` core serialised into tools array (M3) | 100 `self.core = sorted(core_names)`; 107 `tools_json` = core + search + call | CONFIRMED |
| 3 | `v5_policy.py:574-578` initialize edits system message (M1) | 576-577 edit `messages[0]` (system), not the last user message; 578 `prefix_sha` | CONFIRMED (insertion point is M1's proposal [I]) |
| 4 | `tools_sha` logged `:973`; arm choices `:45`; `--loo-history` `:213`; surface note `:38-41` | all present | CONFIRMED |
| 5 | `p1_memory.py:194-195` `functions = core + [SEARCH_DEF] + seeds` | exact | CONFIRMED |
| 6 | `18-e2e-readiness.md:195` and `:184` "about 1-2%" | exact | CONFIRMED |
| 7 | `04-design.md:35,98,99,100,10,115` | exact | CONFIRMED |
| 8 | `04-design.md:107` lifetimes: warm 2 h all, cold 4 h gpt-oss, ~5 h MiniMax (M3) | exact; also `10-p0:122,126` | CONFIRMED |
| 9 | M2 G5 "warm at 75 min on all models; gpt-oss 2-4 h; MiniMax 4-5 h; GLM 5.5 h" (`10-p0:77,102,122-126`) | exact | CONFIRMED (weaker than M3's 2 h) |
| 10 | h* table: K=3/T=10/r=.1 client 0.20; K=1 0.29; K=3/T=30 0.30; K=1/T=30 0.50 (0.43 at r=.05); server K=1/T=30 0.72 (0.54) | `calc/memory_seed.stdout.txt:3-21` and rerun of `hstar()` | CONFIRMED |
| 11 | M4 h* 0.14-0.21 with H=14,500 | rerun `effect.py`: 0.136 (T8,K3), 0.157 (T12,K3), 0.176, 0.209 (K1) | CONFIRMED (conflicts with M3's 0.20, see 3.6) |
| 12 | P1 billed -16% (-$0.039 to +$0.008) / +16% (`RESULTS-P1.md:43`) | exact | CONFIRMED |
| 13 | P1 measured h 0.271/0.268 at "l.31-32" (M1) | values right; lines are 32-33 | CONFIRMED value; WRONG line |
| 14 | P1 searches -1.14 (-1.72 to -0.63) `:45`; mean ratio 1.08, median 0.97 `:91`; cached share 0.63-0.74 `:85`; users a construction `:87` | exact | CONFIRMED |
| 15 | "none r1 $3.002 / 44 sessions, `:28-29`" (M4) | value right; table row is line 30 | WRONG line |
| 16 | AppWorld: same-user others 0.25 vs random 0.27; siblings 0.97; 83 users, 34 with 2+; 49/49 scenarios 3 users; 132/147 one date (`D6-APPWORLD-CHECK:7-9,15-18`) | exact | CONFIRMED |
| 17 | Oracle ceilings A1-S/A1, never-capped r=.08: DS 0.85 (0.76-0.93), gp 0.74 (0.62-0.87) (`STAGE-C-CLOSURE:41-42`) | exact | CONFIRMED |
| 18 | Padding +5 defs: DS 1.08 (1.02-1.14), gp 1.04 n.r. (`:43-44,81,106`); capped tasks 43% of A1 bill (`:23`); avoided search 0.88/1.48 (`:19`) | exact | CONFIRMED |
| 19 | "S 0.07-0.27 on the whole bill (`STAGE-C-CLOSURE:11`)" (M4 1.3a) | line 11 gives DS 0.22/0.11/0.48 and gp 0.20/0.12/0.03; 0.27 is the drift-flag threshold in `closure-dsflash.json` | WRONG: S spans 0.03-0.48 |
| 20 | Variance inputs L, H (`closure-dsflash.json`) | all values present | CONFIRMED |
| 21 | 3.7 needed tools/task-pass (420/114), recall 0.929, precision 0.58 | 420/114=3.68; 390/(5.92x114)=0.578 | CONFIRMED |
| 22 | `D6-REVIEW-POWER-COST:95` per-run SD median .66; DEFF 1.87 (1.08-2.83); `:41` ICC .26; `:39` flip .137 | all on those lines | CONFIRMED |
| 23 | "ratio of totals variance up to 5x; D5 PS/A1 log half-width 0.52 vs 0.22 (`POWER-COST:105`)" (M4 2.1) | line 105 is a heading; "0.52/0.22" not found in D6-REVIEW-* or D5-* | NOT FOUND |
| 24 | SWE-chat accounting 0 +/- 0.5%, saved share 0.06-0.20%, error 10-40%, 780 pairs (`DIRECTION:6,9,22,26`) | exact | CONFIRMED |
| 25 | M2 H5 naive "+0.09 / -0.10 / -0.37 %" | source `DIRECTION:18`: +0.09 / -0.11 / -0.38 | WRONG (small) |
| 26 | SWE-chat SUIT:13,27,31,34-38,45,46; FEAS:30-33; R3A3:22-24 (M2) | ~25 numbers spot-checked | CONFIRMED |
| 27 | FreeInference k=3/5/10/20 coverage, 94.7%, G4 gap numbers (M2) | exact | CONFIRMED |
| 28 | Roadmap `:24`, `:26`, `:85`, `:134`, `:157`, `:274` | exact | CONFIRMED |
| 29 | Roadmap `:104-105` estimands A and B(ii); `:277` "section 14 item 4" (M4) | A is at line 103; threshold item is line 276 | WRONG lines (off by 1-2) |
| 30 | 14.9% of P1 no-memory bill in search-only requests (M1: `MEMORY-EVALUATION-ANALYSIS.md:9`) | 215 requests, $0.793 of $5.317 = 14.9% | CONFIRMED (M4's "not located" resolved) |
| 31 | Own cross-scenario recall 0.20 (49/242), precision 0.14, siblings 0.96 (`MEMORY-EVAL:14-15`) | exact | CONFIRMED |
| 32 | Group B (c): 0.91 (0.80-1.02), 0.84, 33.0/34.5, 0.79/4.12, seeds 194/163/128 (`GROUPB-RESULTS:56-60,175`); 296/296 unreliable (`:6`) | exact; M1's spread-rule "l.64" is really l.60 and l.175 | CONFIRMED values; WRONG line |
| 33 | Extension: sibling bill 0.96/1.02, 0.97/1.10; cross 1.00/0.94; "94-96% of seeds wasted" | seeds 9/141 and 9/108 called, so 94% and 92% not called | CONFIRMED except "94-96%" (is 92-94%) |
| 34 | `GROUPB-PROTOCOL:8,25,28` | exact | CONFIRMED |
| 35 | D6 final: M-N +0.25, M-X +0.12, M-O +0.102 (0.054-0.155); A1 spread 3.3%/7%; notes F-N +0.135 (`FINAL:16,25,84`) | exact | CONFIRMED |
| 36 | `D6A-04:12` sibling h 0.901, cold 0.317; `:20,23` 56% empty store, 41 of 49 identical sets | exact | CONFIRMED |
| 37 | ATRBench: +0.092 (0.048-0.139) test, ~0 prequential, ceiling 0.715; 20 personas/284/568; ATR pilot 0.810/0.803/0.799/0.750, B-A -0.007 | exact (ATR table is lines 13-16, M1 says 12-16) | CONFIRMED |
| 38 | Frozen list: 22 files in `inputs/rq/freeze/MANIFEST.json` | 22 files | CONFIRMED |
| 39 | `eval_analyze.py:19` (r .08, o 4), `:66` bill(); `run_drive.py:53-61` Latin square; `ws3/README:17` p sweep | exact | CONFIRMED |
| 40 | AppWorld system text carries name/email/phone at `instructions.txt:4`, `{app_descriptions}` l.12, `{instruction}` l.54 (M1) | exact; a "Disclaimer" paragraph follows the instruction in the same user turn | CONFIRMED |
| 41 | ShopWorld tautology (`AUDIT-3:38`): own reader 0.842, placebo 0.158, 0 of 20 share a preference | exact | CONFIRMED |
| 42 | M3 sec.1 counts (apps 78/69/42/21/15; 64 APIs; 28 in one scenario; 6 in >=10; 69% pairs no overlap; 85%; 22 spotify-only; 12 phone+venmo) | `explore.py` rerun | CONFIRMED |
| 43 | M3 "mean 3.9 non-core tools per task" | rerun: 3.82 (M2 A5 says 3.8) | WRONG (3.8) |
| 44 | M3 B2 beta 4 row (rec .48/.20, own .31, gate .33, plc .20) | rerun seeds 2-4: .481, .308-.318, .333-.346, .194-.202 | CONFIRMED |
| 45 | M3 own_task h at B2 beta 1/2/4 = 0.45/0.49/0.55 | `feasibility_B2sweep.json`: 0.434/0.472/0.539 | WRONG (0.01-0.02 high) |
| 46 | M3 disjoint U=20,n=7 feasible 30/30; recall 0.09 lower at beta 4 | rerun: 30/30; recall .39 vs .48; own h .25 | CONFIRMED |
| 47 | M3 net row: B2 b4 +0.9k (+4%), b8 +1.6k (+7.6%), A e0 +1.5k, C p.5 +0.65k/+1.9k (+8.7%), oracle +6.2k (+29%) | recomputed: +891 (4.1%), +1631 (7.6%), +1498, +650/+1878 (8.7%), +6234 (28.9%) | CONFIRMED arithmetic (denominator issue, see 3.2) |
| 48 | M3 "placebo about 0 (-1.7% to +0.2%)" | recomputed range -2.5% (C p.75) to +0.2% | WRONG (-2.5%) |
| 49 | M3 "at server K=1,T=30,r=.05 every non-oracle rule is negative (-0.4k to -1.5k)" | task rule +243/+418/+448 in C p>=.25 and +55 at B2 b8 | WRONG |
| 50 | M3 "clear K=1 (0.29) only at B2 beta 8, A eps 0, C p>=0.75" | own table has own_naive 0.31 at B2 beta 4 | WRONG (beta 4 also clears) |
| 51 | M3 calibration "B2 beta 4 to 8 reproduce gated range 0.38-0.50" | gated h at beta 4 is 0.33 | WRONG (only beta 8 and A eps 0) |
| 52 | M4 tables (a) to (e) | reran `power.py`, `pools.py`: identical | CONFIRMED |
| 53 | M4 effect model quantiles | reran `effect.py` (same seed) | CONFIRMED |
| 54 | M4 "pop6 row brackets P1's point estimates (-5%, -16%, +16%)" | row is -6.1 / -1.6 / +2.6: only -4.6% is inside | WRONG (-16% and +16% outside) |
| 55 | M4 e08 `:1852,2044,1957`, m01 `:276` | exact | CONFIRMED |
| 56 | M2 UserToolBench 10 profiles 1,065 turns | line 296 matches | CONFIRMED |
| 57 | M3 "ScaDS warm after 2 h on all probed models" | true, but probed models are gpt-oss-120b, MiniMax-M3, GLM-5.3 only; `10-p0` has no DeepSeek | CONFIRMED but misapplied |

## 2. RECOMPUTATION
(a) M4 equivalence sample size: `power.py` and `pools.py` reproduce every table. L/10% N=174; M/10% 463; H/10% 926; M/5% 1,953. Closed form L/10%: (1.645+1.2816)^2 x 0.15 x 1.5 / 0.10536^2 = 173.6. Pool half-width train+dev (147, DEFF 1.9, k=1): L 12%, M 19%, H 26%. Correct as computed. Gaps: DEFF is built for 3 sessions per user (1.5); M3's design has 6 measured sessions per user so DEFF = 1+5x0.25 = 2.25, giving N(10%) = 260 (L), 694 (M), 1,389 (H); N(7.5%) = 476/1,268/2,536; N(5%) = 1,099/2,929/5,859. Log margin is -ln(1-delta) on both sides (slightly asymmetric); immaterial.
(b) M3 h* and feasibility: `hstar()` and four sample cells reproduce. `sim.py` for B2 (seed 1, 60 users, 8 sessions) and three other seeds: row reproducible (own h 0.306-0.318; placebo 0.194-0.202; between-seed spread under 0.01). No look-ahead or reuse bug in the store (earlier sessions only; target scenario excluded from donor stores). Defects: tf-idf fitted on all 147 instructions (mild look-ahead, M3 admits); simulation scores ground-truth APIs, not executed tools; tasks reused across users in simulation (live is disjoint); "pooled_other" placebo is ONE other user's first k sessions (thin placebo, see 4iii); net-bill denominator (below); with theta 0.35 and histories of 1-6 sessions "gated35" is nearly "naive" (seeded share 0.85-0.99), so not a real gate.
M3's "net %" uses H=5,000 (calculator default), so its "lower-bound A1 bill" is 21.6k units. Measured AppWorld prompts are 14.5k (`RESULTS-P1:30`) and measured A1 bills are 50-73k reference tokens (`STAGE-C-CLOSURE:28`). Recomputed with H=14,500 (denominator 42.0k, same D-02 credit):
| Scheme / rule | M3 basis | H=14,500 |
|---|---|---|
| oracle | +28.9% | +21.3% |
| B2 b4 own_top | +4.1% | +4.2% |
| B2 b4 placebo | -0.1% | +1.3% |
| B2 b4 own minus placebo | +4.2% | +2.9% |
| B2 b8 own minus placebo | +7.6% | +5.3% |
| null own | -1.5% | +0.3% |
These use the one-search-per-needed-seed credit that M3 itself calls an upper bound. Even so, own-vs-placebo is about 3-5% of the A1 bill.
(c) M4 effect model: "role memory like P1 pop6" returns -6.1 / -1.6 / +2.6, as reported; it does not bracket P1's -16% and +16% (item 54). Part A closed form returns -5.8% at (T8, K3, m6, h .27), matching.

## 3. CONSISTENCY
| # | Contradiction | Better-supported value |
|---|---|---|
| 3.1 | M3 U=20, n=7 (120 measured sessions per arm) vs M4: rule-out at 10% needs 174-926 sessions; G-N needs >=30 user clusters | M4 (verified). At N=120 the smallest ruled-out delta is 12% (L) / 19% (M) / 25% (H) with DEFF 1.5, or 14% / 22% / 30% with DEFF 2.25. M3's size is pilot grade and has 20 < 30 user clusters, so the gate fails by construction |
| 3.2 | Oracle credit: M3 +29% vs M4 ceiling 10-26% | Measured ceiling A1-S/A1 never-capped 0.85 (15%) DS, 0.74 (26%) gpt-oss; whole-bill 0.735 and 0.853. M3's 29% comes from a 21.6k denominator (H=5,000); at H=14,500 it is +21%, inside M4's range |
| 3.3 | 14.9% share: M4 "not located" vs M1 located | `MEMORY-EVALUATION-ANALYSIS.md:9` (P1 GLM no-memory runs, search-only requests, 215 of 939). Single-route figure (route now gone); numerically close to DS oracle ceiling (15%) |
| 3.4 | M2 recurrence vs what M3 realises | M3's null (0.32) equals AppWorld's random baseline (0.27), not natural recurrence (0.19-0.20). M2's "high rho 0.8" and "h 0.50" are not reached by any M3 user scheme (max 0.58 and 0.40-0.44); only the sibling channel (C, task rule h 0.8-0.9) reaches them, and that is template memory. M3's calibration to the SWE-chat gated range holds only at B2 beta 8 and A eps 0 |
| 3.5 | M1 frozen list vs M3 "new files only" | Consistent (22 files verified). Caveat: M3 relies on importing frozen `eval_analyze.py` for arm names it was not written for, and on subclassing `fixed_surface` (de-facto frozen per M1). Wrapper untested [U] |
| 3.6 | h* base: M3 H=5,000, d=250 (K=3,T=10 h*=0.20); M4 H=14,500 (h*=0.14-0.16 for K=3); M3 d=250 vs its own measured ~140 | M4 for AppWorld (measured prompt 14.5k). M3's break-even is too high for AppWorld, so "clears break-even at B2 beta>=4" is conservative; "does not clear K=1" is not |
| 3.7 | Yardstick caveat: M1/M2 note the lead withdrew "below break-even in every class", and SWE-chat re-measurement gives h* 0.01-0.27 (`CHAL:7,22`: a search costs 17-19k tokens vs the equation's 1.4k). M3 reads h* as main criterion with no caveat | M1/M2. On AppWorld one avoided search is about one request bill (`STAGE-C-CLOSURE:19`: 0.88 DS / 1.48 gp), about 2.5x the calculator credit at H=14.5k |
| 3.8 | Cache lifetimes: M2 "warm at 75 min" vs M3 "warm 2 h" | M3 (`04:107`, `10-p0:126`). Both omit that DeepSeek-V4.1-Flash and GLM-5.3-Flash (the RQ models) were never probed (`10-p0` has 0 mentions of DeepSeek; Stage A gaps <= 300 s, `STAGE-A:78`) |
| 3.9 | M3 sec.9 "consistent only if mechanism/pilot" | Agreed; M4's own G-N (30 clusters) makes M3's size INCONCLUSIVE a priori |

## 4. LOGIC ATTACKS
(i) **B2 and the ShopWorld tautology.** B2 obeys M3's rule (need is the benchmark's, fixed before assignment; assignment depends on a hidden trait F, not the store). Not tautological at the bill level; it is at the recurrence level: F is the union of the ground-truth needs of two scenarios; scenario choice has weight exp(beta x overlap with F); the store is a noisy sample of F, so the share of need present in the store is set by beta, as ShopWorld's was by construction (`AUDIT-3:38`: own 0.84 vs 0.16). M3's tautology report rejects only "own at ceiling and placebo at floor"; at beta 4 own is 0.31 and placebo 0.20, so it cannot catch this. `CHAL:15` demands the need process be independent of memory content; B2 meets that only through F, which the memory samples. Valid only as "conditional on a stipulated recurrence, realised recurrence reported" (M3 already proposes it): a mechanism test.
(ii) **Open-loop store.** Defensible as offline policy evaluation but biases toward memory: no pollution or feedback (P1 had ~7 seeds called-but-unneeded per run entering the store; seeds change which tools execute); expiry/renewal (V5-R14) untestable (n>=12 needed); A1 must run on all 140 sessions first, which a deployed system could not; A1 runaways (DS cap rate 7.9%, `STAGE-C:26-28`) put junk or nothing in later stores and the "no runaway" gate makes the store survivorship-conditioned; live executed sets differ from gold sets (store precision overstated, M3 [U]).
(iii) **"Own vs placebo = memory of this user."** Not supported with M3's placebo. A pool-wide popularity placebo (top-m over all OTHER scenarios' tasks, target excluded; M5's `pop.py`, train+dev ground truth) gives h = 0.306 at m=3 (cov 0.235), and 0.359 inside B2-beta-4 users. Own_naive at B2 beta 4 is 0.308 (cov 0.245). So own vs a popularity list is about 0 up to beta ~4 and positive only at beta 8 (0.40). Cause: six APIs occur in >=10 scenarios (date, show_song, search_contacts, ...). Caveat: that placebo uses other users' later tasks (look-ahead, same flaw as P1's pop6). The realistic version (pooled earlier sessions of all other users) lies between M3's 0.17-0.20 and M5's 0.31 and was not simulated. M3's "popularity floor 0.16-0.17" is the floor of a thin one-donor placebo, not of popularity. P1's measured pop6 h was 0.27 live.
(iv) **Decision-rule hole (M4 sec.3).** With M4's own gates no AppWorld pool can return anything but INCONCLUSIVE for the expected effect sizes (M4: -2% to -4%; M3 best case own-minus-placebo +3-5% bill):
- G-H(i): oracle must show reduction >= 2 delta. DS ceiling 15% so delta <= 7.5%; gpt-oss 26% so delta <= 13%.
- G-N: delta <= 7.5% needs N = 317 / 845 / 1,691 (L/M/H; DEFF 1.5; 476/1,268/2,536 at DEFF 2.25) vs pool 147 (train+dev) or at most 417 (test_challenge, reserved). Smallest delta at 147 tasks is 12-26%. At delta 10% the DS oracle gate fails (15% < 20%).
- G-S(i): spread S < delta/2. Whole-bill A1 S per chunk is 0.03-0.48 (`STAGE-C:11`, median about 0.15), so S < 0.05 (delta 10%) or < 0.0375 (7.5%) passes in at most 1 of 6 chunk-cells.
- G-N also needs >= 30 user clusters (M3: 20).
- So "FAIRLY SHOWN NOT TO HELP" and "SEEDS HELP" are unreachable except for template-sized effects (10-24%), which M4 labels "not user memory". The rule is a non-test at feasible N; INCONCLUSIVE is near-certain whatever the truth. Honest presentation: "unresolved, smallest resolvable delta = X". The numbers 2 delta, delta/2, "30 clusters" are M4's choices, i.e. thresholds the workspace must not set (CLAUDE.md); keep as proposals.
(v) **Cache claim.** A block appended after the instruction leaves every byte before it identical to A1's request, so the cached tools+system+demos prefix is unchanged by construction [I]. Stage A (`STAGE-A-RESULTS:23-24,37-38,46-47`) supports only that appends at the END of an already-cached prompt keep it (DeepSeek and gpt-oss, synthetic prompts, 1 output token, gaps 20-300 s; `:49`: behaviour beyond 300 s not in the grid). Not tested or unsupported:
 (a) first-turn placement or a real AppWorld request body with tool_calls roles; M3's mock byte-stability test is proposed, not run;
 (b) any cross-session reuse: the system message embeds the AppWorld supervisor's name, email, phone (`instructions.txt:4`) and each task has its own supervisor persona, so a constructed "user" shares only the tools array (17 tools) between sessions; cache warmth is not a user property in this harness; M3's imposed gap schedule is a model, not a measurement;
 (c) ScaDS first requests returned cached_tokens 0 (`D6-ROUND2-REPORT:40`), so cross-session reuse may be nil;
 (d) DeepSeek-V4.1-Flash lifetime beyond 300 s (M3's first model) unmeasured; the 2-5 h brackets are for gpt-oss-120b, MiniMax-M3, GLM-5.3 (`10-p0:77,102,122`), under unknown load (`:125`);
 (e) 16-token block granularity (`10-p0:124`); the block's own tokens are never cache-read across sessions (task-specific text precedes them), a cost term M3 does price.
Net: "keeps the cached prefix" is true by construction for A1's shared part; "and the block is cache-read across sessions" is unsupported.

## 5. REQUIREMENTS CHECK
- **REQ-J22-01** (`requirements/REGISTER.md:136`): "memory must not stay switched off, it must be tested properly in the right place." The plan fits the first half. On "properly in the right place" only partly: CANON-STATUS Q13 says no data combines returning users, time gaps, a large catalogue and success; the plan supplies stipulated users, imposed gaps, a 458-tool catalogue and success. Given 4(iv) the likely outcome is "unresolved", so memory is still effectively untested; allowed only if the initial answer says so, as the lead plans.
- **13 Dec text (INT-T-133):** "Do not preserve a mechanism merely because it was part of our earlier vision"; "Preserve a clean distinction between development and held-out evaluation ... Avoid contaminating evaluation populations through policy development or repeated selection"; "not required to combine mechanisms". Compatible if memory is judged by evidence. Conflict point: it spends scarce effort on a mechanism whose own notes estimate -2% to -4%, and M3's live design consumes 140 of 147 train+dev tasks (all designer-seen), leaving no confirmation population.
- **DC-11** (`DECISIONS.md:18`; `requirements/intake/2026-11-11-user-pilot-authorization.md`): "Do not manufacture tasks or entire benchmarks to force an experiment. Minor adaptations are permissible only when scientifically justified and validity-preserving." M3 constructs recurrence over existing tasks (no new tasks), but `21-controlled-experiments:73` (E9) says returning-user memory is "not replaceable by constructed workloads for the claim (E3's constructed recurrence tests mechanisms only)". M3 and M4 flag it as a human decision; fine provided nothing runs and every verdict carries "mechanism-level only".
- **AUTH-078** (`ops/AUTHORIZATIONS.md:82`): offline analysis, delegation, evaluation design allowed. "Not authorised: any model request ... any confirmatory run." "test_normal ... and the 57 dev tasks are not used as confirmatory populations." All four notes stay offline; M4 lists test_normal and test_challenge only as options; keep them off the table until phase B is audited. M3's live design cannot be run under AUTH-078 and no recorded AUTH covers the memory lead (charter admits "none yet"; the appointment is a chat statement M5 cannot verify). CLAUDE.md: "Work only on tasks the human has authorized in ops/AUTHORIZATIONS.md", so a recorded AUTH is a precondition for any next step beyond notes.
- **`ops/RESEARCH-PRINCIPLES.md` principle 3** (No silent narrowing): the lead's reply to M2 (c), "primary = conditional on a session needing non-core tools", narrows AppWorld's 100% non-core demand (real 11-27%); must be recorded as a deliberate limit, not a default.
- **DC-08/INT-T-022** estimation-only, no margin: M4's TOST verdict needs a delta from the human; acceptable only as a grid with no adoption (as M4 says).

## 6. VERDICTS
- **M1 (inventory): USABLE AFTER FIXES (nearly as is).** Substance verified. Fix line cites (items 13, 32, 37), the "94-96% wasted" figure, and add: DeepSeek lifetime unprobed, AppWorld persona per task defeats per-user cache sharing, ScaDS cached_tokens 0 on first requests.
- **M2 (recurrence): USABLE AFTER FIXES.** About 30 numbers verified. Fix H5 rounding, G5 (use 2 h bracket and say DeepSeek unprobed), mark that rho 0.8 / h 0.5 are not attainable by user-habit schemes on AppWorld.
- **M3 (design): USABLE AFTER FIXES as a proposal and mechanism sketch; NOT USABLE as a power/size statement or for the "own vs placebo" interpretation.** Required: recompute percentages at H=14.5k (or measured A1 bills), add a pool-wide popularity placebo (earlier sessions only), correct items 43, 45, 48-51, state that 3.1 makes U=20, n=7 a pilot, drop "every non-oracle negative", note the withdrawn yardstick (`CHAL:7`), state the DeepSeek lifetime gap.
- **M4 (power/rule): USABLE AFTER FIXES for N tables and effect-size range (reproduced); NOT USABLE as a decision rule** until gates are made reachable or the document says plainly the rule yields INCONCLUSIVE at every feasible pool. Fix DEFF for 6 sessions per user, S range (item 19), "brackets P1" (item 54), unsourced "0.52/0.22" (item 23), cite the 14.9% source.

### Ten most serious problems (ranked)
1. Decision rule unreachable (4iv): outcome INCONCLUSIVE regardless of truth.
2. M3's U=20, n=7 (N=120, 20 user clusters) cannot rule out better than +/-12% (L) to +/-30% (H, DEFF 2.25) and fails M4's own G-N (30 clusters); expected effects are 2-5%.
3. "Own vs placebo" with a one-donor placebo understates the popularity floor: pool-wide popularity top-3 h=0.31 = own at B2 beta 4 (0.31).
4. B2 recurrence is the dial: own>placebo by construction; own-minus-placebo bill effect only +2.9% (beta 4) / +5.3% (beta 8) even with the upper-bound credit, far below detectable (MDE 12-19% at 147 tasks).
5. M3 bill percentages use a 21.6k-unit A1 bill (H=5,000); measured prompt 14.5k, A1 bills 42-73k. Oracle +29% becomes +21%, placebo -0.1% becomes +1.3%, h* 0.20 becomes 0.14-0.16.
6. Break-even yardstick disputed/withdrawn (`CHAL:7,22`) and D-02 per-seed credit is an upper bound; M3's headline reading rests on both without caveat.
7. Cache/gap story unsupported (4v).
8. Open-loop store biases toward memory.
9. Population and requirement conflicts: 140 of 147 train+dev tasks consumed, no confirmation pool; E9 says constructed workloads cannot support the claim; DC-11 and REQ-J22-01 "right place" unmet; no recorded AUTH for the memory lead; principle 3 needs recording.
10. Citation and arithmetic slips that would propagate: M4 S "0.07-0.27" (really 0.03-0.48); M4 "brackets P1's -16%/+16%" (no); M4 "0.52 vs 0.22" (not found); M3 "server: every non-oracle negative" (task rule positive); M3 "K=1 only at beta 8"; M3 own_task 0.45/0.49/0.55 (0.43/0.47/0.54); M3 mean 3.9 (3.8); M2 H5 -0.10/-0.37 (-0.11/-0.38); line-number slips (items 13, 15, 29, 32).
