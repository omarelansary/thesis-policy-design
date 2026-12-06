# 20. Research roadmap: dependencies, dispositions and decision gates (lead; revision 2 of 2026-12-06, after the independent challenge R6; INT-T-115; AUTH-071 amendment 4)

**Status: a proposal for the human. Nothing here is a decision, an approval or an authorization.** No experiment, university-API request, money, pilot, held-out split or push is proposed for now. The dispositions in section 3 are the lead's recommendations; **the human accepts, changes or vetoes each one**; no hypothesis status, register entry, margin, budget, route, framing or policy is changed by this file. Labels: [F] in a named committed file, [R] reported by a researcher and not re-run by the lead, [I] interpretation, [P] proposal, [U] unknown. Sources: `inputs/synthesis/SYNTHESIS-2026-12-06.md` (rev 2) with reports R1 to R5, the challenge of this roadmap `inputs/synthesis/R6-CHALLENGE-OF-ROADMAP-REPORT-2026-12-06.md` (filed verbatim; its findings were spot-checked by the lead before use), `inputs/d6-agent/round3/D6-ROUND3-REPORT.md`, `inputs/d6/D6-SWECHAT-CHALLENGE-RESPONSE.md`, `04-design.md`, `19-provisional-experimental-designs.md` (rev 3), `ops/STATE.md`, `hypotheses/`, `requirements/REGISTER.md`. The lead re-ran none of the researchers' numbers. Revision 1 is in commit ac2687d; section 10 says what changed.

---

## 0. The answer in one page

1. **Why the programme has not converged [I].** Nothing has been *closed*: all 21 hypotheses are `proposed`, the to-do list dates from 7 November, and most open items wait on the same few decisions. The cost side is well measured (D6, P5, the AppWorld studies). What is missing is **(i) a decision about which object the thesis claims** and **(ii) evidence about accuracy and behaviour for that object**. More observation of the cost side no longer changes a decision, **with two exceptions**: whether session length is predictable from start-of-session variables, and whether recovery turns are visible in the logs.
2. **Your structure (F1 foundation; F2 and F4 mechanisms; F3 selection) is right in outline and needs five amendments** (section 1): F1 has a finished cost half and an open behaviour half; **"staged" is three different objects in the record** (V5-R's append-only graph, a swap or shrink policy, and the supervisor's multi-stage question cascade with re-adding); F4 is three things (seeds; tool-result handling; history, compaction and resumption); F3 has a simple form that is upstream as the comparator, and the supervisors' latest word ("before the query comes", 20 November) points at it; and model or route and accuracy preservation cut across every mechanism.
3. **What to finish first:** G0a, a human-only decision set that can be settled now; then three bounded workstreams that are needed whichever path is chosen (D6's optional round 4; the lead's free items: power-parameter reconciliation, the simple selection rule written down with its threshold conflict resolved, and a mapping of the 14 older hypotheses). A supervisor-dependent set (G0b: which object, what "the graph" means) follows. Section 4.
4. **Everything else** is closed (14 investigations, some with a stated caveat), waiting for one named step (4), blocked by a named decision (9), or parked or eliminated (6); section 3 gives the evidence and the trigger that would reopen each.
5. **How this reaches a defensible contribution** (section 6): three paths with the same columns (cost, obstacle, what failure gives); **no path is chosen**. By the human's decision D-G the final form of the contribution is left to the research: a calculator or regime map is one possible outcome, not an assumption. The three workstreams in point 3 are needed on every path, so waiting for the supervisors loses nothing.

---

## 1. Dependency structure: the human's hypothesis, tested

