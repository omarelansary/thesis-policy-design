# M4: power, falsifier, population (memory phase, 2026-12-16)

Saved by the MP lead from M4's hand-back (M4 could not write: single-writer guard). Unchecked by a second reader; M5 will review. Scripts/outputs by M4: `mp/m4/{effect.py,power.py,hregion.py,pools.py,sim.py}`.
Labels: [F] file:line, [I] inference or computation, [U] unknown. PKG = design/package-v5, D6 = PKG/inputs/d6, e08 = evidence/literature-20261019/v5-ls-e08-arxiv-pdf-2608.20664.txt, m01 = v5-bm-m01-arxiv-html-2411.00640v1.txt. The accuracy margin is not chosen anywhere; nothing here is authorised.

## 0. Headline
1. Effect size [I]: a user-level seeding rule that exists in practice moves the bill by about -11% to +3% on AppWorld-like short tasks (median -2% to -4%). AppWorld-chance user memory -4% to +6%; role memory like P1 pop6 -6% to +3%; template/sibling memory -10% to -24% but it is not user memory. In a deferral-harness real regime 0 +/- 0.5%, oracle ceiling 3.7% (roadmap l.24). Inputs uncertain by a factor 2-3 each.
2. Sample size [I]: ruling out +/-delta (equivalence, 80% power, one run per session, user ICC .25) needs sessions N for low / mid / high variance of 174 / 463 / 926 at 10%, 732 / 1,953 / 3,906 at 5%, 2,077 / 5,538 / 11,077 at 3%. Detecting needs about 0.7-0.9 of these. Variance uncertain by 3.5x; ratio of totals up to 5x more.
3. Pool limits [I]: no AppWorld pool can rule out below about 7-12% (417 tasks) or 12-19% (train+dev, 147). 3% and 5% unreachable. Constructed users add nothing beyond the scenario clusters.
4. Rule: "fairly shown not to help" = gates pass AND N and cluster minimums met AND bill interval inside +/-delta in both A and B(ii) AND mechanism check agrees; else INCONCLUSIVE with a reason code (a valid outcome).
5. Source gaps (M4's report): the Six Pitfalls text was not found at the path M4 was given, so all Six Pitfalls claims are from the brief only (MP lead: check path, see section 6); "G37" and "searches at most 14.9% of the bill" not located (the 14.9% came from the lead's own papers note, to be re-verified); DreamBench-SWE does not pre-register an equivalence margin, it says its bands "are diagnostics, not equivalence margins" (e08 l.1852, l.2044), so the brief overstated it.

## 1. Effect size to detect or rule out
### 1.1 Facts that bound it
- [F] P1 role memory (pop6) vs none, 33 sessions, 16 users: billed -16% (-$0.039 to +$0.008 per session), +16% if a cap-cut session counts (-$0.031 to +$0.074); about one search saved (-1.14, -1.72 to -0.63); sign flips on one or two sessions (PKG/inputs/p1/RESULTS-P1.md:43-52, 63-65, 81). Mean per-session ratio 1.08, median 0.97 (:91). Relative interval about -57% to +12% [I, from :43 and none r1 $3.002/44 sessions, :28-29].
- [F] ATRBench pilot: own-list vs none hit@3 -0.007 (-0.033 to 0.018), not resolved; 20 persona clusters, synthetic recurrence (D6/D6-ATR-PILOT-RESULTS.md, results table).
- [F] SWE-chat corrected accounting (Claude Code-like harness): seeding about 0 +/- 0.5% of session bill; saved share 0.06-0.20%; accounting error 10-40% of each term (D6/D6-SWECHAT-DIRECTION-AND-DELEGATION-PROPOSAL.md:6, 9, 22). Detecting 3% net directly "would need about 780 pairs (G3)" (:26).
- [F] Pooled real regime: definitions about 5.4% of bill (4.1-7.1), oracle exposure ceiling 3.7% (2.6-5.1) (PKG/20-research-roadmap.md:24).
- [F] AppWorld has no per-user signal: same user's other tasks predict needed tools 0.25 vs 0.27 random; siblings 0.97; 49 of 49 scenarios have three different users; no real time order (D6/D6-APPWORLD-CHECK-2026-11-24.md:8-9, 17-18). P1's users are a construction (RESULTS-P1.md:87).
- [F] Oracle ceiling (all needed tools declared; never-capped tasks, r = 0.08): A1-S/A1 = 0.85 (DS, 0.76-0.93), 0.74 (gpt-oss, 0.62-0.87) (PKG/inputs/stagec/STAGE-C-CLOSURE-2026-12-13.md:41-42). +5 unneeded definitions cost about +4 to 8% (:81, :106; DS 1.08, 1.02-1.14; gp 1.04 not resolved: :43-44). One avoided search saves about one request bill (DS 0.88, gp 1.48; :19).
- [F] About 3.7 needed tools per task-pass (420/114), predictor recall 0.929, precision 0.58 (closure-dsflash.json, key H_predictor).

