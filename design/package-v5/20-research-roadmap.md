# 20. Research roadmap: dependencies, dispositions and decision gates (lead; revision 1 of 2026-12-06, before challenge; INT-T-115; AUTH-071 amendment 4)

**Status: a proposal for the human. Nothing here is a decision, an approval or an authorization.** No experiment, university-API request, money, pilot, held-out split or push is proposed for now. The dispositions in section 3 are the lead's recommendations; **the human accepts, changes or vetoes each one**; no hypothesis status, register entry, margin, budget, route, framing or policy is changed by this file. Labels: [F] in a named committed file, [R] reported by a researcher and not re-run, [I] interpretation, [P] proposal, [U] unknown. Sources: `inputs/synthesis/SYNTHESIS-2026-12-06.md` (rev 2) and its reports R1 to R5, `inputs/d6-agent/round3/D6-ROUND3-REPORT.md`, `inputs/d6/D6-SWECHAT-FEASIBILITY-ASSESSMENT.md`, `04-design.md`, `19-provisional-experimental-designs.md` (rev 3), `ops/STATE.md`, `hypotheses/`, `requirements/REGISTER.md`. The lead re-read these; it re-ran none of the researchers' numbers.

---

## 0. The answer in one page

1. **Why the programme has not converged [I].** Nothing has been *closed*: all 21 hypotheses are still `proposed`, the to-do list (`ops/OPEN-TASKS.md`) dates from 7 November, and most open items wait on the same few decisions. The cost side is well measured (D6, P5, the AppWorld studies); what is missing is **(i) a decision about which object the thesis claims** and **(ii) evidence about accuracy and behaviour for that object**. More observation of the cost side no longer changes any decision.
2. **Your structure (F1 foundation; F2 and F4 mechanisms; F3 selection) is right in outline and needs four amendments** (section 1): F1 has a finished cost half and an open behaviour half, and only the second gates F2; "staged" means two different things in the record (the V5-R design only *appends* tools and never swaps them; a changing-subset policy that swaps or shrinks was never designed in detail); F4 is two things (seeds belong to F2's first offering; tool-result handling is an independent lever with the largest ceiling and no test bed); and F3 has a simple form that is *upstream* of the mechanisms, as the comparator they must beat.
3. **What to finish first:** one decision set (gate G0: what the thesis claims, what "staged" denotes, the accuracy standard, whether tool-result handling is a requirement) and three small, free, bounded pieces of work (D6's optional round 4, the power-parameter reconciliation, and writing down the simple selection rule with its threshold conflict resolved). Nothing else needs to be active. Section 4.
4. **Everything else** is closed (15 investigations), waiting for one named step (4), blocked by a named decision (7) or parked or eliminated (6); section 3 lists each with the evidence and the trigger that would reopen it.
5. **How this reaches a defensible contribution** (section 6): a spine that the evidence already largely supports (a measured, regime-indexed decomposition plus a pre-declared selection rule evaluated against baselines, with honest unresolved estimates), and two extensions (swap-based staging; tool-result handling) that enter **only** if a gate shows a regime where they can win and the human wants them. The spine is also the cheapest path; section 6 says what would make the lead recommend otherwise.

---

## 1. Dependency structure: the human's hypothesis, tested

### 1.1 The hypothesis (S0) against the record
| S0 claim | What the record shows | Verdict |
|---|---|---|
| F1 is the empirical foundation | The cost-side decomposition exists and is audited: definitions about 5.4% of the pooled bill (4.1 to 7.1) in 267 free-gateway accounts, oracle exposure ceiling 3.7% (2.6 to 5.1), tool-set mutation 1.2% (0.8 to 1.7), regime map reproducing the share within one point by length bin [F, D6 round 3 report section 1 and E1 to E7]; break-even 10 to 30 tools on GLM [F, P5] | **Holds, for the cost half.** Accuracy and behaviour of the exposure lever (A0, main and DeepSeek studies, D5) are unresolved for the staged-versus-one-shot question |
| F2 is a candidate mechanism | V5-R's graph is *append-only*: "never change the tools array within a session", matches "stay for the session" [F, `04-design.md` section 3, HYP-0009]. A0's stand-in S holds the array constant within a task [F, A0 results]. A policy that **swaps or shrinks** the subset mid-session has not been designed in detail or run; the cache cost of removing definitions is not appendable and breaks even only after about 240 to 290 remaining requests [R, R2; D6 cache-replay review] | **Holds, but "staged" is two objects** (F2a append-only, F2b swap or shrink) |
| F4 is a candidate mechanism | Seeds (HYP-0016, 0017): own-history recurrence real (+0.15 to +0.30 coverage over others'), net bill effect about zero in a deferral harness (−0.4% to +0.1%), naive seeding fails and habit-gated is borderline [F, D6 round 3 reports; SWE-chat feasibility assessment]. Tool-result handling (P4 clearing x2.06 on short tasks; storage, recovery and resumption never tested): **history plus tool results are 69% of the Copilot bill and 82% of FreeInference prompt tokens** against a definitions share of at most 5.4% [F, D6 round 3 report section 1 item 3] | **Holds only after splitting F4** (4a seeds, 4b tool-result handling) |
| F3 selects or combines mechanisms | V5-R already contains a deployment-level rule (graph step S2: regime from the billing equation; `04-design.md` section 3); HYP-0001 asks whether a quantity observable at or shortly after session start predicts whether restriction pays. A per-session or adaptive form needs session length L, which nothing committed predicts [R, R2] | **Holds for F3-full only.** A simple rule (F3-lite) needs no mechanism result and is upstream |

### 1.2 Four amendments [I]
- **A. Split F1.** *F1c* (cost accounting: shares, ceilings, mutation, break-even, regime map) is **closed enough**. *F1b* (accuracy and behavioural response to a changed offering) is the open half, and it is the half that gates F2 and F4. Nothing more from logs changes F1b: logs bound behavioural effects only above about 50% per tenfold change of D [R, R2/D6].
- **B. Split F2.** *F2a* append-only staging (V5-R: small core, deferral, appended matches, seeds appended after the prefix) is largely **assembled from measured parts** (P2, P3, P5, A0's stand-in). *F2b* swap or shrink is the object the supervisor called "your novelty" (O14 L423) and the object the synthesis described as "changing-subset"; it is **unbuilt, and its best case is narrow** (long sessions only; typical pooled ceiling 3 to 5%, below AppWorld's behavioural swings [R, R2]). **Correction of the synthesis:** its section 9 option 2 and section 10 F2 row discuss F2b under the name "the staged policy" without saying that V5-R is append-only; the shrink break-even evidence applies to F2b only.
- **C. Split F4.** *F4a* seeds is **part of F2's first offering** (the same object, stage 0), not a parallel mechanism. *F4b* tool-result handling (the supervisor's 21 October scope: storing results in files, selective recovery, resumption) is an **independent lever on a different term of the bill** (history, not definitions). It depends on F1c only through the shared cache accounting, and it is blocked by two things: the scope decision (REQ-U21-12 reads storage, recovery and resumption as illustrations) and the absence of a test bed with long results (AppWorld results are short).
- **D. Split F3.** *F3-lite*: a **deployment-level threshold rule from the billing equation** and static variables (catalogue size, definition tokens D, provider, harness). It exists in outline (D-01, P5, V5-R step S2), needs no mechanism result, and is the **comparator any F2 or F4 claim must beat**: if a threshold rule on D already captures the available saving, a swap policy adds complexity for nothing. *F3-full* (per-session, adaptive, "before the query") is downstream: it needs (i) start-of-session variables that predict L and discoveries per session, and (ii) at least two mechanisms whose ranking **reverses** across regimes.

### 1.3 Alternative dependency structures considered
| Structure | Idea | What it implies first | Why not (or why partly) |
|---|---|---|---|
| **S0** (the human's hypothesis) | F1 → {F2, F4} → F3 | Finish F1, then build mechanisms, then select | Treats F1 and F3 as one block each; hides that F3-lite is upstream and F4b is independent |
| **S1 ceiling-gated ladder** | Each component of V5-R (regime rule; deferral with search; seeds; swaps) must pass **its own best-case ceiling check** before it is integrated or tested end to end | Free arithmetic memos before any run; run only what survives | Adopted **inside** S3 below; its weakness is that ceilings from logs ignore behaviour (D6: repricing cannot show the sign of effects of a few percent) |
| **S2 two levers, one ledger** | Definitions lever (F2, F4a, F3) and results lever (F4b) are independent terms of one bill; they interact only through the cache | Decide which lever(s) are in scope; F3 combines them last | Adopted **as the top-level split**; it shows that the largest ceiling (results) has the weakest evidence |
| **S3 selection first** | F3-lite first: decide which regimes need *any* mechanism, then study mechanisms only where one is needed | Write the simple rule, find the regimes with no-model answers (forced deferral at large catalogues, D below 5k, new accounts) and the middle band | Adopted as the **ordering**: it shrinks the space every other question must cover |
| **S4 parallel independent** | All four directions run at once | Nothing blocks | Rejected: this is the pattern that produced the convergence problem |

**Recommended structure (S0 amended) [P]:** S2 at the top (two levers on one ledger), S3 as the order inside the definitions lever (rule first), S1 as the entry test for every mechanism (ceiling before experiment).

```mermaid
flowchart TD
  G0["G0 decisions (human, supervisors): object, meaning of staged, accuracy standard, F4b scope"]
  F1c["F1c cost accounting (closed enough)"]
  F3l["F3-lite rule written in advance + threshold reconciled (active, free)"]
  PW["Power parameters reconciled (active, free)"]
  L["L-predictability and recovery turns (D6 round 4, optional, free)"]
  F2a["F2a append-only staging: assembled from measured parts"]
  F4a["F4a seeds: part of stage 0; bounded near zero"]
  F2b["F2b swap or shrink: ceiling memo first (only if G0 says swap)"]
  F4b["F4b tool-result handling: independent lever; needs scope and a test bed"]
  F3f["F3-full per-session selection: only if L is predictable and mechanisms reverse"]
  G1["G1 free feasibility closure (no runs)"]
  G2["G2 at most one experiment authorised, by path"]
  W["Write-up"]
  F1c --> F3l
  G0 --> F3l
  G0 --> F2b
  G0 --> F4b
  F1c --> PW
  PW --> G1
  F3l --> G1
  L --> G1
  F2b --> G1
  F4b --> G1
  F2a --> G1
  F4a --> F2a
  G1 --> G2
  G2 --> F3f
  G2 --> W
  F3f --> W
```

### 1.4 What follows from the structure
| Class | Items |
|---|---|
| **Prerequisites of others** | G0 (what is claimed) gates F2b, F4b, F3-full and any margin choice. F1c gates everything and is done. F3-lite gates the claim that any mechanism adds value. L-predictability gates F3-full. The power parameters gate every sizing |
| **Independent of each other** | F4b and F2 (different terms of the bill); D6 round 4 and the lead's free items; F3-lite and F2a (the rule can be written while components are assembled) |
| **Need only preliminary feasibility evidence** | F2b (a best-case ceiling by arithmetic from D6's numbers and the break-even), F4b (is there a benchmark in the existing register with long tool results and executable scoring; do the logs show recovery turns), F3-full (can start-of-session variables predict L) |
| **Cannot be finalised until earlier questions are resolved** | The thesis claim and framing (G0); a margin and population (G0, power reconciliation); the form of F3 (G1); any end-to-end policy test (G1, G2); the contribution statement (G2) |

---

## 2. Closing is not proving: closure types and the reopening rule
- **C+ closed, positive within stated limits** (the finding stands and is used). **C− closed, negative or bounded** (the effect is below a stated ceiling or the mechanism does not pay in the regime tested; this is a result, and "a negative result is still a thesis" applies). **C0 closed, inconclusive** (the interval is wide and no feasible further study would change a consequential decision). **P parked** (blocked or low value now, with a named trigger). **X eliminated** (no consequential decision depends on it).
- A closed investigation reopens **only** on (i) new evidence (named), (ii) a consequential methodological flaw (named, with its effect), or (iii) a dependency that requires reconsideration. Section 7 applies this rule to the lead's own earlier work: three reconsiderations, none a re-run of a study.
- Closing an investigation does not change a hypothesis status. HYP statuses change only when the human accepts a proposed change (section 8).

---

## 3. The programme ledger (every investigation, with a proposed disposition)

Ids are this document's (W-nn). "Owner" is who holds the open end: **L** lead, **D6** the independent D6 owner (reached only by a file the human passes on), **H** the human, **S** the supervisors.

### 3.1 Sufficient evidence to close
| Id | Investigation | Evidence and limits | Type | Reopens if |
|---|---|---|---|---|
| W-01 | Cost-side observational programme (D6 rounds 1 to 3d: FreeInference, Copilot, TraceLab; shares, ceilings, mutation 1.0 to 1.3%, cache lifetime 0.525 pooled, regime map) | Audited six times; confirmatory splits; population is free-gateway, mostly open-weight, proxy prices; no corpus has a catalogue of 26,000 tokens or more | **C+ / C−** (bounded) | a corpus with D at or above 26k or an identified deferral harness appears, or a flaw in the 5% share is shown |
| W-02 | Break-even economics (calc D-01 to D-04, P5 A and B, pilot and extension) | Break-even between 10 and 30 tools on GLM with client deferral (P5 part A) **against about 74 (MiniMax) and 63 (GLM) tools in the pilot extension** (log-linear interpolation between measured sizes, oracle-complete catalogues); different comparators, not reconciled [F, `inputs/p5/RESULTS-P5-A.md`, `inputs/pilot/EXTENSION-RESULTS.md`] | **C+ with one residual** (W-18) | threshold conflict not resolved |
| W-03 | University API reading and probes (P0, cache counters, `allowed_tools` refused) | HYP-0020: the falsifier did not occur on six models; whether a discount is applied is unobservable, so bills are in reference units | **C+** | provider documentation of cached prices |
| W-04 | Probes R1 to R3 (offer all 469 against subset) | All tools cost 2.2 to 2.6 times the subset on MiniMax; about 1.5 on GLM | **C+** | none |
| W-05 | P3 uninstructed search and stop rule | Models search unprompted; stop rule cut wasted requests 32 to 48% (in-sample) | **C+** | a long-session setting |
| W-06 | P2 and P2b fixed-prefix offering | Cache kept; no accuracy difference for most arms, gpt-5-mini +0.117 (+0.033 to +0.217) | **C0** (HYP-0018 stays proposed) | a design that can resolve small effects |
| W-07 | P1 role memory | About one search saved per session; no bill effect shown; per-user memory loses on gold | **C−** for the bill | real returning-user data with outcomes |
| W-08 | P4 clearing old tool results | x2.06 on short tasks; accuracy difference not detected; long results untested | **C−** on short tasks; the long-result question moves to W-21 | a long-result test bed |
| W-09 | AppWorld comparative studies (main, DeepSeek, group B complete-case, D4 two passes, D5 held-out, K0 on GLM) | Designs 0.16 to 0.41 of all tools (K0) in reference units; PS, CA and the stand-in H against A1 unresolved; K0 comparison depends on the assumed cached price | **C0** | a new arm (a built staged policy) or a changed accuracy standard |
| W-10 | A0 (stand-in H on DeepSeek, 57 dev tasks x 2) | Bill ratio 0.82 (0.69 to 1.01), 0.93 if the refused first attempt counts; accuracy +0.061 (+0.009 to +0.123), no loss shown, not "maintained"; exploratory | **C0** | W-24 is authorised |
| W-11 | Requirements trace, power, estimands, synthesis (INT-T-114) | Reports R1 to R5 filed; synthesis rev 2 challenged; residuals are W-16 and the naming of B (a decision) | **C+ as analysis** | none |
| W-12 | SWE-chat (acquisition, suitability, semi-synthetic feasibility, challenge round) | Cannot be a policy-evaluation environment (catalogue, counterfactual behaviour and success unobserved); seed accounting done: net −0.4% to +0.1% in a deferral harness; the ceiling of a seeding saving is about 1% pooled over long sessions but 16 to 21% of the bill in short sessions | **C−** (direction B rejected; direction A answered) | new data with outcomes |
| W-13 | ReAct re-send assessment (`inputs/react-resend/`) | Re-reading the prefix was 66% of the all-tools bills; stop rule and call count not analysed as levers; the supervisor question "is reducing model calls in scope" is unanswered | **C+ as assessment**; the scope question goes to G0 (H4) | scope answer |
| W-14 | Executor investigation | Closed by the human (WD-069, INT-T-025) | **C** | the human or the supervisor reopens |
| W-15 | Literature, landscape and benchmark searches (13, 14, 15, 17; D6 benchmark searches) | No new search authorised; nothing found that removes the programme's questions; prior art for joint pre-execution selection not found at snippet level | **C+** | a named gap |

### 3.2 Need one specific remaining step before closure
| Id | Step | Owner | Closes |
|---|---|---|---|
| W-16 | Reconcile the stand-in's run-to-run variance (0.027 or 0.061) in R3's script, on existing per-task vectors | L | every sample-size table (document 19 section 4; synthesis section 5) |
| W-17 | D6 round 4, Q1 (can start-of-session variables predict L, discoveries and event counts?), Q3 (recovery turns in the logs), Q4 (ranked value of further observation); one-page "no change" note is an acceptable outcome | D6 (the human passes the brief) | F3-full's per-session form; F4b's observational anchor; D6's cost-side workstream |
| W-18 | Write the F3-lite rule in advance (inputs, thresholds, fallback), **resolve the 10 to 30 versus 63 to 74 tools difference on one comparator**, and state its evaluation plan on units not used to define it | L, reviewed by design-challenger | W-02; the "own method" candidate |
| W-19 | F2b best-case ceiling memo (arithmetic from D6 shares, mutation cost, break-even, behavioural allowance; AppWorld as anchor A and a typical regime): **only if G0 says swap or shrink is in scope** | L, reviewed by design-challenger | F2b: either a regime where it can win, or C− without a run |

### 3.3 Blocked by a scientific or scope decision
| Id | Investigation | Blocked by | Preliminary evidence that unblocks it |
|---|---|---|---|
| W-20 | End-to-end test of a built staged policy (implementation, Option C cache probe about 1,000 requests, contemporaneous paired study) | G0 (object, meaning of staged), W-16, W-19 | the ceiling memo and the sizing |
| W-21 | F4b: storage, recovery and resumption of tool results | G0 (requirement or illustration); no test bed | W-17 Q3; a read-only check of the existing benchmark register (17, D6 benchmark searches) for long tool results with executable scoring (item iv of AC-3) |
| W-22 | Seeds with real returning users (HYP-0016, HYP-0017) | no real multi-session user data with outcomes; ceiling about zero in logs | none expected |
| W-23 | A population for margin 0.05 (test_normal added, a constructed family, another benchmark) | the accuracy standard and the held-out decision (H3) | W-16 |
| W-24 | A0b: contemporaneous re-run of the stand-in and A1 on the 57 dev tasks (at most about 3,700 requests; margin 0.10 at 76 to 85% power; bill unresolved) | G0: whether the stand-in is an object of the claim at all | W-20's framing |
| W-25 | Option C: cache mutation probe on the university route | W-20 | none |
| W-26 | Supervisor answers Q-J31, Q-J32 and S1 to S5 (the human sends them) | the human | none |

### 3.4 Parked or eliminated
| Id | Item | Disposition | Trigger |
|---|---|---|---|
| W-27 | Group B addendum (33 missing KS-120 tasks) | **X**: the pinned provider left OpenRouter; no decision depends on it | none |
| W-28 | Behavioural-channel experiment by designed variation of D (D6's LD proposal) | **P**: paid, large-D regime | W-20 on a large-D route |
| W-29 | Prospective own-session logging and a volunteer-cohort ethics route (D6 round 3 D1) | **P** for the cohort; the human may start local logging at any time (it cannot be backfilled), off the critical path | the human's decision |
| W-30 | Further FreeInference or Copilot reanalysis for its own sake; the null-semantics outward question; SWE-chat semi-synthetic environment; the 40-session reconstruction pilot (D-F) | **X** (null semantics: **P**, one outward question to the dataset authors) | a named decision that depends on it |
| W-31 | Large-catalogue MCP environments (D-E), thinking-level test, cold-start write term, allow-list-only arm, Executor baseline, the workbook and Q-U15, Q-U25, Q-U27 | **P** | G0 decides the object |
| W-32 | The lead's old to-do list (`ops/OPEN-TASKS.md`) | superseded by this section for research items; housekeeping items stay for the human | none |

---

## 4. What stays active now (three items, all free, all bounded)

| | AC-1 G0 decision set | AC-2 D6 round 4 (optional) | AC-3 Free feasibility closure |
|---|---|---|---|
| **Owner** | The human with the supervisors; the lead prepares the questions (section 8) | D6 (the human decides whether to pass `inputs/d6/D6-ROUND4-BRIEF-2026-12-06.md`) | The lead; design-challenger reviews W-18 and W-19 |
| **Depends on** | Nothing | Nothing (its window ends 2026-12-19) | W-16 needs nothing; W-18 needs nothing; W-19 needs G0's answer on swap or shrink |
| **Scientific objective** | Fix the claimed object, the meaning of "staged", the accuracy standard and the scope of tool-result handling | Whether session length and discoveries per session are predictable from start-of-session variables; whether recovery turns are observable | (i) reconcile the variance convention; (ii) a written rule with one threshold set; (iii) a best-case ceiling for swap or shrink; (iv) whether a test bed for long tool results exists in the register |
| **Closure criteria** | Written decisions, each recorded from the human's words as a requirement; supervisor answers if obtained | A report that answers Q1, Q3, Q4 from the data D6 holds **or** a one-page note that no further work would change a decision; either closes D6's workstream | A single reconciled (Vp, Vw) with the script; a rule document with thresholds, fallback and an evaluation plan; a ceiling table (regime by best-case saving by allowance) or "swap not in scope"; a yes or no with the benchmark named |
| **Decision it supports** | Which path in section 6 (P-A, P-B, P-C); which items of the ledger stay blocked | Whether F3-full per session can exist (if L is not predictable, a per-deployment rule is the form); whether F4b has any observational anchor | Which margins are feasible on which pool; whether swap or shrink is worth building; what rule is tested; whether F4b can be tested at all |
| **Limit** | G0 requested by 2026-12-19 (D6's window end) [P] | Ends 2026-12-19 by AUTH-071; no API, no money | Two weeks of lead time; no API, no experiment |
| **If it comes out the other way** | A different path (section 6) | L predictable: F3-full gets a workstream; unpredictable: it is closed as C− | Swap has a regime: W-20 is authorised for decision; no regime: F2b is closed C− and the staged claim is F2a only |

Nothing else is active. The lead will not start a new investigation without an authorization and an entry in this ledger.

---

## 5. Decision gates

| Gate | Needs (evidence or decision) | Decided by | Becomes possible |
|---|---|---|---|
| **G0 Claim and standard** | The answers to H1 to H6 in section 8; optional: Q-J31, Q-J32 from the supervisors | The human, with the supervisors | Selection of one path (section 6); release of the blocked ledger items that belong to it; the termination of those that do not |
| **G1 Free feasibility closure** | AC-2 and AC-3 closed (or AC-2 declared not requested); the sizing under one variance convention | The lead proposes; the human accepts | A statement, for each candidate mechanism, of its best-case saving against the resolvable effect size; closure without a run for any mechanism whose ceiling is below what a feasible design can resolve and below its own cost; one named candidate experiment, or none |
| **G2 One experiment** | A protocol with predictions, margin or grid, route, budget, analysis and code hash before the first request; reading grid declared; the human's explicit authorization | The human | Run **at most one** study; the path decides which (section 6); on the open route the remaining quota is 21,669 requests, 151 per hour [F, A0] |
| **G3 Close and write** | The pre-declared reading applied; every ledger item closed or parked; the contribution statement (section 6) mapped to its evidence | The human, with the supervisors | Writing; a registration date and the 22-week limit are the student's statements and their meaning is not recorded [U] (H6) |

---

## 6. From the gates to a defensible contribution

**Three paths; the human chooses at G0 (with the supervisors); the lead gives its reading, which is not a choice.**

| Path | Thesis object | Needs | Contribution if the gates pass | If they do not |
|---|---|---|---|---|
| **P-A Spine** | A regime-indexed decision method: measured decomposition (F1c), a pre-declared deployment-level rule (F3-lite), V5-R's append-only components (F2a, F4a) evaluated component by component, honest estimates of accuracy and bill | AC-1 to AC-3; at most one confirmation study of the rule on units not used to define it (G2) | (1) a validated regime map and calculator (share within one point by length bin; absolute bill under-predicted by 16 to 38%, so validated as a share only); (2) bounded component findings (definitions' share about 5% pooled and 33 to 52% at a large catalogue with short sessions, of which a policy can save at most about three quarters; mutation about 1%; seeds about zero net); (3) a rule fixed in advance and tested against all-tools, always-deferral and one-shot subsets; (4) estimates with explicit unresolved outcomes. **A negative result in typical regimes is a thesis** (O14 L382) | The rule loses to a baseline: report the regime where each wins; still a bounded decomposition |
| **P-B Staged policy** | The swap or shrink policy (F2b) | G0 says swap is the object; W-19 finds a regime; W-16; then Option C (about 1,000 requests) and a contemporaneous paired study of the built policy against A1 and K0 (up to a few thousand requests; accuracy at margin 0.10 resolvable, **bill not resolvable for effects below about 15 to 20%** at feasible task counts) | The supervisors' "own method" tested; component-level accounting beside the total because the total cannot resolve small differences | A negative result at the most favourable regime (AppWorld resembles anchor A: large catalogue, short tasks [I]); F2b closed |
| **P-C Results lever** | Storage, recovery and resumption of tool results (F4b) as a requirement | G0 says requirement; a test bed with long results and executable scoring (not in hand [U]); a plain-text-file mechanism first (O21 L443-472) | The supervisors' stated scope tested on the term of the bill with the largest ceiling | No test bed: the claim stays an illustration and an identified gap |

**The lead's reading [I]:** P-A is where the evidence is, and **it is also the cheapest path, so the lead flags the risk of choosing it for that reason.** Two arguments are independent of cost: (i) the cost side is measured and F2b's best case is narrow on the evidence in hand; (ii) F4b has the largest ceiling but no test bed and no scope decision, so it cannot be run now whatever is preferred. The strongest argument *against* P-A is the supervisor's own test: a survey of existing methods "doesn't work" for a master's thesis and the staged graph is "your novelty" (O14 L212-221, L423). The own-method claim of P-A rests on F3-lite plus its out-of-sample test, which is modest; whether the supervisors accept it as the method is their decision (Q-J31 is the question). **What would make the lead recommend P-B or P-C instead:** the supervisors state that the staged policy or tool-result handling is the thesis; or W-19 finds a regime where swap or shrink wins by more than a feasible design can resolve; or AC-3 finds a test bed for long tool results.

---

## 7. Where the lead reconsidered closed work (the reopening rule applied)
| Item | Reason (kind) | Scope of rework |
|---|---|---|
| Stand-in run-to-run variance in R3 (0.027 versus 0.061) | A consequential methodological conflict inside a report that sizes every later study (found by the independent challenge R5) | One script run on existing per-task vectors (W-16); no study is re-run |
| Synthesis wording of "the staged policy" (section 9 option 2, section 10 F2) | A dependency that needed reconsideration: V5-R is append-only, the shrink evidence applies to a different object | A correction to the synthesis (this document records it; the synthesis gets a one-line pointer) |
| A0 results JSON field `requests_per_task` counts HTTP 429 rows | A minor data-field flaw, already flagged; the note uses the ok-only counts | A one-line caveat; no re-analysis |
No other completed investigation is reopened. In particular W-09 and W-10 are **not** re-run to gain precision: the stored-baseline design already bought no precision and a contemporaneous re-run buys protection against drift only.

---

## 8. Decisions for the human (defaults are the lead's recommendations, not choices)
1. **H1 The claimed object.** P-A (spine), P-B (staged swap policy) or P-C (tool-result handling) as the thesis object; or a named combination. *Default:* P-A, with P-B and P-C each entered only through a gate. The supervisors' answer to Q-J31 would settle it.
2. **H2 What "staged" denotes.** Append-only (V5-R; F2a) or swap or shrink (F2b), or both as separate claims. *Default:* both named separately; only F2a is currently assembled.
3. **H3 The accuracy standard.** Estimation-only reporting (INT-T-022) or a margin; target the AppWorld pool or AppWorld-like tasks in general; whether test_normal may be opened. *Default:* estimation-only with intervals at 0.10 and 0.075 reported; the 0.05 margin is "not reached at the central estimate" (187 to 351 tasks against at most 147) and is not chosen for convenience.
4. **H4 Whether reducing the number of model calls and a native code-agent baseline are in scope** (the react-resend question, open since 9 November). *Default:* out of scope, stated as a limit.
5. **H5 The name "B".** Retire the bare letter in favour of three named quantities (R4's wording). *Default:* yes.
6. **H6 The timeline.** What the 18 February date and the 22-week limit mean (a registration date, a latest start, a total length); how many weeks of research remain before writing. *Default:* none: the lead cannot infer it.
7. **H7 D6 round 4.** Pass the brief or not. *Default:* pass it, bounded to Q1, Q3 and Q4; if not passed, F3-full per session is parked.
8. **H8 The ledger.** Accept the dispositions of section 3 as a set, or name the ones you veto. Proposed hypothesis changes (not made): HYP-0019 closed by P3; HYP-0016, HYP-0017 and HYP-0021 parked; HYP-0015 blocked; HYP-0018 closed inconclusive; HYP-0020 closed as to its falsifier (HYP-0001 to HYP-0014, older, are not reviewed here beyond their titles [U]).
9. **H9 Pushes.** `v5-roadmap` stays local until you say; merge into `v5-audit` only on your word.

---

## 9. Limits and unknowns
[U] Whether the supervisors accept P-A's own-method claim. [U] The meaning of the 18 February date and the 22-week limit. [U] Whether a benchmark with long tool results and executable scoring is in the existing register (AC-3 checks, read-only). [U] D6's answers to Q1 and Q3. [U] R3's variance convention. [I] "AppWorld resembles anchor A" is the lead's reading of the shares and the K0 ratios, not a measurement of the share on AppWorld. The dispositions rest on the lead's reading of documents and on researcher reports it did not re-run. This revision has not yet been challenged.
