# Exploratory ledger (round 3)

Rule: a row for every statistic computed on a dataset, written when computed. "Seen before the hypothesis was fixed" is stated per row. Status: exploratory (the data influenced a method decision, or the hypothesis was fixed after looking) or confirmatory (protocol hashed before the data was opened, data unseen). Round 1 and 2 data are recorded as seen. SWE-chat v2: examined extensively by the lead before this round, every result there is exploratory by construction (brief section 3).

| date | dataset | statistic | seen before hypothesis fixed? | status |
|---|---|---|---|---|
| 2026-12-05 | Copilot traces (lead's sample) | segment types, System median 4,118 tokens, cached share 0.891, 118 tool names in a 3,000-session sample of one day (2026-06-06) | yes (lead's look) | exploratory for those quantities; the other six days and all other quantities unseen by the project |
| 2026-12-05 | SWE-chat v2 | all numbers in `D6-SWECHAT-*.md` | yes | exploratory |
| 2026-12-05 | TraceLab v0.0.2 | schema of the first row only (field names, no statistic) | n/a | exploratory (schema look) |
| 2026-12-05 | FreeInference week 2026-05-17_2026-05-23 (8 accounts, 125 sessions incl. nested, 10,738 requests) | token shares by role, bill shares of tool definitions at three (r, w), unused-definition ceiling, mutation causes and tool-definition mutation cost, idle gap against cached share, by harness and by session length (`s1-fi-exploration-week1-output.txt`); also mutation causes and subagent nesting counts for one day (2026-05-18) | no: this is the exploration set; the predictions S1-1 to S1-7 were set after seeing it | **exploratory** |
| 2026-12-05 | FreeInference weeks 2026-05-24 to 2026-09-05 | none yet (protocol R3-P1 committed first; one run on all 15 weeks) | to be: no (opened after the protocol) | to be **confirmatory** for S1-1 to S1-7 |
| 2026-12-05 | Copilot 2026-06-06 and 2026-06-07 (21,803 sessions, 731,107 calls) | segment-cost shares, length bins, gap against cached share, tool counts (`s2-cp-exploration-weekend-output.txt`) | no: exploration set; predictions S2-1 to S2-7 set after it | **exploratory** |
| 2026-12-05 | Copilot 2026-06-01 to 2026-06-05 | one run after protocol R3-P2 was committed (bbf6b76) | no | **confirmatory** for S2-1 to S2-7 |
| 2026-12-05 | FreeInference 15 confirmation weeks | one run after protocol R3-P1 was committed (4c8c1b0) | no | **confirmatory** for S1-1 to S1-7 |
| 2026-12-05 | FreeInference even accounts (137), all 16 weeks | recurrence of tail tools by account (`s1b-fi-recurrence-exploration-even-output.txt`) | no: exploration; predictions S1b-1 to S1b-4 set after it | **exploratory** |
| 2026-12-05 | FreeInference odd accounts (130) | one run after protocol R3-P4 was committed (7993baf) | no | **confirmatory** for S1b-1 to S1b-4 |
| 2026-12-05 | TraceLab odd users (29) | one run after protocol R3-P3 (26df0a3) | no | **confirmatory** for S3-1 to S3-5 |
| 2026-12-05 | FreeInference confirmation weeks (after S1 was finished) | analytic regime map vs measured share (`s4-regime-map-output.txt`); single-tool sizes from one-name set changes (`s6-fi-toolsize-output.txt`) | not predicted; looked at after the confirmatory run | **exploratory, descriptive** (the data were already used for S1) |
| 2026-12-05 | Copilot 2026-06-01, 06-02, 06-06 | first-call prompt size and cost (`s5-cp-firstcall-output.txt`) | not predicted | **exploratory, descriptive** |
