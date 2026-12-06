# D6 round 3d report (D6 owner, branch v5-d6; 2026-12-06; AUTH-071 amendments 1 and 2)

Answers the seven correction items of `D6-ROUND3D-LEAD-ANSWER-2026-12-05.md` and ASK R3c-A1, after `D6-AUDIT-6-ROUND3C-2026-12-05.md` (both read with `git show v5-groupb:`). Labels: [F] computed here from a named output file; [R] taken from another report and not re-run; [I] interpretation; [U] unknown. Aggregates only; no raw text, ids or paths. No data access beyond the processed FreeInference tables and the lead's AppWorld vectors that rounds 3b and 3c already used; no money, API, SWE-chat or push. Round 3, 3b and 3c files are not edited (they are audited and committed); where this report corrects a sentence of 3c, **this report supersedes it** and the quoted sentence is named. Code: `design/package-v5/tools/d6r3d_*.py`; outputs `d1`, `d3`, `d5`, `d7` in this folder. Scripts were run with the isolated environment's Python, `-I`; they need only the standard library.

**Where I disagree with the audit or the lead:** one point, item 1 (below). The audit's explanation of 4,495 (a transition filter) is not what separates 4,495 from 4,554; I checked it and the two counts are two different windows of the data. I accept the other six items, with small additions I name in each.

## 1. The 4,495 against 4,554 [F] `d1-events-output.txt`; closes ASK R3c-A1 for the counts

