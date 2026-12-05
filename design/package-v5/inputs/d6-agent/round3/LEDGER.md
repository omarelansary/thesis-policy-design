# Exploratory ledger (round 3)

Rule: a row for every statistic computed on a dataset, written when computed. "Seen before the hypothesis was fixed" is stated per row. Status: exploratory (the data influenced a method decision, or the hypothesis was fixed after looking) or confirmatory (protocol hashed before the data was opened, data unseen). Round 1 and 2 data are recorded as seen. SWE-chat v2: examined extensively by the lead before this round, every result there is exploratory by construction (brief section 3).

| date | dataset | statistic | seen before hypothesis fixed? | status |
|---|---|---|---|---|
| 2026-12-05 | Copilot traces (lead's sample) | segment types, System median 4,118 tokens, cached share 0.891, 118 tool names in a 3,000-session sample of one day (2026-06-06) | yes (lead's look) | exploratory for those quantities; the other six days and all other quantities unseen by the project |
| 2026-12-05 | SWE-chat v2 | all numbers in `D6-SWECHAT-*.md` | yes | exploratory |
