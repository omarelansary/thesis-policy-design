---
type: "intake-text"
id: "INT-T-155"
authorization: "AUTH-081 (refinement of INT-T-152)"
supplied_by: "human (user), answer to AskUserQuestion in the lead session"
supplied_utc: "2026-12-17T05:5xZ (approx.)"
form: "structured answer (the option chosen, with its description), recorded by the lead"
stated_nature: "For DeepSeek missing cells (PROTOCOL-DRAFT 5.3), only two-failed-calls (timeout) stops count toward the 3 attempts; 429 stops are reruns."
caveats: "Missing cells are recomputed from the stop logs, so cells that were skipped under INT-T-152 because of 429 stops are retried."
body_sha256: "dc92181c3e5109af3d06a5d308d12fffcadbd464eb2b458876083413bf307830"
---
<<<BEGIN-VERBATIM
Answer of the human to the lead's question on counting DeepSeek's missing cells, 2026-12-17 (asked about 00:20 UTC, answered about 05:5x UTC). The question: six DeepSeek cells were missing under the INT-T-152 rule, most from route congestion; protocol 5.3 assumes in-task retries of a 429 before a failure counts, but the frozen harness stops at the first 429; "two failed model calls in a row" is the harness's exhausted-retry case; counting only timeouts leaves 2 cells missing (36705ae_3 and a676f2a_1, policy arm, 3 timeouts each) and returns 4 to the queue; no results are read either way.
"Count only timeouts (Recommended)": a 429 stop is treated like an interrupted run (rerun, not counted). Only "two failed model calls in a row" counts toward the 3 attempts. 2 cells stay missing; 4 are retried. Recorded as a refinement of INT-T-152.
END-VERBATIM>>>
