# Researcher report R5: challenge of the synthesis, revision 1 (2026-12-06)

**Provenance.** Final report of a fresh-context subagent (general-purpose) launched by the lead under AUTH-071 amendment 3 (INT-T-114), launch 5 of at most 6 (the sixth is unused). It was told to read INT-T-114 first, to check the synthesis and the four researcher reports against their sources, and to look for steering, hidden choices and omissions. Read-only; no network. It re-ran R3's DeepSeek variance estimates from `inputs/d6/aw-vectors/aw-per-task-vectors.csv` and `scripts/power/partial.csv`; its scratch scripts were not copied. The text below is its report **verbatim** (model output; the harness indent is removed); it is evidence of what the challenger reported, **not a verified fact**. "S:n" refers to line n of `SYNTHESIS-2026-12-06.md` **revision 1** (commit b166bb5), "Rn:n" to the line of the named researcher report. The lead's response (what was applied to revision 2 and what was not) is in `SYNTHESIS-2026-12-06.md` section 12 and `ops/DESIGN-DECISIONS.md` WD-135.

---

CHALLENGE REPORT on SYNTHESIS-2026-12-06.md (rev 1). Nothing here is a decision. Paths are under /home/omar/Documents/thesis-policy-design/. "S:n" is the line in design/package-v5/inputs/synthesis/SYNTHESIS-2026-12-06.md. Rn:n is the line in that report.

Method and guard events: I read INT-T-114 first, then the synthesis, R1 to R4, A0-RESULTS and the json, the HYP files, the meeting records, the register, WD-046 and the D6 files. I re-ran R3's DeepSeek variance estimates from `inputs/d6/aw-vectors/aw-per-task-vectors.csv` and `scripts/power/partial.csv`. Two of my shell commands were blocked by tools/guard.py because I put '..' in a path. I did not route around it. I reran them with absolute paths. I wrote nothing outside scratch.

## Ranked findings

### A. Changes a conclusion

| # | Finding | Evidence |
|---|---|---|
| 1 | **Section 10 steers.** It is titled "a direction the evidence supports". By the synthesis's own section 1 (S:22, S:24) only its layer 1 is evidenced: staged policy "never run", selection "no workstream". The question makes staged exposure the object. REQ-J22-01 (REGISTER L136) records it as "an example" and says "memory must not stay switched off". Memory is absent from the headline question. Oct 21 puts memory in scope (O21 L242-244). All three "what would make the lead change it" triggers add staged or selection scope (S:126). None removes it. | S:120-126 |
| 2 | **Adverse evidence in R2 and D6 is omitted.** (a) Shrinking cannot be done by appending. It breaks even only after about 240 to 290 remaining requests (R2 L56, L105; D6-REVIEW-CACHE-REPLAY L31). Median session length is 34 and p90 is 192 (S:42). AppWorld tasks run about 10 to 15 requests. This bears directly on layer 3 and option 2. (b) The typical pooled ceiling is 3 to 5%, "below AppWorld's measured behavioural swings" (R2 L108). (c) H's accuracy effect depends on the model: -0.158 on MiniMax, +0.009 on GLM, +0.061 on DeepSeek (R2 L27). So "without costing accuracy, decided from pre-execution information" has no pre-execution accuracy predictor. (d) Subhendu's N20 L166-172 challenge, that conversation is longer than the tool definitions, is never mentioned. The synthesis's own 5% pooled share supports it. | S:42-46, S:122-125 |
| 3 | **The pool-as-target option is a weaker accuracy criterion in disguise.** S:58 says "the margin is not weakened in any option below". The option keeps the margin number but drops the persistent task-by-arm variance Vp and shrinks the claim to the tuned dev pool, where all outcomes were seen (S:72 admits this). Its headline figure, 0.038, rests on Vw = .027. With the alternative Vw in finding 4, the minimum margin at N=147, k=1 is 2.8*sqrt(.061/147) = 0.057, which is above 0.05. Reword S:58 to say the criterion and the target are both unchanged except in this option, which changes the target. | S:58, S:72; R3 L59 |
| 4 | **R3's DeepSeek-H profile is internally inconsistent, and the headline sizes move.** R3 L32 gives Vp .050, Vw .027 and "persistent share 45%". Those cannot all hold: .050/(.050+.027) = 65%. My recompute: Vp = .0498, Vrun-Vp = .0266, but within-arm run variance wA+wX = .0351+.0263 = .0614. The 45% share matches wA+wX. For PS and CA, Vw equals wA+wX exactly (I reproduced both); for H it does not. With wA+wX, m=.05 needs 351 tasks at k=1, 255 at k=2 and 223 at k=3 (not 244, 187). m=.075 needs 157 at k=1 and 100 at k=3 (not 109, 84). test_normal's 315 tasks would not suffice at k=1. The "8 to 42% fits 147" probability was bootstrapped on the .027 convention. The k=inf floor of 159 is unchanged. "Unresolved, not infeasible" survives only as: "at the central estimate it does not fit (187 to 351 needed against 147); it fits only if Vp is at the low end." | R3 L32, L39-48; S:63 |
| 5 | **Option 1 contradicts section 5.** S:114 says 57 tasks with two passes "answers margins of 0.075 to 0.10". S:64 says 0.075 needs 84 to 135 tasks. Using R3's own parameters (Vp .05, Vw .027), power at n=57, k=2 is 62% at 0.075 and 85% at 0.10. With Vw .061 it is 51% and 76%. A0's stated half-width of 0.057 is a realised width, and A0 says it is "not guaranteed elsewhere" (A0-RESULTS L24). Option 1 also leaves the bill unresolved. A0's log half-width is about 0.19 (A0-RESULTS L43), and the contemporaneous design has the same variance (S:52). R4 L141-143 says A needs about 871 tasks for a log half-width of ±0.05, which is about 216 for ±0.10. Section 5's "feasible" therefore holds for accuracy only. A joint "bill saving at maintained accuracy" claim cannot be resolved on the bill side within 147 tasks. | S:64, S:114; R4 L141-143 |
| 6 | **The ordering in section 9 is unsupported.** S:113 ranks "how much each would settle per request". No such calculation exists. Option 1 re-measures the stand-in whose bill stays unresolved. Section 7 rates the changing-subset policy "highest". Free item 9(b) pre-commits "contemporaneous baselines" in document 19 revision 3 before the human decides. | S:111-118, S:87 |
| 7 | **The closing claim of section 7 contradicts its own table.** S:98 says only L-predictability can change decisions. The table has "Yes" for L, "Partly" for Vp and "Possibly" for recovery turns (S:91, S:94). "Observation" is ambiguous. S:90 says interleaved baselines need "no new observation", yet that is new data collection. | S:84-98 |

