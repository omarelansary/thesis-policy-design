---
type: "intake-text"
id: "INT-T-161"
authorization: "AUTH-085"
supplied_by: "human (user), one chat answer in the evidence auditor session, as quoted by the evidence auditor in its message to the build session, which the human pasted; plus one chat message in the build session"
supplied_utc: "2026-12-17"
form: "one question and one answer quoted verbatim (typos kept), with the auditor's statement of what they authorize and its rules for smoke 2, relayed in a message the human pasted"
stated_nature: "The human's written go for a second pilot P smoke with two users (smoke 2 only), after the audit of smoke 1 passed."
caveats: "The lead did not receive the human's words directly; it has them from the auditor's message (not checked against that session's transcript), as for INT-T-156 to 160. The reading of the scope (section 2) is the auditor's; the AUTH row restates it as the lead's reading. Not a go for the full run, the drift controls or any change to phase B. The human's line about committing was typed in the build session."
body_sha256: "46ea8bf568e746c2b4b67623b7aabc19a36c9972691b2f061d129f9f3a0eba01"
---
<<<BEGIN-VERBATIM
Source: the evidence auditor session's message to the build session, "smoke audit passed; the human's go for a SECOND smoke with two users (17 Dec 2026)", which the human pasted into the build session. Section 1 quotes the human's own words (typos kept); section 2 is the auditor's statement of what they authorize; section 3 its rules.

The auditor's question to the human: "Should the build agent run a second short smoke test with two users, limited to the placebo arms, for about $0.80?"
The human's answer: "yes run the second smoke with two users"

The auditor's statement of what this authorizes (section 2): record a new AUTH row and go file for smoke 2 only. Purpose: exercise live the arms that offered 0 seeds with one user: the five placebos (m_plc, m_plc_own, m_plc_gate, m_plc_task, m_plc_all), m_gate70c2 and m_task. Users: 2, so each user is the other's donor; A1 runs on the tasks these arms need and the seed plan is built from it as usual. Arms: only those 7; if the driver cannot run a subset without a code change, all 12 arms on the 2 users may be run instead (about 158 task-runs, about $1.3, about 3.4 h), and the lead says which was done. Provider and limits: deepseek/deepseek-v4.1-flash-1214 pinned to Inferact vLLM, no fallbacks; hard cap $3; one harness process at a time; memory floor 2,000 MB. Separation: its own run prefix and state folder (for example smoke2-); it must never mix with smoke 1 or with the future full run. Not authorized: the full run, the drift controls, any change to phase B.

The auditor's rules (section 3): phase B first (do not stop, pause, restart or slow any phase B process, its watchdog or auto-resume; if memory runs low the smoke pauses itself, report it); stop only your own processes, by process id; never print the key; no code change is needed for the resume checks, which passed in smoke 1, so they are not repeated.

The auditor's report list (section 4), when the smoke ends, holds or hits the cap, then stop and wait for the audit: (1) seeds offered per arm and session (mean, max, zeros), each placebo must now offer seeds, any shortfall of a pool placebo against its matched arm with the count; (2) any unplaceable seed, and confirm that a placebo never offers a tool of the user's own; (3) block sizes (extra request-1 tokens against A1); (4) errors by HTTP code, retry waits, holds; (5) cost: ledger total, billed against computed; (6) tools_sha still one value; (7) run folders, ledger checksum and backup paths. No effect reading: 2 users say nothing about whether memory helps. Records: intake note, AUTH row, WD entry, BUILD-LOG; ask the human before any commit; no push.

The auditor's audit of smoke 1 (section 0): PASS; findings S1 (placebo gap, answered by this smoke), S2 (requests per task-run 25.4 against 13.6 assumed), S3, S4 as written in AUDIT-SMOKE-2026-12-17.md.

The human, later in the same lead session, about commits: "then commit when u finish"
END-VERBATIM>>>
