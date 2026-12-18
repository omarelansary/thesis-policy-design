---
type: "intake-text"
id: "INT-T-162"
authorization: "AUTH-086"
supplied_by: "human (user), two chat answers (AskUserQuestion) in the evidence auditor session, as quoted by the evidence auditor in its message to the build session, which the human pasted"
supplied_utc: "2026-12-18"
form: "two answers quoted verbatim (typos kept), with the auditor's list of the offline changes it asks for before the full run, relayed in a message the human pasted"
stated_nature: "The human's decisions after the audit of smoke 2: the four recommendations accepted, and the full run to start after phase B ends."
caveats: "The lead did not receive the human's words directly; it has them from the auditor's message (not checked against that session's transcript), as for INT-T-156 to 161. The list of changes (items 1 to 9) is the auditor's; the AUTH row restates it as the lead's reading. Not a go for the full run, which needs the auditor's audit of the changes, the end of phase B, the human's go and a new AUTH."
body_sha256: "6d5f0c6a6a720f9db9c0bcefb98e464bfac2241c4b279c7443bee07a54012313"
---
<<<BEGIN-VERBATIM
Source: the evidence auditor session's message to the build session, "Message for the build session (pilot P): smoke 2 audit and the changes before the full run" (2026-12-18), which the human pasted into the build session; the audit it refers to is `evidence/AUDIT-SMOKE2-2026-12-18.md` (verdict PASS for safety, money and records). The human's words are quoted by the auditor; typos kept.

The auditor's four recommendations to the human: (T2) keep the placebo as it is; (T1) move the m_gate pair to the end of the run order; fix the control seed at 20261217; let the $35 hard cap cut the last optional group.
The human's answer to the four recommendations (AskUserQuestion, 2026-12-18): "Accept all four (Recommended)"
The human's answer to "When should the full memory run start?": "After phase B ends (Recommended)"

What the auditor asks the lead to do (offline only: no model request, no spend, nothing touched in phase B):
1. Evidence: copy the audit file into inputs/mp/evidence/ and add it to SHA256SUMS.
2. Run order (T1): m_gate offered exactly the tools of m_own in 12 of 12 smoke sessions. Move the m_gate + m_plc_gate group to the LAST optional group. New order: A1; primary b8, then primary b0; ctl1; m_all + m_plc_all; ctl2; m_task, m_gate70c2, m_plc_task, m_plc_own; ctl3; m_gate + m_plc_gate; ctl4; within each group b8 before b0. Write the reason into the pre-registration (decided from the deterministic seed plan, before any outcome). Update mp_driver.py, full_plan() in mp_estimate.py, the pre-registration and the tests.
3. Placebo (T2): leave plc_pool unchanged; in the analysis add a descriptive line per placebo arm: the share of its seeds that are among the user's own earlier tools; in the pre-registration give the reason (a placebo built from the most popular tools of other users is the standard non-personalised baseline, Cremonesi, Koren and Turrin, RecSys 2010; excluding the user's own tools would repeat the ShopWorld tautology, ref/m3-design.md:16).
4. Provider-400 ends (T4): make the pre-registration's wording match the code (mp_resume.py:4); in the analysis list the tasks that ended by a provider 400 per arm and give every ratio with and without them, as F3 does for waits. Do not change the harness.
5. Control seed: 20261217 is final; record it.
6. Cap: hard cap $35 with a report at $20; the last group, now the m_gate pair, is the one the cap may cut.
7. Estimate: update to $0.0107 per task-run from smoke 2; with 3,107 task-runs about $33, plus the time at the measured rate.
8. Tests (S5 from smoke 1): in test_mp_driver_real, test_mp_e2e, test_mp_harness and mp_e2e_mock.py replace "~/r3-work/mp-pilot must not exist" with "the mock run leaves the live folder unchanged" (list the folder with sizes and mtimes before and after); run every test file with python -m unittest, one file at a time, only when available memory is at least 3 GB; run make_harness.py --check.
9. Folders: move ~/r3-work/mp-pilot to ~/r3-work/mp-pilot-smoke2, delete nothing, check the ledger sha256 is still 9de081d7...44d38; the full run then starts in an empty mp-pilot.
Then stop: commit locally after the human approves; report the commit, the test results per file, the new estimate and the diff summary. Do NOT start the full run: it starts only after phase B has ended and after the auditor's audit of these changes; the auditor will then write the go message.
END-VERBATIM>>>
