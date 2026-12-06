# Discussion with the supervisors: six decisions that need your academic judgement (draft for the human; lead, 2026-12-06; INT-T-118)

**Status.** A draft for the human to review and send or present; the lead contacts nobody. It replaces the long list as the thing to bring (the long list, `SUPERVISOR-SCOPE-QUESTIONS-2026-12-06.md`, stays an **internal requirements document**). Everything not listed here (estimators, variance and sample-size methods, scorer validation, clustering, closure criteria, how long each study runs) is a methodological matter that we decide and report, not something we ask you to decide. Each item gives the evidence we have, the options, and what each option would need. Evidence labels: [F] computed or quoted from a stored record; [R] reported by a study file; limits in brackets.

## 1. What should the thesis's own contribution be?
**Evidence.** Tool definitions are about 5% of the bill in logged agent sessions (267 accounts), more in rare large-catalogue sessions (requests with definitions of 26,000 tokens or more are 5.6% of requests and carry about 22% of the definition bill) [F]. A billing equation with measured inputs says when exposing fewer definitions pays; the break-even depends mainly on how many tools a session discovers (about 11 tools with one discovery per session, about 30 to 75 with three to four in AppWorld) [F]. In AppWorld the designs we built cost 0.16 to 0.41 of exposing everything, but **none is resolved against a simple fixed-surface baseline** at the precision we have, and accuracy effects depend on the model (−0.16, +0.01, +0.06 across three models for one stand-in) [R].
**Options.** (a) A measured decomposition, a selection rule fixed in advance and tested out of sample, honest negative or unresolved results; (b) a built staged mechanism tested against the best simple baseline; (c) tool-result and history management; (d) a stated combination. **Question:** which would you accept as an own method for a master's thesis, and is an unresolved or negative result on a built mechanism acceptable?

## 2. What is the role of the staged graph?
**Evidence.** The design we have is **append-only**: the tools list is never changed within a session and discovered definitions are added (a reduced form of the graph you described). The multi-stage cascade (narrow 1,000 to 10, one question per stage, a removed tool can be added back) is not built. Appending definitions to the tools list rewrote 65% of the prompt on one route [F]; removing definitions breaks even only after roughly 240 to 290 remaining requests under stated parameters [R].
**Question:** is the append-only form acceptable as "the graph", or must the cascade be built and tested for the thesis? (If the cascade is required, it is the larger work; the append-only form remains its minimal case.)

## 3. When does policy selection occur?
**Evidence.** Three decision points: (1) per deployment, from the catalogue and the deployment's historical workload distribution; (2) per session, from what is known at session start; (3) during execution. On stored sessions a deployment-level rule is within 0 to 24% of the per-session best choice and equals it outside a band around the break-even [F; tool-block bill only, one benchmark]. Your phrase "before the query comes" fits (1), and (2) if "query" means the session.
**Question:** which of the three do you intend the thesis to claim, and is (1) sufficient?

## 4. Scope of memory and tool-result management
**Evidence.** Tool results are 21% of a real coding-agent bill and 40% of prompt tokens in a second corpus; conversation history 48% and 42% (the largest cost components we see) [F]. Clearing old tool results multiplied the bill by 2.1 on short tasks (cache effect) [R]. Memory seeds saved searches, not money, at pilot scale [R]. No test bed with long tool results has been piloted.
**Question:** are storing results in files, selective recovery and resumption **requirements to be tested**, or ideas to validate first with a plain text file? If required, which test bed would you accept?

## 5. Is reducing the number of model calls in scope?
**Evidence.** Re-reading the prefix on each call was 66% of the all-tools bills; a simple stop rule cut requests by 32 to 48% in one probe [R]. This is a different lever from definitions.
**Question:** in scope (with a native code-agent baseline) or a stated limit?

## 6. Accuracy and generality standards
**Position.** Accuracy preservation is an essential constraint; we will not trade it for bill savings, and we report the bill at the accuracy we can show. We have not fixed a margin.
**Evidence.** With 57 tasks the accuracy difference is known to about ±0.08 to 0.19; resolving a loss of 0.10 needs roughly 40 to 190 tasks depending on the model and arm, and 0.05 about 170 to 730 [F, planning figures with a factor 3 to 4 of uncertainty]. The accuracy effect of the same change differs by model.
**Questions.** (i) What loss in tasks solved would you regard as "nearly the same", in what unit, and is a stated margin required or is reporting by estimation with intervals sufficient? (ii) How general must the claim be: one or two open-weight models and one executable benchmark (AppWorld), or more models, harnesses, benchmarks or real users?