### 1.2 Effect model [I] (effect.py)
Net bill change = -c*rho + p*(m - 3.7*rho). c = oracle ceiling 0.10-0.26; p = cost per unneeded definition 0.4-1.6% of bill; rho = share of needed tools covered; m = seeds offered. Uniform draws, 20,000 per case; 5th / median / 95th percentile (%, negative = saves):
| Case | 5th | median | 95th |
|---|---|---|---|
| per-user memory at AppWorld chance (rho .15-.35, m 4-8) | -4.0 | +0.4 | +5.8 |
| role memory like P1 pop6 (rho .25-.45, m 6) | -6.1 | -1.6 | +2.6 |
| good habit-gated per-user rule (rho .3-.6, m 2-4) | -12.1 | -6.5 | -2.2 |
| template/sibling memory (rho .9-1, m 3-5), not user memory | -23.5 | -16.4 | -9.5 |
| seeds with no benefit (rho 0, m 3-6) | +1.8 | +4.2 | +8.2 |
Check [corrected by M5]: the pop6 row (-6.1 / -1.6 / +2.6) contains only P1's -5% point estimate; P1's -16% and +16% lie outside it. Its saved-search share is 1.14 of about 3.9 searches per session, 29% (RESULTS-P1.md:32, 43). It does not explain the +16% runaway sessions.
Second route: calc/memory_seed.py rev 4 with measured prompt H = 14,500, r = 0.1, client search, T = 8 or 12: h* = 0.14-0.21. At h = 0.14 net +0.3% to +1.5%; at h = 0.27, -0.7% to -5.8%; at h = 0.5, -3% to -16% (m = 3-6). Cells with m*h above 3.7 needed tools ignored.
Range [I]: rule with precision 0.14-0.5: -11% to +3% on AppWorld-like short tasks, typical -2% to -4%; best case with template information -10% to -25%; deferral regime with short definitions +/-0.5% to +/-4%. A model spread, not a confidence interval.

### 1.3 What size is worth caring about (not chosen)
No record states one. It belongs to G0a/G0b with the human (20-research-roadmap.md:277, section 14 item 4). Anchors: (a) identical-design pass-to-pass spread S, 0.03-0.48 on the whole bill across chunk cells (STAGE-C-CLOSURE:11; 0.27 is the drift-flag threshold in closure-dsflash.json) [corrected by M5]; (b) break-even m <= s*g (g = 3.7% gives 0.033 at s = 0.9; D6/D6-REVIEW-FORMULATION-MARGINS-2026-12-05.md:8, 28); (c) the model's range: effects above about 6% need a rule far better than AppWorld's user signal; (d) Six Pitfalls "about 170 paired tasks for +/-5%" [U, brief only]. Suggested grid to declare, not select: 3, 5, 10%, reported together, as phase B reports accuracy against several margins (PKG/inputs/rq/PHASE-B-REQUEST-2026-12-13.md:15 item 2).

