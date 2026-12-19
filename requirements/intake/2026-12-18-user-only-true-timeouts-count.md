---
type: "intake-text"
id: "INT-T-160"
authorization: "AUTH-081 (refinement of INT-T-155 and INT-T-152)"
supplied_by: "human (user), answer to AskUserQuestion in the lead session"
supplied_utc: "2026-12-18T16:5xZ (approx.)"
form: "structured answer (the option chosen, with its description), recorded by the lead"
stated_nature: "For DeepSeek missing cells (PROTOCOL-DRAFT 5.3) only APITimeoutError stops count toward the 3 attempts; server (HTTP 500/503) and connection errors are interruptions, not counted."
caveats: "Missing cells are recomputed from the stop logs; 16 cells marked missing under INT-T-155 return to the queue."
body_sha256: "d7373317bb735668034600be6cc0eb9d06845515a93bfa9e925aef378107985b"
---
<<<BEGIN-VERBATIM
Answer of the human to the lead's question after DeepSeek's server outage, 2026-12-18 (asked about 15:30 UTC, answered about 16:5x UTC). The question: from about 15:19 UTC DeepSeek returned HTTP 500/503 on every request; DeepSeek paused; in four minutes the quick requeue used all three attempts of 10 tasks (missing cells); under INT-T-155 any "two failed model calls in a row" counts, including server errors; counting only true timeouts, with server (500/503) and connection errors treated like 429s, gives 8 missing cells instead of 24 and returns 16 tasks to the queue.
"Only true timeouts count (Recommended)": server and connection errors become interruptions, like 429s. 8 missing cells: policy 5, no-constraint policy 2, A1 1. The other 16 tasks are rerun. To stop an outage burning through retries, a server error now pauses DeepSeek: the watchdog restarts it after a few minutes and holds it, retrying every 2 hours, if errors keep coming. Resume now. Recorded as a refinement of INT-T-155.
END-VERBATIM>>>