**Which is right: both, for different windows.** The processed data are 16 weekly files, 14,036 session records (2,034 nested), 1,222,199 requests. Round 3 (R3-R1) analysed the 15 confirmation weeks (files 2 to 16: 13,911 sessions, 1,211,461 requests) and kept week 1 (10,738 requests, 59 events) as the exploration week. Counting requests with cause `tool_definitions` and `transition == "mutation"` (round 3's filter, `d6r3_fi_analyze.py` line 115):

| window | sessions | requests | events | per 1,000 requests |
|---|---|---|---|---|
| week 1 (round 3's exploration) | 125 | 10,738 | 59 | 5.5 |
| weeks 2 to 16 (round 3's R3-R1) | 13,911 | 1,211,461 | **4,495** | 3.71 |
| all 16 weeks (rounds 3b, 3c; the reproduction's data) | 14,036 | 1,222,199 | **4,554** | 3.73 |

4,495 + 59 = 4,554. **The audit's explanation (round 3 applies a transition filter, 3b and 3c do not) does not hold:** in these data every one of the 4,554 requests with cause `tool_definitions` has transition `mutation` and a predecessor in its session record, so the filter removes nothing. What differs is the window. The loss: round 3's 1.2% (0.8 to 1.7) is the 15-week figure under null = 0; the same convention over 16 weeks gives 1.18% (`d1`, point) and 1.2% (0.9 to 1.6) in `c4` (account bootstrap; the interval differs a little because the number of resamples and the sample differ). There is nothing to reconcile in the cost.

**The reproduction.** Its "4,495 ... identical against R3-R1" is the 15-week count, and its 4,554 is the 16-week count; I have no reason to think it counted twice. **I retract my 3c sentence "both counts appear in one report" as a discrepancy** (3c section 1.4, "Events and rates [U]"). Both are the right number for the window each names. Per 1,000 requests both are 3.7.

**Harness rates (named denominators) [F].** Events per 1,000 requests of the harness, 16 weeks, four harnesses compared with the reproduction's: copilot 24.7 (reproduction 22), codex 10.1 (9), hermes 4.7 (3.5), pi 1.35 (0.75). The denominator makes no difference in my data: all requests, requests with a prompt count (all of them), and top-level requests only give the same to within 0.2 (copilot 24.7, 24.7, 24.7; hermes 4.68, 4.68, 4.80; pi 1.35, 1.35, 1.36). Other named denominators: mean of per-session rates (sessions of 2 or more requests) copilot 39.1, codex 15.1, hermes 6.7, pi 4.9; account-equal mean copilot 10.9 (9 accounts), codex 3.5 (22), hermes 8.1 (91), pi 1.5 (45); excluding each session's first request 25.0, 10.2, 4.8, 1.36. None reproduces 22, 9, 3.5, 0.75 at once. The reproduction's gaps are 11% (copilot), 11% (codex), 25% (hermes) and 44% (pi) below mine in rate; for pi 187 of my 421 events would have to be absent, and the event count of the 59 week-1 events is not the explanation (week 1 has 5 pi sessions). **The gap in the harness rates is open [U]**; likely a different harness attribution or request denominator, which only the reproduction's query could settle. I do not think the lead owes it (the lead's answer: no query owed); my cost conclusions use the harness table only in the descriptive column, and the headline cost does not depend on it.

## 2. Provider cache lifetimes [F] `c5-b1-null-policies-output.txt`

**Correction.** The 3c sentence "A 0.37, B 0.69, C 0.49, D 0.53 (null = 0; 0.64 excluded), E 0.67" mixed conventions (D and E were read from the null = 0 block). Under the recommended per-provider rule (mean cached share per request at idle gaps of 300 to 3,600 s): **A 0.365 (n = 10,078), B 0.693 (8,579), C 0.492 (1,834), D 0.642 (1,211), E 0.744 (482)**; range 0.37 to 0.74. The pooled figure is 0.525 (0.485 to 0.572). Under null = 0: A 0.365, B 0.693, C 0.492, D 0.532, E 0.673; excluded: 0.825, 0.698, 0.552, 0.642, 0.789.

Two cautions of mine [I]: D's and E's figures under the rule are computed over the requests that were kept (D: 1,211 of 1,463; E: 482 of 533 in the gap bin; the rest dropped as undecidable), so they are conditional on a non-null count; and E has n = 482. The scope-table row 4 of 3c becomes: "cache lifetime: cached share 0.52 to 0.55 after 5 to 60 min, pooled (per-provider rule 0.525); by provider 0.37 to 0.74 (A 0.37, B 0.69, C 0.49, D 0.64, E 0.74); mean per request". The sentence "one pooled number hides a factor of two" stands (0.37 against 0.74).

## 3. D5 is test_normal; percentiles from committed code [F] `d3-aw-percentiles-output.txt`

D5 (study `d5`, 168 tasks, three arms) is labelled "AppWorld dev" in 3c and was pooled into the 23-cell medians and ranges. It is test_normal [R, the lead's note] and must not be pooled with dev. **Superseding 3c section 1.2:** the cells are now reported as 20 dev cells and 3 D5 cells; percentiles are computed by `d6r3d_aw_percentiles.py` (linear interpolation; the 3c percentiles were typed from the output and not computed by committed code; the audit's recomputation 0.42/0.79 and 0.625/1.65 for all 23 cells is right and my 0.41/0.75 and 0.61/1.59 were wrong).

| estimand and set | per-task SD: min / p25 / median / p75 / max | tasks for a 95% half-width of 0.05: median (min to max) | of 0.10 |
|---|---|---|---|
| mean of per-task ln ratios, **20 dev cells** | 0.26 / 0.41 / **0.56** / 0.71 / 1.15 | **474** (103 to 2,030) | 118 (26 to 507) |
| ln ratio of totals (A), **20 dev cells** | 0.39 / 0.60 / **0.83** / 1.33 / 2.02 | **1,074** (236 to 6,277) | 268 (59 to 1,569) |
| mean of ln ratios, D5 only (3 cells, test_normal) | 0.83 / 0.95 / 1.06 / 1.15 / 1.24 | 1,739 (1,063 to 2,344) | 435 |
| ratio of totals, D5 only | 2.06 / 2.23 / 2.41 / 2.75 / 3.09 | 8,888 (6,509 to 14,646) | 2,222 |
| for comparison, all 23 cells as in 3c | 0.26 / 0.42 / 0.64 / 0.79 / 1.24 and 0.39 / 0.62 / 0.97 / 1.65 / 3.09 | 633 and 1,432 (3c said 629 and 1,446, from the rounded SDs) | 158 and 358 |

The two bases of the "1.6 times" and "2.3 times" are now the same: for the 20 dev cells the median per-cell ratio SD_A/SD_m is 1.51 and the median per-cell ratio of tasks is 2.27 (= 1.51²; the ratio of the two medians of tasks, 1,074/474, is also 2.27). For all 23 cells the per-cell figures are 1.64 and 2.69 and the ratio of medians 2.26, which is why the two numbers in 3c looked inconsistent. D5's SDs are those of a different split with 168 tasks; they say what a test-split run would look like, not what dev variance is, and I do not use them for dev planning. The 3c sentence "in noisy cells (D5, ratio of totals SD 2.1 to 3.1)" stays correct as a statement about D5 and is now labelled so. As before these are half-widths, not power; power and margins are the lead's.

**The PS sign statement (3c 1.1).** With D5 labelled: PS over A1 in the four dev cells has requests 0.68, 0.68, 0.63, 1.14; prompt 1.36, 0.72, 0.56, 1.26; output 1.39, 0.89, 1.04, 1.10. The D4-GLM pattern (requests down, prompt up, output up) holds in one of four dev cells under strict signs; D5 (0.85, 1.03, 1.34) is a second only if +3% in prompt is called "up" (strict signs: 2 of 5; with a flat band of ±5% on prompt and output: 1 of 5, D4 only). "Two of five cells" and "D5 flat" in one paragraph were not consistent; the count is 2 of 5 strict, 1 of 5 with the band.

## 4. The "plus or minus 30%" statement, per arm [F] `d3` (arm-over-A1 ranges over cells)

**Withdrawn as a statement about structural arms in general; it held for PS only** (and for PS the ranges are −44% to +39%, so "about ±40%" is closer than ±30%). Per arm (ratio of means over A1, all cells | dev cells only; cells in brackets):

| arm | requests | prompt tokens | output |
|---|---|---|---|
| PS [5 \| 4] | 0.63 to 1.14 | 0.56 to 1.36 | 0.89 to 1.39 |
| CA [5 \| 4] | 0.84 to 1.19 | 0.34 to 1.23 | **0.20 to 2.15** \| 0.20 to 1.10 |
| K0 [5 \| 4] | 0.52 to 0.95 | **2.31 to 5.34** \| 2.62 to 5.34 | 0.44 to 1.12 \| 0.63 to 1.12 |
| H [2] | 0.79 to 1.13 | 0.92 to 1.34 | 0.87 to 1.17 |
| KS-60 [2] | 0.58 to 0.90 | 0.92 to 1.34 | 0.96 to 1.06 |
| KS-120 [2] | 0.54 to 0.97 | 1.79 to 2.21 | 1.23 to 1.36 |
| M [2] | 0.63 to 0.97 | 0.71 to 1.06 | 0.95 to 1.01 |

Restated: **T3 and T4 move with the arm, by a factor from about 0.2 to 5 in components, not ±30%**: K0's prompt is 2.3 to 5.3 times A1's, CA's output 0.20 to 2.15 times (the 2.15 is D5, a test split cell; dev 0.20 to 1.10). The sign of a component depends on the arm, the model and the harness, and the bill ratio is the net of terms of both signs. These are structural arms, not menu-size contrasts, so none is evidence on the size of T3 or T4 as a function of D. The scope-table row 6 of 3c is replaced by this paragraph.

## 5. The three 2.3 to 2.8 SE contrasts, counted properly [F] `d5-looks-output.txt`, `c3-b3-pooled-output.txt`

**Looks in `c3-b3-pooled-output.txt`:** 51 effect estimates: event study 16 (4 groups × 4 outcomes), strata 24 (4 types + 2 gap strata, each × 4 outcomes), contrasts 8, dose-response 3; plus 19 heterogeneity z (16 event, 3 dose-response). Before that, round 3b looked at halves A and B separately and at the same quantities, and four independent reports had looked at related ones (LEDGER). "Eight looks" understated it.

**Counts of |z| (estimate/SE):** at least 1.96 in 23 of 51 (a chance count of 2.6 if all were null and independent; they are not independent, and most of the large ones are tool calls per request, which rise by about +0.2 in every group, including the small-change placebo); at least 2.3 in 20; Bonferroni thresholds: 2.73 over the 8 contrasts, 3.30 over all 51. Heterogeneity: 0 of 19 z reach 1.96 (largest 1.82; 1 expected by chance), which tells nothing about absence of heterogeneity at these SEs.

**The contrasts.** Of the 8: increase minus small change on error share z −2.71, on endings −2.32; decrease minus small change on completion +2.77. **Only the last clears the Bonferroni threshold for 8 (2.73), by 0.04, and none clears it for 51.** The strata point the other way on the same outcome: events of type **"same names, other size"** are followed by a **fall** in ln(1+completion) of −0.190 (SE 0.073; z −2.60), against +0.163 (SE 0.055; z +2.96) for remove-only events. Remove-only events mostly belong to the decrease group [I; the overlap is not tabulated], but the "same names, other size" events, which change the block's size in either direction, go the other way, so a story in which a smaller exposed block lengthens output is not supported consistently across the two ways of cutting the same events. I withdraw "a shrinking block followed by longer output is the one worth a designed test" and call the decrease-minus-small completion contrast **post hoc and unreplicated** (the largest z of eight is picked after the fact). Whether a designed test of D on output is worth running depends on the lead's design, not on this contrast. My 3c text and LEDGER line "what noise predicts" (B3-4 and B3-5 on half B) is replaced by: "the failure of B3-4 and B3-5 on half B is compatible with noise; nothing in the data distinguishes it from a real difference."

## 6. Causal phrases, restart, log [F]/[I]

Rewordings (each replaces the 3c phrase):
- "The harness differences are a type mix" → **"the harnesses differ in type mix (remove-only share 73% in codex, add-only 50% in copilot, same-name size changes 84% in opencode), in events per 1,000 requests (1.4 to 25 among the larger harnesses), and in bill per request; I have not apportioned the loss differences among the three."**
- "A change event itself, whatever its size, marks a phase of the session" → **"all change events, including the small-change placebo, show nearly the same shifts in tool calls per request (+0.20) and in endings within 20 requests (+0.13); so the shift is shared by events regardless of size and the control windows do not match it; a session-phase effect would produce this, but I did not test that, and other explanations (event definition, window overlap) are not excluded."**
- "The difference [in the ln L elasticity] is the null convention, not weighting" → **"within my own code, switching the null convention moves the ln L elasticity from −0.29 (null = 0) to −0.28 (per provider) to −0.25 (excluded); the independent −0.24 is 0.01 beyond the excluded value, which I have not explained (weighting is untested). That null rows are over-represented in short sessions is my reading of the cold-start rows [I], not tested here."**
- "What noise predicts": see item 5.

**Restart.** The 3c sentence "after the final round-3b commit the laptop restarted" is wrong. Audit 5 gives a boot at 20:19:32 and my resumed session at 20:22:31; by my commit times the restart happened **between 20:03:48 (7421f0f) and 20:23:58 (2cf9938)**, that is during round 3b, and my last two round-3b commits (20:24:34, 20:24:40) came after it. I have no clock record of my own actions before the restart; the audit's "a /tmp task directory of D6's created 20:23:09" is consistent with my post-restart checks but I cannot confirm what it was.

**Log and files.** `LOG.md` in this folder has clock times for this round and, for round 3c, the file modification times (21:36 to 21:49 on 2026-12-05; the round-3c LOG itself recorded no clock times). It names the five lead files read in round 3c: the round-3b integrity audit (audit 5), the round-3b science review, the null-cache-semantics review, the power-cost review and the formulation-margins review (all dated 2026-12-05, read with `git show v5-groupb:`), besides the brief. The recount of the 10 weeks now has a script: `d6r3d_fi_events.py` prints counts per weekly file.

## 7. The small items [F] `d7-small-items-output.txt`

- **"Bound effects above about 50%"**: the 48% is the 80%-power minimal detectable slope (2.8 SE = 0.171). The 95% interval of the pooled slope (+0.088, SE 0.061) is −0.032 to +0.208, i.e. **−7% to +61% in requests over a 10-fold change of D** (point +22%). The logs exclude effects on requests larger than about +61% (and below about −7%) over a 10-fold change, not "above 50%".
- **"Factor of 2"** is 11.6/5.1 = **2.3** (per provider; 2.3 under null = 0, 2.15 excluded).
- **The cancellation note (1.08/1.07/1.06)**: from the shares printed in `round3/s4-regime-map-output.txt`, predicted over measured definition share is 0.134/0.124 = **1.08** (2 to 15 requests), 0.098/0.099 = **0.99** (16 to 60), 0.051/0.047 = **1.09** (61 and over). My 3c ratios 1.07/0.99/1.06 came from the rounded cost ratios (0.90/0.84, 0.71/0.72, 0.66/0.62); the "1.08" in 3b was the first bin. The closed form is within 9% of the measured share in all three length bins.
- **Account counts**: dose-response uses **235 accounts** (341 groups), the event study **110 accounts**; "all 267 accounts" in 3c 1.3 applies only to the data, not to these estimates.
- **"About 2 points"**: raising r from 0.1 to 0.25 and 0.5 moves the pooled share at D at least 26k by **+1.9 and +2.9 points** (19.0 to 20.9 and 21.9%).
- **"Window binds"**: the 3c sentence "it is a small share where the window binds" is replaced by **"it is a small share of the prompt at long prompts (median 3.2% at 200 to 500k tokens); I do not have the model windows, so I cannot say where the window binds."**
- **P5 break-even units**: P5's break-even is in tools (10 to 30). In these logs the pooled number of tokens per exposed tool name is 370 (median per request 358; median over sessions 409; 443 for sessions with a median D of 10 to 26k, 352 at 26k and over). Sessions with D under 10k expose a median of 11 names, sessions with D of 10 to 26k expose 30, and sessions at 26k and over expose 112. So in **counts**, the median session at D of 10 to 26k is at the top of P5's 10 to 30 range and the median session at 26k and over is far above it; in tokens, 10 to 30 tools is 4 to 13k tokens at FreeInference's token size per tool. P5's own tokens per tool I have not looked up [U], so "break-even already crossed at 10 to 25k" is restated as: **at FreeInference's tokens per tool, P5's 10 to 30 tools correspond to about 4 to 13k tokens of definitions, and the sessions above 13k are beyond that range in count; whether the break-even transfers depends on P5's tokens per tool and on the model, which is not in these logs.**

## 8. What I changed my mind on, and what I did not
- Changed: 4,495 is the right count for its window (I had called it unreconciled); 1.2% is consistent across windows; the PS-only scope of ±30% and the post hoc status of the contrast, the provider lifetimes, D5 labelling, the restart timing and five small numbers.
- Not changed, challenged: the audit's attribution of 4,495 to a transition filter (finding 1); the harness-rate gap to the reproduction remains open under five named denominators, which I record rather than explain.
- Not touched: margins, power, budgets, null semantics and the experiment proposal are the lead's; my B7 numbers stay advisory input.

## 9. Scope (replaces the affected rows of 3c section 4)
| claim | population | regime | objective | estimand |
|---|---|---|---|---|
| tool-definition events: 4,495 (weeks 2 to 16, round 3) and 4,554 (16 weeks), 3.7 per 1,000 requests; cost 1.0 to 1.3% of the bill | FreeInference, 267 accounts | harness-driven changes, all gaps | T2 | loss over bill, null convention named |
| cache lifetime: 0.52 to 0.55 pooled after 5 to 60 min; by provider 0.37 to 0.74 | FreeInference | idle gaps | cost | mean per request; D and E over kept requests |
| structural arms move components by arm-specific factors (0.2 to 5 in some), sign model- and arm-dependent | AppWorld: 20 dev cells and 3 D5 cells (test_normal) | structural arms | requests, prompt, output | ratio of means |
| per-task SD of the bill: 0.56 (mean of ln ratios) and 0.83 (ratio of totals), medians over 20 dev cells; 474 and 1,074 tasks for ±0.05 | AppWorld dev | per arm | half-width, not power | as named |
| behavioural channel: pooled slope +0.088 (SE 0.061; −7% to +61% over 10-fold D); event-study contrasts post hoc | FreeInference, 235 and 110 accounts | within account × harness | T3/T4 | slopes, DiD; exploratory |
