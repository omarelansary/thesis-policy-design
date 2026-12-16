---
type: "intake-text"
id: "INT-T-149"
authorization: "AUTH-081 (operational decision within it)"
supplied_by: "human (user), answer to AskUserQuestion in the lead session"
supplied_utc: "2026-12-16T12:3xZ (approx.)"
form: "structured answer (the option chosen, with its description), recorded by the lead"
stated_nature: "The watchdog handles any DeepSeek 429 (wait max(120 s, retry-after), restart), three within an hour hold DeepSeek for the human."
caveats: "The mechanism (abandoned server-side generations after client timeouts) is the lead's interpretation, not established."
body_sha256: "9eaa5b1273e4063067360cedd44cc5e053e764dd9f431f5c7c4554f51401f213"
---
<<<BEGIN-VERBATIM
Answer of the human to the lead's question after DeepSeek's long 429 at 12:10:47 UTC (retry-after 60, task 36705ae_3; the 429s follow calls on scenario 36705ae that hit the 300 s timeout), 2026-12-16:
"Watchdog handles them (Recommended)": treat DeepSeek's long 429s like GLM's: wait at least 2 minutes (or the retry-after if longer) and restart at the slow pace. Three 429s within an hour still stop DeepSeek for the human, with the persistent hold. Resume now.
END-VERBATIM>>>
