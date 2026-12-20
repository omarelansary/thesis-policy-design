---
type: "design-draft"
status: "DRAFT v3.1 for supervisor discussion, 2026-12-20 (lead; v3.1 adds the consultant's second reading, section 2.4 and the router bound of analysis 16.9). Novelty audit (section 2) written after reading six papers, then challenged independently by the consultant (`inputs/advisor/convergence-2026-12-20/CHALLENGE-OF-NOVELTY-AUDIT-3166f4c-2026-12-20.md`); their six corrections and one omission are applied here. Claims that rest on sources only the consultant read are marked. A proposal: nothing here is approved or final. Every number is copied from the record named beside it; if they disagree, the record wins."
authorization: "AUTH-091; INT-T-170"
---
# Candidate contributions and the claims each can bear

*The current evidence grade of each contribution (C1 to C5) and what challenges it is kept in the C1 to C5 lines of `ops/RESEARCH-MAP.md`; this draft holds the reasoning, the novelty audit and the claim ledger behind those rows.*

**Purpose.** For the supervisor discussion: which results we could defend today against existing work, under which conditions, and what is still missing. Reader: a supervisor who knows agent systems and tool use but has not followed our records. The decision it should enable: which contribution the thesis is built around. Labels: [F] stated in a record or source, [O] our observation, [I] interpretation, [U] unknown.

## 1. Setting in six lines
- **Task and benchmark.** AppWorld `test_challenge`: 139 scenarios, 417 tasks, executable success checker, about 470 tools in 9 apps (5 apps appear in our training tasks; the other 4 are unseen).
- **Default (A1).** The agent sees 17 fixed tools and finds any other by a search call, then calls it through a wrapper.
- **Policy (predictive exposure).** At the start of a task one model call reads the task text and declares about 9 tools; their definitions are appended as text, so the model calls them directly. Search remains the fallback. Decided once per task, by an LLM predictor, from the task text only.
- **Bill.** Per request: (prompt tokens − cached) + 0.08 × cached + 4 × output tokens, summed over the task, predictor call included. Ratios of sums over matched tasks; scenario-clustered bootstrap intervals (2,000 draws). Estimation only; no accuracy margin has been chosen.
- **Frozen test.** One pass, 14 to 18 December, three open-weight models (DeepSeek-V4.1-Flash, gpt-oss-120b, GLM) on the university route; arms interleaved in chunks, so contrasts are same-time (`inputs/rq/results/HELDOUT-RESULTS-2026-12-18.md`).
- **Not tested.** Another benchmark, a vendor-hosted route, real users, tool results and history; and **loading every tool with caching (K0) was not an arm of the held-out test** (only of the 57-task development study, one pass: the default costs 1.13, 0.97 and 0.79 times K0 when cached tokens cost 0.025, 0.05 and 0.1 of fresh ones, `inputs/deepseek/DEEPSEEK-RESULTS.md`; the sign of dynamic exposure against loading everything flips with the cached price).

## 2. Novelty audit (lead's assessment, corrected after the consultant's challenge)
Sources: six papers read in full text on 20 December through fetch agents (`inputs/advisor/convergence-2026-12-20/PRIMARY-READING-NOVELTY-2026-12-20.md`), plus the consultant's earlier novelty check (`mem:design/package-v5/inputs/mp/evidence/NOVELTY-CHECK-2026-12-18.md`, search results and summaries, not all read in full). Absence is "not found in these places", never "does not exist".

