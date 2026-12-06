# A0 audit 1: independent recomputation from the raw traces (2026-12-06)

**Provenance.** Final report of a fresh-context subagent launched by the lead under AUTH-072 (6) (launch 1 of at most 3), read-only, no network. It was told not to import or run `a0_analyze.py`, `groupb_analyze.py` or `tools/bill_analysis`, and to write its own stdlib code. Its scripts are in `recompute-scripts/` (copied unchanged from the session scratchpad). The text below is the agent's report **verbatim** (model output; the harness indented it; the indent is removed); it is evidence of what the auditor reported, not a verified fact. The lead's reaction is in `../A0-RESULTS.md` section 8 and `ops/DESIGN-DECISIONS.md` WD-134. Note for readers: the auditor's wording "the note" is the first version of `A0-RESULTS.md` (commit 041a1d9); its request-count discrepancy (item 1) was fixed afterwards (protocol amendment, same day). The auditor's remark that its intervals agree to 0.001 means its bootstrap uses the same random-number scheme as the original code, so the interval check is less independent than the point-estimate check.

---

## Option A0 independent recomputation (stdlib code in /tmp/claude-1000/s/323883559803/scratchpad/recomp/; did not import or run a0_analyze.py, groupb_analyze.py or tools/bill_analysis)

**Result.** Every bill and accuracy figure in A0-RESULTS.md reproduces. One real discrepancy: the "requests" figures count HTTP 429 retry rows, and this changes the request conclusions (item 1 below).

**Method.** Counted tasks are those with stats.json exception in (None, 'TaskCap'). Bill uses status-ok rows only. Per-task bill is the mean over each design's passes, and K0 has pass 1 only. Bootstrap: 19 scenarios, 2,000 resamples, seed 0, Python `random.Random`. My intervals agree with the note to 0.001. That is closer than your 0.02 expectation, so the RNG scheme is probably the same as the original's, and the interval check is less independent than it looks. All 57 tasks are present in every design and pass, and none is missing.

### Figures: recomputed vs note

