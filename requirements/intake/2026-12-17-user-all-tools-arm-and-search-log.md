---
type: "intake-text"
id: "INT-T-158"
authorization: "AUTH-082"
supplied_by: "human (user), chat answer in the evidence auditor session, as quoted by the evidence auditor in its add-on message, which the human pasted into the build session"
supplied_utc: "2026-12-17"
form: "one chat answer quoted verbatim (typos kept) with its context, relayed in a message file the human pasted; the auditor's build tasks summarised"
stated_nature: "The human's yes to a 'hand over all earlier tools' arm with its matched placebo, and to saving the searches. The auditor estimated about $2-3 and 10 extra hours; the build estimate for two populations is in BUILD-LOG (about $4.4 at the 17 Dec list and about 20 extra hours at one process)."
caveats: "The lead did not receive the human's answer directly; it has it from the auditor's message file (not checked against that session's transcript), as for INT-T-156 and INT-T-157. The L2 idea is a hypothesis for an offline replay after the run; it is not a HYP record and not built. Not a go for any model request."
body_sha256: "33c2a7b6f0a29f3759f597f22d409a6602fdbb9fb08bcfaccda77efdf8f4c5d3"
---
<<<BEGIN-VERBATIM
Source: the evidence auditor session's add-on message to the build session, `MESSAGE-FOR-BUILD-SESSION-ADDENDUM-2026-12-17.md` (scratchpad `/tmp/claude-1000/s/917952554576/scratchpad/mp/`), which the human pasted into the build session after checkpoint 4 was committed (ef692b8). Section 1 quotes the human's chat answer (typos kept); the build tasks of section 2 are the auditor's.

The auditor asked: "Do you want to add the "hand over all earlier tools" arm with its matched placebo, for about $2–3 and 10 extra hours? Whatever you answer, I'll write one short add-on message for the build agent that also covers search logging." The human: "yes add the all earlier tools arm and save searches"
Context the human gave before (verbatim, part): "isnt handing over all users earlier tools in the arm? or we can think of it as another passive space we can search in? ... it's like L1,L2,L3 memory idk this is an ilustratiuve idea ... maybe there is a answer for that in our recoreds or our tests will tell us more!"

The auditor's build tasks (summary of its section 2): (1) optional arm m_all: every tool in the user's store, no cap, ordered as own_naive, same block format, header and placement, tools array A1's; (2) optional arm m_plc_all: the pool placebo matched to m_all (same number of seeds per session from other users' tools); (3) both arms in step 4, right after the m_gate / m_plc_gate pair, beta 8 before beta 0; (4) re-run the placement check with the largest m_all block of each population and report its size in tokens; (5) search logging: for every tools__search call store the query as sent, the ranked result list exactly as returned (names in order and any score the search computes), the task, the request index and the arm, nothing about the search changes, tested in a mock run; (6) the estimate with the real block sizes; (7) records: the L2 idea (search results ranked toward the user's earlier tools; zero added tokens; ceiling from A0, `A0-RESULTS.md:20`) is a hypothesis for an OFFLINE replay on the pilot's search logs after the run; it is not built or run in pilot P.

Not a go: offline build only (AUTH-082 limits); no model request.
END-VERBATIM>>>
