# Independent audit of `HELDOUT-ANALYSIS-2026-12-19.md`

Auditor: independent agent, 2026-12-19. Offline only, Python stdlib, `python3 -I`. No model or API request. Nothing outside `ws6/audit/` was written; the synthesis was not edited; no commit.
Recomputation scripts (run from `design/package-v5`): `ws6/audit/recompute1.py` (corrected accuracy, cost per success, place_order any route, E7 splits), `recompute2.py` (GLM wrapper split, gpt-oss purchase split, discordance, request ratios, searches), `recompute3.py` (G = 17 subsample table), `recompute4.py` (declared tools, 28:7 vs 21:6, stop twins, predictor share, first-request cache share, 74% / 28%). My bootstrap uses its own seed, so my interval limits can differ from the frozen ones by up to about 0.003; point estimates match exactly.

Severity: **must-fix** = a number or claim is wrong, mislabelled, or contradicted by its own source, or a known caveat that changes how a reviewer reads the headline is missing. **should-fix** = wording stronger than the evidence, or an unlabelled post hoc or oracle quantity. **nit** = rounding, source disagreement, clarity.

## 0. What I verified and found correct
- Every point estimate in section 2 reproduces from `taskpasses.jsonl` plus `rescore.json`: bill ratios (0.9194, 0.9727, 0.9472, 0.9041, 0.7092), corrected accuracies (DeepSeek pol/A1 0.8297 vs 0.8078, +0.0219; pol/H +0.0073; H/A1 +0.0169; gpt-oss 0.4005 vs 0.3261, +0.0743; GLM 0.7890 vs 0.3573, +0.4317), and cost per solved task (0.895, 0.964, 0.928, 0.736, 0.321). My intervals agree with those printed to within the seed effect.
- Place_order by any route: DeepSeek A1 115/416, H 124/415, pol 117/412; gpt-oss 119/417 and 128/417; GLM 49/417 and 131/417; ablation arms 20/60. Zero attempts on any task outside the 138 order-requiring tasks, in every arm and model. E7 corrected for DeepSeek pol/A1: excluded set n = 289, 0.8967 [0.841, 0.956]; attempt set n = 122, 0.9745.
- GLM wrapper split: 231 never-called tasks (wrapper_calls = 0 and `called_names` agree on the same 231), A1 success 0 of 231 (230 capped), median 49 logins. Frozen grading: pol 0.762 on 231, contribution +0.4221 of +0.4269, remainder +0.0048. The split itself is right; the problem is the grading mix (M3).
- Requests per task, agent requests (predictor call excluded): 0.786, 0.738, 0.375. Searches per task: 8.99 to 3.29, 8.15 to 0.82, 4.24 to 1.03. Bill per agent request: 1.098, 1.137, 1.797. Predictor share of pol bill: 6.12%, 7.21%, 4.94%. First agent request cached share: DeepSeek 0.647 to 0.364. Pairs differing by more than 10% in bill: 73.4%. Identical declared set pol vs H: 116 of 411 (28.2%). A1 declares 17 tools on every ok request on all three models. Stopped DeepSeek tasks: 36 in pol (28/5/2/1), twins A1 12, H 16 successes.
- G = 17 subsample table, 500 draws, inner B = 200, own seed: DeepSeek pol/A1 p5-p95 0.80-1.05, P(resolved) 0.26, same side 0.85; gpt-oss 0.73-1.18, 0.24, 0.76; pol/H 0.84-1.12, 0.09, 0.65; GLM 0.55-0.89, 0.68, 1.00. Consistent with the table in 7.2 (differences are Monte Carlo noise of the order 0.02-0.03).
- Section 3 profile sums (11/13/18 points up front; 19/23/47 later), section 7.3 numbers (0.19, 0.16), section 7.2 power numbers, section 6 and 7 numbers traced to their reports: all match the reports.

## 1. Must-fix

