# STATUS round 3 (keep at most 40 lines)

- Started 2026-12-05 (brief read, `git merge v5-groupb` done). Limit: 14 days, 2026-12-19. Branch `v5-d6`, worktree /home/omar/Documents/thesis-d6. No push, no merge, no money.
- University API: about 23,297 of 40,000 requests left (16,703 used before round 3); none used in round 3.
- **Data (public, CC-BY, local git-ignored folders; about 12 GB of the 20 GB cap):** Copilot traces (7 days), FreeInference Agentic Trace (16 weeks, processed + traces), TraceLab v0.0.2. SWE-chat v2 is outside my worktree (ASKS R3-A3). No isolated venv (denied by the classifier, ASKS R3-A1): stdlib only.
- **Studies (each: exploration split looked at, predictions set, protocol and code hash committed, confirmation split opened once):**
  - S3 TraceLab (recurrence, cache lifetime): DONE, `R3-R3-TRACELAB-RESULTS.md` (own-user seeds beat others' by +0.37; project adds +0.04; cache loss at 5 to 60 min gaps varies 0.23 to 0.70 between user halves).
  - S2 Copilot (bill shares by segment, session length, gaps): confirmation run in progress (protocol bbf6b76).
  - S1 FreeInference (tool-definition share of the bill, unused-definition ceiling, tool-set mutation cost): confirmation run in progress (protocol 4c8c1b0).
- **Next:** write S1 and S2 results; recurrence of tool names by account on FreeInference (S1b, protocol first); accounting-validation checks (G3 list) on the three corpora; regime map from the closed form with the measured regimes; telemetry and ethics design (an official-docs check by a sub-agent is running); design memo (estimands, accuracy-preservation criteria, power from the aggregate S and F of the AppWorld studies); evidence register; report.
- **Open asks:** R3-A1 (isolated environment denied), R3-A2 (per-task AppWorld vectors), R3-A3 (SWE-chat content-free queries). None blocks work.
