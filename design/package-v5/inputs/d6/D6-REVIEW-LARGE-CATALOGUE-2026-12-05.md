# Structure of the large-catalogue regime in the FreeInference trace (independent researcher; filed by the lead, 2026-12-05)

Provenance: fresh-context researcher under AUTH-071 amendment 1; worked on the raw FreeInference tables with its own code (it did not read D6's notes or scripts); scratch scripts and a derived DuckDB (no ids exported) are in the lead's scratchpad (not committed; the lead can re-run on request). Labels in the original: [F] measured, [I] interpretation, [U] unknown, [S] speculation. All shares in input-price units (not dollars); "obs" = provider-reported cached, uncached and completion tokens at r, w and 5x output; "replay" = a prefix-cache replay on tiktoken counts; "CF" = the closed form (R3-R5) with each session's own D, S0, h, o, L. The lead has not re-run these numbers.

## Corpus counts the researcher found
1,222,199 requests, 14,036 sessions (includes 2,034 subagent sessions; the README's 12,002 sessions and 1,186,582 requests are top-level only, both reproduced), 267 accounts, 14 harnesses, 17 models. Each week's manifest excludes 1,729 sessions whose first request named no harness (selection unknowable). 4.8% of requests (58,886) have a null cache_read; dropping them gives the observed shares (13,727 sessions, 266 accounts); treating them as zero cache gives 5.44% instead of 5.06%.

## Q1 distribution and concentration of D
- Request-weighted D (definition tokens): p50 7.7k, p90 22.0k, p95 27.5k, p99 43.9k, max 120k. p90 stable across weightings (session median 23.3k; account median 21.7k). The tail is continuous (no visible break).
- Requests with D at least T: 10k 43.6% (172 accounts, 7,181 sessions, 12 harnesses); **22k 9.8% (70 accounts, 1,591 sessions); 26k 5.6% (68,790 requests, 48 accounts, 1,017 sessions, 11 harnesses)**; 30k 4.5% (34 accounts); 40k 1.3% (15); 50k 0.74% (9 accounts, 229 sessions); 60k 0.42% (4); 80k 0.03% (2 accounts, 6 sessions).
- Concentration: whole corpus Gini 0.76 over accounts (top 10 accounts 37.5% of requests). At D at least 26k the top 1, 5, 10 accounts hold 15%, 56%, 79% of requests (effective number of accounts 12.6); at 40k+ the top account holds 47%; at 50k+ one account holds 81%. In D at least 26k requests the top 5 accounts hold 55% of the definition bill, the top 10 80%.
- Not one harness default: variance of ln D is 64% between harnesses, 29% between accounts within a harness, 7% within an account. Harness medians differ (pi 2.8k, codex 3.0k, opencode 5.4k, hermes 13.5k, claude-code 22.0k). Among D at least 26k requests, 100% have D at least twice their harness's 10th percentile. Harness shares of all D at least 26k requests: pi 35%, claude-code 29%, kilo 17%.
- Of 240 distinct tool-name sets at D at least 26k, 229 belong to one account only (78% of those requests); none is shared by more than 5 accounts. Large D means many tools (median tool count 29 at 10 to 15k, 60 at 20 to 26k, 108 at 30 to 40k, 179 at 40k+; tokens per tool about 300 to 450). MCP-style names appear in 37 to 68% of D at least 20k requests; 8 accounts expose 200 or more tools.
- D is set at session start and stays: 85% of sessions use a single tool set, 82% have constant D; 95% of D at least 26k requests are in sessions whose first request already had D at least 26k; only 6.8% of such sessions grow by more than 10%. Subagent sessions have a median D of 0.62 of the parent's.

## Q2 share and unused definitions as functions of D (obs, r = 0.1, w = 1.25; by session-median D)
| D bin | sessions | accounts | obs | CF | replay |
|---|---|---|---|---|---|
| under 2k | 1,753 | 61 | 0.5% | 0.7% | 0.6% |
| 2 to 5k | 1,993 | 102 | 1.3% | 1.6% | 1.4% |
| 5 to 10k | 2,944 | 169 | 2.8% | 3.4% | 3.3% |
| 10 to 15k | 3,908 | 128 | 5.9% | 6.6% | 6.5% |
| 15 to 20k | 1,375 | 87 | 7.8% | 8.9% | 8.5% |
| 20 to 26k | 772 | 60 | 11.7% | 14.2% | 13.0% |
| 26 to 30k | 178 | 27 | 14.8% | 17.5% | 16.3% |
| 30 to 40k | 471 | 27 | 17.0% | 19.0% | 19.3% |
| 40k+ | 333 | 15 | 27.9% | 32.8% | 30.9% |
Overall pooled: obs 5.06%, replay 5.70%, CF 5.96%. Session-level log-log regression with harness fixed effects (10,841 top-level sessions, 260 accounts, account bootstrap): share proportional to D^0.79 (0.70 to 0.89) x L^-0.24 (-0.27 to -0.20). At D at least 26k, L matters less (observed share 18% at L under 5, about 25% at 5 to 99, 18% at 100+). Across accounts at similar D the share varies a lot (10th/50th/90th: 11/19/32% at D at least 26k, 26 accounts, against 4.5/8.5/17.5% at 10 to 20k).
Tools actually called per session stay flat as the catalogue grows: median distinct tools used about 2 (D under 5k), 5, 7, 7, 7 (p90 13) at 26k+ while tools defined go from 5 to 114; the top 5 names take 90 to 99% of calls. Unused definitions (equal tokens per tool; "other" as all-used or as one tool): about 77 to 81% of tools unused at D 15k and above; **3.3 to 3.6% of the whole bill; 14 to 17% of the bill at D at least 26k** ("used" = any call at any time, which a staged policy could not know in advance).
Where the closed form fails: arithmetic is accurate given the session's own parameters (median error +0.1 point against replay); it overstates observed spend on definitions at large D (pooled 22.0% against 19.1% at D at least 26k) because of cross-session cache reuse (at step 0, 87% of requests already have some cached prefix, 57% have D fully cached) and because 16 to 20% of sessions change tool set mid-session; the cache is not a clean prefix model (after gaps over 5 minutes, 58% of requests with definitions not fully cached still show a hit above 90%); replay with no TTL, 1 h or 5 min differs by 0.1 point pooled.

## Q3 representativeness (r = 0.1, w = 1.25)
| weighting | obs | CF |
|---|---|---|
| request-pooled | 5.1% | 6.0% |
| session mean | 11.0% | 13.8% |
| account mean (each equal) | 8.6% | 10.2% |
| account median | 7.0% | 7.8% |
| harness mean (14) | 5.8% | 7.2% |
"Single digit" is a request-weighted statement; for the typical session it is 11%. 83 of 266 accounts have an own pooled share above 10%, 20 above 20% (15% of the bill). Requests at D at least 26k carry 5.7% of the bill but 21.9% of the definition bill; D at least 15k carries 21.6% of the bill and 50.9% of the definition bill. By harness, hermes (29%), pi (15%) and claude-code (13%) carry most of the definition bill. At D at least 26k: 48 accounts (18% of 267), 1,017 sessions, 68,790 requests, all 16 weeks, 11 harnesses, 14 models; 36 accounts have 3 or more sessions of that size, 21 have 10 or more, 15 have 1,000 or more requests. Caveats: open-weight models via a free gateway (582 Claude requests, one account); no enterprise-managed deployment; MCP-heavy use is anecdotal; account count rises from 8 to 141 per week; the harness set is partly chosen by the exclusion rule; removing the automated evaluation harness changes the pooled share from 5.06% to 5.10%. [I] The sample shows that D at least 26k exists and who has it; it cannot give a prevalence outside this gateway.

## Q4 large-D sessions different in kind?
Small differences: median L 22 to 40 across D bins, no trend; tool-error rate per call 2.1 to 5.2%, no trend; compaction and drops rise a little at 40k+ from under 1.3 per 1,000 requests (463 compactions in all); system-prompt mutations rise from about 1 per 1,000 requests at under 2k to about 26 at 30 to 40k; within account-harness pairs with at least 2x variation in D (109 pairs) low-D sessions are shorter (median L 16 against 44), probably subagents and task type, not evidence that big menus lengthen sessions; prompt size does not rise with D. **[U] Survivorship cannot be tested**: sessions that failed before any request leave no trace (only 82 sessions have L = 1).

## Q5 sensitivity (pooled obs, 13,727 sessions)
r (w = 1.25): 0.05, 0.1, 0.5 give 4.5%, 5.1%, 5.8% overall and 16.6%, 19.1%, 23.1% at D at least 26k; session-mean at D at least 26k 21.7%, 26.4%, 35.7%. Write premium 1 to 1.25: under 0.3 point. Output weight 2 to 8: at D at least 26k 20.5% to 18.0%. Cache lifetime in replay: 0.1 point. Definition-token counting: provider-token coefficient on tiktoken D is 1.00 overall (by model 0.96 to 1.19; at D at least 26k 1.07), so the share can be off by about 10 to 20%. Null cache fields: 5.44% against 5.06%. These models bill differently from the assumed r and w.

## The researcher's statements
Best supported: (1) large D is set per account and deployment, not per harness default, and is fixed within a session; (2) the tail is concentrated and thin (D at least 26k = 48 accounts, 1,017 sessions; D at least 50k dominated by one account); (3) the definition share is a smooth, increasing, sub-linear function of D (elasticity 0.79) and decreasing in L, while distinct tools used stay about 7. Least supported: that the large-catalogue regime is an enterprise or MCP-heavy regime; that big menus do not cause failure or abandonment; that the 5% figure applies to a deployment (it depends on weighting, r and the null-cache requests). What would settle it: invoices or logs from MCP-heavy enterprise deployments with schema text; logs of rejected, errored or abandoned requests at large D; actual cache pricing, TTL and cross-session behaviour on the real provider; per-tool token sizes; more than 3 accounts per large-D configuration.

## Lead's reading (provisional)
- D6's sentence "no corpus contains a catalogue of 26,000 tokens or more" is **wrong for FreeInference** (48 accounts, 1,017 sessions, 5.6% of requests, up to 120k). The large-catalogue regime is observable here and the regime map can be tested against it (the researcher found the closed form accurate as arithmetic and over-stating observed spend by about 15% at large D).
- "A single-digit share" is a request-weighted statement; session-weighted it is 11%, and at D at least 26k pooled about 19%. Any thesis sentence must name its weighting (the human's objective is an average over turns and sessions, so session or turn weighting is the relevant one for the headline).
- The unused-definition fraction (about 80% of tools at large D; 14 to 17% of the bill there, 3.3 to 3.6% overall) is consistent with D6's 3.7% pooled figure; it is not a savings estimate (hindsight "used" and equal tokens per tool).
- The regime is concentrated in a few accounts, each with an idiosyncratic tool set (229 of 240 sets single-account): it supports a regime claim about deployments with large per-user catalogues, not about a prevalence.