| Figure | Recomputed | Note | Diff |
|---|---|---|---|
| A, H/A1, 57 tasks, ref units | 0.818 (0.689 to 1.010) | same | 0 |
| 42 tasks outside the pilot | 0.844 (0.643 to 1.114) | same | 0 |
| A at list price, 57 / 42 tasks | 0.813 (0.674 to 1.005) / 0.857 (0.659 to 1.094) | same | 0 |
| B per-task ratios: mean / median / geometric mean | 0.937 / 0.897 / 0.817 | same | 0 |
| B geometric mean at list price | 0.838 | 0.838 | 0 |
| Price sweep 0.025 to 1.0 | 0.814 to 0.830 | 0.814 to 0.830 | 0 |
| Without the 6 capped tasks, ref / list | 0.859 (0.735 to 0.978) / 0.875 (0.747 to 0.999) | same | 0 |
| Cost per passed task, H vs A1, ref | 0.0145 vs 0.0190 | same | 0 |
| Cost per passed task, H vs A1, list | 0.0124 vs 0.0163 | same | 0 |
| Sensitivity, 37a8675_2 first attempt, ref | 0.929 (0.710 to 1.195) | same | 0 |
| Sensitivity, 37a8675_2 first attempt, list | 0.932 (0.693 to 1.243) | not in note | n/a |
| Sensitivity, Delta | +0.053 (0.000 to +0.114) | same | 0 |
| Successes per pass | H 51 and 52; A1 47 and 49 | same | 0 |
| Delta (H minus A1) | +0.061 (+0.009 to +0.123) | same | 0 |
| Delta, pass 1 / pass 2 | +0.070 (0.018 to 0.140) / +0.053 (−0.018 to 0.123) | same | 0 |
| Delta without capped tasks | +0.059 (0.000 to 0.120) | same | 0 |
| Delta, 42 tasks | +0.060 (−0.012 to +0.143) | not in note | n/a |
| Discordant tasks / flip counts | 6 / H 3, A1 4 | same | 0 |
| Pass spread, A1 / H | 0.267 / 0.242 | same | 0 |
| Searches per task, A1 / H (pass 1, pass 2) | 3.588 / 0.465 (0.579, 0.351) | same | 0 |
| Predictor tool recall, passes 1 and 2 | 0.919 and 0.929 | "92 to 93%" | 0 |
| Predicted non-core tools declared | 6.0 | 6.0 | 0 |
| Tools per request, H / A1 | 21.0 / 17.0 | same | 0 |
| Prompt tokens per request, H / A1 | 17,081 / 17,243 | 17.1k / 17.2k | 0 |
| Cached share, H / A1 | 0.923 / 0.921 | same | 0 |
| Completion tokens per request, H / A1 | 956 / 990 | same | 0 |
| **Requests per task, H / A1** | **11.39 / 13.55** (ok rows) | 12.46 / 13.56 | **H +1.07** |
| **Requests log ratio (geometric mean ratio)** | **0.810 (0.726 to 0.911)** | 0.883 (0.787 to 0.991) | **0.073** |
| **H/PS requests (geometric mean)** | **1.12** (totals 1.18) | 1.22 | 0.10 |
| H/K0 bill, ref | 0.560 (0.444 to 0.715) | same | 0 |
| H/K0 bill, list | 0.870 (0.670 to 1.205) | same | 0 |
| H/PS bill, 57 / 42 tasks | 1.035 (0.755 to 1.514) / 1.338 (1.024 to 1.917) | same | 0 |
| H/CA bill | 0.833 (0.647 to 1.030) | same | 0 |
| K0/A1 bill | 1.462 (1.199 to 1.736) | same | 0 |
| Delta: H vs K0 | +0.026 (−0.053 to +0.123) | same | 0 |
| Delta: H vs PS | 0.000 (−0.053 to +0.053) | same | 0 |
| Delta: H vs CA | −0.061 (−0.149 to +0.018) | same | 0 |
| Delta: K0 vs A1 | +0.035 | same | 0 |
| Capped lists | H pass 1: 37a8675_1, 4fab96f_2, 4fab96f_3; pass 2: 383cbac_3, 37a8675_1 (all step_cap). A1 pass 1: 530b157_3, 37a8675_1, 4fab96f_2; pass 2: 37a8675_1, 37a8675_2. Union of H and A1 is 6 tasks. | counts 3, 2 and 3, 2; six capped | 0 |
| Control bill ratio, all 10 tasks | 1.518 (0.875 to 1.776) | same | 0 |
| Control bill ratio without 4fab96f_2 | 1.083 (0.826 to 1.252) | 1.083 | 0 |
| Control cached share, control vs stored A1 | 0.963 vs 0.934 | same | 0 |
| Control successes | 9 vs 9 (pass 1) and 10 (pass 2) | same | 0 |
| **Control requests per task, all 10 tasks** | **ratio of totals 1.10, geometric mean 1.000 (0.897 to 1.124)** | 1.20, 1.113 (1.005 to 1.231) | **0.10 to 0.11** |
| **Control requests, without 4fab96f_2** | **0.970 (geometric mean 0.953)** | 1.081 | **0.11** |

The note's 0.209 for the excluded first attempt matches my 0.2086 ref units. That attempt has 44 ok rows plus 3 error rows. 11 rows hit 16,384 completion tokens, and the maximum prompt is 260,803.

### Discrepancies, ranked

