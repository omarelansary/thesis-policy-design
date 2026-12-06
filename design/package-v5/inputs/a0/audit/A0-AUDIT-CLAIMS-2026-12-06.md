# A0 audit 2: claims audit of the first results note (2026-12-06)

**Provenance.** Final report of a fresh-context subagent launched by the lead under AUTH-072 (6) (launch 2 of at most 3; the third was not used), read-only, no network, no recomputation from raw traces. It audited the first version of `../A0-RESULTS.md` (commit 041a1d9) against `a0-results.json`, `a0-results-listprice.json`, `../A0-PROTOCOL.md`, document 19, the DeepSeek study protocol and results, `requirements/REGISTER.md` section H and AUTH-072. The text below is the agent's report **verbatim** (model output; the harness indent is removed); it is evidence of what the auditor reported, not a verified fact. Statements of the auditor marked "inferred" were confirmed by audit 1 (`A0-AUDIT-RECOMPUTE-2026-12-06.md`): the request counts included the 429 retry rows. The lead's reaction (what was applied, and where) is in `../A0-RESULTS.md` section 8 and `ops/DESIGN-DECISIONS.md` WD-134. Two limits of this audit: its "could not check" list (the auditor could not see the git-ignored `local/` folder or the analysis script from its sandbox view). The lead adopted the "Weight of the 0.93" suggestion as co-headlines (0.82 and 0.93 side by side) and did not choose between them.

---

CLAIMS AUDIT of A0-RESULTS.md (read-only; JSONs, protocol, doc 19, DeepSeek protocol/results, AUTH-072 read; nothing recomputed from raw traces).

**1. Numbers vs JSON.** Every figure I could trace matches a0-results.json or a0-results-listprice.json to the stated rounding. This covers the headline, the 42-task rows, B (0.937/0.897/0.817; list price 0.838), the sweep, the capped-excluded rows, cost per passed task, the sensitivity (0.929 (0.710 to 1.195)), Delta and its subsets, the S/F values, the secondary table, and the control values (1.518 (0.875 to 1.776), 1.113 (1.005 to 1.231), 1.20, 0.963 vs 0.934). Errors found:
- Section 6 R2: "inside the range except 1.11 and 1.19" is wrong. Both upper ends sit below 1.3. The values outside [0.7, 1.3] are the lower ends 0.689 (57 tasks) and 0.643 (42 tasks).
- Section 7(ii): "interval about plus or minus 0.15 (ln 0.79 to 1.23) as predicted" does not fit the JSON. The ln half-width is 0.19 for 57 tasks (0.689 to 1.010 around 0.818) and 0.28 for 42 tasks. The "0.79" matches no bill bound; it is close to the requests geometric-mean lower bound 0.787.
- "About 12% fewer requests" is the geometric mean (0.883). The ratio of totals is 0.9185, which is 8% fewer. "About 7 times less searching" is 7.7 pooled and 6.2 / 10.1 by pass.
- Not in the JSONs, so unchecked: the leave-one-out control figures (1.083, 1.081, 0.66 to 1.36, "bill ratio 1.9"), the 1,628-request count and the ledger (`local/` does not exist here), and the script `tools/a0_analyze.py` (absent from the workspace).

**2. Claim vs evidence.**
- "Accuracy maintained at every declared margin" matches the grid (all five M, both co-primary sets, JSON). It is safe only as the grid's label for "lower bound above -m". It is not safe as a plain claim about S.
  - Delta is +0.061 (+0.009 to +0.123), but pass 2 alone is -0.018, and the capped-excluded and first-attempt variants have lower bound 0.000.
  - Under rule F the gain (3.5 tasks per pass) is below the larger flip count (4), so it is not distinguishable. The note lists F but does not say this.
  - A1 is the weakest stored arm (48.0 successes against PS 51.5, K0 50, CA 55), so part of the "gain" may be a low baseline.
  - The note states intervals under-cover (0.81 to 0.92 simulated). Widening the lower half-width 1.5 times would still give about -0.024 (M at 0.05 holds). Widening it about 2.1 times would break it.
