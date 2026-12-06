# 21. From observation to controlled experiments: what the remaining uncertainties need, and conditional designs (lead, 2026-12-06; INT-T-120, AUTH-071 amendment 9; design on paper only)

**Status.** A proposal for the human. **No experiment, API request, money, pilot, held-out split or push is authorised** (INT-T-120); nothing here selects an object, a scope alternative, a margin or a route. Each experiment becomes a G2 dossier after G0a/G0b and needs the human's explicit authorisation. Labels: [R] stored record (cited), [I] interpretation, [U] unknown, [P] proposal. Scientific necessity (section 2) is stated before and apart from feasibility (section 6). Not independently reviewed (no review is commissioned, INT-T-120).

## 0. What this document does not claim
- **Limited predictability is not falsification.** That session length is not predictable at the start in logged regimes (D6 R² 0.13 to 0.16) says that one *selection input* is weak, not that deferral, staged exposure or selection by regime fail.
- **Small modelled savings are not falsification.** D6's analogue (3.4 to 3.8% before overhead) holds the trajectory fixed, uses one free gateway, and omits behaviour (requests, output, loops), accuracy, route-specific cache architecture and any mechanism built for the purpose; it bounds only the direct token term (roadmap 2.2). The large-definitions corner (where the direct-token ceiling is about 17 to 19% of the bill [R, D6 R-B]) lies outside what it can settle.
- **No observational result is promoted to a finding about a mechanism.** The hypotheses keep their registered status; HYP-0014's "rejected on the corpus" (D6) is recorded as D6's person-level finding, and the falsifier at task level and in held-out tasks remains untested (section 3, E3).

## 1. Operational closure of the observational programme (scientific questions preserved)
Two statuses per item (principle 3); a resource reason is none of the categories.
| Item | Scientific status (what remains open) | Operational status and reason category | Carried by |
|---|---|---|---|
| W-01 cost-side observational programme (D6 rounds 1 to 3d) | shares, ceilings, regime ordering established **for logged regimes**; bill, deferral harness, behaviour, accuracy not established | closed: **answered** (what logs can answer) | ER2 to ER4 -> E1 to E4 |
| W-17 D6 round 4 (Q1 to Q4, R-A to R-C) | session length not predictable at start; regime variable and own history carry the information; sign of a harness-level rule near break-even is account- and overhead-dependent; recovery proxy a hint | closed: **answered** for observation; D6's own Q4: no further observation changes a named decision (**no consequential decision depends on it**) | ER5 -> E2, E5; ER7 -> conditional E7 |
| Q1 predictability of L, discoveries | an input to F3-lite, not its precondition | closed: **answered** | none (a null result) |
| Q2 out-of-sample rule across time and accounts | the regime **ordering** persists; the level of the switch depends on k (unmeasured) and the core | closed for logged regimes: **answered**; the thresholds need the controlled k | E1, E2, E5 |
| Q3 recovery turns | hint only (+0.10 Read share after compaction; arguments unobservable) | closed for backfill: **answered** (cannot be improved from existing logs); forward evidence is the human's own log (cannot be backfilled; **blocked by a named decision**: the human's logging start) | own log; E7 |
| F2a recurrence and cross-session coverage | top-5 earlier tools cover 57% of used tools against 26% random (person-level, same harness) [R, D6] | closed: **answered** at person level; task-level and prospective coverage **not tested** | E3 |
| Add-only prefix retention (37% intact on logged routes) | F2a's cache premise is route-specific | closed: **answered** for logged routes; target route **unmeasured** | E0 |
| Null semantics for providers D, F, G, I, K | bounded (<0.1 point) | closed: **no consequential decision depends on it** | none |
| W-18 observational part (D-01 reconciliation, selection analyses) | bill-structure analyses only; constants (H, Q, K, k) **unmeasured** | closed as analysis: **answered**; constants **blocked by evidence still to be obtained** | E1 |
Reopening rule: a flaw in the data or a new corpus with outcomes (roadmap section 10). The roadmap is not otherwise reopened.

## 2. The four uncertainties as controlled questions (necessity first)
| Id | Uncertainty | Why only a controlled design can resolve it | Terms it bears on |
|---|---|---|---|
| U1 | **Discovery overhead** k: bill of one discovery in request-bills, and what a search triggers (extra requests, loops, retries, reasoning) | logs carry neither the interface nor outcomes; AppWorld's within-arm slope is confounded by difficulty (2.0 and 3.1 request-bills, wide); a floor of about 1 is mechanical | T1, T2 (cache), T3, T4 |
| U2 | **Large-catalogue behavioural effects** (definitions 26k tokens and above; AppWorld all-tools is about 71k tokens [R]) | within-account variation of D in logs is too small (median within-group SD of ln D 0.08; slope +0.088, SE 0.061); the sign of net saving at large D rests on T3/T4 | T3, T4, T5 |
| U3 | **Initial core selection** (size and source of an always-exposed set) | D6's analogue shows the core decides the sign (k\* 0.8, 1.6, 2.7 for 0, 5, 10); coverage was tested person-level, not task-level, and accuracy and behaviour not at all | T1, T3, T5 |
| U4 | **Cache-preserving append architectures** | whether appending leaves the prefix intact depends on route and layout (65% rewritten on one route; intact in 37% of logged add-only events) | T2, then all |