**M1. "Removing tool-search turns on all three models" is false for GLM, and the ordering claim in section 9 is contradicted by the data.**
- Location: section 0 sentence 1; heading "The removed requests are searches" in section 3; section 9 row 4 ("ordering GLM > gpt-oss > DeepSeek in rescue share and searches saved"); section 4 "Why the models order as they do".
- Evidence: `trajectories/REPORT.md` 3.2, bill by turn type, GLM pol minus A1: search -4,772, setup (logins) -55,493, work +26,784, predictor +3,499. `bill-anatomy/REPORT.md` finding 2: on GLM "searches saved explain none of it", 93% of the request saving is in the 236 A1-capped tasks. Searches saved per task: gpt-oss 7.33 > DeepSeek 5.65 > GLM 3.21 (trajectories 3.1; my recomputation 8.15-0.82, 8.99-3.29, 4.24-1.03). So GLM saves the fewest searches, and the stated ordering is false for "searches saved". Also gpt-oss 0.904 vs DeepSeek 0.919 are not distinguishable, so an order between those two is not established.
- Fix: say "on DeepSeek and gpt-oss by removing search turns; on GLM by removing login-loop turns". Drop "searches saved" from the ordering row (keep rescue share, which does order 226 > 45 > 16 tasks), and add that the DeepSeek/gpt-oss order is within noise.

**M2. Section 4, GLM: the bill ratio 0.916 [0.789, 1.084] is attached to the wrong set.**
- Location: section 4 GLM bullet 2 ("On the 186 tasks where A1 uses the wrapper ... There the bill ratio is 0.916 ...").
- Evidence: 0.916 [0.789, 1.084] is the ratio on the **169** tasks where A1 does not loop (`trajectories/REPORT.md` finding 1, 3.5). On the 186 wrapper-using tasks (accuracy-anatomy partition) I get 0.849 [about 0.745, 0.995]; on the 231 never-called tasks 0.631. The accuracy figures in the same sentence belong to the 186 set, so the sentence mixes two partitions (186 and 169).
- Fix: use one partition throughout. If the 186 set: 0.849 [0.745, 0.995], resolved cheaper and larger than the design models' typical saving, which also changes the claim "like the design models". If the 169 set, give its accuracy (0.793 vs 0.799).

**M3. Frozen and corrected grading are mixed, sometimes in the same bullet; one interval changes status.**
- The document states that section 2 is corrected and that accuracy is corrected in section 8, but these figures are frozen-grading:
  - Section 4 GLM: "0.762 [0.689, 0.832]", "0.422 of the +0.427", "A1 0.796 and pol 0.806 (+0.011)". Section 0 and section 2 give +0.432 for the same quantity. Corrected: pol on the 231 is 0.771 (+0.771 [0.697, 0.842]), contribution 0.4269 of 0.4317; on the 186, A1 0.801, pol 0.812 (+0.011).
  - Section 4 gpt-oss: "+0.115 [0.039, 0.194] on 279, 0.000 on 138". Corrected: +0.108 [0.032, 0.190] and +0.007 [-0.087, 0.101]. Also "77 tasks only the policy solves" (corrected 78; A1-only 45 becomes 47), "66% of A1 successes repeated" (corrected 65.4%), and the permutation p = 0.021 (computed on +0.077).
  - Section 4 DeepSeek: p-values 0.14, 0.60, 0.39 and the +0.058 / -0.029 stop decomposition are frozen-based (accuracy-anatomy was written before the rescore).
  - Section 4 table (rescue accuracy +0.75, +0.31, +0.79) and section 6 meta-analysis are frozen-based.
- **Status change:** the section 6 meta-analysis of accuracy for the two design models, "+0.046 [+0.001, +0.090]", uses frozen differences (+0.029, +0.077). With the corrected differences (+0.022, +0.074) and the same bootstrap SEs, DerSimonian-Laird gives about +0.041 [-0.008, +0.091] (my recomputation, `heterogeneity/meta_joint_robust.json` SEs). The interval then includes 0. The three-model accuracy interval also shifts (+0.175 [-0.056, +0.406]).
- Fix: rerun the WS6 scripts that use accuracy on the rescored successes, or label each such number "frozen grading" at the point of use. Do not leave +0.427 and +0.432 in one section.