### 2.1 The closest published work, and what it did not do
| Work | What it shows | What it does not show |
|---|---|---|
| Tool-Prune, 2612.12523 (single author, library paper) | Choosing a top-5 list ahead of deferral cut cost 48% against stock deferral on 443 tools in Claude Code (88 to 90% accuracy, intervals overlap); per-query changes to the tool array raise cost 2.5 to 3.6 times | No explanation of how dollars were computed; single-call tasks, stub server; one harness and vendor; no multi-step success checker; no open-weight models |
| CacheRouter, 2608.22708 | A router that keeps the main model's tool list fixed cuts input charge by half against loading everything; appending retrieved definitions to the main request leaves 2.26 times the cache misses | One model, 30 questions, one run, no intervals; assumed 1:50 price ratio, input only; success read by the authors; hides definitions from the main model instead of exposing them. [I] The half against loading everything is a size effect, not a cache effect (hit rates 96.40% and 96.48%, misses 1.99 times and input 2.04 times); the only cache-specific evidence is the append-only row, resting on 4 routing questions, and the paper does not say where that baseline puts the definitions. By its own counts append-only is cheaper than loading everything only above a hit price of about 1 in 120 of a miss (arithmetic from Table 5, lead) |
| Don't Break the Cache, 2601.06007 | Prompt caching cuts agent cost 41 to 80% on four closed APIs | The sentence that a changed tool set invalidates the prefix is a stated mechanism: no condition changes tool definitions; no open-weight model |
| TRACER, 2610.21267 | Per-step recomputed candidate lists raise tool-selection accuracy and cut prompt tokens by 31 to 90%; end-task success reaches parity only at the largest budget for one model | No dollars, no caching analysis; needs logged successful runs; cold start was not run; free-running success on two models |
| ETAPP, 2503.00771; ToolSpectrum, 2505.13176 | Personalised tool use is hard for current models | Neither tests whether a user's tool history helps; no cost or caching; synthetic profiles and GPT-4o-generated gold; not prior art for tool memory |
Read by the consultant, not by me (their notes): **MiniMax Code, 2612.13801** (same bill formula as ours; deferral on 162 tools cut a weighted cost 43.8% [−64.3, −25.8] while requests rose from 13.3 to 16.8 and pass rate moved +4.5 [−0.5, +10.5] against a stated −5 point non-inferiority margin); a field-telemetry blog (tool swaps broke the cache on 2.4 to 3.4% of turns and cost fell); Baseten (a vendor blog on an open-model server with the same append-inline layout; one sentence about Toolathlon-GYM sits in its speed section and gives no cost figure, so cite it as efficiency, possibly time; no cost definition, variance or pass rates); Tool-Prune's own 443-tool table (all definitions up front, 0.037 dollars, against 0.042 for stock deferral). The direction of "deferral against loading everything" depends on the workload and on the cached price; it is not settled in either direction.

### 2.2 What is established, what is ours, what we may not claim
| Class | Items |
|---|---|
| **Established mechanisms (not ours)** | Prefix caching and its invalidation by changed prompts (vendor documents, DBtC); deferred loading and search on demand; pre-selecting a small tool list (Tool-Prune, CacheRouter, TRACER); billed-cost accounting with cache terms; step caps and loop guards; pre-registration in agent evaluation |
| **Original empirical findings** | (a) The billed effect of pre-exposing a predicted list against search on demand, on three open-weight models, held-out, with intervals; the decomposition for this contrast (requests removed, each about 10% dearer; predictor 5 to 7% of the bill), which is the mirror image of MiniMax's (requests added, each cheaper), so the trade-off is known and its sign depends on the regime; and the conditions under which the saving appears (largest where the default fails on its own protocol; it moved with the period). (b) A confirmation, on a serving class we found no measurement for (open-weight automatic caching), that where a definition is delivered decides whether the cache survives (Stage A: array edits lose it, appended text keeps it; synthetic prompts, two models, one route); the vendors' own designs and Tool-Prune already show the effect elsewhere. (c) Follow-up bounds: room of about 5 to 13% for a seed source on top of the policy (an order of magnitude, not a bound); the guard not shown to matter held-out; no evidence that a fixed list or a retrieval list beats the predictor (the replay is too coarse to say) |
| **Methodological contributions** | Frozen, interleaved same-time arms; scenario-clustered intervals; replay of rules on logged trajectories validated against arms actually run (and its failure to reproduce the sign on all tasks, reported); correction of the place-order flag, both versions on record; the route's day-to-day drift (about +40%) shown to exceed the policy's saving |
| **Not claimable on current evidence** | That pre-exposure is a new idea; that changing tools breaks caches (known, and not universal); that predictor beats static list (cross-day only); that memory adds to the policy; that the guard has no function; that results hold on other benchmarks, vendor routes or real users; non-inferiority (no margin) |

