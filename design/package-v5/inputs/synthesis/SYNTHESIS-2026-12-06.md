# Synthesis: supervisors' objectives, hypotheses, evidence, uncertainties, contributions and options (lead, 2026-12-06; revision 1, before challenge)

**Status.** A proposal for the human (INT-T-114, AUTH-071 amendment 3). **Nothing here is a decision, an approval or an authorization to run anything.** No margin, budget, route, framing, primary-versus-constraint choice or policy is chosen. It rests on four independent researcher reports filed verbatim beside it (`R1` requirements, `R2` regime selection, `R3` power and designs, `R4` estimands; each carries its provenance and limits), on the lead's spot-checks of R1's quotations (of 17 checked passages, 16 were found verbatim and one with different line breaks and filler words), and on earlier committed material. **The lead has not re-run the numbers of R2 to R4**; R4 reproduced A0's committed figures and R3 reproduced the earlier power review's tables, which checks their pipelines but not every new figure. A fresh-context challenger reviews this document before it is shown as final. Labels: [F] in a named committed file, [R] reported by a researcher and not re-run, [I] interpretation, [U] unknown, [P] proposal.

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
| Memory reduced to tool seeding | **Implicit** (no memory arm in the main study; D6 then concentrated on seeds); partly corrected by the human on 11-11 and 12-05 | not recorded as a scope decision |
| "Any agent" reduced to one benchmark, open-weight models, plus observational logs | **Implicit** (availability); the rule not to synthesise tasks is deliberate | partly recorded |
| **Choosing the policy beforehand** | **No decision either way: it has no workstream** | none |
| Accuracy reported by estimation, no margin | Deliberate (INT-T-022); supervisors gave no margin (the question on 11-20 went unanswered) | recorded |

**What follows [I].** Two parts of the supervisors' ask are not covered by any experiment: (i) the staged (changing-subset) policy itself has never been run (A0's arm S, like H, holds its tool array constant within a task); (ii) selecting a policy before execution has not been studied. The project is also broader than the supervisors in places they never mentioned (per-component cache billing, mutation costs, null semantics, power analysis); these are supporting analysis, not contradictions. Questions that only the human or the supervisors can answer: does the thesis claim a fixed staged policy, a decomposition of when fewer tools pay, or a method that selects per deployment; does "before the query" mean per deployment or per query (the 11-20 record has both, and the cache argument makes per-query switching costly); are storage, recovery and resumption requirements or illustrations; what accuracy standard (R1 section 5).

## 2. Hypotheses and what the evidence says now

| Hypothesis (register) | Status | Evidence in this period | What would change it |
|---|---|---|---|
| HYP-0015 regime switch beats staged narrowing | proposed | Regime map is retrospective (D6); no run | A prospective test (section 3) |
| HYP-0016 text summary as cheap as memory seeding | proposed | D6 round 2: rule-written records beat model-written; seeds cheapest [F, D6-ROUND2-REPORT] | Real-user data |
| HYP-0017 memory-informed offering pays for returning users | proposed | Seeds: hit +0.25 over no memory, bill −2,563 per session in a synthetic world; P1 role memory saves about one search; per-user memory loses on gold | Real users; bill test (D6 ASK A-2) |
| HYP-0018 fewer tools at a fixed prefix keeps accuracy nearly the same | proposed | P2: no difference detected, small effects not excluded; related but not the same test: A0 shows no loss for a one-shot predicted subset (Delta +0.06, +0.01 to +0.12), while H lost 0.158 on MiniMax | Paired contemporaneous study; swaps |
| HYP-0019 models recover by searching uninstructed | proposed (P3 closed) | Models search; R17 stop rule added | — |
| HYP-0020 the university API exposes the bill's cache terms | proposed | Not tested in this period; related: bills are in reference units and the sign of K0 and CA comparisons depends on the assumed cached price | Provider documentation or a probe (Option C) |
| HYP-0021 observation masking lowers the bill of long runs | proposed | P4: clearing cost ×2.06 on short tasks; no test on long results | Long-result tasks |

**Established, in the sense of independently reproduced or audited [F/R]:** definitions are about 5% of the pooled bill, 11.6% by session, about 19% at D of 26k or more; tool-definition changes cost 1.0 to 1.3% of the bill, mostly from events that cannot be appended; the null cached count has provider-specific meanings; the behavioural channel is not identifiable from the logs ("imprecise and confounded"); A0 shows no accuracy loss and an unresolved bill. **Not established:** that a staged policy saves money at nearly the same accuracy in any regime; its accuracy effect under swaps; the size of T3 and T4; predictability of session length. [I] The programme has measured the cost side of the token term well and the accuracy and behaviour terms poorly; the thesis question needs the latter.