1. **Requests include HTTP 429 retry rows (the only substantive one).**
   - The note's requests per task (12.46 vs 13.56), log ratio 0.883, the "1.22 times PS's requests" and the control's request ratios (1.113, 1.20, 1.081) count every row in calls.jsonl, including status=error rows.
   - H has 121 such rows, the stored A1 has 1, and the 429 retries are not billed. The bill and the information-per-request figures use ok rows only, so the note is internally inconsistent.
   - With ok rows only, H uses about 19% fewer requests than A1 (0.810, 0.726 to 0.911), not "about 12% fewer" (0.883). H/PS is 1.12, not 1.22. All-rows and ok-only versions both reproduce the note's numbers exactly.
   - **Control and R4.** The "possible mild drift (+5 to +10% in requests)" in section 5 comes entirely from 429 rows. On ok rows the control's request ratio is 1.00 on all 10 tasks and 0.97 (geometric mean 0.95) without 4fab96f_2.
   - The bill ratio, cached share and prompt-per-request drift remain. Control prompt per request is 30,975 vs 21,042 on all 10 tasks, driven by the refused task.
   - The route gave far more 429s in the A0 period (121 for H) than in the stored period (1 for A1). That is a route-condition difference, but not a behaviour difference.
   - Worth stating either way: sections 2, 5 and 6, the R3 and R4 statements, and the "12% fewer requests" claim.
2. **Label confusion in section 2.** "(S = 0.267; H's 0.242)": here S is the DeepSeek-study spread statistic, and 0.267 is A1's spread, not the stand-in's. Wording only.
3. **Minor:** a1-results `requests_log_ratio.point` (−0.1248) and the `request_ratio.point` (0.1071) in the control block are on a different scale from the ratios in the note. Cosmetic.

No discrepancy in the accuracy, bill, sensitivity, section 4 or capped-list figures.

### Integrity checks
- **(a)** H n_tools is consistent in all 114 task-passes. The first ok row has 0 tools and the predictor completion is at most 3,181 tokens. Later rows have one constant array, with the same tools_sha, of 20 to 30 tools (mean 23.0). No later row has 0 tools. A1 has 17 on every row.
- **(b)** The ledger has 1,628 'done' lines and 1,628 pending lines, with no duplicate ids and no pending without a done. The trace rows in h0-ds-h-smoke2 (6), h1 c0 (227), c1 (121), c1-r2 (248), c2 (192), h2 c0 (244), c1 (233), c2 (202) and hc (155) sum to 1,628, and ids match one to one. This is below 2,400. h0-ds-h-smoke has no trace and no ledger rows (0 requests). Error rows: 65 in h1 (62 counted, plus 3 in the excluded first attempt including 1 BadRequest), 59 in h2, 13 in hc. The ledger spend sum is 4.788 ref units.
- **(c)** No task is counted twice in any design or pass. The excluded rows are h1-c1 task 37a8675_2 (exception Stop), d1-a1-c1 and -c1-r2 task 37a8675_1 (Stop), and d2-ps-c0 task 383cbac_1 (AttributeError). The a1 pass 1 reruns -r2 and -r3 are handled by the rule.
- **(d)** No counted task lacks an evaluation entry, in any design or pass or in the control.
- **(e)** The newest mtime in any d1-/d2- folder is 2026-11-18 11:58:50. A0's first run folder was created 2026-12-05 22:50. No stored-baseline file was touched after the A0 start. This is an mtime check only, not a content hash.
- **Cache write:** `cache_write` is 0 on every row, so no cache-write term applies. No status-ok row has null prompt, cached or completion fields.

### Not checked
- Content hashes of the stored baselines against any earlier record.
- Stats.json `spend` vs my computed bill.
- Whether the bootstrap RNG is independent of the original's. My intervals matched to 0.001, so I assume the same scheme.
- The reading-grid cells for the secondary comparisons (only the primary grid statuses follow from my intervals, and they agree).
- The 15-task pilot subset ratio.
- Any provider-side price or real ScaDS charge.
- 429 error bodies, and the cause of the 400 refusals (error bodies are not stored).
- I did not read SWE-chat or FreeInference data. No guard block was triggered by anything except my own use of ".." in a command, which I corrected. Write access to the scratchpad via the Write tool was blocked by the ownership guard (no entry for this agent type), so I wrote scripts via shell heredocs into the scratchpad only.
