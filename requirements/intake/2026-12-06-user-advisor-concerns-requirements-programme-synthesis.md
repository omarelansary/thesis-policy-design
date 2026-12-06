---
type: "intake-text"
id: "INT-T-114"
authorization: "AUTH-071 amendment 3 (requirements trace, A0 reading, power under any defensible design, estimands, programme assessment, synthesis; no execution)"
supplied_by: "human (user), message of 2026-12-06 in the lead session, relaying observations of the independent advisor (synchronised through commit 4afc2e8)"
supplied_utc: "2026-12-06 (time of day not recorded)"
form: "message (pasted)"
stated_nature: "Request to revisit the supervisors' objectives against the current direction, to distinguish deliberate from implicit narrowing, to study retrospective regime identification against prospective selection, to read A0 and the baseline-comparability question, to challenge the power conclusions, to revisit the pooled bill estimand and its secondary quantity, to assess the programme as a whole, and to prepare a synthesis; no experimental execution"
caveats: "Read by the lead as: (1) the human relays the advisor's observations as concerns to be challenged, not instructions to expand the thesis, rescue a mechanism or adopt an architecture; (2) the lead owns the requirements trace, the synthesis and the cross-workstream questions and may commission independent fresh-context researchers; D6 keeps ownership of the cost-side and memory evidence and is addressed only by files the human passes on (the lead cannot message D6); (3) no experimental execution, no university-API request, no money, no push; (4) the seven meeting records named (26 June to 20 November) are not all in this workspace: the lead has the 2, 14 and 21 October and 20 November records (`requirements/intake/`); earlier ones are outside the admitted material (previous-thesis rule) and are not used; (5) the lead does not take the advisor's observations as findings: each is checked against the records."
body_sha256: "7e036687153aeeed5f81ac5d74173ab75730c50265656a4ff0b69a5c9abbc92b"
---
<<<BEGIN-VERBATIM
The independent advisor is now synchronized through commit 4afc2e8.

While you and D6 were working, the advisor independently examined the seven supervisor meeting records from June 26 through November 20, including the relevant transcripts. Several observations deserve consideration before we commit to the next experimental direction.

First, there may be a discrepancy between our current standing research question and the broader objectives discussed with the supervisors.

The October 2 meeting emphasized global token savings across trajectories, including overhead and recovery. The October 14 meeting emphasized systematically determining what works and what does not. The October 21 meeting explicitly discussed memory and tool calls, including external tool-result storage, selective information recovery and conversation resumption. The November 20 meeting emphasized determining which optimization mechanisms work under different settings and how an appropriate policy can be selected beforehand.

I want you to independently revisit these requirements and examine whether our current research direction adequately represents them. If we have narrowed the scope, distinguish deliberate and justified scoping decisions from narrowing that happened implicitly through our experimental work.

A particularly important distinction is between retrospectively identifying regimes in which mechanisms perform well and prospectively selecting mechanisms using information available before execution. Some regime variables are known beforehand; others may depend on future agent behaviour. Investigate the implications without assuming that a predictive model or any particular architecture is necessarily required.

Second, A0 is useful exploratory evidence. However, it evaluates a one-shot predicted subset rather than the complete staged policy. Its cost result remains unresolved, and the historical baseline introduces uncertainty about comparability. Investigate what A0 establishes, what it changes about our prior understanding, and whether subsequent experiments should use contemporaneous, paired and interleaved baselines.

Third, challenge the assumptions behind the statistical power conclusions. In particular, distinguish a margin being infeasible under the currently examined AppWorld design from it being infeasible under any scientifically defensible design. Investigate alternative designs, task populations, evaluation methods and allocation strategies where appropriate. We should not choose a weaker accuracy-preservation criterion merely because it is easier to demonstrate.

Fourth, revisit the pooled bill estimand and its relationship to the secondary estimands. We should preserve total operational cost, including failures and recovery, while understanding how heavy-tailed observations influence the results. Clarify whether the secondary quantity is an arithmetic session mean, a mean ratio or a geometric mean, since they answer different questions.

Finally, I want us to assess the research programme as a whole. We have accumulated substantial evidence and corrected many assumptions. Determine which uncertainties are still consequential, which can be closed, which require new experiments, and whether further observational investigations would materially change our decisions.

These concerns are not instructions to expand the thesis, rescue a particular mechanism or implement a predetermined architecture. Challenge them and independently establish what is scientifically justified.

Use the existing workstream owners where appropriate. Preserve D6's ownership, avoid unnecessary duplication, and delegate new investigations according to their objectives rather than assigning a rigid checklist.

I would like the next synthesis to connect the supervisor's objectives, our current hypotheses, accumulated evidence, unresolved uncertainties, possible contributions and experimental options. The purpose is to establish a coherent research direction rather than simply generate another collection of local findings.

No additional experimental execution is authorized by this message.
END-VERBATIM>>>