## 3. Experiments (necessary evidence; none authorised)
Common elements (all experiments; **pre-declared, not chosen here**): arms **interleaved in the same run** with randomised order and **per-request cache state recorded**; route pinned and drift monitored (retries per request, repeat variation); tasks with a **validated scorer** (executable preferred; roadmap section 15); **failures, capped and refused tasks inside** the headline A, with B beside it; term-resolved reporting (T1 to T5); estimation-only (INT-T-022) with the accuracy difference reported with its interval against **candidate** margins (0.05, 0.075, 0.10) and no margin chosen; an **internal pilot** with a minimum of clusters and a pre-registered re-estimation rule (variance note: the design quantity is cluster-aware, known only to a factor 3 to 4); the information-availability rule for anything that selects (decision-points note section 2); code and rule hashes frozen before a held-out set is opened.

### E0. Route and cache behaviour under each append architecture (mechanical probe) -> U4
- **Question.** On the route that will be used, what share of the cached prefix survives (a) appending a definition to the tools array, (b) removing one, (c) reordering, (d) appending the definition as text in the message stream with a client-side dispatcher, (e) a vendor-hosted deferral where the route offers one (D-01h), and how does that depend on idle gap?
- **Design.** Deterministic synthetic prompts at three prefix sizes, temperature 0, identical continuation; per request: cached and uncached prompt tokens as billed. No tasks, no accuracy. Candidate architectures (a) to (e) are [I]; which exist depends on the route (the university proxy refuses `allowed_tools` [R]).
- **Tests.** The premise of HYP-0009 (add-only adequate) and HYP-0007 (stable surface keeps its hit rate), which are route-dependent [R, roadmap 4.5]; replaces the 37% and 65% figures with a number for the target route.
- **Outcome -> decision.** (i) Some append layout keeps the prefix (>= a pre-declared share): E4 may test F2a with that layout; (ii) none does: F2a's cache advantage is **absent on this route** (a route-conditional result, not a refutation of the mechanism) and F2b/F2c costs are the relevant ones; (iii) route offers no layout control: E4 is limited to what the route allows and the limit is declared.
- **Dependencies.** A route; no scope or accuracy decision. It is the cheapest evidence-bearing step and a prerequisite for E4.

