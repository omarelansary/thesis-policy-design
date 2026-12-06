# Synthesis: supervisors' objectives, hypotheses, evidence, uncertainties, contributions and options (lead, 2026-12-06; revision 2, after the independent challenge R5)

**Status.** A proposal for the human (INT-T-114, AUTH-071 amendment 3). **Nothing here is a decision, an approval or an authorization to run anything.** No margin, budget, route, framing, primary-versus-constraint choice or policy is chosen. It rests on four independent researcher reports filed verbatim beside it (`R1` requirements, `R2` regime selection, `R3` power and designs, `R4` estimands; each carries its provenance and limits), on the lead's spot-checks of R1's quotations (of 17 checked passages, 16 were found verbatim and one with different line breaks and filler words), and on earlier committed material. **The lead has not re-run the numbers of R2 to R4**; R4 reproduced A0's committed figures and R3 reproduced the earlier power review's tables, which checks their pipelines but not every new figure. Revision 1 was challenged by a fresh-context reviewer (`R5`, filed verbatim); section 12 says what was applied and what was not. Labels: [F] in a named committed file, [R] reported by a researcher and not re-run, [I] interpretation, [U] unknown, [P] proposal.

---

## 1. What the supervisors asked for, and what that means for scope

**The advisor's four readings hold, with gaps [F, R1; quotations checked].** Oct 2: savings are judged "from the global lens", over turns, with overhead counted, "saving token and maintaining accuracy". Oct 14: "what works and what doesn't" is the novelty, but a survey of existing methods "doesn't work" for a master's thesis: an own method compared against baselines under one scorer is wanted, and the staged graph is named "your novelty" (O14 L423); a negative result is still a thesis. Oct 21: memory and tool calls only, memory in service of tool calls; storing tool results in files, selective recovery and resumption are described as theory to validate with a plain text file first; nothing about accuracy is said. Nov 20: which mechanisms work under which settings, and a policy chosen "before the query comes" from a dataset, with explicit-cache and context-window levers.

**Scope as it stands, separated by how it happened [R1, checked where cheap]:**

| Narrowing | Kind | Recorded as |
|---|---|---|
| Staged policy treated as an example, not the object | Deliberate, by the human on the supervisor's behalf; supervisor's own "your novelty" not retracted | REQ-J22-01; Q-J31 open |
| Tool count replaced by the bill | Deliberate, by the human on the supervisor's behalf; no supervisor confirmation | REQ-J22-02, REQ-U21-07; Q-J32 open |
| Executor not a baseline | Deliberate, human, on a second-hand report | WD-069, INT-T-025 |
| Tool-result storage, recovery, resumption not experimentally covered | Deliberate for P4 (parked) and "illustrations" (REQ-U21-12); **implicit** through AppWorld's short results | partly recorded |
| Memory reduced to tool seeding | **Implicit** (the lead recommended dropping memory as a bill lever; no memory arm in the main study; D6 then concentrated on seeds); partly corrected by the human on 11-11 and 12-05; REQ-J22-01 says memory must be tested properly | not recorded as a scope decision |
| "Any agent" reduced to one benchmark, open-weight models, plus observational logs | **Implicit** (availability); the rule not to synthesise tasks is deliberate; on the model dimension Subhendu advised fixing one or two models (N20 L396-398), against Joaa's "every kind of agent" (O21 L364) | partly recorded |
| **Choosing the policy beforehand** | **No decision either way: it has no workstream** | none |
| Accuracy reported by estimation, no margin | Deliberate (INT-T-022); supervisors gave no margin (the question on 11-20 went unanswered) | recorded |

**What follows [I].** Two parts of the supervisors' ask are not covered by any experiment: (i) the staged (changing-subset) policy itself has never been run (A0's arm S, like H, holds its tool array constant within a task); (ii) selecting a policy before execution has not been studied. The project is also broader than the supervisors in places they never mentioned (per-component cache billing, mutation costs, null semantics, power analysis); these are supporting analysis, not contradictions. Questions that only the human or the supervisors can answer: does the thesis claim a fixed staged policy, a decomposition of when fewer tools pay, or a method that selects per deployment; does "before the query" mean per deployment or per query (the 11-20 record has both, and the cache argument makes per-query switching costly); are storage, recovery and resumption requirements or illustrations; what accuracy standard; whether one or two models suffice (R1 section 5).

