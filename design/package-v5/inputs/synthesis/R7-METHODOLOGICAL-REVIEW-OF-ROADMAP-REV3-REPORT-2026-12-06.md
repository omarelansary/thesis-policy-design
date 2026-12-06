# Researcher report R7: bounded independent methodological review of roadmap revision 3 and the four notes of 2026-12-06 (2026-12-06)

**Provenance.** Final report of a fresh-context subagent (general-purpose) launched by the lead under AUTH-071 amendment 6 (INT-T-117, the one bounded review the human allowed). It was told to read the human's principles and INT-T-117 first, to look only for consequential methodological problems (no re-drafting, no new revision cycle), to review `20-research-roadmap.md` (revision 3, commit adf8116) and the notes `CEILING-CLOSURE-AND-VARIANCE-NOTES`, `VARIANCE-QUANTITY-REQUIRED-BY-THE-DESIGN`, `ACCURACY-STANDARD-JUSTIFICATION`, `F3-LITE-RULE-AND-THRESHOLD-RECONCILIATION` and `SUPERVISOR-SCOPE-QUESTIONS` (commit ecc8181) with their scripts, and to spot-check at least 15 numbers or quotations. Read-only; no network; no API. The text below is its report **verbatim** (model output; the harness indent is removed); it is evidence of what the reviewer reported, **not a verified fact**. The lead's response (which findings were checked, what was corrected, what was not) is in `ops/DESIGN-DECISIONS.md` WD-139 and in section 14 of the roadmap. "Syn" is `inputs/synthesis/`.

---

# Independent methodological review of roadmap revision 3 (one round, read-only)

I did not edit anything in the repository, made no network or model requests, and wrote only to the scratchpad. I re-ran the four lead scripts with `python3 -I`. Their stdout is byte-identical to the committed `*.stdout.txt` files, so the arithmetic is reproducible. All findings below concern design and inference, not arithmetic. Paths are under `/home/omar/Documents/thesis-policy-design/design/package-v5/` unless stated. "Roadmap" is `20-research-roadmap.md`, "Syn" is `inputs/synthesis/`, and L is a line number.

## 1. Findings, ranked

**F1. Consequential. The accuracy standard turns a constraint into a trade-off, and the note calls that "settled by derivation".**
- *Claim attacked:* Syn `ACCURACY-STANDARD-JUSTIFICATION` L39, "Settled by derivation (methodological, mine): the form of the standard", and L17, "no margin pre-declared".
- *Evidence:*
  - The algebra is right: net cost = bill + φ·b_ref·failure gives d ≤ (1−A)/φ.
  - Choosing this objective is a value judgement. The human's wording is a bill minimised "with accuracy nearly the same", which is a constraint.
  - In the net-cost form, any saving buys accuracy. The note's own retry valuation at L14 tolerates a loss of 0.17 at A = 0.8 and s = 0.85. That is 17 points, which is not "nearly the same".
  - φ is a margin with a different knob: d* = (1−A)/φ. Someone still has to choose φ. L40 offers three options for the asserted φ, and the recommendation (b) reports three valuations side by side. L21 says the choice is a scope decision for the supervisors and the human.
  - φ is denominated in the baseline's bill (`b_ref`, `net_cost_phi.py` header). A human's cost of a failed task does not scale with token price. The same real failure cost is therefore a different φ on MiniMax, GLM or DeepSeek, and under reference-unit versus list prices (M7). The thesis's model-agnostic billing equation (DPR-0006, STATE B) does not carry over to the φ-window, and a φ-window pooled across models mixes unlike units.
  - The supervisors' file still asks S5 as "tolerable loss in tasks solved" (`SUPERVISOR-SCOPE-QUESTIONS` L13). The accuracy note L21 says S5 is "now phrased" as a φ question. The two documents disagree, and the φ rephrasing is the lead's framing.