**M4. Section 5: "the control cut runaways (+4.0 points) and made false stops (-3.3 points); the two roughly cancel" mislabels the +4.0.**
- Evidence: the +4.0 is the end-state row "pol completed / A1 capped" (16 tasks, ratio 0.552), which `heterogeneity/REPORT.md` finding 5-6 calls the **rescue** term. In those tasks the control did not act (pol completed). The rows where the policy stopped: "policy stop / A1 capped" +0.4, "policy stop / A1 completed" -3.3 (`bill-anatomy/REPORT.md` 3.4). The same error is in bill-anatomy finding 9 and was inherited.
- Fix: say the stop-related classes net -2.9 points against A1 (not a control effect: confounded with exposure and noise); the control's effect is measured by pol/H (0.973) and the replay (3.75% on H runs, 9 successes cut). Remove "the two roughly cancel".

**M5. Section 8.2: the grader validation is untraceable, and "33 completed task-passes" is wrong.**
- Evidence: `rescore.json` has `"check": {}` in all 23 folders; the stored `evaluation.json` is absent for them, so no re-graded known task exists in the output (0 check tasks, not 17). `ws6_rescore.py --drive` would produce check tasks only from folders that hold an `evaluation.json`. The 33 task-passes: 25 `completed`, 7 `capped`, 1 `policy_stop` (DeepSeek A1 7 = 4 completed + 3 capped; gpt-oss A1 9, pol 7, forcectl 1; GLM A1 3, pol 3; DeepSeek H 2, pol 1). Of the 33, 17 are gpt-oss.
- Fix: either point to the file containing the 17 matches (none is in `ws6/data/`) or delete the sentence; replace "33 completed task-passes" with "33 task-passes (25 completed, 7 capped, 1 policy stop)". Grading capped and stopped runs on the stored database is a different claim from grading completed runs and needs its own justification.

**M6. Known caveats that qualify the DeepSeek headline are missing, while the headline is called "robust" and "strong".**
- Section 7.1 says "DeepSeek pol/A1 is robust" and section 9 says "strong". The frozen note (`HELDOUT-RESULTS-2026-12-18.md` sections 2, 3, 4) shows: cold-first bound 0.961 [0.909, 1.017] not resolved; r = 0.025 0.958 [0.908, 1.017] not resolved; missing-cell bound upper limits 0.998 and 0.999; the any-failure and strict readings; 8 missing cells in 7 task-passes (5 of them policy cells, the expensive tail); abandoned-attempt spend 0.913 [0.858, 0.973]. The synthesis mentions none of the missing cells, the cold-first or r = 0.025 results, or the matched n (411, 414, 411; section 1 says "417 tasks"; section 2 has no n column). Section 10 (threats) omits missing cells and the reading choice.
- Fix: add a short "sensitivity of the DeepSeek label" bullet (cold-first, low r, missing-cell bounds, switch subset) and a matched-n column. Keep "resolved at the reference price" and drop "strong/robust" or qualify them.

## 2. Should-fix

