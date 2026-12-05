# Exploratory ledger (round 3)

Rule: a row for every statistic computed on a dataset, written when computed. "Seen before the hypothesis was fixed" is stated per row. Status: exploratory (the data influenced a method decision, or the hypothesis was fixed after looking) or confirmatory (protocol hashed before the data was opened, data unseen). Round 1 and 2 data are recorded as seen. SWE-chat v2: examined extensively by the lead before this round, every result there is exploratory by construction (brief section 3).

| date | dataset | statistic | seen before hypothesis fixed? | status |
|---|---|---|---|---|
| 2026-12-05 | Copilot traces (lead's sample) | segment types, System median 4,118 tokens, cached share 0.891, 118 tool names in a 3,000-session sample of one day (2026-06-06) | yes (lead's look) | exploratory for those quantities; the other six days and all other quantities unseen by the project |
| 2026-12-05 | SWE-chat v2 | all numbers in `D6-SWECHAT-*.md` | yes | exploratory |
| 2026-12-05 | TraceLab v0.0.2 | schema of the first row only (field names, no statistic) | n/a | exploratory (schema look) |
| 2026-12-05 | FreeInference week 2026-05-17_2026-05-23 (8 accounts, 125 sessions incl. nested, 10,738 requests) | token shares by role, bill shares of tool definitions at three (r, w), unused-definition ceiling, mutation causes and tool-definition mutation cost, idle gap against cached share, by harness and by session length (`s1-fi-exploration-week1-output.txt`); also mutation causes and subagent nesting counts for one day (2026-05-18) | no: this is the exploration set; the predictions S1-1 to S1-7 were set after seeing it | **exploratory** |
| 2026-12-05 | FreeInference weeks 2026-05-24 to 2026-09-05 | none yet (protocol R3-P1 committed first; one run on all 15 weeks) | to be: no (opened after the protocol) | to be **confirmatory** for S1-1 to S1-7 |
