---
type: "intake-text"
id: "INT-T-148"
authorization: "AUTH-081 (operational decision within it)"
supplied_by: "human (user), answer to AskUserQuestion in the lead session"
supplied_utc: "2026-12-16T09:38Z (approx.)"
form: "structured answer (the option chosen, with its description), recorded by the lead"
stated_nature: "DeepSeek resumed at a slow pace (1 process, 70 s) for chunk c55, then back to 3 processes at 16 s."
caveats: "The cause is the lead's interpretation from route counters and per-call token counts; not established."
body_sha256: "2a197d23d33a19fd2600eee11bff1b2d8b4a37e82b8d7e0c64d66676a3604423"
---
<<<BEGIN-VERBATIM
Answer of the human to the lead's question after DeepSeek's 06:00 UTC resume got a 429 at 06:02:35Z (retry-after 60), 2026-12-16. The question corrected the lead's earlier interpretation: the cause looks like the run's own long replies on held-out task 36705ae_2 (replies up to the 16,384-token cap exhausting the route's 20,000 output tokens per minute), not another user of the key.
"Slow pace for that task (Recommended)": resume DeepSeek with 1 process and 70 s between calls, so one long reply cannot push the next call over the per-minute budget. Once that task is done in all three arms, return to 3 processes at 16 s. Same 429 rule. No frozen file changes; the plan's pacing only.
END-VERBATIM>>>