### 2.3 Is this new knowledge or a known method on another benchmark?
[I] Partly the second. The direction of the main effect, choosing a small list instead of searching, is already reported (Tool-Prune, CacheRouter, MiniMax), on small tasks, single runs or one vendor. Among the papers actually read, none combines open-weight models, a frozen held-out protocol with intervals and a billed cost with cache terms for this contrast; but each ingredient exists elsewhere (AppWorld has been priced with cached input before, per the consultant's notes; MiniMax reports intervals and a non-inferiority margin), so none is a differentiator alone, and "what prior work lacks" holds only against the papers read, not against the literature. The least duplicated parts are the period dependence (the DeepSeek saving moved from 2% to 13% across the thirds of the run; cause not identified), GLM's gain being a rescue from a protocol failure, and the follow-up bounds and negative results. The thesis should be stated as an evidence-grade evaluation with conditions, not as a new method.

### 2.4 What the sources settle, what our results add, and what is still open (consultant's second reading, checked by the lead, 20 Dec)
| Question | Existing research (and its grade) | Our evidence | Status and consequence |
|---|---|---|---|
| Does changing the tool list break the cache? | Vendor documents (Anthropic, OpenAI), Tool-Prune (measured, Claude Code), Don't Break the Cache (stated) | Stage A: array changes lose it, appended text keeps it, on DeepSeek and gpt-oss; whole-bill effect depends on the runaway tail (TA 0.812 whole, 1.204 never-capped) | **Answered; do not re-measure.** Cite as confirmation on open-weight routes |
| Does pre-selecting tools beat search on demand, with cache terms, on a multi-step executable benchmark? | Not found in the places searched (this and the consultant's); direction reported on small tasks (Tool-Prune, CacheRouter, MiniMax) | Held-out, three models: 0.92, 0.90, 0.71 of the default | **Our contribution (C1)**; the claim names the exposure effect and its conditions |
| Should found definitions stay out of the main prompt (router-style)? | CacheRouter: one run, 30 questions, assumed price | 16.9 and 16.10: search results are 7.5% to 16% of the default's bill, an upper bound before a router's own cost and overlapping with the policy; AppWorld tasks make 12 to 25 long-tail calls over 5 to 9 tools, against 4 routed questions in 30 in CacheRouter; with a router request of about 2,500 units (assumed) the add-on is +3.4% on DeepSeek, −0.5% and −0.2% on gpt-oss and GLM, and a router instead of the default loses | **Not supported (unresolved on DeepSeek as an add-on, zero or negative elsewhere); deferred as an architecture; no experiment warranted** (challenged by the consultant, revised) |
| Does an LLM predictor beat a cheap retrieval list? | No source | 16.8 replay: no evidence either way | **Open; needs a billed arm and the human's authorization;** the lean is to claim only the exposure effect |
| Is loading everything (K0) cheaper than deferral? | MiniMax and Tool-Prune, depending on workload and cached price; Baseten unclear | Development only, 57 tasks: A1/K0 1.13, 0.97, 0.79 at cached prices 0.025, 0.05, 0.1 | **Depends on the price; scope statement only** |
| How often is a needed tool missed? | ITR defines a miss as an episode failing because the correct tool was hidden (6.1% naive, 2.4% with fallback; low-grade source, not cited as an effect) | 16.7: tasks with a used-but-undeclared tool 65%, 22%, 35% (DeepSeek, gpt-oss, GLM); search recovers most | **Not comparable** (ours counts recovered misses too) |
| Does history help tool choice? | TRACER, ETAPP, ToolSpectrum read: none tests history for tool recurrence | Pilot P (memory), unaudited | C5, conditional |
[F] for our numbers (records in sections 1 to 3); [I] for the status column. Mechanism-by-failure-mode dispositions, with the conditions that differ between the external results and ours: analysis note 16.10. One complementary mechanism has a measured bound: bundling login sequences into one tool (AWO, same benchmark) could remove at most 5.5%, 8.6% and 11% of the policy bill (DeepSeek, gpt-oss, GLM); deferred, a test only if a combination claim is wanted.

## 3. Candidate contributions, revised

### C1. A frozen, cost-accounted held-out evaluation of predictive exposure against search on demand (core)
| | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| Bill, policy over default | 0.919 [0.868, 0.975] | 0.904 [0.817, 1.006], not resolved | 0.709 [0.634, 0.792] |
| Success, policy minus default (corrected grading) | +0.022 [−0.012, +0.054] | +0.074 [+0.012, +0.137] | +0.432 [+0.360, +0.504] |
| Requests per task, policy over default | 0.786 | 0.738 | 0.375 |
Source: `HELDOUT-RESULTS-2026-12-18.md`; corrections and mechanism in `HELDOUT-ANALYSIS-2026-12-19.md` (sections 4 and 8). [F]
- **Can bear:** on this benchmark, route and these models, exposing a predicted subset is cheaper than search on demand by about 8% (DeepSeek, resolved; 0.897 [0.840, 0.959] under the corrected place-order check, a post hoc amendment), probably cheaper on gpt-oss, and about 29% cheaper on GLM, with no loss of success detected. The saving is fewer requests; each policy request costs about 10% more on DeepSeek.
- **Cannot bear:** novelty of the idea (2.1); equivalence (no margin); generality; the gpt-oss figure alone.
- **Conditions:** the DeepSeek ratio moved 0.98, 0.92, 0.87 over the thirds of the run; the same configuration cost about 40% more on another day (valid contrasts are same-time only). The frozen decision rule (policy against exposure alone) was not met: 0.973 [0.918, 1.037].

### C2. Where a definition is delivered decides the cache (supporting; mostly confirmatory)
[F] Stage A, offered as a confirmation, not a discovery (`inputs/e0e1a/STAGE-A-RESULTS-E0-E1A-2026-12-07.md`): appending a tool to the array costs 2.6 to 3.8 request bills on DeepSeek and 5.3 to 11.9 on gpt-oss; appending the definition as a message costs 0.9 to 1.5 and 1.2 to 1.9. [I] This agrees with Tool-Prune (Claude Code, measured) and, weakly, with CacheRouter (one run, no variance; its append-only baseline predates fixes and the paper does not say where definitions were inserted), and it measures what Don't Break the Cache only states, on open-weight automatic caching. Our TA arm (found tools added to the array mid-run) is the nearest analogue of CacheRouter's append-only baseline only if that baseline edits the array, which the paper does not say; on the 45 tasks never capped in any arm TA/A1 was 1.204 [1.10, 1.32], but **on the whole bill it was 0.812 [0.63, 1.11], so the direction agrees only on those tasks** (Stage C closure, section 2, P1). Limits: synthetic prompts, two models, one route; the field-telemetry and deferral results above point the other way for some workloads.

### C3. Method: frozen, interleaved, replayable evaluation of agent cost (supporting)
Interleaved arms, scenario-clustered intervals, a replay that reproduces the logged bill exactly when the list is empty and reproduces part of the policy's real effect, and a record of corrections. Preregistration in agent work has precedents; what we add is the combination with billed cost and replay.

### C4. Bounded and negative results (supporting; kept open)
| Mechanism | Finding | Status |
|---|---|---|
| Execution control | Development 14.8% [2.6, 27.1], 0 of 660 successes lost; held-out policy over exposure alone 0.973 [0.918, 1.037]; replay saves 3.75% [2.1, 5.6] at 9 of 339 successes; capped tasks 43% of the default's bill in development, 24% held-out | Deferred; reopening conditions in the map |
| Fixed list | Top-9 list covers 0.18 of tools used (predictor 0.755); replay 1.03 to 1.04; GLM against a same-day default 1.09 [0.83, 1.38] | No gain shown on unseen apps |
| Retrieval list (BM25 plus history prior) | Recall against the majority gold 0.292 [0.265, 0.320] at the predictor's list size (predictor 0.755); replay 1.023 (DeepSeek) and 0.987 (gpt-oss) against 1.002 and 0.943 for the predictor's own list (note 16.8) | **No evidence either way:** the 2 to 5% replay gap is smaller than the replay's own error (the predictor's list replays at 1.002 and 0.943 against real 0.919 and 0.904) |
| Cheaper predictor | Predictor bill 0.19 of before; whole bill 1.023 [0.942, 1.111] | Unresolved |
| Seed source on top of the policy | Room of about 5 to 13% of its bill (12.8% DeepSeek, 4.9% gpt-oss, 5.8% GLM remaining search cost) | Order of magnitude, not a bound |
All follow-up runs reused the held-out tasks and are exploratory. Guard literature read by the consultant, not by me: 2602.14798 (loop guards "do not reliably restore the trade-off" on DeepSeek-V3.2 and GLM-4.7), 2510.16786, 2604.22750, BAGEN; cite beside the guard row.

### C5. Memory of a user's earlier tools (conditional; result pending)
[F] Pilot P (separate worktree) compares a user's own history with a popularity placebo on constructed users with stipulated habits; it can resolve only effects of about 14 to 29%. [O] AppWorld has no per-user signal (0.25 against 0.27 random); the expected net effect is −3% to +2%; the interim oracle arm gave 1.021 and 0.950 of the plain default (interim, unaudited). [I] The published personalisation benchmarks (ETAPP, ToolSpectrum) do not test tool recurrence, so there is no external result to set this against. The audit follows the end of the run.

## 4. Missing evidence
**Essential to defend what we would claim:**
1. **An independent audit of sections 13 to 16 of the analysis note.** They hold the follow-up results and the ceilings cited here; they were not audited (note status line). Offline; the consultant.
2. **Choose what the claim names.** If the thesis claims only the exposure effect (C1), no comparison with a retrieval list is needed. If it claims that an LLM predictor is needed, only a billed retrieval arm can support it (the replay cannot, 16.8); that needs the human's authorization and is not proposed here. Our lean: claim only the exposure effect.
2b. **The K0 sentence and the development price sweep** (section 1), so the reader knows loading everything was not tested held-out and that the sign depends on the cached price. No run.
2c. **A non-inferiority note:** MiniMax states a −5 point margin; we have none (G0a); our accuracy statements are estimates with intervals.
3. **A statement of scope in the thesis claim:** one benchmark, one route, three models. No new evidence is needed, only the wording.
4. **For C5 only:** the audited pilot P result.
**Optional (improves, not required):** a same-day default-and-policy repeat on DeepSeek, needed only if "8%" is the headline number; a second benchmark or a vendor route (commercial spend is not authorized); more gpt-oss passes; a static arm on the design models; scale-up of the cheaper-predictor question; a head-to-head with CacheRouter or Tool-Prune (different systems; new experiment; **not warranted**: CacheRouter's evidence is one run on 30 questions, and a router-style design has no prize beyond the policy here, 16.9); strategy memory and per-step cache-safe lists (parked in the map with reopening conditions).

## 5. The hardest questions, and where each stands
1. *Pre-selecting tools is known; what is new?* Section 2.3: the evidence grade, the decomposition and the conditions, not the idea.
2. *Why an LLM predictor and not retrieval?* Recall against the majority gold 0.755 against 0.292 for the retrieval rule at the predictor's list size; no billed arm, and the replay cannot decide it; we do not claim it (4.2).
2b. *Why not load every tool?* Not an arm of the held-out test; development, 57 tasks, one pass: the default costs 1.13, 0.97, 0.79 times loading everything at cached prices 0.025, 0.05, 0.1; Tool-Prune's all-up-front was cheaper than stock deferral. The sign depends on the cached price (section 1).
3. *Is 8% worth a predictor?* Resolved on one model, about 30% on GLM; a modest contribution alone. G0a and G0b decide whether that suffices.
4. *Is the default a weak baseline?* GLM's default loops at login in 55% of tasks. Stated, not hidden.
5. *Does it generalise?* No; one benchmark, one route.
6. *Day-to-day drift?* Valid contrasts are same-time; the headline is a range.
7. *Is memory worth building?* Not shown on top of the policy; pilot P bounds it.

## 6. What we need from the supervisor (decisions, with our lean)
- **Object of the claim (G0b).** Our lean: C1 with C2 to C4 as supporting and bounded results; memory (C5) only if the pilot warrants it. What changes: whether tool results and history, the larger bill terms, enter the thesis.
- **Accuracy standard (G0a).** Not ours; C1 stays estimation-only until a standard exists.
- **Do we claim that an LLM predictor beats retrieval (then a billed arm, your authorization) or only the exposure effect (no run)?** Our lean: only the exposure effect.
- **Whether to pay for a same-day DeepSeek repeat** (free route, model requests only) if "8%" is the headline.