- *Why it matters:* it changes what "accuracy preserved" means and which claims can be asserted.
- *Smallest correction:*
  - Re-label the net-cost form as one candidate objective, not as settled methodology.
  - Keep the constraint form co-equal: a non-inferiority margin in tasks solved, set by the stakeholder.
  - State φ in absolute failure-cost units next to `b_ref`, per model.
  - Move the choice of form to Part A or Part C.

**F2. Consequential. The ceiling test cannot show that behaviour exceeds the 3.7% ceiling. It mixes run noise with exposure response, and it uses the wrong ceiling.**
- *Claim attacked:* Roadmap L10 and L91-97, "request ratio differs from 1 by more than 3.7% in 16 of 18 cells"; Syn `CEILING-CLOSURE` L12.
- *Evidence:*
  - I recomputed the same-design pass-2 over pass-1 request ratio in 17 cells (script in scratchpad, `reqnoise.py`). It exceeds 3.7% in 13 of 17 pairs with nothing changed. The median |ln| is 0.067, against 0.133 between arms.
  - So most of the 16 of 18 is what noise alone gives. The real between-arm excess is about 2x noise, and the arms also differ in kind (CA has no tool block, PS has a predictor call, KS arms are oracle catalogues).
  - The 3.7% is a FreeInference logged-regime figure for definitions of tools never called (D6 round 3 report E2). AppWorld arms have very different definition shares: K0 costs 2.4 to 3.2 times A1.
  - KS-60 and KS-120 are counted in the 18 while K0 is excluded, although their direct term is also large.
- *Verdict:* the logical point stands. A ceiling on T1 does not bound T3 to T5, and withdrawing ceiling-based closure is right. But that rests on the argument, not on this test. The test does not demonstrate what it is cited for.
- *Smallest correction:* put the same-design request-ratio noise (13 of 17, 0.067) beside the 16 of 18. Say the count is illustrative and that the 3.7% is not an AppWorld ceiling.

**F3. Consequential. Retiring readings (a) and (b) does not leave a usable planning variance, and the explanation for the low DeepSeek variance is contradicted by the data.**
- *Claim attacked:* Syn `VARIANCE-QUANTITY` L13 and L15, and the resolution at L28-32.
- *Evidence:*
  - "Not consequential" holds only when pooled over 11 overlapping cells, where the arms in a study share one A1. In the A0 cell it is consequential: 0.027 against 0.061 gives 224 against about 350 tasks at 0.05 and k = 1.
  - The cluster-aware direct estimate (V1 − C) is the same quantity as reading (a), so the "replacement" 167-224 simply takes the (a) end.
  - The cluster-aware A0 components are very uncertain (`design_variance.stdout.txt`): Vp_c 0.081 with a 95% interval of 0.000 to 0.214, and Vw_c 0.048 with an interval of 0.000 to 0.148. One cell has a negative C (d4/GLM/CA, −0.097). The pooled Vp_c = 0.077 averages cells of both signs.
  - L15 says DeepSeek's variance is lowest "because DeepSeek's baseline accuracy is high". The stdout pass means say otherwise: DeepSeek A1 is 0.82 and 0.86, below MiniMax A1 at 0.88 and 0.89. What is near ceiling on DeepSeek is the X arms (CA 0.96 in both passes, so wX = 0.000 in `reconcile_vw.stdout`).
  - The internal-pilot remedy (L28) gives no pilot size and no rule for acting on an estimate with a 0-to-0.2 interval. It also says only "the usual caution" about the adaptive step in a non-inferiority test.
- *Smallest correction:*
  - State that planning variance is known only to a factor of about 3 to 4.
  - Specify a minimum number of clusters in the pilot block, or plan on an upper bound.
  - Replace the explanation of the DeepSeek variance with "X arms near ceiling [I]".
  - Say that (a) versus (b) matters in the A0 cell.