### B. Needs rewording

| # | Finding | Evidence |
|---|---|---|
| 8 | The HYP-0020 row says "Not tested". Its result block says the falsifier did not occur on six models, and WD-047 says "supported for the six models". The row also mixes this with price and mutation issues. | hypotheses/HYP-0020.md |
| 9 | The HYP-0016 row cites "seeds cheapest" without saying this runs against the hypothesis. In D6 round 2, the same notes as text cost +3,526 more than seeds at equal hit (D6-ROUND2-REPORT L12). The −2,563 and +0.25 figures are bill-shaped units in the synthetic ATRBench. | S:31-32 |
| 10 | HYP-0015's falsifier is a matched-run bill comparison of S-min against a staged arm, so it needs the unbuilt staged arm. It is not "a prospective test (section 3)". | S:30 |
| 11 | HYP-0018: P2 gpt-5-mini shows +0.117 (+0.033 to +0.217), which excludes 0. "No difference detected" blurs that. | S:33; HYP-0018 |
| 12 | Section 4 says A0 "shows no accuracy loss", and S:38 repeats it. A0 L24 says the grid label is "not 'accuracy maintained'". Rule F treats the gain as indistinguishable from noise. A1 is the weakest stored arm. H against CA accuracy is unresolved up to a margin of 0.10 (A0 L31). | S:50 |
| 13 | S:38 says the behavioural channel is "not identifiable ('imprecise and confounded')". That contradicts itself. D6-ROUND3C-LEAD-ANSWER L20 replaced "not identifiable". The minimum detectable slope is .17, about 48% per tenfold D. | S:38 |
| 14 | Section 1 classifies "any agent" as an implicit narrowing. N20 L396-398 has Subhendu advising "fix one model or two model". That is supervisor-endorsed for the model dimension. It is also missing from the questions at S:24 (R1 Q8). | S:20 |
| 15 | S:103 uses "a negative result is a thesis" (O14 L382) to bless contribution 2, which is evaluations of PS, CA and H. The same transcript (O14 L212-221) says evaluating only existing methods is a survey that "doesn't work". Contribution 2 alone fails the supervisor's own test. The 21 Oct "don't engineer it at all" (O21 L472) and the conditional scope (O21 L212-214) are not weighed against option 2. | S:103, S:115 |
| 16 | S:43 says "If L is unpredictable, a per-session rule cannot beat a per-deployment one". Other start-of-session variables could drive a per-session rule, such as own-history recurrence (0.58 against 0.28) and task. Per-query selection has Joaa's "Yep" (N20 L363-364), and R1 and R2 disagree on this. | S:43; R2 L66-67 |
| 17 | S:69 says two-stage allocation gives "about 2×". R3 L66 says that holds only for the s.9-like OpenRouter profile, which is closed. On DeepSeek it gives no gain, and the naive version is biased. | S:69 |
| 18 | S:64 mixes conventions. 135 tasks is the exact k=1 figure, which would cost about 4,350 requests, against "3,500" from the normal approximation. R3's 5,900 for 0.10 has no derivation in its table. | S:64-65 |
| 19 | The request counts use document 19's 29.6 requests per pair plus 9%. A0 measured 24.9 successful requests per pair. At the measured rate, option 1 is about 3,050 and A1 alone about 1,650. Label 3,700 and 1,840 as upper figures. | S:54, S:114 |
| 20 | S:78 says "one task moves A by a median 0.115". R4 L85 gives the median log-range over leave-one-out, which is not a single task's movement. The "0.86 to 0.92" coverage comes from a toy simulation that excludes its own 0.83 case (R4 L118, L157). Use A0's 0.81 to 0.92. | S:78 |
| 21 | S:44 says "nothing to save" below D of 5k. R2 L103 says the share is at most 1.4%. The synthesis also drops R4's median of 2.8 times (interquartile range 1.7 to 3.9) and "4.5 on D5" for A against the geometric mean (R4 L143-144). | S:44, S:80 |
| 22 | The R1 header cites WD-135, which does not exist. DESIGN-DECISIONS ends at WD-134, and S:129 plans WD-135. The label "[F, R1; quotations checked]" covers interpretive "hold, with gaps". The quotation "before the query comes" drops an "uh" (N20 L411). | R1 L3; S:9 |

