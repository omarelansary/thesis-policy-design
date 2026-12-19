---
type: "intake-text"
id: "INT-T-164"
authorization: "AUTH-087"
supplied_by: "human (user), relayed by the evidence auditor's message \"Answers from the human\", which the human pasted into the build session"
supplied_utc: "2026-12-19"
form: "four answers quoted verbatim (typos kept)"
stated_nature: "The human's decisions on the official generator seeds of the two populations, on the memory wait, the hold limit and the test runs."
caveats: "Relayed by the auditor, not checked against that session's transcript, as for INT-T-156 to 163. The seeds are fixed before any run and not picked from results. Not a go for the full run."
body_sha256: "0686743d3f89d25923f8cc683d178673c230a158fb87dbfaed404fd7cd6865b7"
---
<<<BEGIN-VERBATIM
Source: the evidence auditor session's message "Answers from the human" (2026-12-19), which the human pasted into the build session, in reply to the build session's report and its question about the generator seeds, the memory and the hold limit (WD-174 (a) to (c)).

The human's answers, as pasted (typos kept):
1. Generator seeds: b8 = 20261219, b0 = 20261220 (new, fixed now, before any run; not 17/18). [edit if you prefer other numbers]
2. Memory: wait for ws7; do not touch those jobs. Notify-only monitor: yes (3 GB free for several readings in a row; it starts nothing).
3. Holds: plan's max_holds stays 8. Report holds at each pause.
4. Tests: run test_mp_pause and test_mp_driver now and record peak memory (/usr/bin/time -v). The other two wait for 3 GB. Commit locally only after all four pass. Then stop for the auditor.

The auditor's earlier note on the seeds (its table, same day): any number is statistically fine as long as it is not picked from results; the smokes used 17 and 18, so reusing them would make the real users copies of the test users (the auditor's reasoning, not a cited rule).
END-VERBATIM>>>