**S1. Accuracy wording stronger than the evidence.**
- Section 0 (3) "Accuracy is **not lower** on any model"; section 0 (5) "unchanged or better accuracy on every model tested"; section 9 thesis statement "Accuracy was not lower". Evidence: DeepSeek +0.022 [-0.012, 0.054]; pol/H +0.007 [-0.029, 0.044]. This supports "no loss observed; a loss larger than about 1 point (pol/A1) or 3 points (pol/H) is excluded", not "not lower" or "unchanged". The same statement in section 4 ("Not shown to differ is not shown equal") is right; apply it in sections 0 and 9.
- The thesis statement says the policy "lowered the token bill ... on all three models"; gpt-oss is unresolved (upper limit 1.006). Say "lowered on DeepSeek and GLM (resolved); gpt-oss point estimate -10%, not resolved".
- Section 0 (2) says the gpt-oss interval "touches 1"; it exceeds 1 (upper 1.006).
- Section 0 (5): "could not have been passed at this sample size" versus section 7.3 "about 0.19". Also 0.19 uses the observed effects as truth (post hoc power, winner's-curse risk) and the lenient reading of leg (c) (statistics report 3.5); 0.07 if only (b) counts. Say "had probability about 0.2 (0.07 to 0.19 depending on the reading of leg (c)) if the observed effects were the truth".

**S2. Section 7.4: "reversed" and "the development gain was tail removal".**
- Control saving 14.8% [2.6, 27.1] against replay 3.75% [2.1, 5.6]: same sign, intervals overlap; what failed is "0 of 660 lost" (now 9 of 339) and pol/H (0.973, unresolved). "Reversed" overstates. Say "shrank to about a quarter and now costs successes".
- "The development gain was tail removal" is an interpretation; `statistics/REPORT.md` finding 6 states that a winner's-curse reading and a different task population are not separable. Label [I].

**S3. Section 3, predictor quality: upper-end figures, mixed gold, and an unlabelled outcome-derived stratification.**
- "seeds cover about 0.80 (0.83, 0.80, 0.86)" are the top-k (upper-estimate) figures; the majority-gold floor is 0.755, 0.688, 0.763, and `policy-internals` says the truth lies between (about 0.76 to 0.83 on DeepSeek). The comparison "against 0.96 on train tasks" is true-gold recall against proxy-gold recall. Give the range.
- "Recall matters for accuracy on gpt-oss (+0.256 vs +0.033)": the gold is built from the tools used by successful runs, so tasks where gold exists and is fully covered are tasks that some arm solved with a small tool set (n = 78 against 302; tasks without a successful run have no gold). This is outcome-dependent (oracle) and confounded with task difficulty. Label it oracle/post hoc and drop "matters" (causal).
- "so a model-based predictor is necessary here": the evidence is two no-model baselines (history rule 0.015; retrieval top-14 0.35), and the same report shows seeds plus retrieval top-14 reaching 0.816. Say "these no-model baselines are far worse".
- "Each avoided search saves 1.6 requests" is a cross-task regression slope, not an intervention (bill-anatomy threats); say so.

**S4. Section 4 three-part split is not exhaustive and its strata are outcome-defined.**
- "Every pol/A1 contrast splits into three parts": DeepSeek 360 + 16 + 16 = 392 of 411 (19 policy-stop/A1-capped tasks omitted, +0.4 points); gpt-oss 343 + 45 + 21 = 409 (8 both capped); GLM 172 + 226 + 9 = 407. Also "Almost the entire accuracy gain is the rescue term" is partly by construction (rescue = A1 capped, pol completed). The heterogeneity report's threat T1 (regression to the mean in the capped stratum; a repeat A1 pass is the test) is carried only as opening 2. Label the strata "outcome-defined, descriptive".
- "Why the models order as they do ... follows how badly each model handles A1's protocol" is stated as fact in section 4; section 9 correctly calls it an interpretation from 3 models. Make section 4 match.

**S5. Probabilities and accuracy significance.**
- "probable, P = 0.97" (sections 0, 9) is a flat-prior Bayesian-bootstrap posterior (`statistics` 3.3 caveats: conditional on representativeness, ignores multiplicity and development evidence). The frozen frequentist figures are p = 0.051 and Holm 0.116. Add the caveat where P is first used.
- gpt-oss accuracy "+0.074 [0.012, 0.137]" is presented as higher; the statistics report gives Holm-adjusted p = 0.079 over eight tests. State unadjusted and adjusted.

**S6. E7 withdrawal needs fuller framing; "purchase tasks alone" is mislabelled; other models not reported.**
- E7 was a pre-declared sensitivity; the synthesis re-defines it after the data (the flag measured routing). The correction is defensible but should say "post hoc amendment of a pre-declared analysis; both versions shown" and that the exclusion set (attempt in either arm) depends on the arms' outcomes; the oracle partition (order-requiring tasks) agrees (0.897 [0.839, 0.962], n = 275; accuracy-anatomy 3.7).
- "On purchase tasks alone 0.974 [0.870, 1.092]" is the attempt-in-either-arm set (n = 122), not "purchase tasks" (133-138 order-requiring: 0.955 [0.861, 1.050] or 0.961 [0.866, 1.060] by the two regexes). The reports disagree on the number of order tasks (133, 135, 136, 138); state which.
- Corrected E7 for gpt-oss (0.916 [0.791, 1.062], n = 285, acc +0.109; unresolved, as before) and GLM (0.662 [0.565, 0.776]) are in `corrected-contrasts.json` but not reported. `ops/STATE.md` and the frozen note still say "not under E7"; list the places that need the correction.

**S7. Section 8 heading and item 4.**
- Items 3 and 4 are not corrections to the frozen note (item 3 corrects BRIEF.md; item 4 concerns WS6 sub-analyses). Retitle.
- Item 4 mixes sets: "+0.041 (28 tasks to 7)". +0.041 is the n = 363 "neither run touched by the rule" pair (21 vs 6; `policy-internals` finding 12). 28:7 is the n = 376 "pol not stopped" pair under frozen grading (+0.056; corrected 26:7, +0.051; my recomputation). "Biased" applies to the 376 set (conditions on the policy outcome) but not to the symmetric 363 set, which still shows 17:2 before the switch and 4:4 after. That unexplained batch heterogeneity (the cause is marked [U]) is dropped by the synthesis; it bears on the noise-floor argument in section 10.

**S8. Requests per task and per-request cost.**
- "Requests per task fall to 0.79, 0.74, 0.38" is the agent-request ratio (predictor call excluded). Total requests: 0.827, 0.772, 0.404 (bill-anatomy 3.7). Say which. "Each remaining request costs a little more": 1.10 and 1.14, but 1.8 on GLM.

**S9. Price dependence is reported selectively.**
- Section 7.1 gives the gpt-oss ScaDS vector (r = 0.1, w = 3: 0.889 [0.800, 0.992], resolved) and omits the opposite end (D5-style r = 0.02: DeepSeek 0.963 [0.912, 1.019], gpt-oss 0.941 [0.851, 1.043], both unresolved; `bill-anatomy` 3.6). Also section 1 calls the bill "a price-free equation that covers any provider"; the reference r and w are assumptions and the label depends on them (DeepSeek resolved only for r >= 0.04 at w = 4; gpt-oss r >= 0.098). Say so in sections 1 and 7.1.

**S10. Section 7.2 details.**
- Header "Would 50 tasks have shown the same? No." is false for GLM (resolved 0.66, same side 0.99). Say "not for the design models".
- The table is from inner B = 200 (not 2000), and `statistics` threats says small-G rows overstate the chance of resolving. pol/H is resolved dearer in about 2% of subsets (my 0.020), which the table omits.
- "The task count is the effective sample size": n_eff is 246 to 414 of 411-417 (GLM 246, gpt-oss success 284). Say "design effect 1.1 to 1.7".

**S11. Control section wording.**
- "The best zero-loss rule chosen with each scenario held out saves 1.7% and loses 3 successes": zero-loss in sample, loses 3 out of sample; say so.
- "'>= 20 all-error requests' never hit a success: 0 of 23 gpt-oss runs and 0 of 15 A1 runs": these are gpt-oss pol and gpt-oss A1 runs; in a DeepSeek paragraph this reads as DeepSeek. On DeepSeek the rule saves 0.3% (H), none reach in A1.
- "As a component, the control is not worth its complexity" is a design judgement [I], and sits beside "neither shown to help nor shown to hurt". Label it.
- "Held-out capped runs are cheaper (470k against 721k)": 470k is pol_nocon capped, 418k is A1 capped, 721k is development A1. State the arms.

**S12. Post hoc and oracle labels at the point of use.**
- Section 0 (2) and section 9 row 1 use "typical-task" (geometric mean, post hoc; never-capped, pre-declared but defined by both arms' outcomes) and cost per solved task without the post hoc label; the label is only in section 2's source note and section 10.
- Section 7.2 "scenarios needed for 80% power at the observed effect" is a projection from observed effects and should say so. Section 3 "largest untested lever" is a ranking not shown against other levers (stable tool array, fixed companion seed); label [I].

## 3. Nits (numbers and rounding)
- Predictor share DeepSeek: synthesis 6.2% (bill-anatomy); recomputed 6.12% and policy-internals/trajectories 6.1%. Use 6.1%.
- First-request cached share DeepSeek: 0.36 (recomputed 0.364; trajectories) but bill-anatomy prints 0.37.
- Tokens per declared tool on DeepSeek: 178 (bill-anatomy OLS) against 187.6 (policy-internals, mean per definition). Give both or pick one with its method.
- "22 to 32 declared tools": actual range 17 to 34/35, mean 25-26; 22-32 is roughly the 10th-90th percentile (21-31).
- "Upper limit 0.974 to 0.979 across six interval methods": the naive task bootstrap gives 0.970; five clustered methods give 0.975-0.979.
- "ICC 0.77 for the task's own A1 bill": DeepSeek only (gpt-oss 0.45, GLM 0.52).
- GLM "avoids the wrapper in 62%": 62% (258 of 417) is no search at all; never calling `tools__call` is 272 of 417 (65%).
- Trajectory example: the phrase "I notice the tokens keep regenerating" is in 41 of the 49 responses of `scgl-c1-a1-p1-c35` / `8a13317_2`; the task has 46 phone logins and 47 gmail logins. "Before each of 46 logins" is approximate.
- Network switch: two partitions are in the reports (statistics/trajectories: 237 before and 174 after; bill-anatomy: 235 and 167); the synthesis uses the first, which is fine, but name the definition.
- "Run noise is large. Only 66% of A1 successes are repeated by pol": cross-arm agreement mixes the arm effect with noise; it is not a replicate. Label as such.
- gpt-oss "354 errors over 128 attempting task-passes" is the policy arm only; say so.
- Section 6 "ICC" and the meta-analysis assume independence although the same 417 tasks enter every model (heterogeneity T5); one clause.
- Section 7.1 "Holm 0.016" is z-based; "p = 0.006" is randomisation; they are not comparable adjustments of one statistic. Say so.
- "Bill = ... price-free": see S9.

## 4. The five hardest questions a skeptical reviewer will ask

1. **Is the GLM result about your policy, or about a broken baseline?** A1 never makes a wrapper call in 55% of GLM tasks and is stuck in login loops; any configuration that declares tools directly would rescue those. The document says "only the rescue is a property of the policy", but it has no arm that separates model-predicted exposure from "declare a few fixed tools" (no static-seed or full-tool arm; `pol_noexp` is control only). The accuracy gain also halved from the pilot and varies from +0.22 to +0.67 over the run, so a fixed-seed baseline might do as well. What does model-predicted exposure add beyond not using the wrapper? The document does not answer this, and the thesis claim "tool-access policy" depends on it.

2. **With one pass at temperature 0 and 12% success discordance between near-identical arms, why believe an 8% DeepSeek saving?** The per-task bill ratio has SD 0.40 between two arms that differ by a rarely acting control, the predicted tool set is identical in 28% of pairs, and the DeepSeek label is not resolved before the 18 Dec network switch (0.952 [0.879, 1.034]), under cold-first, at r = 0.025, or under the missing-cell bounds (upper 0.998 to 0.999). The document says intervals include noise; it does not show a repeated pass, and does not explain why the same-configuration pair differed in accuracy 17:2 before the switch and 4:4 after.

3. **Which of these results are confirmatory?** Roughly 120 intervals unadjusted, six analyses, post hoc estimands (geometric mean, cost per solved task), and corrections made after unblinding. The corrections found so far (E7 flag, rescoring) were made by the team that wants the effect; E7 moved from "not resolved" to "resolved" while other pre-declared sensitivities that still do not resolve (cold-first, r = 0.025, missing-cell bounds) are not revisited. Was equal scrutiny applied in both directions? The document needs a table separating pre-declared, corrected pre-declared, and post hoc results.

4. **How much of the bill result is the price model?** Bill is fresh + 0.08 cached + 4 output with cache discount and output weight assumed. The DeepSeek label flips below r = 0.04, the gpt-oss label above r = 0.1, and a D5-style price (r = 0.02) makes both unresolved. The university API's real tariff is not known to this analysis. What is the claim in dollars, or is the thesis claim only about token volume with an assumed tariff?

5. **What is left of the "per-model selection" thesis?** The control is not shown to help; per-task selection adds nothing; the effect ordering follows A1's weakness rather than any model-specific choice; GLM was a known-bad baseline; recall on held-out tasks is 0.69 to 0.83 against 0.96 in development and the development whole-bill (0.677) and control (14.8%) estimates did not transfer. The surviving claim is a uniform exposure rule applied to three models. Why is that a per-model policy, and what would falsify the claim that exposure generalises beyond AppWorld test_challenge, one serving route, and tool sets the predictor has never seen? The document's section 9 concedes the control result but not the consequence for the research question as posed.
