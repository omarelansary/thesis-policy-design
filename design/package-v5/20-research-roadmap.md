# 20. Research roadmap: evidence requirements, dependencies, dispositions and decision gates (lead; revision 3 of 2026-12-06, after the human's standing principles; INT-T-115, INT-T-116; AUTH-071 amendments 4 and 5)

> **Where things stand now is not here** (added 2026-12-26): this roadmap is the plan of 6 December. Current checklist: `ops/RESEARCH-MAP.md`, first screen. Hypotheses: `inputs/rq/OBJECTIVE-AND-AUDIT-2026-12-25.md`, section 6. Policy versions: `inputs/rq/POLICY-VERSIONS-2026-12-24.md`.

**Current standing is not stated here: it is the first screen of `ops/RESEARCH-MAP.md` (the status columns below are as of 2026-12-06 and are not updated; this document remains the reference for the evidence requirements, the F1 to F4 dependency analysis and the decision gates).** **Status: a proposal for the human; nothing here is a decision, an approval or an authorization to run a model.** The human **provisionally accepted the ledger as a research-management structure, subject to the standing principles** (REQ-U1206-06), approved D6 round 4, the five free investigations (subject to their dependencies) and explicit metric names (REQ-U1206-07), and left the accuracy standard provisional (REQ-U1206-08). No experiment, university-API request, money, pilot, held-out split or push is authorised. Labels: [F] computed or quoted from a named committed file, [R] reported by a researcher and not re-run by the lead, [I] interpretation, [P] proposal, [U] unknown. Sources: `ops/RESEARCH-PRINCIPLES.md`; `inputs/synthesis/` (synthesis rev 2, reports R1 to R6, `CEILING-CLOSURE-AND-VARIANCE-NOTES-2026-12-06.md`); `inputs/d6-agent/round3/D6-ROUND3-REPORT.md`; `04-design.md`; `19-provisional-experimental-designs.md` (rev 3); `17-benchmark-register.md`; `hypotheses/`; `requirements/REGISTER.md` (H.5). Revision 2: commit 9efad78; section 13 lists what changed. **Revision 3 has had no independent challenge** (all six launches of amendment 3 are used; see H9).

---

## Current plan, 31 December 2026 (this section is current; the plans of 28 and 6 December below are history)

**Done since 28 December, all on 168 other untouched tasks:** six agents side by side, stronger search, the released Executor. **v5 + programs is the best candidate so far:** clearly cheaper than search on demand, stronger search and Executor on all three models, with no clear loss of solved tasks. Against the code-only agent: no clear difference on DeepSeek and GLM, clearly better on gpt-oss. So "the cheapest" may not be said.

**Order of the remaining work**
**Added 31 December:** version 6 with the step rule passed on practice tasks and on the 168 used test tasks (`inputs/rq/ws34/RESULTS-2026-12-31.md`). Testing stops here; the reasons are in `inputs/rq/FINAL-REVIEW-2026-12-31.md`.

1. **Done on 1 January 2027:** the human chose version 6 as the main policy (WD-277). Contributions and paper directions: `24-contributions-and-paper-directions.md`. MiniMax stays on hold.
2. **The supervisors:** the questions on the slides (main claim, scope, long or short paper).
3. Literature: searched again on 30 and 31 December (`inputs/rq/literature/CHECK-2026-12-31.md`); left: check the numbers of 2612.08291 and 2609.37590 in the PDFs.
4. The chapters, when the human says so.
5. An independent check of the analysis.

---

## Plan of 28 December 2026 (history)

**The planned testing is finished.** What remains is to agree on the claim and to write. **Corrected later on 28 December:** 168 test tasks (test_normal) on which our policy never ran are still there; the second test on them is paused after 69 of 2,520 runs, unread. First, code writing was put into the policy in two versions and compared on practice tasks: neither passes the rule fixed beforehand (`inputs/rq/ws24/RESULTS-2026-12-28.md`). The human decides which agents the second test gets.

| Part of the plan | Closed by | Left |
|---|---|---|
| What a tool description costs | measured: about 5% of real bills | nothing |
| Where the tool list may change | measured: a list fixed before the start keeps the cache | narrowing in several stages: not tested, future work unless the supervisors ask for it |
| Choosing tools before the start | first version tested on 417 tasks; final policy on 276 untouched tasks: bill −29%, −44%, −37%, more tasks solved on all three models | nothing |
| Remembering | personal habits: no clear saving, left out; tools of a similar earlier task: in the policy | storing long tool results: not tested, future work unless the supervisors ask for it |
| Which version is the thesis's policy | the human: the final policy (version 5) | nothing |
| Main claim | the human: the full policy is the headline, "why it works" comes second | the supervisors' agreement |
| What is new | 66 papers, the consultant's included: the idea is known, the measured comparison was not found | nothing |
| Slides | brought up to date on 28 December | - |
| Raw data | encrypted backup on Drive; the human keeps the key | a test download |

**Order of the remaining work**
1. Done on 28 December: the consultant's papers are in the positioning.
2. Meeting with the supervisors, four questions: is the full policy accepted as the main claim; is a comparison with an agent that writes code expected; do stages or storage of results belong to the thesis; long or short paper.
3. Write the chapters.
4. An independent check of the analysis (sections 13 to 16 of the December analysis, the versions after the first, and the final test).

**If the supervisors ask for a comparison with an agent that writes code:** it needs a new authorization and new runs. **Corrected on 28 December:** 31 December is the end date of our own authorization (AUTH-093, written by the lead), not a date given by the university. The 168 tasks of test_normal can serve for it.

Records: `inputs/rq/literature/POSITIONING-2026-12-28.md`, `inputs/rq/ws21/RESULTS-2026-12-28.md`, `ops/RESEARCH-MAP.md`.

---

## 0. The answer in one page

1. **The principle changes the order of this document.** Evidence requirements come first (section 2), feasibility second and separately (section 3). Nothing in section 2 was edited to fit a budget, the pool of 147 tasks, the remaining request quota or the calendar. **The number of experiments is an output** of sections 2 and 6, and is not stated here: it depends on the object the thesis claims (G0b), which is still open.
2. **Ceiling-based closure is withdrawn.** A test on the stored AppWorld runs (section 2.2) shows that behavioural terms exceed the direct-token ceilings: the request ratio differs from 1 by more than the 3.7% definitions ceiling in 16 of 18 arm-against-A1 cells; the same design run twice moves the pooled bill by a median 16%; bill per solved task differs from the bill ratio by up to about 33%. A ceiling bounds one term of the bill on a fixed trajectory; it cannot close a mechanism. Closure criteria are now **term-resolved** (2.2).
3. **The ledger keeps its structure but every item now has two statuses**: the scientific status of its question (what is and is not established, with the interval) and an operational status with a reason category. Resource shortage is never a reason category (section 4). A closed item no longer reads as a settled hypothesis.
4. **The accuracy standard has no recommendation.** My earlier "estimation-only at 0.10 and 0.075" fitted the pool and is withdrawn. Section 2.3 gives the routes by which a standard could be justified; the value judgement is the supervisors' and the human's.
5. **Structure of the programme (unchanged in substance, section 1):** the human's hypothesis holds with five amendments (F1 split; "staged" is three objects; F4 is three parts; F3-lite is upstream and per N20 a candidate own method; model/route and accuracy cut across all mechanisms).
6. **Done under the approvals:** the variance conflict is reconciled as a range (0.027 to 0.061; sizes depend on the standard and on a regime-specific, cluster-aware variance: see section 14; the earlier 185 to 350 tasks at 0.05 were stand-in iid figures); the register check for a long-result test bed found candidates, none piloted; the older hypotheses were read at the level of their falsifiers; the local-logging design was reviewed (`inputs/logging/`); supervisor questions and the D6 file are written. **Not yet done:** the simple rule with its threshold reconciliation (F3-lite) and the F2b/F2c term-resolved memo (it waits for G0b).
7. **Three honest tensions with the principles** are stated rather than hidden (section 8), and the lead's own earlier resource-fitted choices are listed and corrected (section 9).

