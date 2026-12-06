# Audit 6: D6 round 3c report (fresh-context auditor, read-only; filed by the lead, 2026-12-05)

Provenance: fresh-context auditor under AUTH-071; read everything via `git show v5-d6:` (commit 9435213); recomputed the committed `d6r3c_aw_tokens.py` on `aw-vectors/aw-per-task-vectors.csv` (byte-identical to `c1`); could not recompute `c3` to `c5` (FreeInference data are local to D6). The lead has not re-run these checks. Labels: [F] verified, [I] interpretation, [U] unknown. Not an edit of D6's files.

## Verdict
The report is faithful to its output files: no transcription error in sections 1.1 to 1.5, 1.7, 2, 4 beyond the small items below; all seven corrections are answered; privacy clean (0 matches in 19 committed files for 16+ hex strings, emails, URLs, absolute or home paths); scope clean (one commit, 19 added files, all under `round3c/` or `tools/d6r3c_*.py`; no ops/requirements/config/.claude edits); `git merge-tree --write-tree v5-groupb v5-d6` is clean (non-fast-forward; no overlapping paths).

## Ranked findings
| # | finding | class |
|---|---|---|
| 1 | **R3c-A1 is mis-framed.** The 4,495 is D6's own round-3 count (`d6r3_fi_analyze.py` counts `mut.transition == "mutation"` and cause `tool_definitions`; round 3 reported 4,495 and a loss of 1.2% (0.8 to 1.7)); the 3b and 3c scripts count cause `tool_definitions` with a predecessor and no transition filter (4,554; +59). The reproduction's "4,495 ... identical against R3-R1" reads as agreement with round 3, not a second count. Both round to 0.37% of 1,222,199 requests. Harness rates: reproduction lower by 11%, 11%, 25%, 44% (copilot, codex, hermes, pi); 59 events cannot explain pi (187 would have to go): likely harness attribution or denominator scope [I]; the reproduction's query is not in the workspace [U]. | changes a conclusion (item 4 not reconciled) |
| 2 | Scope row 4 range "0.37 to 0.69 by provider" mixes conventions: the recommended per-provider rule gives A 0.37, B 0.69, C 0.49, D 0.64, E 0.74 (range 0.37 to 0.74). | needs rewording |
| 3 | D5 (168 tasks) is test_normal, labelled "AppWorld dev" and pooled into the 23-cell SD medians and ranges (the D5 rule: aggregate only, never pooled with dev). | needs rewording |
| 4 | "T3/T4 of the order of plus or minus 30% in structural arms" holds for PS only (PS prompt already -44%/+36%); CA output ratios 0.20 to 2.15, K0 prompt 2.3 to 5.3. | needs rewording |
| 5 | Three contrasts at 2.3 to 2.8 SE: "eight looks" understates multiplicity (also 12 event-study cells, 8 strata, 16 heterogeneity z); Bonferroni over 8 is about 2.73: only decrease-minus-small completion (2.77) clears it; the contrary stratum "same names, other size" completion -0.190 (2.6 SE) is not mentioned; singling out the largest z is post hoc. | needs rewording |
| 6 | Causal phrases: "harness differences are a type mix" (loss also depends on event rate and bill per request), "a change event marks a phase", "what noise predicts"; "difference is the null convention, not weighting" is untested. | needs rewording |
| 7 | Restart timing: the report says after the final round-3b commit (71cb135, 20:24:40); audit 5 gives boot 20:19:32 and resumed session 20:22:31; commits 2cf9938 (20:23:58), a2c7a6c, 71cb135 are after boot. By commit times: between 20:03:48 and 20:23:58. | needs rewording |
| 8 | Section 1.2 p25/p75 (0.41/0.75; 0.61/1.59) do not match a recomputation from `c1` (0.42/0.79; 0.625/1.65) and the script does not compute percentiles; "1.6 times the SD" (per-cell median ratio 1.63) vs "2.3 times the tasks" (ratio of medians 1446/629) use different bases. | minor |
| 9 | "Bound effects above about 50%" is the 80%-power minimal detectable slope (48%); the 95% upper bound of +0.088 plus 1.96 x 0.061 is 0.208, about +61%. | minor |
| 10 | Ratio-of-ratios item (1.08/1.07/1.06) muddled: the third bin's share ratio is 1.085, the first bin's 1.081. | minor |
| 11 | "Factor of 2" is 11.6/5.1 = 2.3; "two of five cells" vs the same paragraph calling D5 flat; "all 267 accounts" (dose-response uses 235, event study 110); "about 2 points" (1.9 to 2.9). | minor |
| 12 | "A small share where the window binds" contradicts "windows are not in the logs" (say "at long prompts"); P5's break-even is in tools (10 to 30), the report gives no tokens-per-tool conversion for "already crossed at 10 to 25k". | minor |
| 13 | LOG has no clock times, does not name the five lead files, the 10-week recount has no script. | minor |
Confirmed correct: section 1.1 ratios and K0 cache-read ratios 4.55, 2.43, 2.74, 4.24, 6.18; 1.2 medians (629, 157; 1,446, 361) and ranges; 1.3 all eight contrasts and the heterogeneity z; 1.4 type shares 16+48+29+7 = 100, 83 to 84%, break-even 120 to 140 requests, one swap per 268 requests, implied mean request bill about 28k; 1.5 all B1 and regime rows; Copilot 6.6% and 7.9%; the ledger and leakage disclosure consistent with LEDGER and LOG (B3 protocol commit 20:02:04; B4 at 20:00:59).
Could not check: FreeInference data; scripts line by line; the reproduction's query; API or money use; the A-provider reading of the null review.

## For the lead (the auditor's list, with the lead's reading)
1. Do not carry "4,554" and "1.0 to 1.3%" as reconciled with the reproduction until D6's round-3 filter question is answered; the cost conclusion itself is unaffected at the precision shown.
2. D6's request for a per-arm bill SD is already in `c1`; do not use D5 cells as dev-population variance.
3. `v5-d6` merges into `v5-groupb` cleanly (non-fast-forward). AUTH-071 amendment 1(e) lets the lead merge after the corrections are shown; the lead waits for D6's reply to this audit unless the human says otherwise.

## Correction (lead, 2026-12-06, after D6's round 3d)
Finding 1's explanation was wrong: the auditor marked the transition filter as [I] ("likely"), and D6's round 3d (`d1-events-output.txt`; commit b59f3ad on `v5-d6`) shows that all 4,554 events have transition `mutation`, so the filter removes nothing; **4,495 is round 3's 15 confirmation weeks (13,911 sessions, 1,211,461 requests) and 4,554 the 16 weeks; week 1 holds the 59 events (4,495 + 59 = 4,554)**. Both counts are right for their windows; the reproduction's two figures are not a discrepancy. The gap in the harness rates (copilot 24.7 against 22, codex 10.1 against 9, hermes 4.7 against 3.5, pi 1.35 against 0.75 per 1,000 requests) stays open and is not blocking. The lead has not re-run D6's count; the arithmetic of the 59 matches the auditor's own "+59".