**F4. Consequential. Roadmap rev 3 and the supervisor file still carry the superseded sizes, and the dossier contradicts the lead's own later note.**
- *Evidence:*
  - Roadmap L100 gives "185 to 350 … 82 to 156 … 47 to 88" and cites `reconcile_vw.py`. L147 says W-16 is "reconciled as a range". L116 says "the margin 0.10 is resolvable". L117 gives "157 to 221 tasks floor at 0.05".
  - Syn `VARIANCE-QUANTITY` L25 and L34 say those are the iid stand-in figures. The pooled cluster-aware sizes are 733/487/405 at 0.05 and 184/122/102 at 0.10 against a pool of 147. So 0.10 is not resolvable at k = 1 in GLM- or MiniMax-like regimes.
  - Supervisor file L13 (S5) quotes "185 to 350 … 82 to 99 … 47 to 56". L26 (M4) says "report as a range, neither reading is picked". Both are contradicted by the later note. The human is about to review and send S5.
  - The accuracy note's own sizing at L20, "about 7,800 task-runs" for a half-width of 0.007 and about 90 for 0.067, assumes a per-task variance of 0.1. The variance note's design quantity pooled at k = 1 is 0.233 (A0 cell 0.071), a spread of about 0.7x to 2.3x.
- *Smallest correction:* a one-line erratum in the roadmap and in S5/M4 ("sizes depend on the standard and on a regime-specific variance: A0 cell 42-56 at 0.10, pooled regimes 102-184; planning variance is measured in the experiment"). No re-draft is needed.

**F5. Consequential. The F3-lite "reconciliation" is a consistency check with free inputs, and parts of it are overclaimed.**
- *Claim attacked:* Syn `F3-LITE-RULE` L2, L22, L25-27.
- *Evidence:*
  - **Core size.** The script passes 3,000 tokens for AppWorld. D-01 as defined (`calc/regime_bill.py`, "core = 5 non-deferred tools plus a search tool") gives 5·150 + 300 = 1,050. With a 1,500 core the script's own sensitivity gives about 31-40 tools at D = 3 to 4.4. The same table shows a 1,500-to-3,000 core shift moves N* by 10-12 tools, which is the size of the P5 versus pilot gap.
  - **Uncached core.** The stdout also gives 113 (GLM) and 131 (MiniMax) for an uncached core. The note reports only the cached case (42 and 55).
  - **Inputs differ from the table.** The doc table lists D = 3.3 for GLM and T = 7 (expose arms) and 12.5 (A1). The script hard-codes D = 2.9 and T = 9 for both models. The second sentence of L22, "D-01 with these inputs", therefore does not describe what was run.
  - **Unmeasured defaults.** H = 5,000, Q = 150 and K = 3 are D-01 "assumptions (none has an empirical source)" per its docstring. P5's own results say D-01 over-states deferral at n = 10 by about 25% (1.29 against 1.03-1.06).
  - **Sign counts are near vacuous.**
    - P5 "4 of 4" holds for any N* between 10 and 30, and the same data were used to calibrate d.
    - Group B "6 of 6" holds for any N* below 60. The MiniMax KS-60 interval (0.90-1.38) includes 1.
    - The pilot "7 of 9" counts the two K0 cells, which are trivially above 1. Excluding them it is 5 of 7.
    - The pilot's 15 tasks are dev tasks and group B uses the same 57-task dev set, so the two are almost certainly not independent. [Overlap by task id not checked.]
    - L26 says both "no cell contradicts" and that two cells miss.
  - **A behavioural term sits outside D-01.** GLM A1 makes 12.5 requests against 7 under KS. That is 5.4 extra requests for D = 3.3 discoveries, so a behavioural term T3 lies outside D-01. The script header promises an E/b decomposition from measured requests, but the code only evaluates D-01's N*.
- *What is supportable:* "not a contradiction; N* is dominated by D, core size and T; AppWorld crossing bracketed between about 55 and 90; D-01 spans about 25-65 (cached) or 113-131 (uncached)". "One equation with measured inputs" is not.
- *Smallest correction:* report N* for all core cases, use or state the actual D and T, and drop or qualify the sign counts.

