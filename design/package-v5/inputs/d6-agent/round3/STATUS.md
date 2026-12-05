# STATUS round 3 (keep at most 40 lines)

- Started 2026-12-05 (brief read, `git merge v5-groupb` done). Limit: 14 days, 2026-12-19. Branch `v5-d6`, worktree /home/omar/Documents/thesis-d6. No push, no merge, no money.
- University API: about 23,297 of 40,000 requests left (16,703 used before round 3); none used in round 3.
- **Data (public, CC-BY, local git-ignored folders; about 12 GB of the 20 GB cap):** Copilot traces (7 days), FreeInference Agentic Trace (16 weeks), TraceLab v0.0.2. SWE-chat v2 is outside my worktree (ASKS R3-A3). No isolated venv (ASKS R3-A1): stdlib only.
- **Studies (exploration split looked at, predictions set, protocol and code hash committed, confirmation split opened once):**
  - S1 FreeInference bill shares: DONE `R3-R1` (definitions 5.4% of the pooled bill; oracle exposure ceiling 3.7%; tool-set mutations 1.2%; 6 of 7 predictions held).
  - S2 Copilot: DONE `R3-R2` (system block at most 4.4%; history plus tool results 69%; 7 of 7 held).
  - S3 TraceLab recurrence and cache: DONE `R3-R3`.
  - S1b FreeInference recurrence by account: DONE `R3-R4` (own-history seeds cover +0.30 more than others'; S1b-3 falsified, S1b-4 narrowly missed).
  - Regime map and repricing argument: DONE `R3-R5` (exploratory, share validated within one point by length bin; bill under-predicted).
  - Telemetry and ethics design: DONE `R3-D1`. Design memo: DONE `R3-D2`.
  - Exploratory only, no prediction: tool-size check (`s6`; one-name changes are all about 160 tokens, called and uncalled alike, but the mean per name at session start is 409, so these changes are a few small tools and do not test the equal-weight assumption), first-call size on three Copilot days (`s5`, running).
- **Next:** read `s5`; evidence register (claim to source and status); optional independent fresh-context check of R3-R1, R3-R4, R3-R5 numbers by a sub-agent (content-free); final report `D6-ROUND3-REPORT.md` (due 2026-12-19; may be earlier).
- **Open asks:** R3-A1 (isolated environment denied), R3-A2 (per-task AppWorld vectors), R3-A3 (SWE-chat content-free queries). None blocks work. Lead's identity for the report message is unresolved.