## 2. Sample size
### 2.1 Variance inputs
Unit: per-session log ratio seeded/none on the same session. V = Vp + Vw/k.
- L (typical, never-capped, DS-like): Vp .02, Vw .13, V1 .15. [F] never-capped DS run SD of log ratio 0.27-0.37, persistent SD 0.00-0.16 (closure-dsflash.json, task_by_arm_interaction_never_capped_tasks; PKG/tools/stagec_closure.py:310-315); gpt-oss higher (0.38-0.57; persistent 0-0.39).
- M (pooled): Vp .15, Vw .25, V1 .40. [F] D6 pooled per-run SD 0.64-0.66 (D6/D6-REVIEW-POWER-COST-2026-12-05.md:95); split is M4's choice.
- H (tail-driven, DS-like): Vp .30, Vw .50, V1 .80. [F] DS all-task run SD 0.78-0.91, persistent up to 0.63 (closure-dsflash.json, task_by_arm_interaction_log_bill); capped tasks carry 43% of A1's bill (STAGE-C-CLOSURE:23).
- Clustering [F]: scenario DEFF on the mean log ratio median 1.87 (1.08-2.83), ICC of paired difference median .26 (-.15 to .48) (D6-REVIEW-POWER-COST:41, 95). Sessions within users: DEFF = 1+(S-1)rho, S = 3, rho .10/.25/.45 (DEFF 1.2/1.5/1.9). No user-level ICC for the seeded-minus-none difference exists [U].
- Uncertainty [F]: planning variance known to a factor 3-4 (A0 Vp .081, 0.000-0.214; Vw .048, 0.000-0.148; 20-research-roadmap.md:274).
- Ratio of totals A: variance up to about 5x the mean log (M4 cited 'D5 PS/A1 log half-width 0.52 vs 0.22; D6-REVIEW-POWER-COST:105'; M5: NOT FOUND, line 105 is a heading; treat the factor 5 as [U]). Multiply by up to 5, or report the two-part bill (STAGE-C-CLOSURE:25).

### 2.2 Tables (k = 1 run per session, power .8, alpha .05 two-sided or two one-sided .05; N = analysed returning sessions; U = N/3 users; power.py)
(a) Detect a bill effect of delta, rho .25 (DEFF 1.5); N (U):
| Variance | 3% | 5% | 10% |
|---|---|---|---|
| L | 1,904 (635) | 671 (224) | 159 (53) |
| M | 5,076 (1,692) | 1,790 (597) | 424 (141) |
| H | 10,152 (3,384) | 3,580 (1,193) | 848 (283) |
Effect of rho at M, 10%: .10/.25/.45 gives 339/424/537; at 5%: 1,432/1,790/2,267.