**F6. Consequential. The roadmap misreads a source on the large-catalogue regime and so misstates what evidence exists.**
- *Evidence:* Roadmap L24 says "229 of 240 tool sets from one account", and ER1 and W-01 (L80, L129) say "large D from one account". The source (`inputs/d6/D6-REVIEW-LARGE-CATALOGUE-2026-12-05.md` L10, L40, L55) says 229 of 240 sets are single-account (each set belongs to one account). D at or above 26k covers 48 accounts and 1,017 sessions, of which 36 accounts have three or more sessions and 21 have ten or more. Only D at or above 50k is dominated by one account.
- *Why it matters:* W-01's reopen condition ("several accounts at large D") is already met. ER1's "what exists now" understates the observational evidence on the large-D corner, which affects what ER4 and W-28 must obtain by designed variation.
- *Smallest correction:* fix the wording in L24, L80 and L129.

**F7. Consequential. "Equivalent evidence" for contemporaneous multi-arm runs is asserted, not argued, for the cache term.**
- *Evidence:* Roadmap L106 and L237 (item 4) say arms in the same run "give equivalent evidence for all arms at once". Arms with identical system prompts and prefixes, interleaved on one provider route, can warm or evict each other's prefix cache. That changes cached share and the reference-unit bill (T2). Provider-side drift is not removed by interleaving for cache state. [I; not tested.]
- *Why it matters:* the rule that the cheaper equivalent design is chosen depends on this equivalence.
- *Smallest correction:* add to the (α) dossier a requirement that the protocol record the cache state, randomise arm order and, where possible, isolate arms, so that equivalence for T2 is argued before it is relied on.

**F8. Minor to consequential. Ledger reason categories are misused, and closure language leans on evidence that does not yet exist.**
- *Evidence:*
  - W-09 (L136) is "closed … equivalent evidence will come from contemporaneous arms". The category in RESEARCH-PRINCIPLES rule 2 is "equivalent evidence **exists** elsewhere", and nothing has been authorised or run.
  - W-13 (L140) is "closed" and also "blocked by a named decision".
  - W-04 (L131) says "Reopens if: none" for a result with accuracy "not visible in four runs".
  - W-06 (L133) is "answered … small effects not excluded".
  - W-31 (L172) names a number as the "consequential decision".
- *Why it matters:* these are exactly the cases where operational closure could read as a verdict. Hypothesis statuses are correctly left unchanged, so this is wording, not substance.
- *Smallest correction:* re-label W-09 and W-13 as "blocked by named decision (G0b)" or "parked with trigger", and give W-04 a reopening trigger.

**F9. Minor to consequential. Some Part B items are value or scope judgements presented as methodology, and the population restriction is invisible.**
- *Evidence:*
  - M3 closes a mechanism against "the smallest effect that would change a consequential decision". Roadmap ER2 itself says that threshold is part of G0a/G0b, so M3 is inconsistent with ER2.
  - M5 (L27) requires contemporaneous baselines only "at margins of 0.075 or tighter", tying the design to an unchosen margin. It implies looser designs may use stored baselines, which contradicts roadmap L243 item 7 and W-09.
  - ER2 and ER3 require "executable tasks". That quietly restricts the population to tasks with executable scoring. Open-ended agent work is excluded from every accuracy claim, and S6 does not list it.
  - M1's headline A (pooled ratio of totals) is the human's standing decision and approved. But A is dominated by runaway tasks: capped tasks carry 51-59% of A1/PS bills on D5 (`d5/D5-RESULTS.md` L36), and CA/A1 on D5 is 1.21 with them and 2.21 without. This is worth one stated sentence beside M1.
- *Smallest correction:* move the M3 threshold and the "executable tasks" restriction to Part A/C, and drop the margin conditioning in M5.

**F10. Minor. Intervals from 13-19 clusters are quoted without the stated undercoverage.**
- *Evidence:* the φ-window table (accuracy note L30-35), φ* = 9.4 (no interval) and the F3 note's group-B brackets (13-14 scenario clusters, L22) are quoted without the coverage caveat. A0's own simulated coverage was 0.81 to 0.92 (`a0/A0-RESULTS.md` L18). M6 says to state it.
- *Smallest correction:* add one line, and give φ* an interval or label it "point only".