- "Kept accuracy at least as high as A1": reword to "no loss shown; point +0.06, not distinguishable from 0 by rule F".
- "Saving of about 10 to 30% is consistent": the 57-task interval is a saving of about 0 to 31%. The first-attempt sensitivity interval is -20% to +29%. The 10% lower end is arbitrary.
- "Probably below A1's" (section 6) is stronger than "not resolved"; drop "probably".
- "Saving comes from fewer search steps, not fewer visible tokens" is [I] only. Prompt tokens per request are equal and completion tokens are 3% lower, so the bill gap is a request-count effect. My point 6 argues request counts include 429 retries (see Q6).
- "Runaway loops are a property of the model and route, not of H" overreaches. A1 also loops (control, A1 pass 2 on `37a8675_2`), but the data cannot separate H's propensity. It supports "also occurs under A1".
- "Conservative for S under drift" holds directionally if the drift is route-wide and also hit H. The 10 tasks cannot establish it, and the control point (1.52) is driven by one refused task. Keep "if real".
- "Why margin 0.05": the logic is correct. M at 0.05 is a consequence of the point estimate, and the lower bound would be about -0.057 at true Delta = 0.
- Grid application: M/H/U, B-/Bu/B+ and the two-sided 95% intervals are as the protocol declared, and the arithmetic of the 5 x 2 grids matches the JSON. Omissions:
  - H vs PS on the 42 tasks is B+ at every margin (note says only "unresolved").
  - H vs CA at list price is 0.683 (0.516 to 0.882), which excludes 1.
  - H vs CA pass 2 is "stated as different" under rule S/F (0.66).
  - H vs K0 42-task accuracy is U at 0.075.

**3. Estimation-only and order.** Compliant. No p-values or decision thresholds, A is bold and first with B beside it, and "not stated as different" follows rule S/F correctly (|1-0.818| = 0.18 is below S 0.242 and 0.267). Labelling:
- Leave-one-out is labelled post hoc. Capped exclusion is labelled "conditions on an outcome" and was pre-declared.
- The first-attempt sensitivity is "pre-declared" only in the sense that it was written after the stop and before further requests. Say so.
- Weight of the 0.93: it is too little. The amended rule says a `refused_400` task counts as failed with its bill, and that is how the control's refused task was handled (JSON `refused_400_tasks_counted_as_capped`: ctl only). `37a8675_2` was re-rolled solely because it occurred before the amendment and the resume helper reruns unfinished cells. Same event, two treatments. The amendment itself notes the re-roll rule applies to "a task that failed by its own behaviour", yet no stored arm's behavioural failures were re-rolled.
- Section 1's "first attempt excluded per the DeepSeek rule" is a misapplication. That rule covers crashes and provider cuts, and the amendment classed this as arm behaviour. Present 0.82 and 0.93 as co-headlines: "0.82 with the re-roll, 0.93 counting the refused first attempt (0.71 to 1.20)". The 0.93 also sits inside the prior H range of 0.94 to 1.00 that R2 cited. The 0.82 lies outside it, and the note does not say so.

**4. Amendments.** The threshold of 100,000 tokens (chosen after seeing 260,803) is low-leverage. Any threshold under 260k gives the same result here, and the amendment honestly labels it [S]. The consequential flexibility is the re-roll, as above. The disclosure of the amendments is fair and detailed, except that the note's bug-fix text should say the control interval was chosen after the script crashed. That is harmless but post hoc. AUTH-072 (3) allows continuing past a stop by written amendment, so the process is compliant. HTTP 400 is a listed stop, so the changed stop class should be said to widen the authorised stop rule. Refusals appear only in the December period: two of about 124 task runs (H one, A1 control one), against none in about 285 November task runs. This follows from the DeepSeek study completing under a stop-on-400 rule, which I inferred and did not check. It is unremarked evidence of route or model drift.

