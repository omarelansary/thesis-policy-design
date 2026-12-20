---
type: "design-draft"
status: "DRAFT for supervisor discussion, 2026-12-20 (lead). A proposal: nothing here is approved, final or independently audited. Every number is copied from the record named beside it; if they disagree, the record wins."
authorization: "AUTH-091; INT-T-170"
---
# Candidate contributions and the claims each can bear

**Purpose.** For the supervisor discussion: which results we could stand behind today, under which conditions, and what is still open. Reader: a supervisor who knows agent systems and tool use but has not followed our records. The decision it should enable: which contribution the thesis is built around. Labels: [F] stated in a record, [O] our observation, [I] interpretation, [U] unknown.

## 1. Setting in six lines
- **Task and benchmark.** AppWorld `test_challenge`: 139 scenarios, 417 tasks, executable success checker, about 470 tools in 9 apps (5 apps appear in our training tasks; the other 4 are unseen).
- **Default (A1).** The agent sees 17 fixed tools and finds any other by a search call, then calls it through a wrapper. No other tool definition is in its prompt.
- **Policy (predictive exposure).** At the start of a task, one model call reads the task text and declares about 9 tools; their definitions are appended as text, so the model calls them directly. Search remains as the fallback. Decided: once per task, by an LLM predictor, from the task text only. A failed prediction costs a search turn, not a failure.
- **Bill.** Per request: (prompt tokens − cached) + 0.08 × cached + 4 × output tokens; summed over all requests of a task, predictor call included. Ratios are sums over matched tasks, with scenario-clustered bootstrap intervals (2,000 draws). Estimation only; no accuracy margin has been chosen.
- **Frozen test.** One pass, 14 to 18 December, three open-weight models (DeepSeek-V4.1-Flash, gpt-oss-120b, GLM) on the university route; arms interleaved in chunks so contrasts are same-time. Analysis frozen before the data (`inputs/rq/results/HELDOUT-RESULTS-2026-12-18.md`).
- **Not tested.** Another benchmark, a vendor-hosted route, real users, tool results and history.

## 2. Candidate contributions

### C1. A cost-accounted, cache-aware, frozen held-out evaluation of predictive exposure against search-on-demand (core)
| | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| Bill, policy over default | 0.919 [0.868, 0.975] | 0.904 [0.817, 1.006], not resolved | 0.709 [0.634, 0.792] |
| Success, policy minus default (corrected grading) | +0.022 [−0.012, +0.054] | +0.074 [+0.012, +0.137] | +0.432 [+0.360, +0.504] |
| Requests per task, policy over default | 0.786 | 0.738 | 0.375 |
Source: `inputs/rq/results/HELDOUT-RESULTS-2026-12-18.md`; corrections and requests in `HELDOUT-ANALYSIS-2026-12-19.md` (sections 4, 8). [F]
- [O] The saving is fewer requests, not cheaper ones: each policy request costs about 10% more (DeepSeek), and the predictor is 6.2%, 7.2% and 4.9% of the policy's bill.
- [O] On DeepSeek and gpt-oss the removed requests are search turns. On GLM the default fails by looping at login in 55% of held-out tasks; the policy's accuracy gain is a rescue from that failure, and it halved from the development estimate (+0.867 to +0.432).
- **Can bear:** "on this benchmark, route and these three models, exposing a predicted subset is cheaper than search-on-demand by about 8% (DeepSeek, resolved), probably cheaper on gpt-oss, and about 29% cheaper on GLM, without a loss of success we could detect."
- **Cannot bear:** equivalence or non-inferiority (no margin); generality to other benchmarks, vendor routes or real users; a claim for gpt-oss alone.
- **Conditions that matter.** (i) The DeepSeek ratio moved 0.98, 0.92, 0.87 over the thirds of the run, and the same configuration cost about 40% more on another day: only same-time contrasts are valid (analysis note 16.1, section 14). (ii) The DeepSeek saving also holds under the corrected place-order check, 0.897 [0.840, 0.959]; this correction is post hoc and both versions are on record. (iii) The frozen decision rule (pol against exposure alone) was not met: 0.973 [0.918, 1.037].

### C2. Where the bill goes, and why a saving can be small (supporting)
[O] Search and its result tokens are the part a seed source can remove: 12.8% [10.7, 15.0] of the policy's DeepSeek bill, 4.9% gpt-oss, 5.8% GLM (note 16.6). Perfect, free extra seeds would give 0.872, 0.951 and 0.942 of the policy bill. [I] Any addition on top of the policy (memory, a companion list, a better predictor) has a ceiling of a few percent up to 13%, with behaviour held fixed; this is an order of magnitude, not a bound (the replay reproduces only part of the policy's real effect, 16.5). Larger bill terms, not yet addressed: tool results (about 21% of one real log's bill and 40% of another's prompt tokens) and conversation history, against about 5% for definitions (from the external handover section 4.2, unchecked against the D6 records).