**F11. Minor. The accuracy note overstates its own table.**
- *Evidence:* L36 (i) says GLM CA and DeepSeek PS "pay at every φ shown". The table at L30-31 and the stdout show GLM CA at φ = 30 with interval [−7.7, +0.02], and DeepSeek PS at φ = 0 with [−0.46, −0.00]. "Does not pay" is not excluded at the edge of the interval. The table row "DeepSeek PS (D5 pass design)" is the DeepSeek study cell (A 0.79). D5 has no per-task success.
- *Smallest correction:* say "point estimates favour the policy at every φ shown; some intervals touch 0" and relabel the row.

**F12. Minor. Other inconsistencies in the ceiling note and roadmap citations.**
- *Evidence:*
  - The capped-share example (Roadmap L94, Syn `CEILING-CLOSURE` L15) says "58% PS on D5; 48% on D4 against 8% for A1". On D5, A1's capped share is 0.50 (stdout), so D5 shows no PS-versus-A1 difference.
  - Roadmap ER4 (L83) says "AppWorld arms show request ratios of 0.6 to 1.9 against A1". The stdout has 0.56 to 1.14 for non-K0 arms and 0.56 to 0.93 for K0. I could not find 1.9.
  - `decompose.stdout` gives D5 PS/A1 = 1.08 and CA/A1 = 1.12. `D5-RESULTS.md` L34-35 and STATE give 1.17 and 1.21. The cause (price convention or pass aggregation) is unexplained, and the D5 cells are among the 18.
  - Roadmap L227 cites "O14 L427 ('don't implement anything')". The text is at L405 and L458, and L427 is unrelated.
- *Smallest correction:* fix these four citations.

## 2. Spot-check table (28 items)

| # | Claim (location) | Result |
|---|---|---|
| 1 | Definitions 5.4% (4.1-7.1), 267 accounts (Roadmap L24) | Verified, D6 round 3 report L8 and E1 |
| 2 | Oracle ceiling 3.7% (2.6-5.1); mutation 1.2% (0.8-1.7) | Verified, E2 |
| 3 | FreeInference 48 accounts, 5.6% of requests at D ≥ 26k, up to 120k | Verified, large-catalogue review L10 and L52 |
| 4 | "229 of 240 tool sets from one account" | **Wrong**: source says "229 of 240 sets single-account" (F6) |
| 5 | Copilot history 47.6%, FunctionCalls 21.1% | Verified, E3 |
| 6 | Tool results 39.8% and history 41.8% of FreeInference prompt tokens | [not verified]: not found where I searched |
| 7 | Bill under-predicted 16 to 38%, in-sample | Verified, L11, with the lead's own in-sample correction |
| 8 | Request ratio off 1 by more than 3.7% in 16 of 18 and by more than 10% in 10 | Verified (hand recount of the stdout); interpretation challenged (F2) |
| 9 | Same-design pass-2/pass-1 bill median 0.158 (0.026-0.441), 12 cells | Verified (recount: median of 12 = 0.158) |
| 10 | Bill per success up to 33% (MM KS-60 1.05 vs 1.40) | Verified |
| 11 | Capped share PS D5 58%, D4 48% against 8% | Verified, but D5 A1 is 0.50 (F12) |
| 12 | "Request ratios 0.6 to 1.9" (ER4) | **Not supported**: 0.56-1.14 (F12) |
| 13 | A0: A 0.82 (0.69-1.01), 0.93 (0.71-1.19), accuracy +0.061 (+0.009 to +0.123) | Verified, `A0-RESULTS` L11-12, L34 |
| 14 | H accuracy −0.158 / +0.009 / +0.061 | Verified (stdout; A0) |
| 15 | 21,669 requests remain; 151/h; about 144 h | Verified, R3 L88-91; 21,669/151 = 143.5 |
| 16 | About 120 HTTP 429 retries against 1 | Verified, `A0-RESULTS` L46 |
| 17 | About 0.14 pass-to-pass discordance | Verified (0.137, vectors README) |
| 18 | Appending to the tools array rewrote 65% on GLM-5.3 | Verified, `04-design.md` L83 and L128 |
| 19 | 871 tasks for log half-width 0.05; about 0.19 at 57 | 871 verified, R4 L142; 0.19 consistent by scaling (0.05·√(871/57) ≈ 0.195) |
| 20 | gpt-5-mini +0.117 (+0.033 to +0.217) | Verified, `RESULTS-P2-MAIN.md` L48 |
| 21 | ReAct re-send 66% of all-tools bills; stop rule cut requests 32-48% | Verified (`ASSESSMENT.md`, `RESULTS-P3-RUN6.md` L44) |
| 22 | Variance sizes 185/350 etc.; 224/181/167; 733/487/405 | Verified against `reconcile_vw` and `design_variance` stdout |
| 23 | Pooled iid readings 0.131 and 0.131; cluster Vp_c 0.077 against 0.037; Vw_c 0.157 against 0.131 | Verified, stdout |
| 24 | P5 N* = 11 (cold) and 14 (warm); d 229-236; prefix 1,439 | Verified (reproduced; calibration 228.5-236.3) |
| 25 | Pilot crossings 63 (GLM), 74 (MiniMax), KS ratios, 2-5 clusters | Verified, `EXTENSION-RESULTS` |
| 26 | Group B KS-60 1.10 (0.90-1.38) and 1.25 (1.04-1.60); KS-120 1.55, 2.19; success rates | Verified, stdout |
| 27 | F3 table D 3.3/4.3, T 7 / 12.5 / 11.7; slope ratio "2 to 4.5" | Verified (D 3.32/4.25; slopes 2.2x and 4.5x); but the script used D = 2.9 and T = 9 (F5) |
| 28 | Supervisor quotes: O14 L250-252, L382, L423; N20 L363, L411-450, L396-398 | Verified. O14 L427 **wrong** (F12) |