## 2. Hypotheses and what the evidence says now

| Hypothesis (register) | Status | Evidence in this period | What would change it |
|---|---|---|---|
| HYP-0015 regime switch beats staged narrowing | proposed | Not tested: its falsifier is a matched-run bill comparison against a staged arm that has not been built; the regime map is retrospective (D6) | Building the staged arm and a matched run |
| HYP-0016 text summary alone as cheap as memory seeding | proposed | D6 round 2 runs **against** it in a synthetic world: the same notes as text cost 3,526 more than seeds at equal hit (bill-shaped units, ATRBench, DeepSeek) [F, D6-ROUND2-REPORT] | Real-user data |
| HYP-0017 memory-informed offering pays for returning users | proposed | Seeds: hit +0.25 over no memory, bill −2,563 per session in a synthetic world; P1 role memory saves about one search; per-user memory loses on gold | Real users; bill test (D6 ASK A-2) |
| HYP-0018 fewer tools at a fixed prefix keeps accuracy nearly the same | proposed | P2: no difference detected for most arms, but gpt-5-mini shows +0.117 (+0.033 to +0.217), an interval that excludes 0 [F, HYP-0018 result block]; related but not the same test: A0 shows no loss for a one-shot predicted subset (Delta +0.06, +0.01 to +0.12), while H lost 0.158 on MiniMax | Paired contemporaneous study; swaps |
| HYP-0019 models recover by searching uninstructed | proposed (P3 closed) | Models search; R17 stop rule added | — |
| HYP-0020 the university API exposes the bill's cache terms | proposed | Falsifier did not occur on the six models probed (usage records carry cached and cache-creation counts) [F, HYP-0020, `10-p0-university-api-reading.md`]; whether a discount is applied is unobservable on a free API, so bills stay in reference units and the sign of K0 and CA comparisons depends on the assumed cached price | Provider documentation or a probe (Option C) |
| HYP-0021 observation masking lowers the bill of long runs | proposed | P4: clearing cost ×2.06 on short tasks; no test on long results | Long-result tasks |

**Established, in the sense of independently reproduced or audited [F/R], and with the population stated:** in 267 free-gateway accounts (mostly open-weight models, proxy prices) definitions are about 5% of the pooled bill, 11.6% by session, about 19% at D of 26k or more; tool-definition changes cost 1.0 to 1.3% of the bill, mostly from events that cannot be appended; the null cached count has provider-specific meanings; the behavioural channel is not resolved by the logs ("imprecise and confounded": minimum detectable slope 0.17, a 48% change in requests per tenfold change in D); A0 shows no accuracy loss and an unresolved bill. **Not established:** that a staged policy saves money at nearly the same accuracy in any regime; its accuracy effect under swaps; the size of T3 and T4; predictability of session length. [I] The programme has measured the cost side of the token term well and the accuracy and behaviour terms poorly; the thesis question needs the latter.

## 3. Retrospective regimes versus prospective selection [R2, R1]