### C3. Changing the tool array loses the cache; appending text keeps it (supporting; partly prior art)
[F] Stage A: text-appended definitions keep the cache; tool-array changes lose it, completely on gpt-oss (`inputs/e0e1a/STAGE-A-RESULTS-E0-E1A-2026-12-07.md`). [F, prior art] Vendor documents and Lumer et al. (arXiv 2601.06007) state that a changed tool set invalidates the cache. [I] The new part is the controlled measurement of what it costs for dynamic tool loading against search-on-demand, on open-weight models; the statement itself is not new. Limits: two models, one serving route.

### C4. Negative and bounded results, with their evidence (supporting; kept open)
| Mechanism | What was found | Status |
|---|---|---|
| Execution control (runaway guard) | Development: 14.8% [2.6, 27.1], 0 of 660 successes lost. Held-out: policy over exposure alone 0.973 [0.918, 1.037]; replay saves 3.75% [2.1, 5.6] at a cost of 9 of 339 successes. Capped tasks were 43% of the default's bill in development, 24% held out | Deferred; reopening conditions in the map |
| Fixed (static) tool list | Top-9 list covers 0.18 of the tools used (predictor 0.755); on GLM against a same-day default: bill 1.09 [0.83, 1.38], success +0.18 [+0.05, +0.32] | No gain shown on unseen apps; cross-day against the policy, indicated only |
| Cheaper (reasoning-off) predictor | Predictor bill falls to 0.19 of its former cost; whole bill 1.023 [0.942, 1.111] | Unresolved; no saving shown |
| Memory seeds | See C5 | Pilot running |
Source: note sections 5, 16.2, 16.3, 16.5. All follow-up runs reused the held-out tasks and are exploratory.

### C5. Memory of a user's earlier tools (conditional; result pending)
[F] Pilot P (separate worktree, `v5-memory-phase`) compares a user's own history with a popularity placebo on constructed users with stipulated habits; DeepSeek-V4.1-Flash, 3,107 planned task-runs, cap $35. The smallest effect it can resolve is about 14% to 29%. [O] Offline, AppWorld has no per-user signal (0.25 against 0.27 for random), and the expected net effect is −3% to +2%. [F] Its interim oracle arm (perfect seeds) gave 1.021 and 0.950 of the plain default (interim, not audited). [I] A result larger than the expected effect would reopen memory on top of the policy; otherwise the thesis reports the ceiling as a bounded negative result. The audit follows the end of the run.

## 3. Claim ledger (what each number is, so none is read as more)
| Claim | Type | Where it holds | Source |
|---|---|---|---|
| DeepSeek policy/default bill 0.919 | measured, frozen | this benchmark, route, time | HELDOUT-RESULTS |
| gpt-oss 0.904, interval includes 1 | measured, unresolved | same | same |
| GLM 0.709 | measured; size depends on the default's failure rate over time | same | analysis note section 4 |
| Saving from removed search turns | observed mechanism | DeepSeek, gpt-oss | note section 4 (bill anatomy) |
| Predictor beats a fixed list | indicated, not controlled | GLM, cross-day | note 16.3 |
| Room above the policy 5 to 13% | order of magnitude, behaviour held fixed | this benchmark | note 16.6 |
| Memory adds to the policy | open | not tested together | pilot P pending |
| Execution control has no function | **not claimed** (not shown in this period and route) | — | map node, deferred |

## 4. The hardest questions we expect, and where each stands
1. *Is 8% worth a predictor?* A resolved saving on one model and about 30% on GLM; it is a modest contribution on its own. Open: the accuracy standard (G0a) and the claim's object (G0b) decide whether a modest saving suffices. [U]
2. *Is the default a weak baseline?* GLM's default loops at login; the saving there is partly a fix of a protocol failure. Stated, not hidden (C1).
3. *Does it generalise?* One benchmark, one route, three models. No other benchmark or vendor route was run; commercial spend is not authorized.
4. *Does the predictor only encode the benchmark's habits?* Recall 0.755 on unseen apps (held-out), the model does not depend on training history (policy-internals report). History-only lists fail on unseen apps.
5. *Day-to-day drift?* Valid contrasts are same-time; headline stated as a range; a same-day repeat is the one measurement that would tighten it (not run).
6. *Is memory worth building?* Not shown on top of the policy; the pilot bounds it.

## 5. What we need from the supervisor (decisions, with our lean)
- **Object of the claim (G0b).** Our lean: the cost-accounted comparison of exposure against search-on-demand (C1), with C2 to C4 as bounded results, and memory as C5 only if the pilot warrants it. What changes: whether tool results and history (the larger bill terms) enter the thesis.
- **Accuracy standard (G0a).** Not ours to choose; the claim in C1 is estimation-only until a standard exists.
- **Which follow-up, if any, to pay for:** a same-day default-and-policy repeat on DeepSeek (cost: model requests on the free route) only if "8%" is the headline.
