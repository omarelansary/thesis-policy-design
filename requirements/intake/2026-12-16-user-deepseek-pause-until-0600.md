---
type: "intake-text"
id: "INT-T-147"
authorization: "AUTH-081 (operational decision within it)"
supplied_by: "human (user), answer to AskUserQuestion in the lead session"
supplied_utc: "2026-12-16"
form: "structured answer (the option chosen, with its description), recorded by the lead"
stated_nature: "DeepSeek paused until 06:00 UTC, then resumed automatically under the same 429 rule with a persistent hold."
caveats: "none"
body_sha256: "675dc86563f2106ceb74633a4ec39e04c5b6ca9ed3cbeb7fd086a89f16d0ecac"
---
<<<BEGIN-VERBATIM
Answer of the human to the lead's question after the scheduled 01:00 UTC DeepSeek resume was refused with a 429 within 16 s (01:00:37Z, retry-after 60; the fourth resume in a row refused since 22:34Z), 2026-12-16:
"Pause until 06:00 UTC (Recommended)": keep DeepSeek stopped, then resume automatically at 06:00 UTC (3 processes, 16 s) under the same rule; three 429s within an hour leave it stopped for the human (persistent hold).
END-VERBATIM>>>