**5. Prior predictions.**
- R1: met (lower bound +0.009).
- R2: wrong sentence (see Q1). The point 0.818 is inside [0.7, 1.3]. The note omits that the earlier-H range was 0.94 to 1.00.
- R3: reported.
- R4: "met by the points" is generous.
  - The protocol said "requests per task ratio" without naming the estimator. The ratio of totals is 1.20 (outside 0.85 to 1.15). The geometric mean is 1.113 (inside), with the upper bound 1.231 outside.
  - The JSON also shows control prompt tokens per request 30,975 against 21,042 (+47%) and completion tokens 2,320 against 1,558 (+49%). Part of this may come from the refused task.
  - The protocol says to state "possible drift" next to every comparison with the stored baselines. Sections 2 and 4 do not.
  - Say: "R4 met by the geometric-mean point only; not by the ratio of totals or the interval".

**6. Missing caveats, and a likely counting problem.**
- (a) The "requests per task" cells appear to include HTTP-429 retries. H: 13.0 x 57 + 11.91 x 57 = 1,420, and the information block shows 1,299, a difference of 121 = 62 + 59 429s. Control: 155 against 142, a difference of 13. The stored baselines had 0 to 1 error. So H's successful requests are about 11.4 per task against A1's 13.55 (-16%, not -8%). The control's totals ratio would be about 1.10, not 1.20. This is inferred from the JSON and needs the recompute auditor's confirmation. If confirmed, the "12% fewer" and the R4 figures are not like for like.
- (b) The 429 volume itself (about 120 against about 3 in November) is evidence of a different route state. The 70 s waits may also affect the cache. The note does not mention this.
- (c) H vs CA price dependence is missing (0.833 to 0.683).
- (d) The predicted-subset arm was designed on dev tasks, 15 of which are inside the 57.
- (e) State at the top of the results section that H is not better than PS (Delta 0.000).

**7. "Planning stands" (document 19).**
- It is consistent. At true Delta = 0 the lower bound would be about -0.057, and a power-0.8 claim at m = 0.05 needs a half-width of about 0.035.
- It omits that the observed half-width (0.053 / 0.061) is narrower than A0's stated resolution of 0.08 to 0.10. Planning is conservative for S on this route, with low discordance (6/57). Add this sentence, and do not call the bill interval "as predicted" (Q1).

**Ranked findings**

| # | Finding | Rank |
|---|---|---|
| 1 | Refused first attempt treated differently from the control's; 0.82 headline vs 0.93; "probably below" and "10 to 30%" | changes a conclusion |
| 2 | Request counts include 429 retries for H and the control (inferred); "12% fewer" and R4 not like for like | changes a conclusion if confirmed |
| 3 | R4 "met": not met by ratio of totals (1.20), interval, or tokens per request; "possible drift" not repeated per comparison | needs rewording |
| 4 | Refusals and 429s appear only in December: drift evidence; "not of H" is overclaimed | needs rewording |
| 5 | R2 sentence wrong; ±0.15 "as predicted" wrong (ln 0.19 / 0.28); 0.82 is outside the prior 0.94 to 1.00 | needs rewording |
| 6 | "Accuracy maintained" and "at least as high": rule F, pass 2, A1 low baseline, under-coverage | needs rewording |
| 7 | Omitted: H vs CA at list price and pass 2; PS 42-task B+; A0 accuracy resolution narrower than planned | needs rewording |
| 8 | "About 12% fewer" (geomean vs 8% totals); "7 times" (7.7; 6 to 10) | minor |
| 9 | Leave-one-out and the ledger count not traceable to the JSON | minor |

**Rewordings.**
- Section 2 headline: "A = 0.82 (0.69 to 1.01) if the re-rolled task is used, 0.93 (0.71 to 1.20) if its refused first attempt counts, as the amended rule and the control do. Not resolved either way."
- Section 6: replace "probably below A1's" with "point estimate below 1 in both treatments".
- R4: "Met by the geometric-mean point (1.113) and the cached share; not by the ratio of totals (1.20), the upper bound (1.231) or tokens per request (+47%); possible drift applies to every comparison with stored baselines."
- Section 1: replace "excluded per the DeepSeek rule" with "re-rolled by the resume mechanics; counted as failed in the sensitivity".

**Could not check.** Raw traces, the ledger, the analysis script, the control's leave-one-out figures, the amendment timing, and whether the geometric-mean requests figure includes 429 retries.