### 1.1 The hypothesis (S0) against the record
| S0 claim | What the record shows | Verdict |
|---|---|---|
| F1 is the empirical foundation | Cost-side decomposition exists and is audited: definitions about 5.4% of the pooled bill (4.1 to 7.1) in 267 free-gateway accounts, oracle exposure ceiling 3.7% (2.6 to 5.1), tool-set mutation 1.2% (0.8 to 1.7); an analytic regime map agrees with the observed **share** within one point by length bin but **in-sample, as a share and not a bill** (the bill is under-predicted by 16 to 38%; beyond 22,000 tokens it is arithmetic extrapolation) [F, D6 round 3 report section 1 items 1 to 4, E1 to E7]; break-even 10 to 30 tools on GLM [F, P5]. **The large-catalogue regime is partly observable:** FreeInference has 48 accounts, 1,017 sessions and 5.6% of requests at D of 26k or more, up to 120k tokens, though 229 of 240 tool sets belong to one account and no deferral harness is identified [F, `D6-REVIEW-LARGE-CATALOGUE-2026-12-05.md`; audit 4 item 8] | **Holds for the cost half.** Accuracy and behaviour of the exposure lever are unresolved for every mechanism beyond a one-shot subset |
| F2 is a candidate mechanism | Three objects. **F2a** V5-R's graph: tools array never changed within a session, matches appended [F, `04-design.md` section 3; HYP-0009]. The central operation, appending discovered definitions after the prefix, **has not been run end to end**: the studies' A1 uses meta-tools with search results returned as text, PS and H declare predicted tools up front, A0's S holds the array constant, and appending to the tools array rewrote 65% of the prompt on GLM-5.3 [F, `04-design.md` correction of 2026-11-10; `MAIN-STUDY-PROTOCOL.md`]. **F2b** swap or shrink mid-session: unbuilt; removing definitions is not appendable and breaks even only after roughly 240 to 290 remaining requests under stated parameters (L about 50k, w 1.25, r 0.1), a route-dependent figure [R, R2; D6 cache-replay and architectures reviews]. **F2c** the supervisor's staged question cascade: filter by invoker, narrow in steps (1,000 to 10), one question per stage, a filtered tool may be re-added (REQ-O14F-04 to 06; O14 L396-423). V5-R is its reduced form [F, `04-design.md`]; HYP-0002 is the null for the cascade; whether the graph survives the narrowed 21 October scope is open (register N-28) | **Holds, as three objects.** Earlier text (the synthesis, roadmap revision 1) read "the graph" as F2b; the record does not say that |
| F4 is a candidate mechanism | **F4a seeds** (HYP-0016, 0017): own-history recurrence real in sequential tests (+0.15 to +0.30 coverage over others'), but not under a frozen time split for built-in deferred tools (own minus global −0.06, −0.14 to +0.03); net bill effect "small, near zero, sign depends on the size of a tool definition"; adaptive and history-conditioned seeding **not falsified** [F, SWE-chat feasibility assessment section 1 and `D6-SWECHAT-CHALLENGE-RESPONSE.md` items 2, 6, 8, which partly supersede the assessment]. **F4b tool-result handling:** tool results are 21.1% of the Copilot bill and 39.8% of FreeInference prompt tokens [F, D6 round 3 R3-R2; R, R6 for the FreeInference split]; P4 clearing cost x2.06 on short tasks. **F4c history, compaction and resumption:** conversation history is 47.6% of the Copilot bill and 41.8% of FreeInference prompt tokens [as above]; no experiment | **Holds only as three parts.** F4b and F4c have the largest ceiling and no test bed. The earlier "69% and 82%" mixed history with tool results and a token share with a bill share |
| F3 selects or combines | V5-R has a deployment-level rule (graph step S2; `04-design.md` section 3: "Claude Code ships an equivalent threshold"); HYP-0001 (a quantity observable at or shortly after session start predicts whether restriction pays), HYP-0013 (a rule-derived core is not dominated by simple comparators) and HYP-0014 (usage concentrates and transfers to held-out tasks; "precondition of any core rule") are untested. **The supervisors' last word is pre-deployment:** "it should be a task before the query comes ... if you change anything then the whole explicit cache will be lost", "predict from the data set" (N20 L411-450); "for each of the query you need some sort of policy beforehand, and accordingly you will decide which layer you will optimize" (N20 L363) | **Holds.** F3-lite is the comparator and a candidate own method; F3-full (per session or adaptive) needs L-predictability and mechanisms whose ranking reverses |

### 1.2 Five amendments [I]
- **A. Split F1.** *F1c* (cost accounting) is closed enough, with the population caveats above. *F1b* (accuracy and behavioural response to a changed offering) is the open half and gates every mechanism. Logs bound behavioural effects only above about 50% per tenfold change of D [R, D6].
- **B. Split F2 into three objects, and decide which one "the graph" is before anything is built (G0b).** The supervisors' own description (cascade with re-add) is closest to F2c, of which V5-R is the reduced form; F2b is the lead's earlier reading and the form with the narrowest best case. **Correction recorded:** the synthesis section 9 option 2 and section 10 F2 row, and revision 1 of this roadmap, treated F2b as "the staged policy / your novelty".
- **C. Split F4 into three parts** (seeds; tool-result handling; history, compaction and resumption). Seeds are part of F2's first offering (stage 0). F4b and F4c act on a different term of the bill, interact with the cache more than "through shared accounting" (P4 multiplied calls and bills), and are blocked by the scope decision (REQ-U21-12 names only "files not context" and hello-style remarks as illustrations; recovery and resumption are not in it) and by the absence of a test bed with long results.
- **D. Split F3.** *F3-lite* is a deployment-level threshold rule from the billing equation and static variables; it is the comparator any F2 or F4 claim must beat, and per N20 a candidate own method. **Caveat:** a threshold from the billing equation is existing practice (a vendor ships one; industry static-list break-evens of about 25 to 28 tools [R, R2]), which is the supervisor's "evaluating existing methods" test (O14 L221). Its preconditions are HYP-0013 and HYP-0014 (untested) and a threshold conflict (10 to 30 tools in P5 against about 63 to 74 in the pilot extension). *F3-full* needs L-predictability and at least two mechanisms whose ranking reverses.
- **E. Two cross-cutting dependencies.** *Model and route:* H changed accuracy by −0.158 on MiniMax, +0.009 on GLM and +0.061 on DeepSeek; K0 comparisons depend on the assumed cached price; appending to the tools array behaves differently by route. *Accuracy preservation* is a gate on **each** mechanism before any end-to-end test, not only a property of the final study.

### 1.3 Alternative dependency structures considered
| Structure | Idea | Implication | Verdict |
|---|---|---|---|
| **S0** (the human's hypothesis) | F1 → {F2, F4} → F3 | Foundation, then mechanisms, then selection | Right in outline; hides that F3-lite is upstream, that F2 and F4 are three objects each, and the two cross-cutting dependencies |
| **S1 ceiling-gated ladder** | Each component passes its own best-case ceiling before integration | Free arithmetic before any run | **Adopted as the entry test, for the typical regime only.** D6's own limit: repricing "fails to settle sign inside the large-D corner", and the human warned that a mechanism marginal under observed trajectories may change search frequency, retries, accuracy or completion (INT-T-109). A ceiling can close a mechanism in a regime where the ceiling is below the behavioural allowance; it cannot close it in the large-D corner |
| **S2 two levers, one ledger** | Definitions lever (F2, F4a, F3) and results lever (F4b, F4c) are different terms of one bill | Decide which lever(s) are in scope | **Adopted as the top-level split** |
| **S3 selection first** | F3-lite first: find the regimes with no-model answers, then study mechanisms only where one is needed | Write the simple rule | **Adopted as the order inside the definitions lever** |
| **S4 parallel independent** | All directions at once | Nothing blocks | Rejected: the pattern that produced the convergence problem |

**Recommended structure [P]:** S2 at the top, S3 as the order inside the definitions lever, S1 as the entry test in the typical regime, with the two cross-cutting dependencies (E).

```mermaid
flowchart TD
  G0a["G0a human-only decisions: accuracy standard, naming, timeline, D6 round 4, ledger, AC-3, logging date"]
  G0b["G0b with supervisors: which object, what the graph is, call-count lever"]
  F1c["F1c cost accounting (closed enough)"]
  PW["Power parameters reconciled (free)"]
  F3l["F3-lite rule written in advance, threshold reconciled (free)"]
  L["L-predictability, out-of-sample rule test, recovery turns (D6 round 4, optional, free)"]
  HM["Older hypotheses mapped (free)"]
  F2a["F2a append mechanism: untested end to end"]
  F2x["F2b swap/shrink and F2c cascade: ceiling memo, typical regime only"]
  F4["F4a seeds, F4b results, F4c history: scope and a test bed"]
  F3f["F3-full: only if L predictable AND mechanisms reverse"]
  G1["G1 free feasibility closure (no runs)"]
  G2["G2 at most one experiment authorised"]
  W["Write-up"]
  G0a --> PW
  G0a --> F3l
  F1c --> F3l
  F1c --> PW
  G0b --> F2x
  G0b --> F4
  PW --> G1
  F3l --> G1
  L --> G1
  HM --> G1
  F2x --> G1
  F4 --> G1
  F2a --> G1
  G1 --> G2
  G2 --> W
  F3l --> F3f
  L --> F3f
  G1 --> F3f
  F3f --> W
```

### 1.4 What follows from the structure
| Class | Items |
|---|---|
| **Prerequisites of others** | G0a (accuracy standard) gates every sizing; G0b (object) gates F2b/F2c, F4 and F3-full's scope; F1c gates all and is done; F3-lite gates the claim that any mechanism adds value; L-predictability gates F3-full |
| **Independent of each other** | The definitions lever and the results lever; D6 round 4 and the lead's free items; F3-lite and the F2a component studies |
| **Need only preliminary feasibility evidence** | F2b and F2c (a best-case ceiling, typical regime; anchor A not closable by arithmetic), F4b and F4c (a read-only check of the existing benchmark register; recovery turns in logs), F3-full (L-predictability and the out-of-sample rule test) |
| **Cannot be finalised until earlier questions are resolved** | The thesis claim and framing (G0b); a margin and population (G0a, power reconciliation); the form of F3 (G1); any end-to-end test (G1, G2); the contribution statement (G2) |

---

## 2. Closing is not proving: closure types and the reopening rule
- **C+** closed, positive within stated limits. **C−** closed, negative or bounded (the effect is below a stated ceiling or the mechanism does not pay in the regime tested; "a negative result is still a thesis"). **C0** closed, inconclusive (wide interval, and no feasible further study would change a consequential decision). **P** parked, with a trigger. **X** eliminated.
- A closed investigation reopens **only** on new evidence (named), a consequential methodological flaw (named, with its effect), or a dependency that requires reconsideration. Section 7 applies this to the lead's own work. Closing an investigation does not change a hypothesis status; statuses change only on the human's word (H5).

---

## 3. The programme ledger

Ids are this document's. Owners: **L** lead, **D6** the independent D6 owner (reached only by a file the human passes on), **H** the human, **S** the supervisors.

### 3.1 Sufficient evidence to close (14)
| Id | Investigation | Evidence and limits | Type | Reopens if |
|---|---|---|---|---|
| W-01 | Cost-side observational programme (D6 rounds 1 to 3d: FreeInference, Copilot, TraceLab; shares, ceilings, mutation 1.0 to 1.3%, cached share after gaps, regime map) | Audited six times; confirmatory splits; free-gateway, mostly open-weight population at proxy prices; regime map validated in-sample as a share only; large D observable only in FreeInference (one account holds 229 of 240 tool sets); no deferral harness identified | **C+ / C−** (bounded) | a corpus with several accounts at D of 26k or more, an identified deferral harness, or a flaw in the 5% share |
| W-03 | University API reading and probes (P0) | HYP-0020: the falsifier did not occur on six models; a discount is unobservable, so bills stay in reference units | **C+** | provider documentation of cached prices |
| W-04 | Probes R1 to R3 (offer all 469 against subset) | All tools cost 2.2 to 2.6 times the subset on MiniMax; about 1.5 on GLM | **C+** | none |
| W-05 | P3 uninstructed search and stop rule | Models search unprompted; stop rule cut wasted requests 32 to 48% (in-sample). V5-R17's tools-array form of the stop is untested (`18-e2e-readiness.md`; `OPEN-TASKS` section 1) | **C+ with a caveat** | the end-to-end items a to c of V5-R17 are authorised |
| W-06 | P2 and P2b fixed-prefix offering | Cache kept; no accuracy difference for most arms; gpt-5-mini +0.117 (+0.033 to +0.217) | **C0**; **HYP-0018 stays `proposed` at the human's word (INT-T-044: "donot close it we moght need more eviddenve")** | a design that can resolve small effects |
| W-07 | P1 role memory | About one search saved per session; bill estimates −16%, −5%, +16% with every interval including zero [R, R6]; falsifier "not decided for role memory"; per-user memory loses on gold | **C0** for role memory, **C−** for per-user memory on gold | real returning-user data with outcomes |
| W-08 | P4 clearing old tool results | x2.06 on short tasks (x2.66 where it fired); accuracy difference not detected; long results untested | **C−** on short tasks; the long-result question is F4b (W-21) | a long-result test bed |
| W-09 | AppWorld comparative studies (main, DeepSeek, group B complete-case, D4 two passes, D5 held-out, K0 on GLM) | Designs 0.16 to 0.41 of all tools in reference units; PS, CA and the stand-in H against A1 unresolved; K0 comparison depends on the cached price | **C0** | a built staged arm or a changed accuracy standard |
| W-10 | A0 (stand-in H on DeepSeek, 57 dev tasks x 2) | Bill ratio 0.82 (0.69 to 1.01), 0.93 if the refused attempt counts; accuracy +0.061 (+0.009 to +0.123): no loss shown, not "maintained"; exploratory | **C0** | W-24 is authorised |
| W-11 | Requirements trace, power, estimands, synthesis (INT-T-114) | Reports R1 to R5 filed; synthesis rev 2 challenged; residuals are W-16 and the naming of B (a decision) | **C+ as analysis** | none |
| W-12 | SWE-chat (acquisition, suitability, feasibility, challenge response) | Not a policy-evaluation environment as it stands, but the lead's later response **withdraws the blanket rejection**: direction B survives as a conditional design and D as a staged option; seeding accounting small, near zero, sign depends on definition size; adaptive seeding not falsified; the "net −0.4% to +0.1%" figure is the lead's audit-note figure, not found in a committed SWE-chat document (the response gives other ranges) | **C0** for seeds; B conditional and D staged parked (W-30) | adaptive-rule accounting is extended |
| W-13 | ReAct re-send assessment | Prefix re-read was 66% of the all-tools bills; the number of model calls was never analysed as a lever; the supervisor question "is reducing calls in scope" is unanswered | **C+ as assessment**; the scope question is H12 | scope answer |
| W-14 | Executor investigation | Closed by the human (WD-069, INT-T-025) | **C** | the human or the supervisor reopens |
| W-15 | Literature, landscape and benchmark searches (13, 14, 15, 17; D6 benchmark searches) | No new search authorised; prior art for joint pre-execution selection "not found" in 6 snippet-level searches | **C+** for the landscape, **C0** for F3's novelty | a named gap |

### 3.2 Need one specific remaining step before closure (4)
| Id | Step | Owner | Closes |
|---|---|---|---|
| W-16 | Reconcile the stand-in's run-to-run variance (0.027 or 0.061) in R3's script on existing per-task vectors | L | every sample-size table (document 19 section 4; synthesis section 5) |
| W-17 | D6 round 4: **Q1** (can start-of-session variables predict L, discoveries, event counts), **Q2** (how would a rule defined from realised behaviour perform on sessions not used to define it: the observational out-of-sample test of F3-lite), **Q3** (recovery turns), **Q4** (ranked value of further observation). A one-page "no change" note is an acceptable outcome | D6 (the human passes the brief) | F3-full's per-session form; F3-lite's out-of-sample check; F4's observational anchor; D6's cost-side workstream |
| W-18 | **F3-lite, including W-02 (break-even economics):** write the rule in advance (inputs, thresholds, fallback); resolve the 10 to 30 tools (P5 on GLM with client deferral) against about 63 to 74 tools (pilot extension, oracle-complete catalogues, interpolation with 2 to 5 clusters) difference on one comparator **from existing data if it allows**; state the evaluation plan on units not used to define it; check HYP-0013 and HYP-0014 against what exists. If existing data cannot settle the threshold, the existing candidate is document 19 Option B (catalogue dose-response, about 7,200 requests, about a third of the quota; not authorised) | L, reviewed by design-challenger | W-02; the F3-lite comparator and candidate own method |
| W-19 | **Ceiling memo for F2b and F2c, typical regime only** (arithmetic from D6 shares, observed D of 26k or more where available, mutation cost, break-even, behavioural allowance); it **states that the large-D corner and AppWorld cannot be closed by arithmetic**; it **measures the effective D per AppWorld arm** (K0 exposes all 469 definitions, about 71k tokens at about 152 per definition [R, R6]; A1, PS and H expose a few). Only if G0b puts swap, shrink or the cascade in scope | L, reviewed by design-challenger | F2b/F2c in the typical regime: either a regime where it can win, or **C−** there; the large-D corner stays open |

### 3.3 Blocked by a scientific or scope decision (9)
| Id | Investigation | Owner of the unblocking | Blocked by | Preliminary evidence that unblocks |
|---|---|---|---|---|
| W-20 | End-to-end test of a built staged policy (implementation, Option C cache probe about 1,000 requests, contemporaneous paired study) | H, S | G0b object; W-16; W-19 | the ceiling memo and the sizing |
| W-21 | F4b and F4c: storage, recovery, compaction and resumption | H, S | G0b (requirement or illustration); no test bed | W-17 Q3; a read-only check of the benchmark register (17, D6 benchmark searches) for long tool results with executable scoring (AC-3 item v) |
| W-22 | Seeds with real returning users (HYP-0016, HYP-0017) | H | no real multi-session user data with outcomes; REQ-J22-01 requires memory to be "tested properly", so parking is a **choice against that requirement and the human's** | W-12's adaptive-rule accounting |
| W-23 | A population for margin 0.05 (test_normal, a constructed family, another benchmark) | H | G0a accuracy standard and the held-out decision | W-16 |
| W-24 | A0b: contemporaneous re-run of the stand-in and A1 on the 57 dev tasks (at most about 3,700 requests; margin 0.10 at 76 to 85% power; bill unresolved) | H | G0b: whether the stand-in is an object of the claim at all | W-20's framing |
| W-25 | Option C: cache mutation probe on the university route | H | W-20 | none |
| W-26 | Supervisor answers Q-J31, Q-J32, S1 to S5 (open since 22 October) | H sends | the human | none |
| W-33 | Document 19 Option A: full paired study at a chosen margin | H | G0a, G0b; W-16 | W-16 |
| W-34 | Document 19 Option B: catalogue dose-response (about 7,200 requests) | H | W-18 not settled from existing data | W-18 |

### 3.4 Parked or eliminated (6)
| Id | Item | Disposition | Trigger |
|---|---|---|---|
| W-27 | Group B addendum (33 missing KS-120 tasks) | **X**: the pinned provider left OpenRouter; no decision depends on it | none |
| W-28 | Behavioural-channel experiment by designed variation of D (D6's LD proposal) | **P**: paid, large-D regime | W-20 on a large-D route |
| W-29 | SWE-chat direction B (conditional design) and D (staged option); the D-F reconstruction pilot ("remains unauthorized for now ... does not mean that executable reconstruction should be abandoned", INT-T-109) | **P** (not eliminated) | adaptive-rule accounting (W-12) says seeds could matter, or G0b puts F4 in scope |
| W-30 | Large-catalogue MCP environments (D-E: "keep benchmark selection open"), thinking-level test, cold-start write term, allow-list-only arm, Executor baseline, `17` section 9, workbook items, Q-U15, Q-U25, Q-U27 | **P** | AC-3 item v; G0b |
| W-31 | Null-semantics outward question; further FreeInference or Copilot reanalysis for its own sake | **P** (null semantics: one outward question); **X** (reanalysis) | a named decision that depends on it |
| W-32 | The lead's old to-do list (`ops/OPEN-TASKS.md`) | superseded here for research items; housekeeping stays for the human | none |

**Not a ledger item but a dated decision:** D-C (local content-free logging of the human's own sessions) was approved by the human on 5 December; it cannot be backfilled, so the open question is **when it starts** (H7). The volunteer-cohort ethics route stays parked.

### 3.5 The older hypotheses (HYP-0001 to HYP-0014): where they sit [I; from titles and front matter, no result blocks exist; no status change proposed]
| Hypothesis | Concerns | Where it sits now |
|---|---|---|
| 0001 runtime-observable regime gate | F3-full | untested; W-17 Q1 and Q2 |
| 0002 single selection step not dominated by a cascade (the null for the staged graph) | F2c | untested; no cascade was run; blocked by G0b |
| 0003 unused price of an append-only recovery path small | F2a | search overhead measured in P3 and P5; append mechanism untested (W-05 caveat) |
| 0004, 0010 models search when a needed tool is absent; prompted against unprompted | search | tested by P3 (W-05); successor HYP-0019 |
| 0005, 0008 fewer tools does not imply lower cost; billed difference follows the hit-rate differential | cost regimes | addressed by W-01, W-02, W-04, W-09 |
| 0006, 0012 a system-side trigger against model initiation; prevalence break-even | search trigger | left out of V5-R's default (V5-R07); parked |
| 0007 a stable restricted surface keeps its cache hit rate | cache | consistent with W-03 and W-06 |
| 0009 add-only exposure adequate | F2a against F2b | open; route-dependent; blocked by G0b |
| 0011 recovery pays above some prevalence of reference-misses | F2, F4 | parked |
| 0013 a rule-derived core is not dominated by simple comparators | F3-lite | untested; W-18 |
| 0014 usage concentrates and transfers to held-out tasks | precondition of F3-lite | D6 recurrence is by person, not task; W-18 and W-17 Q2 |

---

## 4. What stays active now

| | AC-1 Decisions | AC-2 D6 round 4 (optional) | AC-3 Lead's free items |
|---|---|---|---|
| **Owner** | G0a: the human alone. G0b: the human with the supervisors; the lead prepares the questions | D6 (the human decides whether to pass `inputs/d6/D6-ROUND4-BRIEF-2026-12-06.md`; Q1 to Q4) | The lead; design-challenger reviews (ii) and (iv) |
| **Depends on** | Nothing for G0a; G0b needs the supervisors | Nothing (window ends 2026-12-19) | (i), (ii), (iii) need G0a only; (iv) needs G0b; (v) nothing |
| **Objective** | Fix the accuracy standard, naming, timeline and ledger now; then which object the thesis claims and what "the graph" is | L-predictability; the out-of-sample test of a rule; recovery turns; ranked value of further observation | (i) the variance convention; (ii) F3-lite rule, threshold and evaluation plan; (iii) older-hypothesis mapping read in full; (iv) F2b/F2c ceiling memo; (v) read-only check for a long-result test bed |
| **Closure criteria** | Written decisions, each recorded from the human's words as a requirement; supervisor answers if obtained | A report on Q1 to Q4, or a one-page note that no further work would change a decision; either closes D6's workstream | One reconciled (Vp, Vw) with the script; a rule document; a mapping with a proposed disposition each; a ceiling table or "out of scope"; a yes or no with the benchmark named |
| **Decision it supports** | The path (section 6); which blocked items are released and which end | Whether F3-full per session can exist; whether F3-lite's rule transfers out of sample; whether F4 has an observational anchor | Which margins are feasible on which pool; the rule that is tested; whether F2b/F2c is worth building in the typical regime; whether F4 can be tested at all |
| **Deliverables** | 12 decisions (section 8) | 4 answers | 5 documents or memos |
| **Limit** | G0a now; a G0b date set by the human (H11) | Ends 2026-12-19; no API, no money | Two weeks of lead time; no API, no experiment; **the human authorises it (H6)** |
| **If it comes out the other way** | A different path | Predictable L: F3-full gets a workstream; unpredictable: closed C− | A regime where swap or cascade wins: W-20 is proposed for decision; none in the typical regime: F2b/F2c closed C− there |

[I] AC-2 and AC-3 (i), (ii), (iii) are needed on **every** path, so waiting for the supervisors' answers to G0b loses nothing. Nothing else is active. The lead will not start a new investigation without an authorization and a ledger entry.

---

## 5. Decision gates

| Gate | Needs (evidence or decision) | Decided by | Becomes possible |
|---|---|---|---|
| **G0a Standards and housekeeping** | H1 to H8 of section 8 | The human alone, now | Sizing under one standard; the free items start; D6 is passed the brief |
| **G0b Object and graph** | H9, H10, H12 and the supervisors' answers to Q-J31, Q-J32 (open since 22 October), or a **default** the human sets for a date they choose (H11) | The human with the supervisors | One path (section 6); release of the blocked items that belong to it; termination of those that do not |
| **G1 Free feasibility closure** | AC-2 and AC-3 closed (or AC-2 declared not requested); the sizing under G0a's standard (the "resolvable effect size" is undefined until H1 is answered) | The lead proposes; the human accepts | For each candidate mechanism, a best-case saving against the resolvable effect size; closure without a run **only in the typical regime** (never for the large-D corner); one named candidate experiment, or none |
| **G2 One experiment** | A protocol with predictions, margin or grid, route, budget, analysis and code hash before the first request; the reading grid; explicit authorization. On the open route the remaining quota is 21,669 requests at about 151 per hour (about 144 hours) [R, R3 from A0's ledger] | The human | **At most one** study; the path decides which |
| **G3 Close and write** | The pre-declared reading applied; every ledger item closed or parked; the contribution statement mapped to its evidence | The human, with the supervisors | Writing. Time: the 18 February date (about 10.5 weeks from today) and the 22-week limit are the student's statements; what they mean is not recorded [U] (H3) |

---

## 6. From the gates to a defensible contribution

**Three paths with the same columns; the human decides at G0b, with the supervisors. By D-G the final form of the contribution is left to the research.**

| | **P-A Decomposition and a pre-declared rule** | **P-B A staged policy** (F2b swap or shrink, or F2c cascade) | **P-C The results lever** (F4b tool results; F4c history, compaction, resumption) |
|---|---|---|---|
| **Object** | Measured decomposition of when exposing fewer definitions pays, a rule fixed in advance (F3-lite), V5-R's components, honest estimates | The policy the supervisor called "the graph" (read as a cascade with re-add) or a swap policy | The supervisors' 21 October scope: storing tool results, selective recovery, resumption |
| **Needs** | AC-2, AC-3; at most one confirmation of the rule on units not used to define it; W-18 from existing data **or** Option B (about 7,200 requests, about one third of the quota) | G0b names the object; W-19 finds a typical-regime case or the large-D corner is argued in; W-16; then Option C (about 1,000 requests) and a contemporaneous paired study (up to a few thousand requests) | G0b makes it a requirement; a test bed with long results and executable scoring (none identified [U]); a plain-text store first for memory (REQ-O21-09; tool-result files are REQ-O21-05) |
| **Main obstacle** | The own-method claim is modest: a threshold from the billing equation is existing practice (O14 L221: evaluating existing methods "doesn't work"); **no accuracy-preservation claim beyond the AppWorld estimates** (D6 round 3: accuracy "not supported") | Narrow best case in the typical regime (about 240 to 290 requests to break even on removal, route-dependent; pooled ceiling 3 to 5%); H's accuracy effect depends on the model; **bill not resolvable below about 15 to 20% at feasible task counts**; the effective D per AppWorld arm is unmeasured, so "AppWorld is the most favourable regime" is not established | No test bed; scope not decided; P4 cost x2.06 on short tasks and clearing multiplies calls; history interacts with the cache |
| **What failure gives** | The rule loses to a baseline: a bounded decomposition that says where each wins | A negative result in the regimes tested; the large-D corner stays open | An identified gap, stated as such |
| **Supervisors' words for it** | "What works and what doesn't work ... that is actually the novelty ... you have to just sell it" (O14 L250-252); a negative result is a thesis (O14 L382); "before the query comes", from a dataset (N20 L411-450) | "That's the graph ... that is your novelty" (O14 L423); "don't implement anything" (O14 L427) | Scope "memory and tool calls only" (REQ-O21-01); validate with a plain text file and "don't engineer it" until a large repeated experiment (O21) |

**The lead's reading [I].** The evidence is strongest for the cost decomposition and says almost nothing about accuracy for any mechanism; the supervisors' latest word (N20) points at a pre-deployment policy, which fits P-A; the earlier "your novelty" (O14) points at the cascade, which P-B would have to define first; P-C has the largest ceiling and no test bed. **P-A is the path with the fewest unresolved dependencies, which is not the same as the path the evidence selects, and it is also the cheapest, so the lead flags the risk of choosing it for that reason.** The three active workstreams are needed on all paths, so the choice can wait for the supervisors. **What would make the lead recommend P-B or P-C:** the supervisors state that the staged policy or tool-result handling is the thesis; W-19 finds a typical-regime case where it wins by more than a feasible design can resolve; or AC-3 (v) finds a test bed.

---

## 7. Where the lead reconsidered closed work (the reopening rule applied)
| Item | Reason (kind) | Scope of rework |
|---|---|---|
| Stand-in run-to-run variance in R3 (0.027 against 0.061) | A consequential methodological conflict inside a report that sizes every later study | One script run on existing vectors (W-16); no study is re-run |
| Synthesis and roadmap revision 1 wording of "the staged policy" | A dependency that needed reconsideration (three objects; V5-R append-only; the supervisor's cascade) | Corrections recorded here and in WD-137; a pointer in the synthesis |
| W-12 and the seed ledger: the lead's own earlier "rejected" wording | New evidence: the lead's own later challenge response withdrew the blanket rejection | The ledger now cites the response |
| A0 results JSON field `requests_per_task` counts HTTP 429 rows | A minor field flaw, already flagged | A one-line caveat; no re-analysis |
No other completed investigation is reopened. W-09 and W-10 are **not** re-run to gain precision.

---

## 8. Decisions for the human (a recommendation is the lead's reading, not a choice)
**G0a, the human alone, now**
1. **H1 The accuracy standard.** Estimation-only (INT-T-022) or a margin; target the AppWorld pool or AppWorld-like tasks in general; whether test_normal may be opened. *Recommendation:* estimation-only with intervals at 0.10 and 0.075; 0.05 is "not reached at the central estimate" (187 to 351 tasks against at most 147), not chosen for convenience.
2. **H2 The name "B".** Retire the bare letter for three named quantities (R4). *Recommendation:* yes.
3. **H3 The timeline.** What 18 February and the 22-week limit mean; how many weeks of research remain. Computable facts: today to 18 February is about 10.5 weeks; the quota is about 144 hours of requests at the observed rate. *No recommendation:* only you know.
4. **H4 D6 round 4.** Pass the brief (Q1 to Q4). *Recommendation:* yes; it is free and ends 2026-12-19; if not passed, F3-full per session is parked.
5. **H5 The ledger.** Accept the dispositions of section 3 as a set, or name the ones you veto. Annotations proposed, **no status changed**: HYP-0018 stays `proposed` (your INT-T-044); the 14 older hypotheses stay `proposed` and are mapped in 3.5; parking seeds with real users (W-22) is against REQ-J22-01 and is your choice.
6. **H6 Authorise AC-3** (five free items, no API, no experiment, two weeks). *Recommendation:* yes.
7. **H7 When local logging of your own sessions starts** (D-C, approved on 5 December; it cannot be backfilled). *Recommendation:* as soon as the design is installed.
8. **H8 Pushes.** `v5-roadmap` stays local; merge into `v5-audit` only on your word.

**G0b, with the supervisors**
9. **H9 The claimed object** (P-A, P-B, P-C or a named combination). The answer to Q-J31 settles it; you decided on 5 December that the contribution stays open (D-G).
10. **H10 What "the graph" is:** V5-R's append-only graph (F2a), a swap or shrink policy (F2b), or the staged question cascade with re-adding (F2c; HYP-0002 is its null). Whether it survives the narrowed 21 October scope is register N-28.
11. **H11 What to do if the supervisors do not answer** (open since 22 October): a date after which the lead proceeds under a stated default, or no default.
12. **H12 Whether reducing the number of model calls and a native code-agent baseline are in scope** (open since 9 November). *No default:* the prefix re-read was 66% of the all-tools bills, so excluding the call-count lever excludes the largest lever in the AppWorld bills; the lead recommends putting the question to the supervisors.

---

## 9. Limits and unknowns
[U] Whether the supervisors accept P-A's own-method claim; what "the graph" means to them. [U] The meaning of the 18 February date and the 22-week limit. [U] Whether a test bed with long tool results exists in the register (AC-3 v). [U] D6's answers to Q1 to Q4. [U] R3's variance convention. [U] Whether append works as V5-R specifies on any route (the studies did not run it). [I] The dispositions rest on the lead's reading of documents and on reports it did not re-run; the older-hypothesis mapping is from titles and front matter. The F4b and F4c token and bill shares are corpus ceilings, not savings.

---

## 10. Changes against revision 1 (response to the challenge R6)
| R6 finding | Applied |
|---|---|
| 1 "the graph" is a cascade, not F2b | F2 split into F2a, F2b, F2c; correction recorded (1.1, 1.2 B, section 7); H10 added |
| 2 N20 omitted | Quoted in 1.1 (F3), 1.2 D and section 6 |
| 3 F2a overstated | Relabelled: append untested end to end, route-dependent (1.1; W-05 caveat) |
| 4 "no corpus at D 26k" | Corrected in 1.1 and W-01 (48 accounts, 5.6% of requests, caveats) |
| 5 SWE-chat superseded assessment | W-12 now C0 for seeds; B and D parked, not eliminated (W-29); the unverified −0.4% to +0.1% figure flagged |
| 6 D-G, D-C, D-E | P-A reframed; D-C a dated decision (H7); D-E parked with a trigger |
| 7 hypotheses | Older 14 mapped (3.5); HYP-0018 not closed (INT-T-044); parking seeds named as a choice |
| 8 steering | Three paths with identical columns; P-A's obstacles stated; O14 L250-252 added; "where the evidence is" removed |
| 9 69% and 82% | Replaced by 21.1% and 39.8% (tool results) and a separate history row (F4c) |
| 10 ceiling closure | Restricted to the typical regime; the large-D corner is not closable by arithmetic |
| 11 AppWorld as anchor A | Removed; the effective D per arm is to be measured (W-19) |
| 12 to 15 W-07, W-02, break-even, O21 | W-07 C0; W-02 merged into W-18; parameters stated; O21 reference corrected to REQ-O21-09 and REQ-O21-05 |
| 16 H4 (now H12) | No default; the lead's reasoning stated |
| 17 to 20 wording, G0, AC-3, Q2 | Applied: G0a and G0b; AC-3 authorisation (H6) and its five items listed; Q2 kept |
| 21 diagram | Edges corrected |
| 22, 23 "closed", "validated" | 14 closed with caveats; "validated" restated as in-sample share |
| 24 options A and B | W-33, W-34 added |
| Minor | Owner column added to 3.3; W-15 C0 for novelty; G1's effect size tied to H1; A0 figures labelled as derived from R3 |