---

## 1. Dependency structure (the human's hypothesis, tested; as in revision 2 with the changes marked)

### 1.1 The hypothesis (S0) against the record
| S0 claim | What the record shows | Verdict |
|---|---|---|
| F1 is the empirical foundation | Cost decomposition exists and is audited: definitions about 5.4% of the pooled bill (4.1 to 7.1) in 267 free-gateway accounts, oracle exposure ceiling 3.7% (2.6 to 5.1), tool-set mutation 1.2% (0.8 to 1.7); the analytic regime map agrees with the observed **share** within one point by length bin, in-sample and as a share, not a bill (bill under-predicted by 16 to 38%) [F, D6 round 3 report]; break-even 10 to 30 tools on GLM [F, P5]. The large-catalogue regime is partly observable (FreeInference: 48 accounts, 5.6% of requests at D of 26k or more, up to 120k; 229 of 240 tool sets belong to a single account each; D of 26k or more covers 48 accounts and 1,017 sessions (36 accounts with 3 or more sessions, 21 with 10 or more), and only D of 50k or more is dominated by one account; no deferral harness identified) [F, `D6-REVIEW-LARGE-CATALOGUE-2026-12-05.md`] | **Holds for the cost half.** Behaviour and accuracy are open for every mechanism beyond a one-shot subset |
| F2 is a candidate mechanism | Three objects. **F2a** V5-R's graph: tools array never changed within a session, matches appended [F, `04-design.md` section 3; HYP-0009]; the append operation was **not run end to end** (A1 uses meta-tools with results as text; PS and H declare predicted tools; A0's S holds the array constant; appending to the tools array rewrote 65% of the prompt on GLM-5.3) [F, `04-design.md` correction of 2026-11-10; `MAIN-STUDY-PROTOCOL.md`]. **F2b** swap or shrink: unbuilt; removal is not appendable and breaks even only after roughly 240 to 290 remaining requests under stated parameters, a route-dependent figure [R, R2]. **F2c** the supervisor's staged question cascade with re-adding (REQ-O14F-04 to 06; O14 L396-423); V5-R is its reduced form; HYP-0002 is its null; whether it survives the narrowed 21 October scope is open (register N-28) | **Holds, as three objects** |
| F4 is a candidate mechanism | **F4a seeds**: own-history recurrence real in sequential tests (+0.15 to +0.30), not under a frozen time split for built-in deferred tools (own minus global −0.06, −0.14 to +0.03); net bill effect "small, near zero, sign depends on the size of a tool definition"; adaptive seeding **not falsified** [F, SWE-chat feasibility assessment and `D6-SWECHAT-CHALLENGE-RESPONSE.md`]. **F4b tool-result handling**: tool results 21.1% of the Copilot bill, 39.8% of FreeInference prompt tokens [F, D6 R3-R2; R, R6]; P4 clearing x2.06 on short tasks. **F4c history, compaction, resumption**: history 47.6% of the Copilot bill, 41.8% of FreeInference prompt tokens; no experiment | **Holds as three parts**; F4b and F4c have the largest ceilings (which are ceilings, not savings) and the least evidence |
| F3 selects or combines | V5-R has a deployment-level rule (S2; `04-design.md`); HYP-0001 (static variables fully predict the choice, so no runtime quantity adds power), HYP-0013 and HYP-0014 are untested. The supervisors' latest word is pre-deployment: "before the query comes", "predict from the data set" (N20 L411-450), "for each of the query you need some sort of policy beforehand" (N20 L363) | **Holds.** F3-lite is the comparator and a candidate own method; F3-full needs L-predictability and mechanisms whose ranking reverses |

### 1.2 Five amendments [I]
A. **Split F1:** *F1c* (cost accounting) closed enough, with its population caveats; *F1b* (accuracy and behaviour of the offering) open and gating every mechanism. B. **Split F2 into F2a, F2b, F2c**; which object "the graph" is must be decided before anything is built (G0b). The synthesis and roadmap revision 1 had read it as F2b; the record describes a cascade. C. **Split F4 into seeds, tool-result handling, history and resumption**; seeds are stage 0 of F2; F4b and F4c act on a different term of the bill and interact with the cache (P4 multiplied calls and bills). D. **Split F3:** *F3-lite* (deployment-level threshold rule) is the comparator and, by N20, a candidate own method, but a threshold from the billing equation is existing practice (a vendor ships one; O14 L221 says that evaluating existing methods "doesn't work"); *F3-full* needs L-predictability and mechanism reversals. E. **Two cross-cutting dependencies:** *model and route* (H changed accuracy by −0.158 on MiniMax, +0.009 on GLM, +0.061 on DeepSeek; appending to the tools array behaves differently by route) and *accuracy preservation* as a gate on every mechanism before any end-to-end claim.