(b) Rule out an effect larger than delta either way (TOST, true effect 0), rho .25; N:
| Variance | 3% | 5% | 10% |
|---|---|---|---|
| L | 2,077 | 732 | 174 |
| M | 5,538 | 1,953 | 463 |
| H | 11,077 | 3,906 | 926 |
If the true effect is delta/3 (D6's -m/3 case raised n 2.1-2.7x): L 3,378/1,191/282; M 9,008/3,176/753; H 18,015/6,353/1,506. One-sided "no reduction beyond delta" at true effect 0 needs about 0.72 of (b). M at 10% for rho .10/.25/.45: 370/463/586.

(c) Repeats k = 1/2/3 (equivalence, rho .25), sessions N:
| Variance | 3% | 5% | 10% |
|---|---|---|---|
| L | 2,077/1,177/877 | 732/415/309 | 174/98/73 |
| M | 5,538/3,808/3,231 | 1,953/1,343/1,139 | 463/318/270 |
| H | 11,077/7,615/6,461 | 3,906/2,685/2,278 | 926/636/540 |
Runs rise with k (M, 10%: 463, 636, 810 runs per arm); repeats help only while Vw dominates (D6-REVIEW-POWER-COST:105).

(d) Factor 3.5 on V (M, equivalence): V .114/.40/1.40 gives 3%: 1,582/5,538/19,384; 5%: 558/1,953/6,835; 10%: 132/463/1,620.

(e) Smallest equivalence half-width a pool supports (power .8, true 0, DEFF 1.9, one run per task; pools.py), L / M / H at k = 1 (k = 3 in brackets):
| Pool | L | M | H |
|---|---|---|---|
| dev 57 | 19% (13) | 29% (23) | 38% (31) |
| train 90 | 15% (10) | 24% (19) | 32% (25) |
| train+dev 147 | 12% (8) | 19% (15) | 26% (20) |
| test_normal 168 | 11% (8) | 18% (14) | 24% (19) |
| test_challenge 417 | 7% (5) | 12% (9) | 16% (13) |
[I] 5% is reachable only on L at 417 tasks with k = 3; 3% nowhere. Reusing the same 49 (train+dev) or 139 scenarios in many constructed histories leaves effective clusters at about the scenario count; analyse clustered on the coarser unit and show both.

(f) Accuracy side (margin not chosen): paired non-inferiority, power .8, one-sided .025, d 0.14 (A/A flip share 0.137; D6-REVIEW-POWER-COST:39, 49-62), x1.4 clustering: margin .15: 60 -> 84 sessions; .10: 126 -> 176; .05: 456 -> 640; .03: 1,240 -> 1,740. At margins of .075 or tighter the accuracy side, not the bill, sets the sample; a pool of at most 147 tasks supports it only with repeats at s about .9 (:80-81).

(g) Cost [I]: DeepSeek about 12.6-15.5 requests per task (D6-REVIEW-POWER-COST section 6). Five arms (none, seeded, placebo, equal-history, oracle) at N = 463 and 14 requests is about 32,000 requests; about 16 hours per 100 sessions of five arms at 450 requests/hour. Remaining quota (23,300 on 2026-12-05) is [U] today.

(h) Check [I] (sim.py): symmetric tails and 19/30/60 user clusters, cluster-mean t interval coverage 0.948-0.957. Asymmetric runaway tails and the ratio-of-totals bootstrap not re-tested; the roadmap records undercoverage 0.81-0.92 at 19 clusters (20-research-roadmap.md:274). Miller reports clustered SEs over 3x the naive ones (m01:276).

## 3. Proposed decision rule for "fairly shown not to help" (for pre-registration; not adopted)
Estimand: R = bill of seeded arm / bill of none arm on the same sessions, as A (ratio of totals) and B(ii) (geometric mean per session) (20-research-roadmap.md:104-105), plus the two-part bill (cap rate, uncapped bill); accuracy as an interval against every candidate margin, no margin adopted (as PHASE-B-REQUEST:15). Region delta from the human's grid.
Gates (fixed and hashed before outcomes; a failed gate gives INCONCLUSIVE, never "no help"):
- **G-H headroom:** (i) an oracle-seed arm (seeds = tools the session needs, as A1-S) on the same sessions must show a bill reduction whose interval excludes 0 and whose point estimate is at least 2*delta; (ii) the none arm averages at least s_min searches per session (value from P1's 3.9 and a pilot, not chosen here). Borrowed idea: no-memory headroom gate, B0 pass <= 0.40 preferred / <= 0.50 max (e08:3067-3070); strata with B0 at 12/12 invalid (:1856, :3470). New: headroom defined in bill terms via an oracle arm.
- **G-S stability:** (i) A/A (none run twice, or split-half by user clusters): its ratio interval inside the region and its spread S (a difference counts only if it exceeds the larger S; STAGE-C-CLOSURE:60) below delta/2; (ii) two passes or two disjoint cluster halves agree within delta/2. Borrowed: seed-spread bands 0.12 preferred / 0.16 max (e08:3082); A/A floor and seed stability from Six Pitfalls [U, not read]; the S rule from D5/A0.
- **G-C controls:** placebo (same number and size of seeds from another user or the role pool; ATR condition C and P1 pop6 are precedents) and equal-history (same added tokens, same cache position, no tool seeds). "No help" requires seeded arm equivalent to none and placebo indistinguishable from seeded; a placebo that differs from none means seeds act through size or position, so the memory-content test is inconclusive. New: no stored paper gives this control pair for memory seeds in a billing test.
- **G-N minimum informative sample:** precomputed N_min and U_min from section 2 on the upper variance bound after an internal pilot with a pre-registered re-estimation rule (20-research-roadmap.md:274 item 2); at least 30 user clusters and 30 scenario clusters (roadmap requires not fewer than the stand-in's 19; DreamBench primary uses 60 trap clusters, e08:2705-2706). If achieved N after pre-declared exclusions is below N_min, the verdict is INCONCLUSIVE (underpowered). Borrowed: "failure to reject is not equivalence" (e08:1957-1962), power by nonzero clusters (e08:3018-3027; table E.6 about :3593-3650), Miller's paired clustered power formula (m01:448, MDE inversion :452).
- **G-M mechanism check:** measure precision h (seeds called/seeded), searches avoided and carry; compare h with h* from calc/memory_seed.py at measured T, K, r and definition size. A bill region +/-delta maps to |h-h*| < 0.07-0.27 (3%), 0.12-0.44 (5%), 0.23-0.89 (10%) for m = 6 to 3 (hregion.py; slope 11-43 percentage points of bill per unit h). Per-seed counts are far less noisy than bills (P1: searches saved resolved at 33 sessions, bill not). Sign must agree with the bill; accounting error 10-40% per term, so this corroborates only. New.

Verdicts (exactly one, with reason codes):
1. **SEEDS HELP:** all gates pass and the bill reduction interval lies beyond delta_help; accuracy interval reported against every margin (the human's margin decides whether it is a claim).
2. **FAIRLY SHOWN NOT TO HELP (at delta, in the tested regime):** all gates pass; 90% interval of R (two one-sided .05 tests, or one-sided for "no reduction beyond delta") inside (1-delta, 1+delta) for both A and B(ii), the same in two passes, placebo and equal-history agree, G-M consistent.
3. **HARMS:** interval of R above 1 beyond delta, gates passed.
4. **INCONCLUSIVE:** any gate fails, or A and B(ii) disagree, or G-M contradicts; reported with the reason and the smallest delta the data could have supported. A valid outcome; DreamBench publishes its null and refuses to promote secondary analyses (e08:3224-3228).
Scope on every verdict [I]: constructed recurrence tests mechanisms only; a real-user claim needs real recurrence (E9, PKG/21-controlled-experiments-conditional-designs.md:73); one model route, text-appended layout, stated r; models not pooled.

Borrowed vs new:
- DreamBench-SWE: freeze/hash, null published, no rescue by secondary analyses (e08:3209-3228); "failure to reject is not equivalence"; minimum clusters; seed-spread bands (:1957, 3018-3027, 3082). It does not pre-register an equivalence margin.
- ROPE (Corani et al., k26:272-297, 361-363): no uniquely correct limits, show several widths, decide by mass in region; their +/-0.01 default is for classifier accuracy and does not transfer. Here: frequentist interval inclusion with a grid (Bayesian optional).
- Miller: paired, clustered SE, MDE, repeats (m01:98-102, 276, 448-452).
- Six Pitfalls [U, brief only]: A/A floor, seed stability, about 170 pairs for +/-5%.
- New in this note: oracle-seed headroom gate in bill terms; placebo plus equal-history pair; h against h* as a low-variance second criterion; reason-coded INCONCLUSIVE tied to a minimum N.

## 4. Population options (options only; no recommendation)
Benchmark rule [F]: test splits "only for testing your agent and getting the aggregate score; do not look into these tasks or their task-wise evaluation reports; no tuning" (PKG/inputs/d5/D5-RESULTS.md:6). Whether held-out per-task outcomes may feed a paired design is open for the human (D6-REVIEW-POWER-COST section 9). The charter bars test_challenge content and phase-B outcomes.
| Pool | Size | Contamination and reuse cost | Human decides |
|---|---|---|---|
| AppWorld train | 90 tasks, 30 scenarios | P1/P2 ran on train/dev with outcomes visible; v0's history and predictor examples come from all train ground truth, its pilot used 10 train scenarios (PROGRAMME-2026-12-13.md:18, PHASE-B-REQUEST:6). Not independent of what the main programme tuned; development-grade; supports only a 15-32% region | whether train is a development population for memory |
| AppWorld dev | 57 tasks, 19 scenarios | 15 tasks/5 scenarios were pilot tuning; designer-seen in every study; highest selection risk; 19 clusters give unreliable intervals (coverage 0.81-0.92) | whether dev may tune seed rules (then another pool must confirm) |
| train+dev | 147 tasks, 49 scenarios, 83 users; 34 users with >=2 tasks (98 tasks); 22 users in both (D6-APPWORLD-CHECK:8) | largest legal exploration pool; scenario clusters bound the information; ruling out below about 12% not possible | what is held back to confirm |
| test_normal | 168 tasks, 56 scenarios | used once by D5 (A1, PS, CA, K0; aggregate only; K0 added after results known; per-task bills used in the bootstrap, whether within the rule is open; D5-RESULTS.md:6). New arms there are further looks and must be registered (SWECHAT-DIRECTION:31). Programme lists it "not used for confirmation" (PROGRAMME:20). Paired per-task accuracy unavailable (passed blank, D6-REVIEW-POWER-COST:6); the user field of test tasks was never read, reading it needs the human's explicit decision (D6-APPWORLD-CHECK:24) | whether a second look is accepted and how it is labelled |
| test_challenge | 417 tasks, 139 scenarios | reserved for and in use by phase B (frozen 2026-12-13; AUTH-081, INT-T-140); ids may be used, never content or outcomes (PROGRAMME:19). The only pool large enough for 7-12%, but a second use after phase B contaminates its held-out status; a memory store cannot be built from ground truth (rule), so it would come from the agent's own earlier sessions. M4 does not recommend it | whether it may be used at all, only after phase B is closed and audited |
| New constructed pool (users assigned over train/dev/other tasks, or a new benchmark such as persona sets in PKG/17-benchmark-register.md) | ATR pilot had 20 personas, 284 sessions (selection only, synthetic recurrence) | "No manufactured tasks without the human's explicit go-ahead" (DC-11, qualified by INT-T-106). Recurrence is the author's assumption; per-pair variance unknown (20-research-roadmap.md:117); mechanism claims only (E9) | whether any constructed pool is acceptable and for which claim |
| Real returning users | E9: the human's own log, n = 1; SWE-chat accounting aggregates | the only route to a real-user claim; today observational 0 +/- 0.5%; no scorer in logs | whether to extend logging and the ethics route (SWECHAT-DIRECTION:46) |

## 5. Open decisions for the human and risks
Decisions (none taken):
1. Bill region delta (3, 5, 10% or other) and one- vs two-sided "not help"; changes N by up to 20x.
2. Population for exploration and any confirmation; whether test_normal may be looked at again; whether test_challenge is ever available after phase B.
3. Whether constructed returning users are acceptable for the memory claim (DC-11; E9 says not replaceable); if so the verdict is mechanism-level.
4. Accuracy margin (undecided; reported against 0.05/.075/.10) and whether accuracy gates a "SEEDS HELP" claim (REQ-U1206-19; 20-research-roadmap.md:281).
5. Primary estimand: A or B(ii); A may need up to 5x more sessions.
6. Budget: arms (none, seeded, placebo, equal-history, oracle, A/A repeat), about 32,000 requests at N = 463, quota and route; no money authorised.
7. A new literature search for a memory-benchmark standard (needs an AUTH; only DreamBench, Miller and ROPE stored).
8. Whether to run an internal pilot first to measure persistent variance and user ICC (the factor 3-4 in V exceeds the differences between feasible designs).
Risks [I]:
- Infeasibility: rule-out at 5% or below needs thousands of sessions at plausible variance, and the expected true effect (about -2%) lies inside the region, so a test powered for 10% cannot separate "no effect" from "-5%". INCONCLUSIVE at the tightest delta the human cares about is a likely outcome.
- Variance mis-specification (factor 3-4): internal pilot, upper-bound planning, reason-coded inconclusive.
- Tail risk: runaway sessions (P1 76f2c72_3, 7d7fbf6_1) decided the point estimate both ways (RESULTS-P1.md:47-52); report A, B(ii) and the two-part bill; pre-declare cap handling.
- Wrong effect object: template overlap (0.97) is not user memory (0.25 = chance) (D6-APPWORLD-CHECK:21-22).
- Seed layout: P1 put seeds in the tools array and broke the cache (cached share 0.63-0.74; RESULTS-P1.md:85); text-appended layout is required or the effect is a layout artefact.
- Accounting error 10-40% per term weakens the mechanism check near h*.
- Clustering: crossed user x scenario clusters, 19-49 scenarios in exploration pools; intervals unreliable below about 30 clusters.
- Repeated looks: dev and train designer-seen, test_normal used, test_challenge in use; any rule tuned on dev needs a different confirming pool.
- Source gaps: Six Pitfalls unread by M4; G37 and the 14.9% figure not located; D6 formulation note's FDA/ICH and margin sources read at snippet level only (D6-REVIEW-FORMULATION-MARGINS:3).

## 6. MP lead notes
- Six Pitfalls text: confirmed missing. The scratchpad now holds only CANON-STATUS-2026-12-16.md and mp/; the earlier papers note and deep/ folder (which included the Six Pitfalls text) are gone from it (cleared since 13:55). Six Pitfalls claims stay [U] until the paper is re-read from the stored literature or re-fetched (re-fetch needs an AUTH).
- The "14.9% of bill" figure is from my own papers note and must be re-sourced by M5.
- Corrected for the record: DreamBench-SWE gives diagnostic bands, not a preregistered equivalence margin; my earlier brief to M4 overstated this.

## 7. ERRATA from M5 (applied 2026-12-16)
- Applied inline: S range 0.03-0.48; pop6 row brackets only -5%; "0.52 vs 0.22" NOT FOUND.
- DEFF for 6 measured sessions per user (M3's design) is 1+5x0.25 = 2.25, not 1.5: rho .25 equivalence N(10%) = 260 / 694 / 1,389 (L/M/H); N(7.5%) = 476 / 1,268 / 2,536; N(5%) = 1,099 / 2,929 / 5,859.
- The 14.9% share is sourced: `MEMORY-EVALUATION-ANALYSIS.md:9` (P1 GLM no-memory runs; 215 search-only requests of 939; $0.793 of $5.317). One route, now gone.
- Line slips: roadmap estimand A is at :103 (not :104-105); the threshold item is :276 (not :277); "none r1 $3.002/44" row is RESULTS-P1:30 (not :28-29).
- **Decision rule hole (M5 4iv):** with these gates the rule cannot return SEEDS HELP or FAIRLY SHOWN NOT TO HELP at any feasible AppWorld pool for the expected effect (-2% to -4%): G-H(i) caps delta at 7.5% on DeepSeek (oracle ceiling 15%) and 13% on gpt-oss (26%); G-N at 7.5% needs 317/845/1,691 sessions (476/1,268/2,536 at DEFF 2.25) vs a 147-task pool; G-S(i) needs S < 0.0375-0.05 vs measured 0.03-0.48; G-N needs >=30 user clusters. Present the rule as a reporting scheme ("unresolved; smallest resolvable delta = X"), and treat 2 x delta, delta/2 and 30 clusters as proposals only (thresholds are the human's).
- Six Pitfalls claims remain [U]: the paper text is not available (scratchpad cleared); DreamBench-SWE gives diagnostic bands, not a preregistered equivalence margin.
