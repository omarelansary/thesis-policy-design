# Is our search agent too weak a comparison? (INT-T-251 and the question after it)
Stored practice runs only, no request. Script `tools/rq/ws26_search_check.py`. Looked for after the results were known. "Needed tool" = used in at least half of the solved runs of the task (two or more); a loose measure, solved runs miss such tools too (30 of 78 on gpt-oss). Three folders without a search log are left out.

| Failed runs of the search agent | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| failed runs | 13 | 126 | 99 |
| ended at the step limit | 4 | 119 | 40 |
| a needed tool was never returned nor used | 2 | 105 | 81 |
| of these: all missing tools within the first 10 results of the same searches | 2 | 11 | 30 |

- Our search agent returns 3 results; Anthropic's returns up to 5 by default (`ws22/notes/R11.md`). Version 5 returns up to 10 short lines.
- Wanted tool among the first 3, earlier count (`ws16/ANALYSIS-2026-12-26.md`, section 13): 599 of 615, 358 of 610, 466 of 627; among the first 10: 613, 389, 553.
- [I] On DeepSeek the ranking is not the problem. On GLM most failures are repeated logins up to the step limit. **On gpt-oss the short result list may explain part of the policy's advantage.** Not shown: that these runs would then be solved.
- The running test separates this in part: "repairs without early choice" has the longer result list and no early choice.
- Self-check: the replayed ranking gives the same first three as the run in 464 of 507 first searches; the other 43 are not explained.
- Open: no embedding search was compared on our tasks.
