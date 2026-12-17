---
type: "intake-text"
id: "INT-T-160"
authorization: "AUTH-084"
supplied_by: "human (user), chat messages and two chat answers in the evidence auditor session, as quoted by the evidence auditor in its message to the build session, which the human pasted"
supplied_utc: "2026-12-17"
form: "one chat message and two answers quoted verbatim (typos kept), with the auditor's statement of what they authorize and its rules for the smoke, relayed in a message file the human pasted"
stated_nature: "The human's written go for the pilot P smoke only: provider Inferact vLLM, run now alongside phase B."
caveats: "The lead did not receive the human's words directly; it has them from the auditor's message file (not checked against that session's transcript), as for INT-T-156 to 159. The human pasted the message into this session. The reading of the scope (section 3) is the auditor's; the AUTH row restates it as the lead's reading. Not a go for the full run, the drift controls or any change to phase B."
body_sha256: "0005ad2557dd393ffef8311aa507cdaf7972e277fabc9395d5dcc8583050075e"
---
<<<BEGIN-VERBATIM
Source: the evidence auditor session's message to the build session, `MESSAGE-FOR-BUILD-SESSION-SMOKE-GO-2026-12-17.md` (scratchpad `/tmp/claude-1000/s/917952554576/scratchpad/mp/`), sections 2 and 3, which the human pasted into the build session. Section 2 quotes the human's own words (typos kept); section 3 is the auditor's statement of what they authorize.

The human's message: "if the next step is smoke test then go"
Answer to "Which OpenRouter provider should the smoke (and later the full run) use?": "Inferact (Recommended)"
Answer to "When should the smoke run?" (phase B running, about 2.8 GB free): "Now, alongside phase B"

The auditor's statement of what this authorizes (section 3): record a new AUTH row and go file, from the words above, for the smoke only, as in SMOKE-PROCEDURE.md: 1 user, 7 sessions, A1 plus 12 seeded arms, about 1,070 requests, about $0.70, hard cap $3; model deepseek/deepseek-v4.1-flash-1214, provider pinned to Inferact vLLM, no fallbacks; one harness process; memory floor 2,000 MB unchanged. Not authorized: the full run, the drift controls, and any change to phase B.

The auditor's rules during the smoke (section 4): (1) phase B comes first: do not stop, pause, restart or slow any phase B process, its watchdog or auto-resume; if memory gets low the smoke pauses itself (memory floor), report that, and do not free memory by touching phase B; (2) the Ctrl-C and kill -9 resume checks target only the smoke's own process, by its process id; (3) never print the key; (4) when the smoke ends, holds or reaches the cap, stop and report the smoke reading (cache share, latency, 429 share, billed vs computed cost at the Inferact list price, block sizes, peak RSS, the two resume checks, any unplaceable seeds, the run's own log paths), then wait for the auditor's audit and start nothing else; (5) records: intake note, AUTH row, WD, BUILD-LOG; ask the human before any commit; no push.

Still open for the human (not needed for the smoke): the control seed (placeholder 20261217); whether the $35 cap may cut the last optional group; the go for the full run.
END-VERBATIM>>>
