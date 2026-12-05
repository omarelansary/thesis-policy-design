# Answers to the D6 owner's four SWE-chat queries (R3-A3; the lead; counts and shares only; 2026-12-05)

Authority: AUTH-071 amendment 1(d) (INT-T-110). Scripts `tools/d6_swechat/p25_r3a3_queries.py` (Q1 to Q3, new) and `p24_corrected_accounting.py` (Q4). **Exploratory: SWE-chat v2 results are exploratory by construction.** No ids, text, repository names or paths appear. Population: Claude Code sessions with a recorded API call count (12,104 sessions, 1,280,678 responses). Bill proxy per response: input + 1.25 * cache creation + 0.1 * cache read + 5 * output (the same as the earlier SWE-chat accounting). "Search response" = the API response whose output holds a ToolSearch call, with that response's own usage (as in p22 and p24); "search call" = the output tokens of those responses (weight 5). Length = the session's recorded call count.

## Q1 bill share by session length, cached share
| bin | share of bill | share of sessions | responses |
|---|---|---|---|
| 1 to 15 | 0.018 | 0.245 | 46,844 |
| 16 to 60 | 0.109 | 0.401 | 236,604 |
| 61 or more | 0.873 | 0.354 | 997,230 |
Pooled cached share of prompt tokens 0.973 (cache creation 0.022). (FreeInference: 88% in 61+; Copilot 64% in 61+ calls.)

## Q2 search responses and the search call
| bin | search responses, share of bin's bill | of which the call's output | search responses / all responses |
|---|---|---|---|
| 1 to 15 | 0.0177 | 0.0024 | 667 / 46,844 (0.014) |
| 16 to 60 | 0.0128 | 0.0017 | 2,864 / 236,604 (0.012) |
| 61 or more | 0.0069 | 0.0006 | 7,527 / 997,230 (0.0075) |
| pooled | 0.0078 | 0.0008 | |
Note: the earlier "21% in sessions of at most 15 responses" in the lead's notes used a different definition (single-call search responses against sessions of 15 or fewer calls and a different bill base); the figure above is the share of the bill of the 1-to-15 bin and is not comparable. Do not mix them.

## Q3 idle gaps (gaps between the first rows of consecutive responses; they include tool run time and user time)
- Sessions with at least one gap over 300 s: 0.605; over 3,600 s: 0.255. Gaps: 48,861 of 1,268,574 over 300 s (0.0385); 7,272 over 3,600 s (0.0057).
- Cached share of the response after a gap: under 30 s 0.986 (1,006,364 responses); 30 to 300 s 0.972 (213,349); **300 to 3,600 s 0.871 (41,589)**; over 3,600 s 0.065 (7,272).
- Reading: in this harness population the 5-to-60-minute cached share is 0.87, against 0.51 (FreeInference) and 0.21 (Copilot); with TraceLab's 0.23 to 0.70 loss in the same band, cache lifetime is a per-setup quantity from about 5 minutes (Copilot, many open-weight routes) to at least an hour (most of the SWE-chat Claude Code responses). Any single lifetime in an accounting is a regime assumption.

## Q4 the corrected accounting rerun
`p24_corrected_accounting.py` is deterministic (no random seeds). The rerun reproduces the committed numbers: later sessions 5,190; net of seeding in a deferral harness, pooled share of the bill, d = 150 / 400 / 750 tokens: naive own top-3 +0.09% / -0.10% / -0.37%; habit-gated (35%) +0.06% / +0.01% / -0.05%; own kNN +0.05% / -0.00% / -0.07%; with half credit for the search-response cost at d = 400: -0.21% (naive), -0.03% (gated), -0.04% (kNN); sessions with a net loss 0.63 to 0.84. The omitted terms (co-matches never loaded, carry of search-call and stub tokens) both enlarge a saving; the rewrite and architecture terms of `D6-REVIEW-ARCHITECTURES-2026-12-05.md` are not in this script.