### E1. Discovery overhead and what a search triggers -> U1 (two layers)
- **E1a mechanical.** Take stored or freshly produced task prefixes at several depths; insert a scripted search turn (fixed query, fixed result) at a fixed point and continue identically. The cost difference per insertion, in request-bills of the same trajectory, is the mechanical overhead (T1 + T2 + one request), by depth, prefix size and cache state. Isolates mechanics from behaviour; no accuracy.
- **E1b behavioural, paired within task.** Same task, same model: (A) **A1** fixed surface plus search, (B) **oracle-complete** surface for that task's needed tools (the KS-style arm of group B), (C) all tools (K0). The overhead is the paired difference in bill and in each term, with searches per task as the dose; failures inside. Within-task pairing removes the difficulty confound that spoils the observational slope.
- **Tests.** HYP-0003 (unused price of an append-only recovery path small; needs the human's margin), HYP-0004/0010 and successor HYP-0019 (models search when a needed tool is absent: forced-absence strata per model); gives k with an interval for D-01 and for D6's break-even k\*.
- **Outcome -> decision.** k below the break-even for the regime: deferral can pay in that regime (continue to E2/E4); above: deferral is **dominated there** for this interface (report as the regime where the rule says expose); interval straddling: the decision is the human's with the interval shown. Output also fixes the constants of rule R-1 (F3-lite) with a source.
- **Dependencies.** E0 for the layout; the effective D per arm measured from first requests (W-19); scorer validated per arm; G0a for precision (not for E1a).

### E2. Catalogue-size dose-response, including the large-definitions corner -> U2 (and ER5c reversals)
- **Design.** Within-task paired contrast across catalogue size N with **real** definitions: AppWorld's native catalogue (469 tools, about 71k tokens [R]) provides graded subsets (core plus distractors from other apps; e.g. 30, 60, 120, 240, 469; KS-60 and KS-120 arms exist in group B [R]). Arms at each N: expose-all-at-N, A1-style deferral, oracle-complete. Tasks x models x passes with the common elements above. [I] The same design extends beyond 469 only with a second real catalogue (an MCP server set), as a generality extension (scope S6).
- **Tests.** HYP-0005/0008 (fewer tools does not imply lower cost; the hit-rate differential decides), HYP-0001/0012 (static regime gate; prevalence break-even), the behavioural term T3/T4 as a function of N (ER4), and whether the ranking of mechanisms **reverses** with N (ER5c).
- **Outcome -> decision.** A measured break-even N\* with interval per model (replacing D-01's inputs and the 10 to 30 against 63 to 74 reconciliation); sign of the behavioural term at large N; whether a deployment-level rule from N and workload is enough (F3-lite, via the held-out half of the sessions) or an in-execution rule is needed (F3-full).
- **Dependencies.** E1 (k) for interpretation; G0a; a model/route that can carry 71k-token prompts at the required throughput (feasibility).

### E3. Initial core selection -> U3
- **Design.** Arms: no core; core of K tools from **training** history (most used); rule-derived core (from tool descriptions or schema, no usage data); size-matched **random** core; oracle core (the task's needed tools); K in a small grid. Training/test split by time and unit of dependence (scenario/app); the rule and K frozen and hashed before the test is opened. Measures: coverage of needed tools, discoveries, bill by term, accuracy.
- **Tests.** HYP-0013 (a rule-derived core is not dominated) and HYP-0014 at **task level** (held-out coverage vs a size-matched random subset; D6's rejection is person-level on logs).
- **Outcome -> decision.** Whether a history-derived or rule-derived core is worth its accuracy and bill; the core size that moves k\* across the sign in D6's analogue; whether "core" belongs in the policy or in the deployment's configuration.
- **Dependencies.** Population with recurrence: AppWorld tasks share apps, so recurrence is constructed (limits: not real users; ER6 stays separate); E1 for k.

### E4. Cache-preserving append (F2a) end to end -> U4, U1, U3 combined
- **Design.** Arms: A1; the E0-admissible append layouts; the K0/KS comparators where the cached price matters; interleaved, paired, cache state per request. The append-layout arm must also record tool-call **format errors**, since definitions in the message stream are not native schemas (an accuracy threat for the constraint form).
- **Tests.** HYP-0009, HYP-0003; the term-resolved memo question of W-19.
- **Outcome -> decision.** F2a as the V5-R component or as a comparator only; whether a cache-preserving layout lowers the bill at maintained accuracy; the entry for the policy's interface. A negative result (no saving, or an accuracy loss) is a result of the thesis.
- **Dependencies.** E0, E1; G0a for the accuracy precision; the thesis object (G0b) decides whether E4 is the central experiment or a component.

### Conditional experiments (the final design depends on the supervisors' scope)
- **E5. Prospective selection test (F3-lite, S3).** Uses the sessions of E2 and E4 as the workload distribution: rule frozen on training sessions, applied to held-out sessions (user/scenario split), against best fixed, hindsight oracle and default. **Needs no extra runs if E2/E4 are run** (the efficient form); if the supervisors want a per-session or in-execution claim, the in-execution variant (wait for the first 5 to 10 requests, then decide; D6: 54% of distinct tools are first called within 10 requests) needs a switch arm and the F2b/F2c cost. 
- **E6. Staged cascade / swap (F2b, F2c; S2).** Only if the supervisors require the cascade: shrink/swap arms with re-add against E4's append-only arm; each swap costs about 4 to 5 request-bills and breaks even only after roughly 240 to 290 remaining requests under stated parameters [R]; design = E4 plus a removal/re-add factor, per-request cache state, and the accuracy effect of removing a needed tool. The append-only form is the minimal case; **not excluded and not selected**.
- **E7. Results lever (F4b, F4c; S4).** Requires a **test bed first** (executability of MCPMark local services, a stratified SWE-bench Verified subset, constructed large-output tasks [R, register]; none piloted). Arms: no management; result cap/truncation; store-to-file with selective retrieval; clearing (P4's x2.06 on short tasks is the warning); resumption by rule-written Q&A vs raw vs summary. Tests ER7, HYP-0011. Forward evidence from the human's own log complements (hashed targets after `PreCompact`).
- **E8. Call-count reduction (S5).** Stop rule / loop control against a native code-agent baseline; P3's 32 to 48% request cut is in-sample on a different harness [R]. Only if S5 says it is in scope.
- **E9. Returning-user memory (F4a, ER6).** Real recurrence needs real users: the human's log (n = 1, accumulating) or access to a corpus with outcomes; **blocked by a named decision/evidence** and not replaceable by constructed workloads for the claim (E3's constructed recurrence tests mechanisms only).
- **E10. Generality (ER8, S6).** Replication of E2/E4 across a second model family, harness or benchmark; its size depends on the generality standard the supervisors state.

## 4. Dependency graph and order [I]
E0 -> E1a -> (E1b, E2, E3, E4) -> E5; E6, E7, E8, E9, E10 branch from the scope decisions. E1a and E0 need **no** decision of the human except the route and an authorisation; E1b, E2, E3, E4 need G0a (precision targets) for the size and the object for which of them are central. **Arms of one contemporaneous run give equivalent evidence for all arms at once**, so E1b, E2, E3 and E4 can share runs where their arms coincide (a design question for the dossier, not a count). Replay or repricing of stored trajectories is **not equivalent** for behavioural terms (roadmap 2.2) and is not offered as a cheaper alternative to E1b to E4.

## 5. Which scope alternative needs which experiment (no alternative is chosen)
| Supervisor decision (short discussion) | Alternative | Experiments necessary | Experiments not needed |
|---|---|---|---|
| S1 contribution | (a) decomposition + pre-declared rule | E0, E1, E2, E5 (E3 optional) | E6 to E8 |
| | (b) built staged mechanism vs best simple baseline | E0 to E4, plus E6 if cascade | - |
| | (c) results/history management | E7 (E0, E1 only as context) | E2 to E4 |
| | (d) combination | union as named | - |
| S2 graph | append-only form | E0, E4 | E6 |
| | cascade required | E0, E4, E6 | - |
| S3 when selection occurs | deployment-level only | E2, E5 (deployment variant) | in-execution arm |
| | + session/in-execution | E5 with the switch arm (E6 costs) | - |
| S4 memory/tool results | requirement | E7 (+E9 for real users) | - |
| | idea to validate first | a plain-text-file pilot inside E7 | full E7 |
| S5 call-count | in scope | E8 | - |
| S6 accuracy/generality | one benchmark, few models | the above on AppWorld | E10 |
| | more models/benchmarks/real users | E10, E9 | - |
S6's accuracy standard fixes the population size of every experiment (variance note: cluster-aware sizes about 56 to 224 tasks in the A0 cell for k = 1 depending on the margin 0.10 to 0.05; pooled larger), not whether the experiment is necessary.

## 6. Feasibility, stated separately (facts; they do not edit sections 2 or 3)
[R, roadmap section 3] The route open without money is DeepSeek-V4.1-Flash on the university API (open-weight only; the proxy refuses `allowed_tools`); observed throughput about 151 requests per hour; the MiniMax/GLM route through OpenRouter is closed (execution route lost; the requirement persists); no money authorised; a long-result bed needs local services or Docker; AppWorld dev has 57 tasks (pool at most 147). Order-of-magnitude requests [I, arithmetic from about 13 to 16 requests per task-run in A0 and the earlier two-arm figures]: E0 a few hundred; E1a hundreds; E1b 57 tasks x 3 arms x 2 passes about 340 task-runs, roughly 4,500 to 5,500 requests; E2 with five sizes x three arms about 57 x 15 x 2 = 1,710 task-runs, on the order of 23,000 to 27,000 requests (about 150 to 180 hours at the observed rate, longer per request at large prompts); E3 and E4 in the same range as E1b each unless arms are shared. **These numbers are not limits and no experiment is dropped, narrowed or underpowered because of them** (principle 2); where the route cannot carry the necessary precision the item is recorded as *execution route lost, requirement persists* with the human informed. Dossiers (question, evidence required, designs compared with equivalence argued, resources, expected value, consequence of not conducting) are prepared per experiment after G0b.

## 7. Hypotheses: what is registered and what is proposed
Existing (registered, statuses unchanged): HYP-0001, 0003, 0004/0010 (successor 0019), 0005/0008, 0007, 0009, 0011, 0012, 0013, 0014 (roadmap 4.5). **Candidate new hypotheses [P], not registered** (registration follows the register's process; falsifiers need the human's margin): H-k (overhead per discovery in AppWorld A1 above the regime break-even), H-N (the behavioural term changes sign with catalogue size), H-core (a history-derived core's held-out coverage exceeds a size-matched random core and moves a task's bill), H-cache (an append layout exists on the route with retained cached share at least a pre-declared level). Each would carry its falsifier in the dossier.

## 8. What the lead needs from the human (decisions, not requests to run anything)
1. Whether the lead may prepare the **G2 dossiers** for E0 and E1a now (they need no scope or accuracy decision; the dossier is paper work and runs nothing). 2. The route question for E0 (which routes may be probed; no money). 3. The supervisors' answers (section 5) when available. 4. G0a. Nothing else blocks the design work; no further investigation is started to remain occupied.