Also confirmed: the "10.5 weeks to 18 February" arithmetic (74 days) and the A0 note's "0.818 against 0.937" (M1).

## 3. What I could not check
- I did not re-derive the 15-task and 57-task overlap between the pilot and group B by task id. I inferred it from both being AppWorld dev sets.
- I did not check the R4 and R3 reports in full, the D6 round 3 and large-catalogue reports beyond the cited lines, or the D6 round 4 file.
- I did not test cache cross-contamination between interleaved arms (F7). That is a hypothesis about the design.
- I did not read the hypothesis files or `04-design.md` beyond the cited lines, so the statements about HYP-0001 and HYP-0013 falsifiers rest on the roadmap's own table.
- I did not verify the `[R]` items that are not re-run by the lead (R2 break-even of 240-290 requests; R6 intervals for P1).
- I did not check the 39.8% and 41.8% FreeInference prompt-token shares (item 6).
- Whether the D5 discrepancy (1.08/1.12 against 1.17/1.21) comes from price convention, pass aggregation or task set is unresolved.

## 4. Is the evidence-requirements-first structure sound, and what first?
The structure is sound. The roadmap separates what is required from what is affordable, uses two statuses for ledger items, and states in several places where the lead was wrong earlier (withdrawing the cap and ceiling closure). The logic that T3 to T5 are not bounded by a definitions ceiling is correct. The scripts reproduce exactly, and 22 of 28 spot checks were verified, with the failures concentrated in secondary details. The weaknesses are in the later notes. They supply "resolutions" (the net-cost φ standard, the cluster-aware variance, the F3-lite reconciliation) whose strength is overstated, and in some places they carry feasibility or framing choices that the principles say the human should decide. The roadmap and the supervisor file have not been updated for them. The single thing to fix first is F1 (with F4 right behind it): do not present the net-cost φ form as "settled by derivation" or ask the supervisors about it in cost units. Offer the constraint form and the net-cost form to the human and supervisors as two co-equal standards, and replace the stale sizes in S5 before the human sends it.