- **What can be known before execution:** static configuration only: baseline definition size D (82 to 85% of sessions have constant D; 95% of requests at D of 26k or more are in sessions that started there [R]), catalogue size, provider, model, harness type, price ratios. **Known at session start:** task, user, role, account history (own history covers 0.58 of later tail tools against 0.28 for others' [F, D6 round 3 report, its section R3-R4]). **Visible only during the run:** session length L (median 34 requests, p90 192; 88% of the bill in 34% of sessions), searches per session, realised recurrence, idle gaps. **Mechanism-dependent:** the behavioural response, the swap rate, D under a policy.
- **The key unknown is L and the discoveries per session**, and nothing committed predicts them. Whether start-of-session variables can is answerable only on D6's per-session tables, which are not in the repo (D6 brief Q1; not yet passed on). [I] If L is essentially unpredictable from static variables, a per-deployment rule is the natural form; a per-session rule could still use start-of-session variables (task, own-history recurrence, 0.58 against 0.28) and the supervisors' record is inconsistent on per-query selection (Joaa agreed at N20 L363-364 and said the cache would be lost at N20 L434-438; Subhendu is the main source of the "predict beforehand" challenge).
- **No model is needed in several regimes [R2, I]:** a catalogue that does not fit the window (forced deferral); catalogues above a few hundred tools (deferral cheaper under every computed variant; the open issue is accuracy); D below about 5k (the definition share is at most 1.4%); a new account (nothing to seed). A rule, pilot or adaptive scheme matters only in the middle band (roughly 10 to 60 tools, D of 5 to 26k, uncertain discoveries).
- **Forms of "select beforehand" that need no predictive model:** thresholds from the billing equation (P5: measured break-even 10 to 30 tools on GLM; D-01 overstated deferral's cost at 10 tools), conservative defaults, a short per-deployment calibration pilot, a fallback to the default when a variable is uncertain. Prior art found: per-query model routers choose before execution and lose accuracy out of distribution; nothing found on joint pre-execution selection of tool-exposure, memory and compaction mechanisms (6 snippet-level searches) [R].
- **What each claim would be:** a retrospective regime map is a descriptive contribution that exists now; a prospective rule is a different, stronger claim that needs a rule fixed in writing from pre-execution inputs and evaluation on units not used to define it, against a default and against the hindsight best. The first does not imply the second.

## 4. What A0 establishes and what it changes

**Establishes [F, audited twice]:** on one route, 57 dev tasks, exploratory, a one-shot predicted subset shows no loss of accuracy against A1 at any declared margin (the grid label M, a consequence of the positive point estimate, +0.06, and **not** "accuracy maintained": by rule F the gain is indistinguishable from noise, A1 is the weakest stored arm, and S against CA is unresolved up to margin 0.10) and an unresolved bill (0.82, or 0.93 if the refused first attempt counts). It fits the prior (document 19: a saving at maintained accuracy is unlikely for a one-shot subset) and does not move the thesis position by itself.

**Changes:** (i) the accuracy variance parameters for S on the open route are now measured: persistent task-by-arm variance about 0.05 (scenario-bootstrap 10 to 90%: 0.017 to 0.083), run-to-run about 0.027, six discordant tasks of 57 that are mostly consistent across passes, so task-level differences between arms rather than noise [R3]; (ii) the route behaved differently in December (about 120 HTTP 429 retries against 1; two refusals in 124 task runs against 0 in 285), so a stored baseline weeks old is a risk the 10-task control cannot detect (6 to 13% power against a true accuracy drift of 0.05 to 0.10) [R3]; (iii) the stored-baseline design bought no precision: a contemporaneous A1 with two passes has the same variance as the stored one, so **interleaving buys protection against drift, not precision** [R3]; (iv) one runaway first attempt moves A0's A from 0.82 to 0.93 (section 6).

**Recommendation on design [I, P]:** any further experiment aimed at a margin of 0.075 or tighter should run baseline and arm contemporaneously, interleaved by task, on the same route and day; for margins of 0.10 or looser the stored baseline plus a control is weak but not decisive. Cost on the open route: re-running A1 for A0's design costs at most about 1,840 requests at document 19's rate (about 1,650 at A0's measured 24.9 successful requests per arm-pair; about 12 hours at the observed 151 requests per hour); the remaining university quota is 21,669 (the earlier figure 23,300 in document 19 is out of date), about 144 hours.

## 5. Power: infeasible here or infeasible anywhere? [R3, R5]

No option below weakens the accuracy margin. One option (pool-as-target) changes the inferential target and is flagged as such.

**An unresolved conflict inside R3 (found by the challenger R5, not re-run by the lead).** R3 gives the DeepSeek-H profile as persistent variance Vp 0.050 and run-to-run variance Vw 0.027, and quotes a persistent share of 45%; these cannot all hold (0.050/(0.050+0.027) = 65%). The challenger re-computed Vp = 0.0498 and a within-arm run variance of 0.061, which matches the 45%; for PS and CA R3's Vw equals that within-arm figure exactly, for H it does not. The sizes below are therefore given under both conventions; which is intended is [U] until R3's script is reconciled.

| Quantity (DeepSeek, stand-in S against A1, power 0.8, one-sided 0.025, normal approximation) | (a) Vw 0.027 [R3] | (b) Vw 0.061 [R5] |
|---|---|---|
| Tasks for margin 0.05: k=1 / k=2 / k=3 / k=infinity | 244 / n.a. / 187 / 159 | 351 / 255 / 223 / 159 |
| Tasks for margin 0.075: k=1 / k=3 | 109 / 84 | 157 / 100 |
| Tasks for margin 0.10: k=1 / k=3 | 62 / 48 | not computed |
| Probability that the need fits 147 tasks at 0.05 | 8 to 42% (scenario bootstrap of Vp and Vw, depending on clustering and k) | not computed; lower |
| Power of A0's own design (57 tasks, k=2) at margin 0.075 / 0.10 | 62% / 85% | 51% / 76% |
| Pool as target (all N tasks run, k=1, N=147): minimum margin | about 0.038 | about 0.057, **above 0.05** |
| test_normal added (315 tasks) suffices for 0.05 at k=1 | yes (244) | **no** (351) |

**Reading [I].** At the central estimate margin 0.05 does not fit the current pool on DeepSeek (187 to 351 tasks needed against at most 147); it fits only if the persistent variance is at the low end of a wide interval (Vp from 57 tasks and 19 scenarios: scenario-bootstrap 10 to 90% 0.017 to 0.083). So 0.05 is "not reached with this pool at the central estimate", not "impossible"; margin 0.075 is within reach with about 100 to 160 tasks; 0.10 within reach with about 60 or more. **A0's observed accuracy half-width of 0.057 is a realised width, not a power statement; the same design has about 50 to 62% power at 0.075 and 76 to 85% at 0.10.**

| Further statements | Basis |
|---|---|
| The earlier review applied the design effect to run noise (602 tasks against 464 when applied to the persistent part only) and used a pooled persistent variance that hides a route split: on DeepSeek persistent variance is 2 to 4 times larger and repeats help less (k=3 cuts 244 to 187, not by half); document 19 also costs three arms (K0 needs one pass) and uses an out-of-date quota (21,669 remain, not 23,300) | [R3; document 19 needs a revision 3] |
| 0.05 with comfortable power needs a population beyond the 147: test_normal (the human's open question; per-task success is aggregate-only today), a constructed family (per-pair variance unknown), or another benchmark (100 to 200 tasks each, live services, low success rates); all exploratory under the register | [R3] |
| Partial credit, pass@2, and risk or odds ratio margins do not make a given harm easier to detect (different estimands, same discordant pairs) | [R3] |
| Group-sequential designs save requests (about 0.75 to 0.79 of the fixed size when arms are equal; sequential figures not reproduced), not pool tasks, and spend alpha, which conflicts with estimation-only reporting unless declared. Two-stage allocation saves about 2× in a fitted model **only for the OpenRouter-like profile (run noise dominant), which is closed**; on DeepSeek it gives no gain and a naive version is biased | [R3] |
| Covariate adjustment helps only DeepSeek (adjusted R² 0.14 to 0.16 for S; 159 becomes about 135 at k=infinity); optimistic on 57 tasks | [R3] |
| **Bill side:** the log half-width of A is about 0.19 at 57 tasks; a half-width of ±0.05 needs about 871 tasks (about 216 for ±0.10) [R4]. A joint claim "a bill saving at maintained accuracy" therefore cannot be resolved on the bill side within 147 tasks; the accuracy results above hold for accuracy only | [R4, I] |
| **Infeasible under any defensible design:** m=0 (true equivalence); a margin below the unmeasurable bias floor of a drifting shared route; a claim beyond the sampled task population. A positive margin is not impossible in principle: m=0.03 needs about 670 tasks, about 22,000 requests, the whole remaining quota | [R3] |

**A choice the human owns [P]: the target of the claim.** If the claim is about the AppWorld pool itself, the persistent task-by-arm variance drops out and only run noise remains (see the table: 0.038 or 0.057 at k=1); if it is about AppWorld-like tasks in general, the superpopulation sizes apply. The first is cheaper and **changes the claim** (the pool is exploratory: all outcomes were seen and arms were tuned on it); under convention (b) it does not even reach 0.05 at k=1. It is the cheapest way to make a tight margin look reachable and must be declared, never adopted because it is easier.

## 6. The bill estimand [R4]

- **Naming problem (a real defect in the record).** "B" denotes three different objects: (i) REQ-U22-08, the mean over sessions of the bill per turn; (ii) the study analyses, the mean, median and geometric mean of per-task bill ratios; (iii) D6's session-mean definitions share. "A equals B for single-turn tasks" holds only for (i) with turn = task (A0: 0.818 both ways); (ii) gives 0.937 and (iii) is bill-weighted against unweighted by construction. The earlier statement in the power review needs that qualification.
- **What each answers:** A (ratio of totals) is the ratio of expected costs, linear in money, bill-weighted, the only one that carries failures and recovery at their cost; the mean of ratios weights tasks equally and is dominated by cheap baseline tasks; the geometric mean is a multiplicative typical effect (equal to the ratio of geometric means of the bills); the median ignores magnitude.
- **Heavy tails matter in practice:** across 27 arm-against-A1 cells the four statistics fall on different sides of 1 in 10; A's interval excludes 1 in 9 cells, the geometric mean's in 19; in A0 the re-rolled A is 0.82 (0.69 to 1.01) while the geometric mean is 0.82 (0.70 to 0.97). Capped tasks carry a median 21% of an arm's bill; leaving out one task moves A by a median log-range of 0.115 (maximum 0.36); the percentile bootstrap undercovers for A at 19 clusters (simulated coverage 0.81 to 0.92 in the earlier study; 0.86 to 0.92 in R4's toy simulation) [R4]. The 27 cells overlap in tasks, so the sign-disagreement count is not independent evidence.
- **Proposal [P]:** keep A as the headline with failures, capped tasks and retries inside; report beside it the geometric mean of per-task ratios with its interval, the top 1, 3 and 5 task shares of each bill, the leave-one-task-out and leave-one-scenario-out range of A, and the split of A−1 into a capped-task part and an uncapped part; retire the bare letter B in favour of three named quantities (R4 gives the wording). The geometric-mean interval in A0 is an exploratory look made after the fact and does not change A0's pre-declared reading; the A0 note should say so (an item, section 9).
- **Sample size:** the earlier "A needs about 2.3 times the tasks of the mean of log ratios" reproduces (2.27 on 20 dev cells) but depends on the price weights (2.78 with per-model prices); against the geometric mean R4 finds a median 2.8 (interquartile range 1.7 to 3.9) and about 4.5 on D5; the two statistics target different quantities, so it is not a like-for-like power comparison.

## 7. The programme as a whole: which uncertainties matter, what closes them

| Uncertainty | Consequential for the thesis? | Closed or closable by | Would more observation change a decision? |
|---|---|---|---|
| What the thesis claims (policy, decomposition, per-deployment method); what "before the query" means | **Highest**: fixes what experiments are relevant | Human with the supervisors (R1 questions) | No: a decision |
| Accuracy and bill of the **changing-subset** policy (swaps, cache effects) | **Highest**: the thesis object has never been run | A new experiment with an implemented staged arm; contemporaneous baselines | No (logs cannot show it) |
| T3/T4 behavioural response to menu size | High | Designed variation of D (switchback or randomised); logs bound only effects above about 50% per tenfold D | No |
| Predictability of L and discoveries per session from start-of-session variables | High for any selection claim | D6's per-session tables (round 4 Q1), free | **Yes**: decides whether a per-session rule can exist or only a per-deployment one |
| Baseline comparability (route drift) | High for margins ≤ 0.075 | Contemporaneous interleaved baselines; no new observation helps | No |
| Variance of the persistent arm effect for S/the policy; whether 0.05 fits the pool | Medium to high | A larger or independent sample (new tasks, test_normal if the human opens it); or declare pool-as-target | Partly (a larger Vp sample) |
| Cache mutation cost | Medium: about 1% in logs, harness-specific | Largely closed for rewrite harnesses; Option C (about 1,000 requests) for the university route | No |
| Null cached-count semantics | Low for the pooled share (4.8 to 5.4%); medium for the cache lifetime | Gateway code or the dataset authors (human, outward-facing) | No |
| Memory, tool-result storage, recovery, resumption on real or long results | Depends on the scope decision (illustration versus requirement) | Constructed task families with long results or real-user data; neither exists in the repo | Possibly, if D6 round 4 Q3 finds recovery turns in the logs |
| Real users, multi-turn sessions, any agent | Medium (generalisation) | New data; not available | No |
| Naming of B, the estimand report | Medium (clarity of every result) | **Decision now**, no experiment | No |

[I] **Further observational work (new reading of existing logs) is unlikely to change the main decisions, except the L-predictability question and possibly the recovery-turn evidence; a larger independent sample for the persistent arm variance Vp would change the feasibility of margin 0.05, but that is new data collection and not observation of logs.** The consequential gaps (the policy itself, behavioural response, accuracy under swaps) are not observable in the logs held. Interleaved baselines are a design choice that needs new runs.

## 8. Possible contributions, and what each currently needs (none chosen) [I]

1. **A measured decomposition of when exposing fewer tool definitions can pay** (definition share by regime, cache mutation cost, break-even thresholds, search overhead): exists now, partly observational, partly on one benchmark; supports "which mechanism under which setting" retrospectively. Needs only the scope decision and the estimand naming.
2. **Estimates of accuracy and bill for one-shot subsets and their baselines on AppWorld** (main, DeepSeek, group B, D4, D5, A0): exists; exploratory; honest "unresolved" outcomes. A negative result is a thesis (O14 L382), **but the same meeting says that evaluating only existing methods is a survey that does not work for a master's thesis (O14 L208-221): this contribution alone does not meet the supervisor's own test** and needs an own method (contributions 3 or 4).
3. **A pre-execution selection rule from the billing equation with a pilot calibration** (thresholds, defaults, fallbacks): partially there (P5, D-01 to D-04, V5-R03); would need a rule fixed in advance and evaluated on units not used to define it.
4. **The staged policy tested for accuracy and bill against contemporaneous baselines:** the supervisors' "own method"; not yet implemented or run.
5. **Memory and tool-call mechanisms (seeds, resumption records, storage):** evidence in synthetic worlds only.
Which of these is the thesis is the human's decision with the supervisors; they need not all be one.

## 9. Experimental options, updated by the reports (nothing is authorized)

**Free work (no experiment; needs no new authorization beyond this amendment unless noted):** (a) the human decides the scope questions of section 1 and the naming of B; (b) the lead **proposes** a document 19 revision 3 (quota 21,669; design effect on the persistent part only; two-arm costs; 0.05 "not reached at the central estimate" rather than "out of reach"; the separation of section 5 under both variance conventions; contemporaneous baselines as an option, not a commitment) and an exploratory, post-hoc geometric-mean line in the A0 note; the human may reject either; (c) D6 round 4 (the brief, if the human passes it on) answers the L-predictability and recovery-turn questions from data D6 holds; (d) the lead reconciles R3's variance convention for H (a script run on existing data).

**Experiments (all need the human's authorization, margin or grid, and route). The list is ordered by dependency, not by value per request: no such value calculation exists.**
1. **Paired contemporaneous study of S against A1 on the 57 dev tasks, interleaved, two passes.** Requests: at most about 3,700 at document 19's per-pair rate, about 3,050 at A0's measured 24.9 successful requests per pair. **Accuracy:** it answers margin 0.10 (power about 76 to 85%), gives about 50 to 62% power at 0.075 and does not reach 0.05. **Bill: stays unresolved** (log half-width about 0.19, the same as A0). What it adds is protection against route drift and a second measurement of A0's result on a concurrent baseline. It is still a one-shot stand-in.
2. **Implement the changing-subset policy and test it** (the object the supervisors called "your novelty"): a design task first (no request), Option C's cache probe (about 1,000 requests) for the mutation cost on the route, then a contemporaneous paired study. **Counter-evidence to weigh before choosing it:** shrinking a tool block cannot be appended and breaks even only after about 240 to 290 remaining requests, while AppWorld tasks run 10 to 15 requests and typical sessions 34 (median) [R, D6 reviews]; the typical pooled ceiling is 3 to 5%, below AppWorld's measured behavioural swings; the accuracy effect of H depends on the model (−0.158, +0.009, +0.061) and is known only afterwards; the 21 October record says to validate with a plain text file and "don't engineer it at all" until there is a big repeated experiment (O21 L443-472). Its size depends on the margin.
3. **Larger populations** (test_normal added, a constructed family, another benchmark) only if the human wants a tight margin with power; each is exploratory or needs construction and an access decision.
4. **Behavioural channel by designed variation of D** (D6's LD proposal): paid, large-D regime; relevant to T3/T4; not needed for a first answer.
Not proposed: more FreeInference or Copilot reanalysis for its own sake; null-semantics work beyond the one outward question; memory and storage experiments before the scope decision.

## 10. Possible directions: the alternatives, what the evidence partly supports, and what would change it [I, P]

The supervisors' record supports more than one thesis; the evidence supports the layers below unequally. **The alternatives are given equal space; none is chosen.**

| Framing | What it needs | What exists | Against it | The supervisors said |
|---|---|---|---|---|
| **F1 Decomposition plus estimates** (when does exposing fewer definitions pay; honest "unresolved" estimates) | Scope and naming decisions; own method added to pass the survey test | Regime map, break-even, cache mutation cost, accuracy and bill estimates for one-shot subsets and baselines | Alone it is "evaluating existing methods", which O14 L208-221 says does not suffice | "What works and what doesn't" is the novelty; a negative result is a thesis |
| **F2 The staged (changing-subset) policy as the object** | Implementation with swaps; contemporaneous paired study; cache probe | Nothing on swaps; A0's arm holds the array constant | Shrinking cannot be appended (break-even 240 to 290 requests) against short AppWorld tasks; typical pooled ceiling 3 to 5%; H's accuracy effect is model-dependent | The graph is "your novelty" (O14 L423); the human recorded it as an example (REQ-J22-01) |
| **F3 A pre-execution selection method** (rule, default, calibration pilot) | A rule fixed in writing from pre-execution inputs, evaluated on units not used to define it; clarification of "per deployment" or "per query" | Static variables are known (D, catalogue, provider, harness); thresholds from the billing equation; no workstream | L (session length) and discoveries per session are unknown beforehand; no pre-execution accuracy predictor; the record is inconsistent on per-query selection | Nov 20: "before the query comes", from a dataset; mostly Subhendu's challenge |
| **F4 Memory and tool-call mechanisms** (Oct 21 scope: storage, selective recovery, resumption) | Constructed long-result tasks or real-user data; a scope decision (requirement or illustration) | Synthetic-world evidence (seeds, resumption records), P4 clearing | AppWorld results are too short to reach the regime; REQ-U21-12 reads them as illustrations | Oct 21: validate with a plain text file first |

**A challenge the record leaves weakly answered:** Subhendu argued (N20 L166-172) that conversation is generally longer than the tool definitions; our own pooled definition share of about 5% (11.6% by session, about 19% only at D of 26k or more) supports his point for typical regimes, and the answer recorded in the lead's proposal folder is itself the lead's reading, not evidence.

**A layered reading that the lead finds defensible but only partly evidenced:** layer 1 (the regime map with static variables) is evidenced; layer 2 (a model-free pre-execution rule) has partial support and no workstream; layer 3 (an accuracy and bill test of the real policy against contemporaneous baselines) has no run. A statement of the question that matches it: "When does staged exposure of tool definitions lower the bill without costing accuracy, and can that be decided from information available before execution, **with memory and tool-result handling a declared second thread?**" It keeps accuracy preservation essential, keeps A as the headline with failures inside, and says what is not covered (real users, any agent).

**What would change or remove layers:** a supervisor or human statement that the thesis is the decomposition plus estimates (removes layers 2 and 3); evidence from D6 round 4 that L is unpredictable from static variables and a static rule suffices (removes per-session selection); the implementation work or a pilot showing the policy cannot be run without losing the cache gain on the available route (turns layer 3 into a negative result, which O14 L382 accepts); evidence that L is predictable from start variables (strengthens a per-session rule); a decision to treat memory and tool-result recovery as requirements (adds F4's constructed task family). A framing is the human's choice with the supervisors; the lead's earlier alternatives in the untracked `design/canon-proposal/FRAMING-OPTIONS.md` are not superseded.

## 11. Items the lead will do next, none of which changes direction (the human may cancel any)
Record WD-135; reconcile R3's variance convention for H on existing data; propose document 19 revision 3 and the exploratory geometric-mean line for the A0 note; report to the human. Not done by the lead: any request to the university API; any change of the register; any push; the D6 brief is passed on only by the human.

## 12. Response to the challenge R5 (what was applied)
| R5 finding | Applied in revision 2 |
|---|---|
| 1 section 10 steers | Retitled; four framings with equal space; counter-evidence and removal triggers added; memory in the question |
| 2 adverse evidence omitted | Added to sections 9 and 10 (shrinking break-even, 3 to 5% ceiling, model-dependent accuracy, Subhendu's challenge) |
| 3 pool-as-target is a weaker criterion in disguise | Reworded section 5; both variance conventions shown; flagged as changing the target |
| 4 R3's H profile inconsistent | Both conventions shown; reconciliation listed as a next item; not re-run by the lead |
| 5 option 1 contradicts section 5 | Powers added; bill stays unresolved; accuracy-only wording |
| 6 ordering unsupported | Reordered by dependency; "per request" claim removed; revision 3 described as a proposal |
| 7 section 7 closing contradicts table | Reworded |
| 8 to 11 HYP rows | Corrected (HYP-0015, 0016, 0018, 0020) |
| 12 A0 wording | Corrected in section 4 |
| 13 behavioural wording | Corrected in section 2 |
| 14 any agent / Subhendu | Added to section 1 |
| 15 survey test | Added to section 8 and section 10 |
| 16 L unpredictable sentence | Reworded in section 3 |
| 17 two-stage allocation | Caveat added in section 5 |
| 18, 19 request-count conventions | Upper and measured figures given in sections 4 and 9; the normal-approximation versus exact sizes (for example 3,500 versus about 4,350 requests at 0.075, k=1) are not restated in the tables: **partly applied**, see R3 |
| 20, 21 wording | Applied (section 6; D < 5k; R4 medians) |
| 22 WD-135 | WD-135 is recorded with this revision |
| Minor items | "Established" population qualifier, 27-cell overlap, the lead's part in the memory narrowing and Subhendu's attribution: applied |

## 13. Correction after the roadmap (2026-12-06; `../../20-research-roadmap.md`, challenge R6)
Sections 9 (option 2) and 10 (F2 row) above describe "the staged (changing-subset) policy" as a swap or shrink policy and as the object the supervisor called "your novelty". The record does not say that: V5-R's graph is append-only (`04-design.md` section 3), and the supervisor's "graph" (O14 L396-423; REQ-O14F-04 to 06) is a staged question cascade with re-adding of tools, of which V5-R is the reduced form. The shrink break-even evidence applies to a swap or shrink policy only. The roadmap splits F2 into three objects (append-only, swap or shrink, cascade) and F4 into three parts (seeds, tool-result handling, history and resumption), and corrects the "69% and 82%" figure (21.1% of the Copilot bill and 39.8% of FreeInference prompt tokens are tool results). Nothing above was edited.

