---
type: "intake-text"
id: "INT-T-157"
authorization: "AUTH-082"
supplied_by: "human (user), chat messages in the evidence auditor session, as quoted by the evidence auditor in its message to the build session, which the human pasted"
supplied_utc: "2026-12-17"
form: "chat answers (three messages, quoted verbatim, typos kept) and the auditor's reading of them, relayed in a message file the human pasted into the build session"
stated_nature: "The human's decisions after checkpoint 3: option B (two populations), cap raised to $35 with a report at $20 and no stop there, no request limiter, dynamic seeds per session (m = 3 offered, not a limit), optional arms allowed, a seed that cannot be placed is recorded and the run goes on, resumable runs with little RAM, a run order with a smoke first. The provider is not chosen now."
caveats: "The lead did not receive these messages from the human directly; it has them from the auditor's message file (quotes not checked against that session's transcript), as for INT-T-156. Section 2 (the table) is the auditor's reading, not the human's words. It authorises offline BUILD work only (AUTH-082); it is not a go for any model request, not the live AUTH row and not a provider choice."
body_sha256: "f9bc9ce26e17aa3781f36c1c2e5bb4c85415b1674fde56c4efbf37c46c20ec0a"
---
<<<BEGIN-VERBATIM
Source: the evidence auditor session's message to the build session, `MESSAGE-FOR-BUILD-SESSION-FINAL-BUILD-2026-12-17.md` (scratchpad `/tmp/claude-1000/s/917952554576/scratchpad/mp/`), sections 1 and 2, which the human pasted into the build session. Section 1 quotes the human's chat answers (typos kept); section 2 is the auditor's own reading of them, recorded as the auditor's reading.

## 1. The human's words (verbatim, typos kept), in order
- The auditor asked: "Do you want option B with the hard cap raised to $20 (stop and report at $15), or option A within the current $15 cap?" The human: "Yes, and tell me how much time it might take? And does the other qgent for build has more tasks to do i want to close open parts bec i am confused !" (The auditor read "Yes" as option B and said so in chat; the human did not correct it. The cap is superseded below.)
- The auditor proposed nine defaults (provider Inferact vLLM; scheme B2 beta 8 and beta 0; full definitions; store gate "any normal end"; m = 3; no optional arms; request limit 20,000; same header in all arms; stop the run if a seed cannot be placed). The human: "cannot we make seeds per session dynamic! i asked the agent to do it but do we have to keep a number for it? also for the provider cannot we wait when we probe the openrouter! we can do the extra optional arms 1$ is not amuch to save and why would you stop e run if a placebo cannot be placed?  u can remove any request limiters we donot needd it i guess, finally, others i agree on recommended! also do you have a priority what we can run before what bec A1 we runned it toomuch before!"
- The human: "3 is not a hard cap, a taks may use more than 3, just save aside the value for analysis but leave the tools to be discovered dynamically. raise the cap tp 35$ but donot stop at 20$ just report, make sure the code and runs are resumable, and donot eat alot of ram, can you tell me what is left for the other agent to do? when and who can run the smoke!"

## 2. What these decide (the auditor's reading; record it as such)
| Item | Decision |
|---|---|
| Habit setting | Option B: scheme B2, beta 8 (strong) and beta 0 (none), two populations |
| Provider | Not chosen now. Chosen at go time after a fresh OpenRouter check by the auditor (free listing + a small cache probe) |
| Block mode | Full definitions |
| Store gate | Any normal end |
| Placebo header | Same header in all arms |
| Seeds offered (m) | 3 seeds offered per session; this is NOT a limit on the tools a task may use. The tools array stays A1's (`tools__search`, `tools__call`), so the agent discovers any further tool dynamically [F: mp_surface.py:3, 11]. Save for analysis: seeds offered, seeds called, tools found by search beyond the seeds, distinct tools used per task; plus an offline report of what other values of m would have covered (k = 1..all from the store; reporting only, like `gate_sweep`) |
| Optional arms | All six usable with B2: m_gate, m_task, m_gate70c2, m_plc_gate, m_plc_task, m_plc_own (m_plc_fam needs scheme A: not run) |
| Request limit | None (`max_requests = 0`, already "off" in mp_budget.py:111). The dollar cap and AppWorld's 50-step task cap stay |
| Seed that cannot be placed | Record it and continue: the task counts as missing in that arm and is listed (no stop) |
| Dollar caps | HARD cap $35 (the only stop). At $20: write a spend report and CONTINUE. The old $10 stop-and-report and $15 hard cap are replaced |
| Run order | 0 smoke (1 user, all arms); 1 A1 once on all 147 train+dev tasks (shared by both populations); 2 beta 8, four primary arms (report at the end, continue); 3 beta 0, four primary arms (report, continue); 4 optional arms: m_gate and m_plc_gate first, then the rest, beta 8 before beta 0 |
| Resources | Resumable code and runs; little RAM |

Not a go: the auditor's message says nothing in it is a go for any model request; the smoke and the live run need the human's separate written go and a new AUTH row.
END-VERBATIM>>>