### C. Minor
- "Established" in S:38 omits that the 5% share comes from 267 free-gateway accounts at proxy prices, mostly open-weight (D6-REVIEW-METHODOLOGY L23).
- R4's "27 cells" overlap in tasks, and the A0 cells include two variants of the same data. The sign-disagreement count is therefore not independent evidence.
- The lead's own part in the implicit memory narrowing is not mentioned: it recommended dropping memory as a bill lever (R1 L44).
- N20 L396-398 names Subhendu as the main source of "predict beforehand". The synthesis attributes the argument to Joaa alone.

## Concrete rewordings
1. S:120: "A direction the evidence **partly** supports": only layer 1 is evidenced. Layers 2 and 3 have no workstream or run. Add counter-evidence: shrinking breaks even after about 240 to 290 remaining requests, the typical pooled ceiling is 3 to 5%, and H's accuracy effect is model-dependent and known only afterwards. Add memory (REQ-J22-01) to the question. Add a trigger that removes the selection layer, for example a supervisor or human statement that the thesis is the decomposition plus estimates. Alternatively give the alternatives in FRAMING-OPTIONS equal space.
2. S:58: "The accuracy margin is not weakened in any option; the pool-as-target option changes the inferential target, not the margin, and is the cheapest way to make 0.05 look reachable."
3. S:63: "At the central estimate 0.05 does not fit the pool (187 to 244 tasks at k=1 to 3, or up to 351 if run noise is wA+wX; R3's Vw convention is unreconciled). It fits only if Vp is at the low end of a wide interval."
4. S:114: "answers margin 0.10 (about 85% power) and gives about 50 to 60% power at 0.075; the bill stays unresolved."
5. S:98: "Further observational work is unlikely to change the main decisions, except L-predictability, and possibly Vp and recovery-turn evidence."

## Verified true (checked against source)
- Quota: 40,000 − 16,703 − 1,628 = 21,669. The 16,703 is from D6-AGENT-AUDIT-3 L15. The 23,300 figure is in document 19 L18.
- 151 requests per hour, about 12 hours for 1,840 requests, about 144 hours for the quota, and 3,678 ≈ 3,700 for two arms (57×2×32.3).
- R3's sample sizes under its stated Vp and Vw: 244, 187, 159 (k=inf), 109 and 62 tasks. Requests of 7,900, 18,100, 3,500 and 2,000. m=.03 gives about 670 tasks and about 22,000 requests.
- A0: 0.818 (0.689 to 1.010) against 0.929 (0.710 to 1.195). Delta +0.061 (+0.009 to +0.123). H −0.158 on MiniMax. About 120 retry rows against 1. Refusals 2 of 124 against 0 of 285. One refused task moves A by 0.111. Searches 3.6 against 0.47, about 7.7 times fewer. The json agrees.
- Document 19 L9 says a saving at maintained accuracy is "unlikely by prior".
- Naming defect: REQ-U22-08 (REGISTER L143) defines B as the session mean. CANONICAL-PLAN L45 defines "metric B" as per-task ratio statistics. D6-REVIEW-POWER-COST L135 says "headline A equals B exactly". 18-e2e L231 says the same. A0 gives 0.937 for the mean of per-task ratios.
- Record ids that exist: REQ-J22-01, REQ-J22-02, REQ-U21-12, REQ-U1107-07, Q-J31, Q-J32, H9, WD-069, INT-T-025, WD-046. The 2026-11-11 "Keep memory-informed tool access in scope" line exists. The synthesis uses no placeholder or canon-proposal ids.
- HYP-0015 to HYP-0021 are all `proposed`. The P1, P2 and P4 figures match.
- Quotes: O14 L423 ("your novelty", about the filtering graph), L382 and L221. N20 L396, L363-364 and L400-411. O21 L472. O21 has nothing on accuracy. O2 L486 ("global lens") and L243-246.

## Could not check
- R2 to R4 numbers not recomputed: the regime vectors, R4's bootstrap results and simulation, and R3's sequential and two-stage simulations.
- Raw A0 traces (git-ignored), D6 per-session tables and SWE-chat data.
- The arXiv prior-art ids (no network) and the lead's "16 of 17 quotations" claim.
- Whether 16,703 matches the university API's own counter.
- Whether the 45% share or the .027 value is the intended figure for H. I can show only that they conflict.