## 3. Retrospective regimes versus prospective selection [R2, R1]

- **What can be known before execution:** static configuration only: baseline definition size D (82 to 85% of sessions have constant D; 95% of requests at D of 26k or more are in sessions that started there [R]), catalogue size, provider, model, harness type, price ratios. **Known at session start:** task, user, role, account history (own history covers 0.58 of later tail tools against 0.28 for others' [F, D6 round 3 report, its section R3-R4]). **Visible only during the run:** session length L (median 34 requests, p90 192; 88% of the bill in 34% of sessions), searches per session, realised recurrence, idle gaps. **Mechanism-dependent:** the behavioural response, the swap rate, D under a policy.
- **The key unknown is L and the discoveries per session**, and nothing committed predicts them. Whether start-of-session variables can is answerable only on D6's per-session tables, which are not in the repo (D6 brief Q1; not yet passed on). [I] If L is essentially unpredictable, a per-session rule cannot beat a per-deployment one, which is also what Joaa's "before the first query" argument (explicit cache lost) suggests.
- **No model is needed in several regimes [R2, I]:** a catalogue that does not fit the window (forced deferral); catalogues above a few hundred tools (deferral cheaper under every computed variant; the open issue is accuracy); D below about 5k (nothing to save); a new account (nothing to seed). A rule, pilot or adaptive scheme matters only in the middle band (roughly 10 to 60 tools, D of 5 to 26k, uncertain discoveries).
- **Forms of "select beforehand" that need no predictive model:** thresholds from the billing equation (P5: measured break-even 10 to 30 tools on GLM; D-01 overstated deferral's cost at 10 tools), conservative defaults, a short per-deployment calibration pilot, a fallback to the default when a variable is uncertain. Prior art found: per-query model routers choose before execution and lose accuracy out of distribution; nothing found on joint pre-execution selection of tool-exposure, memory and compaction mechanisms (6 snippet-level searches) [R].
- **What each claim would be:** a retrospective regime map is a descriptive contribution that exists now; a prospective rule is a different, stronger claim that needs a rule fixed in writing from pre-execution inputs and evaluation on units not used to define it, against a default and against the hindsight best. The first does not imply the second.

## 4. What A0 establishes and what it changes

**Establishes [F, audited twice]:** on one route, 57 dev tasks, exploratory, a one-shot predicted subset shows no accuracy loss against A1 at any margin on the declared grid (a consequence of the positive point estimate, +0.06, not of a narrow interval) and an unresolved bill (0.82, or 0.93 if the refused first attempt counts). It fits the prior (document 19: a saving at maintained accuracy is unlikely for a one-shot subset) and does not move the thesis position by itself.

**Changes:** (i) the accuracy variance parameters for S on the open route are now measured: persistent task-by-arm variance about 0.05 (scenario-bootstrap 10 to 90%: 0.017 to 0.083), run-to-run about 0.027, six discordant tasks of 57 that are mostly consistent across passes, so task-level differences between arms rather than noise [R3]; (ii) the route behaved differently in December (about 120 HTTP 429 retries against 1; two refusals in 124 task runs against 0 in 285), so a stored baseline weeks old is a risk the 10-task control cannot detect (6 to 13% power against a true accuracy drift of 0.05 to 0.10) [R3]; (iii) the stored-baseline design bought no precision: a contemporaneous A1 with two passes has the same variance as the stored one, so **interleaving buys protection against drift, not precision** [R3]; (iv) one runaway first attempt moves A0's A from 0.82 to 0.93 (section 6).

**Recommendation on design [I, P]:** any further experiment aimed at a margin of 0.075 or tighter should run baseline and arm contemporaneously, interleaved by task, on the same route and day; for margins of 0.10 or looser the stored baseline plus a control is weak but not decisive. Cost on the open route: re-running A1 for A0's design costs about 1,840 requests (about 12 hours at the observed 151 requests per hour); the remaining university quota is 21,669 (the earlier figure 23,300 in document 19 is out of date), about 144 hours.

## 5. Power: infeasible here or infeasible anywhere? [R3]

The margin is not weakened in any option below; where a margin cannot be met the outcome is "unresolved" with an estimate.

| Statement | Basis |
|---|---|
| Earlier arithmetic reproduces: 456 tasks for margin 0.05 at success 0.9 and k=1, pool 132 to 147 | [R3 reproduced the review's tables] |
| **0.05 is "unresolved", not "infeasible", in the current pool on DeepSeek:** needed 187 to 244 tasks at k=1 to 3, 159 at k=infinity; the probability that the need fits 147 tasks is 8 to 42% depending on the variance estimate and clustering assumption | Vp is estimated from 57 tasks and 19 scenarios; its interval is wide |
| 0.075: feasible with 84 to 135 tasks and 3,500 to 8,100 requests (k=1 to 3) | [R3] |
| 0.10: feasible, 2,000 to 5,900 requests | [R3] |
| 0.05 with comfortable power needs a population beyond the 147: add test_normal (315 tasks, 7,900 requests at k=1; held-out use is the human's open question), a constructed family, or another benchmark (100 to 200 tasks each, live services, low success rates) | all exploratory under the register |
| The earlier review overstated sample sizes by applying the design effect to run noise (602 against 464) and understated the cost of repeats on DeepSeek, where persistent variance is 2 to 4 times the pooled value; document 19 also costs three arms (K0 needs one pass) and uses an out-of-date quota | [R3]; document 19 needs a revision 3 |
| Partial credit, pass@2, risk or odds ratios do not make a given harm easier to detect (different estimands, same discordant pairs) | [R3] |
| Group-sequential and two-stage allocation save requests (about 25% or about 2× in a fitted model), not pool tasks; sequential spending of alpha conflicts with estimation-only reporting unless declared | [R3; sequential figures not reproduced] |
| **Infeasible under any defensible design:** m=0 (true equivalence); a margin below the unmeasurable bias floor of a drifting shared route; a claim beyond the sampled task population. A positive margin is not impossible in principle: m=0.03 needs about 670 tasks, about 22,000 requests, the whole remaining quota | [R3] |

**A genuine choice the human owns [P]:** the estimand's target. If the claim is about the AppWorld pool itself (all N tasks run, k runs), the minimum margin is about 0.038 with k=1 on DeepSeek (4,300 to 4,800 requests); if it is about AppWorld-like tasks in general, the superpopulation sizes above apply. The first is cheaper and weaker (the pool is exploratory: all outcomes were seen and arms were tuned on it); it must be declared, not adopted because it is easier.

## 6. The bill estimand [R4]

- **Naming problem (a real defect in the record).** "B" denotes three different objects: (i) REQ-U22-08, the mean over sessions of the bill per turn; (ii) the study analyses, the mean, median and geometric mean of per-task bill ratios; (iii) D6's session-mean definitions share. "A equals B for single-turn tasks" holds only for (i) with turn = task (A0: 0.818 both ways); (ii) gives 0.937 and (iii) is bill-weighted against unweighted by construction. The earlier statement in the power review needs that qualification.
- **What each answers:** A (ratio of totals) is the ratio of expected costs, linear in money, bill-weighted, the only one that carries failures and recovery at their cost; the mean of ratios weights tasks equally and is dominated by cheap baseline tasks; the geometric mean is a multiplicative typical effect (equal to the ratio of geometric means of the bills); the median ignores magnitude.
- **Heavy tails matter in practice:** across 27 arm-against-A1 cells the four statistics fall on different sides of 1 in 10; A's interval excludes 1 in 9 cells, the geometric mean's in 19; in A0 the re-rolled A is 0.82 (0.69 to 1.01) while the geometric mean is 0.82 (0.70 to 0.97). Capped tasks carry a median 21% of an arm's bill; one task moves A by a median 0.115 in log terms; the percentile bootstrap undercovers for A at 19 clusters (0.86 to 0.92 in the simulation) [R4].
- **Proposal [P]:** keep A as the headline with failures, capped tasks and retries inside; report beside it the geometric mean of per-task ratios with its interval, the top 1, 3 and 5 task shares of each bill, the leave-one-task-out and leave-one-scenario-out range of A, and the split of A−1 into a capped-task part and an uncapped part; retire the bare letter B in favour of three named quantities (R4 gives the wording). The geometric-mean interval in A0 is an exploratory look made after the fact and does not change A0's pre-declared reading; the A0 note should say so (an item, section 9).
- **Sample size:** the earlier "A needs about 2.3 times the tasks of the mean of log ratios" reproduces (2.27 on 20 dev cells) but depends on the price weights (2.78 with per-model prices); the two statistics target different quantities, so it is not a like-for-like power comparison.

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

[I] **Further observational work is unlikely to change the main decisions except the L-predictability question.** The consequential gaps (the policy itself, behavioural response, accuracy under swaps) are not observable in the logs held.

## 8. Possible contributions, and what each currently needs (none chosen) [I]

1. **A measured decomposition of when exposing fewer tool definitions can pay** (definition share by regime, cache mutation cost, break-even thresholds, search overhead): exists now, partly observational, partly on one benchmark; supports "which mechanism under which setting" retrospectively. Needs only the scope decision and the estimand naming.
2. **Estimates of accuracy and bill for one-shot subsets and their baselines on AppWorld** (main, DeepSeek, group B, D4, D5, A0): exists; exploratory; honest "unresolved" outcomes. A negative result is a thesis (O14).
3. **A pre-execution selection rule from the billing equation with a pilot calibration** (thresholds, defaults, fallbacks): partially there (P5, D-01 to D-04, V5-R03); would need a rule fixed in advance and evaluated on units not used to define it.
4. **The staged policy tested for accuracy and bill against contemporaneous baselines:** the supervisors' "own method"; not yet implemented or run.
5. **Memory and tool-call mechanisms (seeds, resumption records, storage):** evidence in synthetic worlds only.
Which of these is the thesis is the human's decision with the supervisors; they need not all be one.

## 9. Experimental options, updated by the reports (nothing is authorized)

**Free work (no experiment; needs no new authorization beyond this amendment unless noted):** (a) the human decides the scope questions of section 1 and the naming of B; (b) the lead issues document 19 revision 3 (quota 21,669; design effect on the persistent part only; two-arm costs; 0.05 "unresolved" rather than "out of reach"; the three-way separation of section 5; contemporaneous baselines) and adds the geometric-mean interval to the A0 note as an exploratory, post-hoc line; (c) D6 round 4 (the brief, if the human passes it on) answers the L-predictability and recovery-turn questions from data D6 holds.

**Experiments, in order of how much each would settle per request (all need the human's authorization, margin or grid, and route):**
1. **Paired contemporaneous study of S against A1 on the 57 dev tasks, interleaved, two passes** (about 3,700 requests for two arms; accuracy half-width about 0.057, so it answers margins of 0.075 to 0.10 with a drift-protected baseline and does not reach 0.05). It would also settle whether A0's accuracy result and bill ratio survive a concurrent baseline. Limited by being a one-shot stand-in.
2. **Implement the changing-subset policy and test it** (the thesis object): requires building the staged arm with swaps (a design task, no request) and Option C's cache probe to know the mutation cost on the route (about 1,000 requests); then a contemporaneous paired study as in 1 on the real policy. This is the only option that tests what the supervisors named "your novelty"; its size depends on the margin.
3. **Larger populations** (test_normal added, a constructed family, another benchmark) only if the human wants a margin of 0.05 with power; each is exploratory or needs construction and an access decision.
4. **Behavioural channel by designed variation of D** (D6's LD proposal): paid, large-D regime; relevant to T3/T4; not needed for a first answer.
Not proposed: more FreeInference or Copilot reanalysis for its own sake; null-semantics work beyond the one outward question; memory and storage experiments before the scope decision.

## 10. A direction the evidence supports (lead's recommendation; the human and the supervisors decide) [I, P]

A coherent reading that uses what has been accumulated and does not require a predictive model: **"When does staged exposure of tool definitions lower the bill without costing accuracy, and can that be decided from information available before execution?"** Its three layers match the three kinds of evidence:
1. **Where the token term is large enough to matter and how that depends on static variables** (D, catalogue size, provider, harness): done, observational, honest about the behavioural gap.
2. **A pre-execution rule that needs no model:** static thresholds from the billing equation, conservative defaults, a calibration pilot per deployment, with the middle band and the unpredictability of L stated as limits; to be evaluated prospectively. (Whether "per query" selection is what the supervisors want is a question for them; the cache argument says it costs the cache.)
3. **An accuracy and bill test of the actual policy against contemporaneous baselines**, estimation-only, with the margin grid declared and "unresolved" an accepted outcome.
This reading keeps accuracy preservation essential, keeps A as the headline with failures inside, keeps memory and tool-result handling as a declared second thread (not silently dropped, not rescued), and says plainly what is not covered (real users, any agent). **What would make the lead change it:** a supervisor statement that the thesis is the policy itself and not the selection question; evidence from D6 round 4 that L is predictable from start variables (strengthening a per-session rule); or a decision to treat memory and tool-result recovery as requirements, which would add a constructed task family to the experimental list. The reading is a proposal; a framing is the human's choice, and the alternatives in `design/canon-proposal/FRAMING-OPTIONS.md` (untracked, the lead's earlier proposal) are not superseded.

## 11. Items the lead will do next, none of which changes direction (the human may cancel any)
Challenge this synthesis with one fresh-context reviewer; correct it; record WD-135; revise document 19 (revision 3); add the exploratory geometric-mean line to the A0 note; report to the human. Not done by the lead: any request to the university API; any change of the register; any push; the D6 brief is passed on only by the human.
