---
type: "intake-text"
id: "INT-T-062"
authorization: "AUTH-038 (the small paid pilot, test_normal download for local preparation, and the remaining offline preparation)"
supplied_by: "human (user), message of 2026-11-11 in the lead session, delivered as a pasted block (the whole message is the pasted text)"
supplied_utc: "2026-11-11 (time of day not recorded)"
form: "message (pasted text)"
stated_nature: "The human corrects the lead's decision-making: the supervisor questions already answered by the record must not be re-asked (objective: minimise actual agent cost over turns and sessions while maintaining task performance, tool exposure being a mechanism to be tested; scope: memory and tool calls together; policy: an adaptive context-dependent policy, the staged graph being a starting concept; evaluation: several relevant approaches compared consistently); the lead must distinguish what the supervisor said from the human's later decisions and from scientific interpretation; historical per-user memory stays in scope and is to be investigated for proper evaluation (P1 did not evaluate it); competing architectures are evaluated experimentally when excluding them would materially weaken the conclusions; the lead owns benchmark, model, baseline, statistical and implementation choices. AUTHORIZED: the remaining offline preparation and a small paid pilot (15 AppWorld dev tasks in five scenarios, K0 against fixed-surface A1, the two provisionally selected models, about $7.3 to 8, absolute maximum $10 total including retries), with prerequisites verified before any paid request, and the download of the untouched test_normal split for local preparation and validity checks, kept separate from pilot development. Not authorized: the main study, additional paid arms, synthetic benchmarks. The pilot is a feasibility check, not confirmation of V5. After the pilot the lead integrates the evidence and reports at the next genuine decision boundary."
caveats: "A pasted block with no words of the human outside it. 'The two provisionally selected models' is read as GLM-5.3 and MiniMax-M3 on GMICloud via OpenRouter (revision 3.2 of `18-e2e-readiness.md`). 'Related requests' (smoke and retry requests) are read as counting inside the $10 maximum. The earlier AUTH-037 limit of no model request is lifted for this pilot only. The statements of the supervisor's position in the human's message are the human's reading of the record; the lead checks them against the meeting records and the register (and reports any difference to the human, not to the supervisor)."
body_sha256: "f2e0daad64f4317cf86157f872fc757ac55147f09eab48f45e77fc2cdd04532c"
---
<<<BEGIN-VERBATIM
I reviewed your latest Stage 0 results and the proposed supervisor questions.

Before proceeding, I want to correct our decision-making approach.

**1. Stop reopening questions already answered by the research record.**

Revisit the original supervisor meetings (October 2, 14 and 21), the requirements register, and my recorded decisions.

Several questions in your supervisor note are already substantially answered:

- **Objective:** Minimize actual agent cost over turns and sessions while maintaining task performance. Reducing tool exposure is a proposed mechanism whose effectiveness must be tested, not the ultimate objective.
- **Scope:** Memory and tool calls together. The supervisor explicitly said memory should support tool calls.
- **Policy:** We are investigating an adaptive, context-dependent policy. The supervisor's staged graph is a starting concept, not a requirement for an arbitrary number of stages.
- **Evaluation:** Multiple relevant approaches should be compared using consistent evaluation and scoring.

Distinguish what the supervisor explicitly said from my subsequent decisions and our scientific interpretations.

Do not ask the supervisor to repeat established requirements. Escalate only genuine contradictions or consequential changes that cannot be resolved from existing evidence.

**2. Do not prematurely narrow the research.**

The current evidence supports investigating fixed-surface deferral, but it does not justify treating that mechanism as the complete thesis contribution.

In particular, P1 did not adequately evaluate historical per-user memory. Its inconclusive results cannot establish that the intended memory mechanism is ineffective.

Keep memory-informed tool access in scope and independently investigate how it can be evaluated properly.

If no existing benchmark or justified subset can evaluate an essential mechanism, identify precisely why. Do not manufacture tasks or entire benchmarks to force an experiment. Minor adaptations are permissible only when scientifically justified and validity-preserving.

If this creates a genuine research-scope conflict, bring the specific evidence and alternatives to me before involving the supervisor.

**3. Own the scientific and technical decisions.**

Choose benchmarks, models, baselines, statistical methods, and implementation details according to their ability to answer the research question.

Do not automatically preserve AppWorld, V5, or previously chosen approaches. Equally, do not restart extensive completed research without a concrete reason.

A competing architecture should be experimentally evaluated when excluding it would materially weaken the research conclusions. Otherwise, justify its exclusion and the corresponding limitations.

Our goal is not merely to demonstrate that a smaller tool block saves money. Establish what the complete research contribution can defensibly claim, including which mechanisms work, under which conditions, and at what cost and accuracy trade-offs.

**4. Authorization to proceed**

I authorize the remaining necessary offline preparation and the proposed small paid pilot.

- **Pilot:** The proposed 15 AppWorld development tasks (five scenarios), comparing K0 against fixed-surface A1 on the two provisionally selected models.
- **Budget:** Approximately $7.3–$8, with an absolute maximum of **$10 total**, including paid retries and related requests.
- **Prerequisites:** Complete and verify the relevant harness, provider configuration, logging, task isolation, and offline checks before making paid requests.
- **Data:** You may download the untouched `test_normal` split for local preparation and validity checks. Keep it separate from pilot development and do not use its outcomes to tune the policy.
- **Controls:** If the pilot is infeasible, scientifically invalid, or likely to exceed the budget, stop and explain the problem rather than forcing completion.

This authorization does **not** extend to the main study, additional paid experimental arms, or construction of synthetic benchmarks.

The pilot should measure task success, actual/computed billed cost as appropriate, request counts, tool usage, cache behavior, and discovery/wrapper failures. Preserve enough evidence to diagnose why either approach succeeds or fails.

Treat the pilot as an implementation and scientific feasibility check—not as confirmation that the complete V5 policy works.

**5. Continue independently until a consequential decision is needed.**

After the pilot, integrate the evidence with the previous experiments and determine the next scientifically justified step.

Specifically, establish what is needed to evaluate the combined policy, including memory; which competing approaches warrant controlled evaluation; and whether the existing benchmarks provide adequate validity.

You own the execution and appropriate independent reviews. Avoid repeated administrative checkpoints and unnecessary approval requests.

At the next genuine decision boundary, report the evidence, your recommendation, alternatives, estimated cost, and the specific decision requiring my authority.

Do not declare the research complete merely because the current experimental plan has been executed.

**The objective is a defensible master's thesis contribution, not confirmation of a predetermined architecture or completion of a checklist.**
END-VERBATIM>>>