### 1.3 Structures considered
S0 (the human's), S1 (ceiling-gated ladder), S2 (two levers, one ledger), S3 (selection first), S4 (all in parallel). **Recommended [P]:** S2 at the top (definitions lever: F2, F4a, F3; results lever: F4b, F4c), S3 as the order inside the definitions lever, and, **replacing S1's ceiling entry test, term-resolved evidence requirements for every mechanism (2.2)**; E as cross-cutting. S4 is rejected: it is the pattern that produced the convergence problem.

```mermaid
flowchart TD
  G0a["G0a human-only: accuracy standard route, timeline, ledger, logging start"]
  G0b["G0b with supervisors: object, the graph, before the query, scope limits"]
  ER["Evidence requirements written first (section 2)"]
  F1c["F1c cost accounting (closed enough)"]
  PW["Variance reconciled: a range (done)"]
  F3l["F3-lite rule written in advance, threshold reconciled (next)"]
  L["D6 round 4: L-predictability, out-of-sample rule, recovery turns (approved)"]
  F2["F2a append untested end to end; F2b swap/shrink; F2c cascade: term-resolved evidence memo"]
  F4["F4a seeds, F4b tool results, F4c history: evidence and a test bed"]
  F3f["F3-full: only if L predictable AND mechanisms reverse"]
  M["Methods, designs, resources (section 3), then dossiers"]
  G1["G1 evidence requirements complete; designs compared"]
  G2["G2 each necessary experiment decided individually by the human"]
  W["Write-up"]
  G0a --> ER
  G0b --> ER
  F1c --> ER
  PW --> ER
  F3l --> ER
  L --> ER
  F2 --> ER
  F4 --> ER
  ER --> M
  M --> G1
  G1 --> G2
  G2 --> W
  F3l --> F3f
  L --> F3f
  F3f --> W
```

### 1.4 What follows
Prerequisites: G0a (the accuracy standard gates every precision requirement) and G0b (the object gates which evidence requirements apply). Independent: the definitions lever and the results lever; D6 round 4 and the lead's free items. Preliminary-feasibility only: F2b/F2c term-resolved memo, F4b/F4c test-bed check, F3-full's L-predictability. Cannot be finalised before earlier questions: the claim and its limits (G0b), the standard and populations (G0a, section 2.3), the form of F3, any end-to-end test, the contribution.

---

## 2. Evidence requirements: what would be required to answer the research question correctly (written before, and independent of, any feasibility consideration)

The thesis question (provisional; `requirements/THESIS_QUESTION.md` is pointers only): *when does a policy for exposing tools and handling memory and tool calls lower the average bill of an LLM agent at nearly the same accuracy, and can it be chosen from information available before execution.* The requirements below follow from that and from the supervisors' scope; they apply in full to whichever object G0b names and **not all apply to every path**; the column "applies to" says which.

### 2.1 Requirements
| ER | Research question and the evidence it requires | Applies to | What exists now (with its limits) | Decision it supports |
|---|---|---|---|---|
| ER1 | Where in the bill can each lever act, by regime (D, L, harness, provider, model)? **Required:** share and bill by component across regimes including the large-D corner and a deferral harness, validated out of sample as a share **and** as a bill | all | Typical regimes audited; large D from 48 accounts, each with an idiosyncratic tool set; no deferral harness; bill under-predicted 16 to 38%; in-sample | which regimes matter; where an experiment is informative |
| ER2 | **Net bill effect of each candidate mechanism, all terms inside:** request count, searches, retries and loops, reasoning and output tokens, cache effects, failed and capped tasks. **Required:** paired runs on tasks with a validated scorer (executable where suitable; section 15), contemporaneous baselines, per-term decomposition, per mechanism and model, with precision that resolves the smallest effect that would change a consequential decision (that threshold is itself part of G0a/G0b) | F2, F4, F3 | One-shot subsets and baselines on AppWorld, three models: net effects measured (log half-width about 0.19 at 57 tasks), mechanisms unresolved against A1; **no staged, swap, cascade, results or memory mechanism measured** | which mechanism pays; the sign, not just the size |
| ER3 | **Accuracy of each mechanism against its baseline at a justified standard** (2.3), including difficult cases (capped, refused, failed tasks), per model. **Required:** enough tasks and runs for the chosen estimand and standard; difficult cases inside | all | ±0.08 to 0.19 at 57 tasks; A0 +0.061 (+0.009 to +0.123) for a stand-in; H −0.158, +0.009, +0.061 across models | whether "nearly the same accuracy" can be stated and for which mechanism |
| ER4 | **Behavioural response to the offering** (requests, searches, retries, reasoning, loops, completion) as a function of menu size and structure, including the large-D regime. **Required:** designed variation (switchback or randomised), not only logs | F2, F3, F4 | Logs bound effects only above about 50% per tenfold change of D; AppWorld arms show request ratios against A1 of 0.56 to 1.14 (K0 0.56 to 0.93), of which same-design run-to-run noise alone is a median absolute log 0.08 (descriptive; arms differ in more than exposure) | whether the behavioural term helps or hurts and where |
| ER5 | **Selectability before execution:** (a) which of the following is justified for choosing before or during execution: the historical workload distribution of the deployment, start-of-session predictors of L and discoveries, conservative defaults, calibrated intervals, uncertainty-aware decisions (the thesis does not depend on L being predictable; section 15); (b) a rule fixed in advance evaluated out of sample against the default and the hindsight best; (c) mechanisms whose ranking **reverses** across regimes | F3 | Static variables known; L unpredicted; rule not written; reversals only for deferral against all tools (break-even, with the threshold conflict unresolved) | whether F3-full exists; whether F3-lite is the method |
| ER6 | **Memory and seeds for returning users:** bill and accuracy with real or realistically constructed multi-session workloads, including adaptive and habit-gated rules | F4a | Synthetic world; SWE-chat accounting near zero, adaptive not falsified; P1 about one search; n = 1 logging begins | whether memory-informed offering is in the tested policy's claim (REQ-J22-01) |
| ER7 | **Tool-result storage, recovery, compaction and resumption** on long-result tasks with executable scoring | F4b, F4c | P4 on short tasks only; candidate beds in the register (MCPMark local services, a stratified SWE-bench Verified subset, constructed large-output tasks), none piloted; AppWorld's tool-result sizes unmeasured | whether the largest ceiling is a saving |
| ER8 | **Generality:** other model families and harnesses, another benchmark, real users, a large catalogue | by G0b | one benchmark, three models (open-weight), logs for others | the limits of the claim |
| ER9 | **Measurement validity:** contemporaneous baselines, repeat variation measured, price conventions, route pinned | all | drift observed in December (about 120 retries against 1); repeat variation of the same design median 16% in the pooled bill | whether any difference can be believed |

### 2.2 Does a ceiling bound the effects that matter? (the human's question; result)
The bill is a sum over requests of priced token components. Changing the offering changes it through (T1) the definitions' tokens in each request, (T2) cache breaks, and, because behaviour responds, (T3) the number of requests, (T4) output and reasoning tokens, (T5) completion: failures and capped tasks still cost, and a lower success rate raises the bill per solved task. A ceiling from the definitions' share bounds **T1 and part of T2 on a fixed trajectory**. On the stored AppWorld vectors [F, `scripts/ceiling/decompose.py`; lead's script, not independently reviewed; cells overlap in tasks]:
- request ratio against A1 differs from 1 by more than 3.7% in 16 of 18 cells (more than 10% in 10), median absolute log 0.133; **but the same design run twice differs by more than 3.7% in 12 of 14 pairs (median absolute log 0.078)**, so run noise gives most of this count and the real between-arm excess is about twice the noise (review R7 F2; the count is illustrative, and 3.7% is a logged-regime figure from FreeInference, not an AppWorld ceiling; the arms also differ in kind);
- the same design run twice moves the pooled bill by a median absolute log of 0.158 (0.026 to 0.441) with nothing changed;
- capped (runaway) tasks carry up to 58% of an arm's bill (PS on D5, where A1's share is 50%, so no difference there; D4: PS 48% against 8% for A1);
- bill per success differs from the bill ratio by up to about 33% (MiniMax KS-60: A 1.05, 1.40 per success, accuracy −0.22).

**Conclusion [I]:** a ceiling is **not** a closure criterion for a mechanism. It only says that the direct-token term cannot carry it, which tells an experiment what to measure. **Term-resolved closure criteria replace it:** an investigation of a mechanism is closed scientifically only by (i) a measured net effect on A (failures inside) and on accuracy with their intervals, compared with the smallest effect that would change a consequential decision, or (ii) bounds on **each** term T1 to T5 from experiments or from data that carry behaviour. D6 reached the same limit for repricing (H-C). **Limits:** arms differ in more than exposure; the per-request ratio mixes definitions and history; the first-request size is not in the vectors; the behavioural term of a changing-subset policy is unmeasured [U].

### 2.3 The accuracy standard: routes to a justification (no choice is made)
"Nearly the same accuracy" is a value judgement with a measurement part. **Routes [I]:** (J1) *Economic:* a loss d at baseline success s is offset by a bill ratio A when s − d ≥ A·s (cost per solved task), i.e. d ≤ s(1 − A); this ties the standard to the saving, so it is a joint reading to report, not a margin to pre-declare (deriving it after seeing A is circular). (J2) *Measurement floor:* the baseline's own run-to-run discordance (about 0.14 pass to pass for an identical design [F, vectors README]); differences below it cannot be distinguished, which is a statement about detectability, not a justification. (J3) *Stakeholder:* the loss in tasks solved that a deployer or user tolerates, in a stated unit; only the supervisors and the human can give it (supervisor question S5). The estimand (risk difference, ratio, partial credit, pass@k), the inference type (estimation, non-inferiority) and the reporting of cost per solved task are methodological and the lead resolves them (Part B of `inputs/supervisors/SUPERVISOR-SCOPE-QUESTIONS-2026-12-06.md`). **Sizes follow from the standard, not the other way round, and from a regime-specific variance (section 14 errata):** on the DeepSeek stand-in alone, iid, margin 0.05 needed 185 to 350 tasks, 0.075 82 to 156, 0.10 47 to 88 [F, `scripts/power/reconcile_vw.py`]; cluster-aware in that cell 224/181/167 at 0.05 (k = 1/2/3), 56/46/42 at 0.10; pooled over regimes 733/487/405 at 0.05 and 184/122/102 at 0.10 [F, `scripts/power/design_variance.py`], against at most 147 tasks in the pool; the planning variance is known to a factor of about 3 to 4 and is measured inside the experiment; a bill half-width of 0.05 in the log needs about 871 tasks for A [R, R4].

### 2.4 Metric names (approved by the human; replaces the bare "B")
**A** = the pooled bill ratio (total bill of the arm over total bill of the baseline on the same tasks, failures, capped tasks, refused tasks and retries inside; per user turn it is total bill over total user turns). **B(ii) typical-task bill ratio** = the geometric mean of per-task bill ratios (companions: mean and median of per-task ratios, named as such). **B(i) session-mean bill per user turn** = the mean over sessions of bill per user turn (a turn is a user turn, never a request). **B(iii) session-mean definitions share** = the mean over sessions of the definitions' share of the bill; its bill-weighted counterpart is the **pooled definitions share**. Also reported: **bill per solved task** and the term decomposition of 2.2. The register entry is REQ-U1206-07; earlier documents keep their text and are not rewritten.

### 2.5 What follows about the number of experiments (an output)
The requirements above imply, per object, evidence-bearing runs of these kinds (not authorised, not counted, and combinable only where equivalence is argued): (α) contemporaneous multi-arm paired comparisons on tasks with a validated scorer (ER2, ER3, ER9; arms in the same run give equivalent evidence for all arms at once and are the efficient form); (β) a population large enough for the justified accuracy standard (ER3); (γ) designed variation of catalogue size and menu structure including large D (ER4, ER5c, ER1); (δ) a results-lever study on a long-result test bed (ER7); (ε) a returning-user study (ER6); (ζ) replications across models, harnesses or benchmarks (ER8). Path P-A needs (α), possibly (β) and (γ); P-B needs a built arm inside (α), (β), (γ); P-C needs (δ); a combination needs the union. **No cap applies** (REQ-U1206-05): the list of experiments is fixed only after G0b, in section 6.

---

## 3. Feasibility, assessed separately (facts; nothing here edits section 2)
**Infrastructure and resources [F/R]:** the only route open without money is DeepSeek-V4.1-Flash on the university API (open-weight models only; the proxy refuses `allowed_tools`); 21,669 requests remain after A0, observed throughput about 151 per hour (about 144 hours for the remainder) [R, R3 from A0's ledger]; the OpenRouter route for MiniMax and GLM is closed (the pinned provider left); **no money is authorised**; a candidate long-result test bed needs local services or Docker (register 17); AppWorld dev has 57 tasks, the pool is at most 147 (train plus dev), test_normal was used once; the calendar is [U] (the 18 February date and 22-week limit are the student's statements and their meaning is not recorded).

**Dossier skeletons for the experiments the requirements make likely to be expensive** (each is filled and brought to the human **after** G0b names the object; none is a recommendation to run):
| Experiment | Evidence required | Designs compared | Resources (basis) | Expected value (which decisions change) | Consequence of not conducting it |
|---|---|---|---|---|---|
| (α) contemporaneous multi-arm paired study of the mechanism(s) in the claim against A1 (and K0 where the cached price matters) | ER2, ER3, ER9 at the justified standard, term-resolved | (1) the 57 dev tasks, two passes, interleaved (about 3,050 to 3,700 requests for two arms [R, R3]; more per added arm); (2) larger pool with k = 1; (3) replay or repricing of stored trajectories: **not equivalent** for behavioural terms (2.2); arms interleaved on one route can warm or evict each other's cache, so the protocol must record cache state per request, randomise arm order and isolate arms where possible (section 14 item 3) | requests as listed; implementation of any built arm unknown [U]; money none | whether a mechanism pays net and at what accuracy; whether 0.10 is resolvable depends on the arm's own variance (about 42 to 56 tasks in the DeepSeek stand-in cell, 102 to 184 pooled over regimes; the pool is at most 147) | the claim stays at "unresolved to ±0.19 (log) in the bill and ±0.08 to 0.19 in accuracy"; any drift-sensitive difference stays unbelievable |
| (β) a population for the justified accuracy standard | ER3 at the standard of 2.3 | (1) test_normal added (aggregate-only success today; opening is the human's decision); (2) a constructed family (per-pair variance unknown); (3) another benchmark (100 to 200 tasks each, live services); (4) k > 1 runs on the pool (at 0.05 the floor is 157 tasks at k = infinity in the stand-in iid figure, and 405 or more pooled cluster-aware at k = 3) | requests per task as in [R, R3] times the task count of section 14 (the earlier 7,900 to 18,100 requests were for 187 to 240 tasks, an iid stand-in figure) | whether "nearly the same" can be asserted to 0.05 or only to 0.10 | the accuracy claim is limited to the resolvable margin, stated as a deliberate limit with the human's decision |
| (δ) a results-lever study on long-result tasks | ER7 | (1) MCPMark local services; (2) a stratified SWE-bench Verified subset with the scaffold's result cap fixed and reported; (3) constructed large-output tasks as a mechanism control | not estimated [U]; Docker and local services | whether the largest ceiling (tool results 21%, history 48% of a real bill) is a saving | F4b and F4c stay an identified gap with their ceilings stated, not a result |

---

## 4. The programme ledger (every investigation; two statuses)

**Scientific status** = what is and is not established about the question (hypotheses keep their registered status; none is changed). **Operational status** = what happens to the work, with a **reason category**: *answered*, *no consequential decision depends on it (named)*, *equivalent evidence elsewhere (argued)*, *blocked by a named decision*, *execution route lost (the requirement persists)*. Owners: L lead, D6, H human, S supervisors. Ids W-01 to W-34 as in revision 2 (W-02 is merged into W-18).

### 4.1 Operationally closed
| Id | Investigation | Scientific status | Operational status and reason | Reopens if |
|---|---|---|---|---|
| W-01 | Cost-side observational programme (D6 rounds 1 to 3d) | Established within the population (free gateway, mostly open-weight, proxy prices): shares, ceilings, mutation; regime map in-sample as a share; large D from 48 accounts, each with an idiosyncratic tool set. **Not established:** the bill, any deferral harness, any behavioural or accuracy effect (logs carry no outcomes) | closed; **answered** (what logs can answer); behaviour and accuracy move to ER2 to ER4 | an identified deferral harness (several accounts at large D already exist, 48), or a flaw in the 5% share |
| W-03 | University API reading (P0) | HYP-0020: the falsifier did not occur on six models; a discount is unobservable | closed; **answered** | provider documentation of cached prices |
| W-04 | Probes R1 to R3 (all 469 against subset) | All tools cost 2.2 to 2.6 times the subset on MiniMax, about 1.5 on GLM; accuracy difference not visible in four runs (small differences not excluded) | closed; **answered** for the cost ratio only | a design that resolves accuracy differences, or any claim that relies on all-tools accuracy |
| W-05 | P3 uninstructed search and stop rule | Models search unprompted; stop rule cut wasted requests 32 to 48% (in-sample); the tools-array form of the stop is untested (V5-R17) | closed; **answered**, with the V5-R17 form carried by ER2 | V5-R17 items a to c authorised |
| W-06 | P2 and P2b fixed-prefix offering | No difference detected for most arms; gpt-5-mini +0.117 (+0.033 to +0.217); **HYP-0018 stays `proposed` (INT-T-044)** | closed; **answered** for what was run; small effects not excluded | a design that resolves small effects |
| W-07 | P1 role memory | About one search saved; bill estimates −16%, −5%, +16%, intervals include 0 [R, R6]; falsifier not decided for role memory | closed; **answered** (not decided); the memory claim is ER6 | real returning-user data |
| W-08 | P4 clearing old tool results | x2.06 on short tasks (x2.66 where it fired); accuracy difference not detected; long results untested | closed for short tasks; **answered**; long results are ER7 | a long-result test bed |
| W-09 | AppWorld comparative studies (main, DeepSeek, group B complete-case, D4, D5, K0 on GLM) | Designs 0.16 to 0.41 of all tools in reference units; PS, CA and the stand-in against A1 **unresolved**; K0 comparison depends on the cached price | **parked with a trigger, not closed on equivalence**: the stored baselines gave no precision (R3), so the comparisons are not equivalent to a contemporaneous run; the evidence is carried by ER2 and **blocked by G0b** | a built staged arm or a changed standard |
| W-10 | A0 (stand-in H on DeepSeek) | Bill 0.82 (0.69 to 1.01), 0.93 if the refused attempt counts; accuracy +0.061 (+0.009 to +0.123): no loss shown, not "maintained"; exploratory | closed; **answered**; replicated only by ER2 | W-24 authorised |
| W-11 | Requirements trace, power, estimands, synthesis | Analysis complete; reports R1 to R6 filed; power conflict reconciled as a range | closed; **answered** | none |
| W-12 | SWE-chat | Not a policy-evaluation environment as it stands; direction B survives as a conditional design (the lead's own response withdrew the blanket rejection); seeding accounting near zero, sign depends on definition size; adaptive seeding not falsified | closed for acquisition and suitability; **answered**; B and D conditional (W-29) | adaptive-rule accounting is extended |
| W-13 | ReAct re-send assessment | Prefix re-read was 66% of the all-tools bills; the call-count lever never analysed | assessment finished, the question stays open: **blocked by a named decision** (scope question S8) | the scope answer |
| W-14 | Executor investigation | Closed by the human | closed by the human's decision | the human or supervisor |
| W-15 | Literature, landscape and benchmark searches | Landscape established; prior art for joint pre-execution selection **not found** at snippet level in 6 searches (not "does not exist") | closed; **answered** for the landscape; novelty claim uncertain | a named gap |

### 4.2 One specific remaining step
| Id | Step | Scientific status now | Owner | Status of the step |
|---|---|---|---|---|
| W-16 | Reconcile the stand-in's run-to-run variance | **Reconciled as a range**, 0.027 to 0.061 (readings differ by 0.035, at the edge of the sampling error; PS and CA agree) | L | **done** (`CEILING-CLOSURE-AND-VARIANCE-NOTES`) |
| W-17 | D6 round 4: Q1 L-predictability, Q2 out-of-sample test of a rule, Q3 recovery turns, Q4 value of further observation, plus the requests R-A to R-C of `D6-ROUND4-APPROVAL-AND-STANDING-PRINCIPLES-2026-12-06.md` | answered for observation (section 16; D6 branch merged locally 2026-12-06, INT-T-120); the open questions moved to controlled experiments (`21-controlled-experiments-conditional-designs.md`) | D6 | **operationally closed: answered** (D6 Q4: no further observation changes a named decision) |
| W-18 | F3-lite incl. W-02 (break-even economics): the rule in writing; the 10 to 30 tools (P5, GLM, client deferral) against about 63 to 74 tools (pilot extension, oracle-complete catalogues, interpolation with 2 to 5 clusters) difference reconciled on one comparator **from existing data if it allows**; the evaluation plan; HYP-0013 and HYP-0014 | open; the two measurements use different comparators and parameters | L; a design-challenger review only if the human authorises one | **not started** (next); if existing data cannot settle it, document 19 Option B (about 7,200 requests) is the existing design and goes to the human as a dossier |
| W-19 | **Term-resolved evidence memo for F2a, F2b and F2c** (replaces the ceiling memo): for each term T1 to T5, what bounds it, from what, and what is unbounded; the effective D per AppWorld arm measured from first requests | open | L | waits for G0b (dependency stated by the human) |

### 4.3 Blocked by a named decision or by evidence still to be obtained
| Id | Investigation | Scientific status | Blocked by (reason category) | Evidence requirement it carries |
|---|---|---|---|---|
| W-20 | End-to-end test of a built mechanism (Option C probe about 1,000 requests, contemporaneous paired study) | not tested | G0b object; W-19 | ER2, ER3, ER4, ER9 |
| W-21 | F4b and F4c: storage, recovery, compaction, resumption | not tested; ceilings only | G0b (requirement or illustration); a test bed to be chosen from the register's candidates and piloted | ER7 |
| W-22 | Seeds with real returning users (HYP-0016, HYP-0017) | not decided; parking is a choice against REQ-J22-01 | G0b; real data (the human's logging accumulates n = 1) | ER6 |
| W-23 | A population for a tighter accuracy standard | n/a until a standard exists | G0a standard | ER3 (β) |
| W-24 | A0b contemporaneous re-run of the stand-in and A1 (at most about 3,700 requests) | n/a | G0b: whether the stand-in is an object of the claim | ER2, ER9 |
| W-25 | Option C cache mutation probe | n/a | W-20 | ER2 (T2) |
| W-26 | Supervisor answers Q-J31, Q-J32 and the scope questions S1 to S10 | open | the human sends them | G0b |
| W-33 | Document 19 Option A (full paired study at a chosen margin) | n/a | G0a, G0b | ER2, ER3 |
| W-34 | Document 19 Option B (catalogue dose-response) and the large-D corner generally | the dose-response is partly measured (group B complete-case, KS-120 above A1); the large-D corner is not run | W-18; G0b | ER4, ER5c, ER1 |

### 4.4 Parked, superseded or eliminated, each with its reason category
| Id | Item | Scientific status | Operational status and reason |
|---|---|---|---|
| W-27 | Group B addendum (33 missing KS-120 tasks) | cost against catalogue size at 60 and 120 partly measured | **execution route lost** (the pinned provider left); **the requirement persists and is carried by W-34**; the 33 tasks themselves are superseded, not the question |
| W-28 | Behavioural-channel experiment by designed variation of D (D6's LD proposal) | unresolved: logs bound only above about 50% per tenfold D | **blocked by G0b**; it is evidence requirement ER4 and a dossier item, **not parked for cost** |
| W-29 | SWE-chat direction B (conditional design), D (staged option), the D-F reconstruction pilot | open (the human: abandonment is not implied) | **blocked by a named decision** (adaptive-rule accounting; G0b) |
| W-30 | Large-catalogue MCP environments (D-E: keep benchmark selection open), thinking-level test, cold-start write term, allow-list-only arm, Executor baseline, `17` section 9, workbook items, Q-U15, Q-U25, Q-U27 | open | **blocked by G0b**; the large-D corner cannot be closed by arithmetic (2.2) |
| W-31 | Null-semantics outward question; further FreeInference or Copilot reanalysis for its own sake | answered as far as the data allow | **no consequential decision depends on it** (named: the claim that definitions are about 5% of the bill, which holds across conventions, 4.8 to 5.4%; a change of that claim reopens it); null semantics: one outward question to the dataset authors stays optional |
| W-32 | The lead's old to-do list | n/a | superseded here for research items |

**Dated decision, not a ledger item:** the human's local logging (D-C) is approved and cannot be backfilled; its start date is the human's (H5). Notes: `inputs/logging/LOGGING-DESIGN-REVIEW-AND-INSTALL-NOTES-2026-12-06.md`.

### 4.5 The older hypotheses (HYP-0001 to HYP-0014): falsifiers read; none has a result block; no status changed
| Hypothesis | Its falsifier requires | Where it sits |
|---|---|---|
| 0001 regime gate | static variables **fully** predict the choice, with no runtime quantity adding power | F3-lite against F3-full; ER5; W-17 Q1 |
| 0002 cascade not dominated | a specified cascade dominates the best single-stage comparator under one scorer with a pre-registered rule | F2c; ER2; blocked by G0b |
| 0003 unused price of an append-only recovery path small | a pre-registered margin set by the human | F2a; search overhead measured in P3 and P5, append not run end to end |
| 0004, 0010 models search when a needed tool is absent | forced-absence strata, per model and interface condition | tested by P3; successor HYP-0019 |
| 0005, 0008 fewer tools does not imply lower cost; the hit-rate differential decides | an inversion exists in some tested regime | consistent with W-01, W-04, W-09 (inversions measured for deferral against all tools) |
| 0006, 0012 system-side trigger; prevalence break-even | two separately tested differences each against a human-set margin | left out of V5-R's default (V5-R07); blocked by G0b |
| 0007 a stable surface keeps its cache hit rate | multi-request replay with one tools array | consistent with W-03 and W-06 |
| 0009 add-only exposure adequate | some surface-change arm lowers cumulative cost at non-inferior success | F2a against F2b; ER2; **route-dependent** |
| 0011 recovery pays above some prevalence | population-level net effect with a fixed reference partition | blocked by G0b |
| 0013 a rule-derived core is not dominated | a complete comparator dominates it in every claimed regime | F3-lite; W-18; ER5 |
| 0014 usage concentrates and transfers to held-out tasks | held-out coverage no better than a size-matched random subset | W-18; W-17 Q2 (D6 recurrence is by person, not task) |

Most of these falsifiers require a pre-registered, human-set margin: they cannot be read until the accuracy standard exists (section 2.3).

---

### 4.6 Added 31 December 2026: the investigations since 28 December
| Id | Investigation | What is established | Status and reason | Reopens if |
|---|---|---|---|---|
| WS21 | Final test, version 5, 276 untouched tasks | cheaper than search on demand (-29, -44, -37%), more solved, all three models | closed; answered | - (tasks used up) |
| WS25 | Second test, six agents, 168 other tasks | the same again; code-only equals v5 + programs on two models | closed; answered | - (tasks used up) |
| WS27 | Strong search | the saving is not owed to a weak search | closed; answered | - |
| WS28 | The released Executor | dearer than v5 + programs on all three models | closed; answered | a new release |
| WS30 | Real prices | holds against search and Executor at all 91 offers, not against code-only | closed; answered | the headline price list changes |
| WS31, WS33, WS34 | Version 6 and ODFuse | version 6 clearly cheaper than v5 + programs on test tasks, solved tasks close; ODFuse better on GLM in solved tasks, not in the bill | closed; answered | the human keeps v5 + programs |
| WS32 | Early choice on, off, switched | keeps tasks solved, does not lower the bill | closed; answered | - |
| - | Another benchmark; repeats on another day; an outside audit | not done | open; no authorization, largest gaps of the thesis | the human or the supervisors ask for it |

## 5. Active now
| | AC-1 Decisions | AC-2 D6 round 4 (approved) | AC-3 Lead's free items (approved; dependencies as stated) |
|---|---|---|---|
| Owner | G0a: the human alone; G0b: the human with the supervisors (questions prepared in `inputs/supervisors/SUPERVISOR-SCOPE-QUESTIONS-2026-12-06.md`) | D6; the human passes `D6-ROUND4-APPROVAL-AND-STANDING-PRINCIPLES-2026-12-06.md` | The lead |
| Depends on | nothing for G0a; supervisors for G0b | nothing; window ends 2026-12-19 | (i) none; (ii) none; (iii) none; (iv) G0b; (v) none |
| Objective | the accuracy-standard route, timeline, ledger, logging start; then object, "the graph", "before the query", limits | L-predictability; out-of-sample rule test; recovery turns; ranked value of further observation; R-A to R-C | (i) variance; (ii) F3-lite and threshold; (iii) older hypotheses; (iv) term-resolved evidence memo for F2b/F2c; (v) test-bed check |
| Closure criteria | decisions recorded from the human's words | report, or a note that no further work changes a named decision, with reason category | (i) range reported; (ii) a rule document and plan; (iii) mapping; (iv) memo by term; (v) candidates named |
| Decision supported | the path; which blocked items are released | whether F3-full exists; out-of-sample transfer; an observational anchor for F4 | feasible precision per standard; the rule; whether a mechanism needs ER2 to ER4; whether ER7 has a bed |
| Status | **open** | **waiting for the human to pass it on** | (i) **done**; (iii) **done** at the level of falsifiers (bodies not re-read in full); (v) **done**: candidates in `17-benchmark-register.md` (MCPMark local services, a stratified SWE-bench Verified subset, constructed large-output tasks), none piloted, AppWorld result sizes unmeasured, no executable long-result test bed confirmed [U]; (ii) **not started**; (iv) **waits for G0b** |

---

## 6. Decision gates (the number of experiments is decided here, one by one)
| Gate | Needs | Decided by | Becomes possible |
|---|---|---|---|
| **G0a** | H1 to H5 of section 11 | the human alone | evidence requirements get their precision targets; D6 receives the file |
| **G0b** | S1 to S10 (scope questions); H6 to H8 | the human with the supervisors | an object, and with it the list of applicable evidence requirements |
| **G1 Evidence requirements and designs** | section 2 completed for the object; designs compared for each requirement (including cheaper designs, with equivalence argued or refuted); feasibility facts (section 3) | the lead proposes; the human reviews | a list of **necessary** experiments, derived, not capped |
| **G2 Each necessary experiment** | for each: a dossier (question; evidence required; designs; resources; expected value; consequences of not conducting it; recommendation); a protocol with predictions, grid, route, budget and code hash; the human's explicit authorization | the human, individually | each experiment may start; an expensive necessary experiment is never dropped by the lead |
| **G3 Close and write** | every requirement met or its limit recorded as a deliberate, labelled limit with the human's decision; the pre-declared reading applied | the human with the supervisors | writing; the calendar [U] enters here, as a decision about limits, not as an edit of section 2 |

---

## 7. Paths (no choice is made; the same columns)
| | **P-A Decomposition and a pre-declared rule** | **P-B A staged policy** (F2a append-only, F2b swap or shrink, F2c cascade; section 15) | **P-C The results lever** (F4b, F4c) |
|---|---|---|---|
| Object | measured decomposition, a rule fixed in advance, V5-R's components, honest estimates; by D-G the final form is left to the research (a calculator or regime map is one possible outcome) | the supervisor's graph read as a cascade, or a swap policy | storing tool results, selective recovery, resumption |
| Evidence requirements that apply | ER1, ER2, ER3, ER5, ER9; ER4 and ER8 as stated | ER1 to ER5, ER9 (a built arm; behavioural response; term-resolved) | ER1, ER2, ER3, ER7, ER9 |
| Experiments implied (not counted) | (α), possibly (β), (γ) | built arm in (α), (β), (γ) | (δ) |
| Main obstacle | own-method claim modest (existing practice); no accuracy claim beyond the AppWorld estimates | best case narrow in the typical regime; accuracy effect model-dependent; the effective D per arm unmeasured; the bill resolves only effects above about 15 to 20% at the current pool (a feasibility fact, not a limit on the question) | no test bed piloted; scope undecided; P4 cost x2.06; history interacts with the cache |
| What failure gives | a bounded decomposition and the regime where each mechanism wins | a negative result in the regimes tested | an identified gap |
| Supervisors' words | O14 L250-252 ("what works and what doesn't ... the novelty"); L382 (negative result is a thesis); N20 L411-450 | O14 L423 ("that's the graph ... your novelty"); L405 and L458 ("don't implement anything") | REQ-O21-01 (memory and tool calls); validate with a plain text file first |

**The lead's reading [I]:** the evidence is strongest for the cost decomposition and says almost nothing about accuracy for any mechanism; the supervisors' latest word fits P-A, the earlier "your novelty" fits P-B and requires the cascade to be defined first, and P-C carries the largest ceilings with no tested bed. **P-A has the fewest unresolved dependencies, which does not make it the path the evidence selects; it is also the cheapest, which is a reason to doubt a preference for it, not to adopt it.** The principle (REQ-U1206-03) forbids choosing a contribution because it is cheaper.

---

## 8. Where the lead qualifies the principles (stated as asked; the human decides)
1. **Necessary is not the same as obtainable.** Some necessary evidence may be unobtainable in the thesis (real users at scale; a 26,000-token catalogue benchmark that is not in hand; the whole population). The principle forbids *silent* narrowing; it cannot make the evidence exist. The remedy is a **deliberate, labelled limit with the human's decision** (and the supervisors' view), recorded as such. The roadmap carries a column "what exists now" for this reason.
2. **Time is listed among the resources not to save, but the thesis has a deadline** whose meaning is not recorded [U]. A programme derived from necessity may exceed it. Then what the thesis claims, not what the lead runs, is a decision for the human and supervisors; the lead's task is to bring the dossiers early and to keep the limits explicit.
3. **"Consequential decision" must not be circular.** It is defined in `ops/RESEARCH-PRINCIPLES.md` rule 6 (changes the claim, the recommended policy, a stated limit or the choice among mechanisms) so that it cannot be stretched to justify closing on cost.
4. **Equivalence of cheaper designs is argued case by case.** The ceiling test shows that replay or repricing is *not* equivalent to a live run for behavioural terms; a contemporaneous multi-arm run *is* equivalent to separate runs for the same evidence and is cheaper.
5. **Convergence and "never terminate" are reconciled by fixing the evidence requirements per version of the claim**: items outside the current claim are *interesting, not necessary* and are closed with the reason "no consequential decision depends on it (named)", never with a resource reason; a change of claim reopens the table.
6. **The accuracy standard is a value judgement** (2.3); "scientifically justified" cannot mean derived from data alone.
7. **Estimation-only reporting (INT-T-022) is compatible with the principle**: it is not a weakening of the standard; the evidence requirement of precision is set by the standard, and the reading of "nearly the same" needs one.

## 9. Self-audit: where the lead made resource-fitted choices (corrected)
(1) Revision 2's recommendation of estimation-only intervals at 0.10 and 0.075 fitted the pool: **withdrawn**, no recommendation. (2) "At most one experiment at G2": **withdrawn**. (3) Ceiling-based closure "for the typical regime": **withdrawn** (2.2). (4) Group B addendum eliminated: **recast** (execution route lost; requirement carried by W-34). (5) The behavioural-channel experiment "parked: paid, large-D regime": **recast** as ER4, blocked by G0b. (6) Seeds with real users parked for lack of data: **recast** as blocked by a decision, with the human's logging as the beginning of data. (7) A0's design (stored baselines plus a 10-task control) was chosen for economy: its limits were reported, and the principle supports reporting them; **contemporaneous baselines are the design for later comparisons** (M5). (8) Document 19 flagged rows as "over quota": informational; the pool as the *target* of a claim remains a change of the target that must be declared.

## 10. Reconsideration of closed work (the reopening rule)
The variance conflict (done: a range); the wording of "the staged policy" (corrected); the SWE-chat "rejection" (withdrawn by the lead's own response); the ceiling criterion (withdrawn, new evidence 2.2); A0's JSON field counting 429 rows (a caveat). No completed study is re-run.

## 11. Decisions for the human
**G0a, the human alone**
1. **H1 The accuracy standard: how to justify it** (routes J1 to J3; the value judgement needs the supervisors, S5). *No recommendation of a number.*
2. **H2 The timeline:** what 18 February and the 22-week limit mean; computable facts: about 10.5 weeks to 18 February; the quota is about 144 hours of requests.
3. **H3 The ledger:** provisionally accepted (INT-T-116); name any item to change; no hypothesis status is changed; HYP-0018 stays `proposed`.
4. **H4 Pass `D6-ROUND4-APPROVAL-AND-STANDING-PRINCIPLES-2026-12-06.md` to D6** (round 4 is approved).
5. **H5 Local logging:** the start date and directories (it cannot be backfilled), the optional outcome label, the two privacy tightenings (D6 owns the code).

**G0b, with the supervisors**
6. **H6** The supervisors' answers to S1 to S10 (`inputs/supervisors/SUPERVISOR-SCOPE-QUESTIONS-2026-12-06.md`): you send them; the lead does not contact the supervisors.
7. **H7** If they do not answer: a date after which the lead proceeds under a stated default, or no default.
8. **H8** The call-count lever and a native code-agent baseline (S8): no default.

**Asked of you because of the limits on launches**
9. **H9 Independent review.** All six launches of amendment 3 are used. Revision 3 has had no independent challenge; do you authorise further fresh-context reviewers (for revision 3 and for the dossiers)?
10. **H10 Pushes.** `v5-roadmap` has been merged into `v5-audit` locally after a consistency check; nothing is pushed.

## 12. Limits and unknowns
[U] The supervisors' answers; the calendar; D6's answers to Q1 to Q4 and R-A to R-C; whether append works as V5-R specifies on any route; the behavioural term of a built policy; the first-request size per arm. The ceiling analysis is the lead's own script on overlapping cells. The older hypotheses were read at the level of their falsifiers. Revision 3 is not independently challenged.

## 13. Changes against revision 2
Restructured around evidence requirements (section 2) with feasibility separate (section 3); the cap on experiments withdrawn; ceiling closure withdrawn and replaced by term-resolved criteria, with the test (2.2); two-status ledger; the accuracy-standard recommendation withdrawn, routes added (2.3); metric names (2.4); variance conflict reconciled (range); register check done (candidates); older hypotheses mapped by falsifier; dossier skeletons; self-audit; qualifications of the principles; D6 and supervisor files added; decisions renumbered.

## 14. Errata after the independent methodological review R7 (2026-12-06; INT-T-117; one round, no further revision cycle)
The review is filed verbatim in `inputs/synthesis/R7-METHODOLOGICAL-REVIEW-OF-ROADMAP-REV3-REPORT-2026-12-06.md`. The lead re-checked its findings against the sources and scripts (F2 recounted: 12 of 14 same-design pairs exceed 3.7%, median absolute log 0.078; F5 confirmed in the script; F6 confirmed in the large-catalogue review; the D5 discrepancy of F12 resolved: `D5-RESULTS.md` quotes pass 1 (PS/A1 1.17, CA/A1 1.21), the decomposition pools both passes (1.08 and 1.12), pass 2 alone gives 1.00 and 1.03, so the same design differs by 17 percent between passes). Corrections made in place above (F2, F4 sizes, F6 wording, F8 ledger labels, F12 citations) and here:
1. **Accuracy standard (F1).** The net-cost form of `ACCURACY-STANDARD-JUSTIFICATION` is **one candidate standard, not settled methodology.** The constraint form stays co-equal: a non-inferiority margin in tasks solved set by the stakeholder (the human's words are "a bill minimised with accuracy nearly the same"). The two forms answer different questions: the constraint form says how much accuracy loss is acceptable whatever the saving; the net-cost form says which losses a given saving can pay for, and can tolerate a loss as large as 0.17 under the retry valuation. φ is a margin with a different knob, and it is denominated in the baseline's bill, so the same real cost of a failure is a different φ on each model and price convention; φ must be stated in absolute failure-cost units next to b_ref per model. The choice of form is **a decision for the human and the supervisors (Part A of the supervisor questions)**, and S5 now offers both. Intervals from 13 to 19 scenario clusters (the φ-window, φ\*, group B brackets) are quoted with the known undercoverage (A0's simulated coverage 0.81 to 0.92) and φ\* is a point estimate only (F10). The table's wording is "point estimates favour the policy at every φ shown; some intervals touch zero" (F11).
2. **Variance (F3).** Planning variance is known only to a factor of about 3 to 4 (A0-cell Vp_c 0.081, interval 0.000 to 0.214; Vw_c 0.048, interval 0.000 to 0.148; one cell has a negative covariance). The distinction between reading (a) and (b) **does** matter in the A0 cell (224 against about 350 tasks at 0.05, k = 1). The explanation that DeepSeek's variance is lowest "because its baseline accuracy is high" is withdrawn: DeepSeek A1 is 0.82 to 0.86, below MiniMax A1 (0.88 to 0.89); what is near ceiling there are the X arms [I]. The internal pilot of the design needs a minimum number of scenario clusters (not fewer than the 19 of the stand-in's own pool, since undercoverage rises as clusters fall) or a plan on an upper bound of the regime range; the adaptive step needs its own treatment in a non-inferiority test (pre-registered re-estimation rule with the final test accounting for it).
3. **Contemporaneous multi-arm runs and the cache term (F7).** The statement that arms in one run "give equivalent evidence" is **an argument still to be made for T2**: interleaved arms with identical prefixes can warm or evict each other's prefix cache. Dossier (α) now requires that the protocol record the cache state per request, randomise arm order and, where possible, isolate arms; equivalence for T2 is argued from that before it is relied on.
4. **Part B items that are scope judgements (F9).** The threshold in M3 (the smallest effect that would change a consequential decision) belongs to G0a/G0b with ER2, not to the lead alone; M5's "margins of 0.075 or tighter" is dropped: contemporaneous baselines are the design for any later comparison. The restriction of ER2 and ER3 to **executable-scored tasks** is a population restriction that excludes open-ended agent work from every accuracy claim; it is added to supervisor question S6. Headline A is dominated by runaway tasks (on D5 the 50-step-capped tasks carry 51% of A1's bill and 59% of PS's, and CA/A1 is 1.21 with them and 2.21 without); this is stated beside M1.
5. **F3-lite (F5):** see the correction paragraph in `F3-LITE-RULE-AND-THRESHOLD-RECONCILIATION-2026-12-06.md`; the claim is "not a contradiction; dominated by D, core size, cache behaviour and T; D-01 spans 31 to 49 cached and 56 to 122 uncached against an observed bracket of about 30 to 75; a bill-structure check, not a validated predictor".
6. **Not adopted:** nothing was rejected; F8's W-31 wording and W-04's trigger are applied; no hypothesis status changed.

## 15. Clarifications after INT-T-118 (2026-12-06; the general roadmap review cycle is closed; these are individual clarifications, not a revision)
1. **Accuracy.** The human's provisional position: accuracy preservation is an essential scientific constraint; economic optimisation and valuations of task failure are complementary analyses, not substitutes for establishing maintained accuracy; the numerical margin stays undecided pending scientific and stakeholder justification (REQ-U1206-19). In section 2.3 and in `ACCURACY-STANDARD-JUSTIFICATION` the constraint form is therefore the primary standard (a bounded accuracy loss in a stated unit, established by estimation or a margin) and the net-cost form a complementary analysis. The earlier "co-equal" wording of section 14 item 1 is superseded by this ordering.
2. **F3-lite decision points.** Deployment-level (historical workload distribution), session-level (start-of-session information) and in-execution decisions are distinguished, and prospective evaluation uses only information available at the decision point: `inputs/synthesis/F3-LITE-DECISION-POINTS-AND-SELECTION-WITHOUT-LENGTH-PREDICTION-2026-12-06.md`. The policy-selection direction is **not conditional on predicting session length**: on the stored sessions a deployment-level rule from the historical workload distribution is within 0 to 24% of the per-session hindsight oracle and equals it outside a band around the break-even. D6 establishes independently which approaches are justified (continuation mandate).
3. **F2a (append-only exposure) is not excluded.** It is V5-R's mechanism (`04-design.md` section 3; HYP-0003, HYP-0007, HYP-0009): the tools array is never changed in a session and definitions are appended on discovery. Its disposition: **in P-A** as V5-R's component and the comparator for F3-lite (it needs no prediction because a definition is added only when needed); **in P-B** as the reduced, prefix-stable form of the staged policy, with F2b (swap or shrink) and F2c (the cascade with re-adding) as the further forms. The appending operation has not been run end to end and appended definitions rewrote 65% of the prompt on one route (GLM-5.3), so F2a is **untested, not eliminated**; its evidence requirements are ER2 to ER4 and ER9 (the cache term T2 above all). The memo W-19 covers F2a with F2b and F2c; whether F2a is an acceptable reduced form of "the graph" is the supervisors' academic question (S2).
4. **Scoring.** Executable scoring is preferred where suitable; no task population is excluded on scorer type alone. A population is eligible if a scorer meets the validity requirements (per-arm check on a pilot, pinned judge, blind to arm, error rates carried into the interval); if none does, the exclusion is a declared limit: `inputs/synthesis/EVALUATION-METHODS-BEYOND-EXECUTABLE-SCORING-2026-12-06.md`. This is already the register's rule R4.
5. **Ledger and review.** The ledger stays provisionally accepted; operational closure is not scientific resolution. Individual methodological questions are reopened only on new evidence or a consequential dependency.

## 16. D6 round 4 integrated (2026-12-06; INT-T-119; evidence only, no ledger item closed)
Source: `inputs/synthesis/D6-ROUND4-INTEGRATION-AND-DISCOVERY-OVERHEAD-2026-12-06.md` (D6's report on `v5-d6`, not merged). **ER5(a)** (is any selection approach justified without predicting length): on logged FreeInference regimes, session length is not predictable at the start; the regime variable (catalogue size) and the deployment's own history carry the information; a deployment-level rule is stable across time and its ordering across accounts, but the **sign near break-even depends on the discovery overhead k (unmeasured; AppWorld A1 gives a floor of about 1 request-bill per search and a confounded association of 2 to 3)** and on the account; wrong deferral costs up to 5% (k = 2) to 13.5% (k = 4) of the bill, so where k is uncertain the default is expose, with bounded regret. Not resolved for AppWorld. **W-18 (F3-lite):** stays comparator and candidate; its rule needs a core-set parameter; its value for the thesis objective is second-order outside the large-definitions corner. **W-19 (F2a):** the cache-intact premise held in about 37% of observed add-only events on logged routes; needs per-request cache state on the target route. **Dependencies named by D6 and accepted:** a run measuring k and the large-catalogue behavioural terms (dossier at G2, needs the object and the accuracy form); the human's logging start for recovery turns. W-31 (run noise) unchanged: R7's point re-checked by D6.

## 17. Transition to controlled experiments (2026-12-06; INT-T-120; design on paper, nothing authorised to run)
`21-controlled-experiments-conditional-designs.md` closes the observational programme operationally with every scientific question preserved (its section 1), derives experiments E0 to E4 for discovery overhead, large-catalogue behaviour, core selection and cache-preserving append (with their hypotheses, dependencies and decision consequences), and gives conditional designs E5 to E10 per supervisor scope alternative (its section 5). No ledger item is closed on a resource reason; no scope alternative, margin or route is chosen. The roadmap is not otherwise reopened.
