---
type: "intake-text"
id: "INT-T-152"
authorization: "AUTH-081 (decision within it; deviation from the frozen driver recorded)"
supplied_by: "human (user), answer to AskUserQuestion in the lead session"
supplied_utc: "2026-12-16T16:35Z (approx.)"
form: "structured answer (the option chosen, with its description), recorded by the lead"
stated_nature: "DeepSeek follows PROTOCOL-DRAFT 5.3: a task-pass with 3 own provider-failure attempts is a missing cell; continue from scenario 56 at 3 processes, 16 s."
caveats: "Scope: DeepSeek. gpt-oss and GLM keep the frozen driver behaviour; the mismatch for all three models goes to the analysis and the auditor."
body_sha256: "14339e738f856a392cd7cdd97277e43f465523db7d2e3f1124a31b179268d781"
---
<<<BEGIN-VERBATIM
Answer of the human to the lead's question on the rerun rule, 2026-12-16 (about 16:35 UTC). The question: the frozen protocol (PROTOCOL-DRAFT section 5.3, kept by the addendum) says a task that fails for provider reasons is retried at most 2 times and then is a missing cell (left out of the comparisons, count reported, worst-case bound); the frozen harness records those stops like a killed process and the driver retries up to 29 times; DeepSeek's stuck task 36705ae_3 (scenario 55) was on its 16th attempt; keeping the driver's behaviour risks DeepSeek stopping at 54 of 139 scenarios; following the text needs a small, outcome-blind skip list in the driver, recorded as a deviation; either way the mismatch is flagged for the analysis and the auditor, including earlier tasks on all three models retried more than twice.
"Follow protocol 5.3 (Recommended)": mark DeepSeek's scenario-55 cells that have used their 2 reruns as missing cells and continue from scenario 56 (back to 3 processes at 16 s). Small skip list added to the driver; deviation recorded; the analysis reports the missing cells and the worst-case bound.
END-VERBATIM>>>
