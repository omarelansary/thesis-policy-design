---
type: "intake-text"
id: "INT-T-159"
authorization: "AUTH-082"
supplied_by: "human (user), chat answer in the evidence auditor session, as quoted by the evidence auditor in its checkpoint-4 fixes message, which the human pasted into the build session"
supplied_utc: "2026-12-17"
form: "one chat answer ('yes') quoted verbatim with the question it answers, relayed in a message file the human pasted; the auditor's tasks summarised"
stated_nature: "The human's yes to an A1 drift control (F2: A1 re-run on 20 fixed tasks four times), relayed with the auditor's audit findings F1 (matched contrasts), F2 and F3 (retry waits) for checkpoint 4."
caveats: "The lead did not receive the human's answer directly; it has it from the auditor's message file (not checked against that session's transcript), as for INT-T-156 to 158. The cap remark is the auditor's recommendation, not a decision. Not a go for any model request."
body_sha256: "d2bc5a926b32dfd036683f03a8e3cb4214ff5d8a92c1dd90f471da6d6bc37356"
---
<<<BEGIN-VERBATIM
Source: the evidence auditor session's message to the build session, `MESSAGE-FOR-BUILD-SESSION-CP4-FIXES-2026-12-17.md` (scratchpad `/tmp/claude-1000/s/917952554576/scratchpad/mp/`), section 1, which the human pasted into the build session after the add-on was committed (7bbc522). The auditor's checkpoint-4 audit itself is copied into `design/package-v5/inputs/mp/evidence/AUDIT-CP4-2026-12-17.md`. Typos kept.

The auditor asked: "Do you want the F2 drift check added, for about $0.7 and 3.5 extra hours? Whatever you answer, I'll write one short message for the build agent with F1, F3 and your answer on F2." The human: "yes"
The cap remark of the audit (keep the run order; let the $35 cap end the last optional group if prices are high) drew no objection; the auditor says to record it as the auditor's recommendation, not as a decision.

The auditor's tasks (summary of its section 2): F1, by default compute every own arm against its matched placebo (m_own/m_plc_own, m_gate/m_plc_gate, m_all/m_plc_all, m_task/m_plc_task, and keep m_own/m_plc), print the realised seed counts of both arms of every pair, name the pairs in the pre-registration draft; F2, one fixed set of 20 train+dev tasks drawn by a seeded random draw before the run (seed and list hashed into the plan and the pre-registration), A1 re-run on exactly these tasks four times (after primary-b0, after opt1-b0, after optall-b0, after opt2-b0) in own run directories tagged ctl<j>, never used as the A1 baseline for stores or seed plans, analysis of control_j / original A1 on the same tasks printed beside every arm-vs-A1 contrast of the steps that ran before it, controls not reached listed as not run, no correction and no threshold, added to the estimate and to the smoke only if under $0.10 there; F3, record for every task whether any request was preceded by a retry wait and print per arm the number of tasks with a wait and every bill ratio also without them (sensitivity, secondary).

Not a go: offline build only (AUTH-082 limits); no model request.
END-VERBATIM>>>
