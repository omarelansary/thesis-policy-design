# DeepSeek-V4.1-Flash study on ScaDS: results (AUTH-044, INT-T-071; written 2026-11-18)

**What this is:** the main study's design (`../main/MAIN-STUDY-PROTOCOL.md`) on a third model and a different route: A1 (search on demand), PS (the benchmark's predicted subset), CA (the benchmark's code agent) and K0 (all 469 definitions declared), 57 AppWorld dev tasks (19 scenarios of 3), **two passes** for A1, PS and CA and one pass for K0, on the free university API (ScaDS) with model `deepseek-ai/DeepSeek-V4.1-Flash`. Protocol, schedule and limits: `DEEPSEEK-STUDY-PROTOCOL.md`; numbers: `deepseek-results.json` (`tools/deepseek_analyze.py`). **Estimation only; no accuracy-equivalence claim; never pooled with the OpenRouter models. Sections 1 to 6 use reference units** (no price had been named); **section 7 adds a dollar view at the OpenRouter list price of the same model (AUTH-045), which is a market reference and not what ScaDS charges**; bills in sections 2 to 6 are in reference units at 0.2, 0.02 and 0.6 per million tokens (fresh, cached, output), **an assumption and not a price**, and every ratio is also shown over a sweep of the cached/fresh price ratio r. Task text stays local.

## 1. How to read it [the main study's reading rules]
- A bill ratio of design X to A1 is the ratio of totals over the same tasks, both passes pooled; the interval is a bootstrap over the 19 scenarios (2,000 resamples), **the code flags every one of them as unreliable (72 of 72 intervals in the numbers file; 19 scenarios, and 14 outside the pilot, are few clusters); read every interval as rough.**
- **Two co-primary estimates:** all 57 tasks and the 42 outside the pilot. A design is said to differ from A1 **only when both estimates lie on the same side of 1, the 57-task interval excludes 1 and the difference exceeds both designs' pass-to-pass spread S**; otherwise "not resolved".
- Success is the evaluator's pass/fail. A success difference counts as distinguishable only if it exceeds the larger of the two designs' flip counts F (tasks whose outcome changes between the passes). **Distinguishable by this rule is not a statement of equivalence or of a mechanism.**

## 2. Results

**Cells (57 tasks per pass; K0 pass 1 only)**

| Design | Pass | Passed | pilot 15 / other 42 | Bill (reference units) | Requests per task | Cached share | Tasks at a cap | Failed calls | Bill per passed task |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 1 | 47 / 57 | 9 / 38 | 1.055 | 14.5 | 0.93 | 3 | 0 | 0.0225 |
| A1 | 2 | 49 / 57 | 11 / 38 | 0.773 | 12.6 | 0.91 | 2 | 1 | 0.0158 |
| PS | 1 | 52 / 57 | 10 / 42 | 0.879 | 9.8 | 0.92 | 1 | 0 | 0.0169 |
| PS | 2 | 51 / 57 | 10 / 41 | 0.566 | 9.5 | 0.87 | 1 | 0 | 0.0111 |
| CA | 1 | 55 / 57 | 13 / 42 | 0.824 | 12.7 | 0.88 | 0 | 1 | 0.0150 |
| CA | 2 | 55 / 57 | 13 / 42 | 0.972 | 13.9 | 0.90 | 0 | 1 | 0.0177 |
| K0 | 1 | 50 / 57 | 8 / 42 | 1.337 | 8.5 | 0.98 | 1 | 0 | 0.0267 |

**Bill ratio to A1, both passes pooled (co-primary estimates)**

| Design | All 57 tasks | Other 42 tasks | Pilot 15 (exploratory) | Metric B: mean / median / geometric mean of per-task ratios | Pass 1 / pass 2 (57 tasks) | Successes of 114 (design / A1) | Success difference per pass beyond the flip count (rule) | Said to differ from A1 (bill rule) |
|---|---|---|---|---|---|---|---|---|
| PS | 0.79 (0.55 to 1.01) | 0.63 (0.41 to 0.85) | 1.07 (0.82 to 1.25) | 0.83 / 0.84 / 0.72 | 0.83 / 0.73 | 103 / 96 | differences 5 and 2 against max(F)=4: yes, no | **not resolved** |
| CA | 0.98 (0.79 to 1.29) | 1.03 (0.78 to 1.44) | 0.90 (0.68 to 1.60) | 1.48 / 1.12 / 0.99 | 0.78 / 1.26 | 110 / 96 | differences 8 and 6 against max(F)=4: yes, yes | **not resolved** |

**Run-to-run spread (S and F)**

| Design | S: bill pass 2 against pass 1 | F: tasks whose outcome flipped (of 57) |
|---|---|---|
| A1 | 26.7% | 4 |
| PS | 35.7% | 1 |
| CA | 18.0% | 0 |

**Reference K0, pass 1 only: bill of the design divided by K0's (same 57 tasks), over the price sweep**

| Design | All 57 at r = 0.1 (reference) | Other 42 | r=0.025 | r=0.05 | r=0.1 | r=0.2 | r=0.5 | r=1.0 | Cold first request | Passed (design / K0 of 57) |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | 0.79 (0.59 to 0.96) | 0.72 | 1.13 | 0.97 | 0.79 | 0.63 | 0.49 | 0.43 | 0.53 | 47 / 50 |
| PS | 0.66 (0.43 to 0.90) | 0.48 | 0.98 | 0.83 | 0.66 | 0.51 | 0.38 | 0.32 | 0.47 | 52 / 50 |
| CA | 0.62 (0.45 to 0.86) | 0.71 | 1.02 | 0.83 | 0.62 | 0.43 | 0.26 | 0.20 | 0.41 | 55 / 50 |

**Price sensitivity of the ratios to A1 (cached/fresh price ratio r; the reference is 0.1) and the cold-start bound**

| Design | r=0.025 | r=0.05 | r=0.1 | r=0.2 | r=0.5 | r=1.0 | Cold first request |
|---|---|---|---|---|---|---|---|
| PS | 0.82 | 0.81 | 0.79 | 0.76 | 0.72 | 0.70 | 0.85 |
| CA | 1.12 | 1.07 | 0.98 | 0.86 | 0.69 | 0.59 | 0.96 |

**Breakdowns (post hoc, exploratory; they do not establish where a difference sits; groups overlap because a task can use several apps; apps with 1 or 2 scenarios have no or very wide intervals; bill ratio to A1, pooled; 'n' = tasks)**

| Design | 2 to 3 tools needed | 4 to 6 tools needed | By app |
|---|---|---|---|
| PS | 0.76 (0.58 to 0.96) (n=27) | 0.80 (0.44 to 1.09) (n=30) | file_system 0.89 (n=6); phone 0.77 (n=27); simple_note 0.81 (n=3); spotify 0.79 (n=30); venmo 0.75 (n=21) |
| CA | 1.12 (0.65 to 1.96) (n=27) | 0.93 (0.78 to 1.18) (n=30) | file_system 0.57 (n=6); phone 0.94 (n=27); simple_note 0.50 (n=3); spotify 1.19 (n=30); venmo 1.01 (n=21) |

*PS without the tasks that hit a cap in either design (37a8675_1, 37a8675_2, 4fab96f_2, 530b157_3): 0.76 (0.63 to 0.88).* Sensitivity only, not the primary estimate (the primary is in the table above); the capped tasks stay in the totals.

*CA without the tasks that hit a cap in either design (37a8675_1, 37a8675_2, 4fab96f_2, 530b157_3): 1.13 (0.85 to 1.58).* Sensitivity only, not the primary estimate (the primary is in the table above); the capped tasks stay in the totals.

## 3. What the data support [I]

- **Bill against K0 depends on the assumed cached-input price, and is suggestive only.** At r = 0.1 every design costs less than K0 (A1 0.79, PS 0.66, CA 0.62, 57 tasks, pass 1) and the intervals exclude 1, but K0 has one pass and no spread, every interval is flagged unreliable, and the gaps of A1 (21%) and PS (34%) are smaller than those designs' own pass-to-pass spread (27% and 36%); only CA's gap (38%) is larger than its spread (18%). At r = 0.025 A1 costs 1.13 and CA 1.02 of K0 (above it) and PS 0.98 (level with it). K0's prompts are 0.98 cached on this route. The passed counts (K0 50 of 57) are shown beside the designs' in the K0 table, but **no success comparison is made with K0**: it has one pass, so no flip count exists. **Section 7 shows the same comparison at a market list price, where the point estimates move to the other side of 1 (also not resolved).**
- **PS against A1: not resolved.** 0.79 (0.55 to 1.01) on 57 tasks and 0.63 (0.41 to 0.85) on the 42 others lie on the same side of 1, but the 57-task interval includes 1 and the difference is smaller than the spread S of the designs (36% for PS, 27% for A1). The pilot's 15 tasks alone point the other way (1.07 (0.82 to 1.25)); by pass it was 0.83 (0.83 (0.57 to 1.01)) and 0.73 (0.73 (0.48 to 1.07)). **Sensitivity:** without the four tasks that hit a cap in either design the PS ratio is 0.76 (0.63 to 0.88), an interval that excludes 1; the primary estimate does not, so the PS reading depends on how tasks at a cap are treated.
- **CA against A1: not resolved on the bill.** 0.98 (0.79 to 1.29); it was 0.78 in pass 1 and 1.26 in pass 2 (A1's own bill moved by 27% between the passes; tasks at a cap were 31% of its pass-1 bill and 20% of its pass-2 bill), and the ratio changes with the assumed price (1.12 at r = 0.025 to 0.59 at r = 1.0).
- **Success:** CA passed 110 of 114 and A1 96; the CA-minus-A1 difference (8 and 6 tasks in the two passes) is larger than the larger flip count (4) in both passes, so **by the protocol's rule it is distinguishable on this model**; PS (103 of 114) is distinguishable from A1 in pass 1 only. The flip counts are small (A1 4, PS 1, CA 0 of 57), so the rule has little room here; it is one pair of passes, 19 scenarios and one benchmark. **This is not a statement of mechanism:** the benchmark's step cap, which ended more A1 tasks than CA tasks, may contribute to the gap and is not analysed here.
- **The cheapest design is not established.** On the reference price PS and CA are below A1 in pass 1 and, for CA, above it in pass 2; the reading is conditional on the price ratio and on how many tasks run into a cap (A1 and PS had the most). Nothing here ranks the designs; it shows how far each estimate depends on the assumptions listed.
- **Capped tasks:** A1 had 3 and 2 tasks at the step cap in the two passes (the most), PS 1 and 1, K0 1, CA 0. Where they occur they are 11.8% to 38.5% of a cell's bill. Some of them (task 4fab96f_1, 4fab96f_2) are runs in which the model's replies repeatedly run to the 16,384-token limit; the others ran to the step cap without such replies.

## 4. What this does not show [limits stated in advance and kept]
One benchmark (57 dev tasks), one model on one route (a university proxy with its own cache behaviour, no provider pin, no reasoning parameter sent: the model's own default); the reference prices of sections 2 to 6 are an assumption, not a price; section 7's dollar view is a market list price of the same model, not a ScaDS charge, and applies ScaDS's cache behaviour to it; two passes bound run-to-run noise only roughly (the bill moved by 18% to 36% between passes); 19 scenarios give wide intervals; the pilot's 15 tasks informed how the arms were defined; PS and CA are the benchmark's own methods; nothing is said about GLM-5.3 or MiniMax-M3 and the results are never pooled with theirs; no real users or long sessions; no test_normal. A reading as "design X is best" is **not** supported.

## 5. Incidents (none hidden)
**Proxy outage:** two pairs of HTTP 503 in a row (about 35 minutes) stopped the A1 cell of chunk 1 in pass 1 after 3 tasks and its first rerun at once; the third attempt after the 10-minute wait finished the cell (18 of 18). **One task crash:** a PS predictor reply of 16,384 tokens broke the benchmark's parser in pass 2, chunk 0; the rerun completed it. The first attempts are excluded with all their rows, so the data hold the rerun's outcome for that task, and the discarded attempts' cost is not in the bills (the crashed PS attempt cost 0.010 reference units). Single failed calls (no task stopped) are in the cell table. **Evaluator errors on counted tasks: none; counted tasks without an evaluation entry: none** (the numbers file lists any). All 21 cells are complete: 57 unique tasks in each of the 7 arm-pass combinations, none missing or counted twice (checked from the run records). The pass-1 sanity check passed. The study made 4,653 requests (4,646 successful and 7 failed calls, rerun attempts included); with the pilot's 726 the ledger holds 5,379 of the 7,500 allowed (the ledger equals the trace rows exactly: True), and 7.9 of 150 reference units.

## 6. Decisions for the human
- **The price in section 7 is a list price of the same model on OpenRouter (provider GMICloud), not a ScaDS charge.** If you want another provider's price, or a price you know, the same code reruns with it (`DS_LIST_PRICE=fresh,cached,output`).
- **D2, D4, D5, D6** and the thesis framing are as in the main-study report (`../main/MAIN-RESULTS.md` section 6).
- The raw run records (git-excluded) should be archived again after this study: `design/package-v5/tools/run_scripts/backup_runs.sh <folder>`.

## 7. A dollar view at a market list price (AUTH-045, INT-T-072)

**Source [F, looked up 2026-11-19; the page and the raw endpoint JSON agree]:** OpenRouter's public endpoint list for `deepseek/deepseek-v4.1-flash`, provider **GMICloud** (the provider the main study pinned for its two models), fp8, context 1,048,575: **$0.18 per million fresh input tokens, $0.72 output, $0.0036 cached input read** (a cached read is 0.02 of a fresh token; the reference units of sections 2 to 6 used 0.1; output is 4 times fresh here, 3 times in the reference). The endpoint's `discount` field reads 0.4 and the response does not explain it; a uniform discount would scale all three prices and leave every ratio below unchanged, but would change the dollar level. Other providers of the same model list fresh input from $0.051 to $3 per million tokens and cache reads from about $0.002 to $0.06 (one provider's off-peak rate is $0.0018). **This is a market list price of the same open-weight model. ScaDS is free and charges nothing; its cache behaviour (the cached shares counted above) is applied to this price list as an assumption.** The MiniMax-M3 and GLM-5.3 prices of the main study were not re-checked and the main study was not recomputed. Five web requests were allowed and four were used.

**Cells at the list price**

| Design | Pass | Bill ($) | Bill per passed task ($) |
|---|---|---|---|
| A1 | 1 | 0.905 | 0.0193 |
| A1 | 2 | 0.663 | 0.0135 |
| PS | 1 | 0.790 | 0.0152 |
| PS | 2 | 0.509 | 0.0100 |
| CA | 1 | 0.855 | 0.0156 |
| CA | 2 | 1.011 | 0.0184 |
| K0 | 1 | 0.733 | 0.0147 |

The whole study (all 21 cells, discarded attempts not included) would have cost **$5.47** at this list price; a design's bill for the 57 tasks is $0.51 to $1.01 per pass.

**Bill ratio to A1, both passes pooled, at the list price**

| Design | All 57 tasks | Other 42 tasks | Pilot 15 (exploratory) | Pass 1 / pass 2 | S of the design / S of A1 | Said to differ from A1 (bill rule) |
|---|---|---|---|---|---|---|
| PS | 0.83 (0.60 to 1.02) | 0.69 (0.45 to 0.90) | 1.07 (0.86 to 1.21) | 0.87 / 0.77 | 36% / 27% | **not resolved** |
| CA | 1.19 (0.93 to 1.61) | 1.25 (0.90 to 1.79) | 1.09 (0.80 to 2.00) | 0.95 / 1.53 | 18% / 27% | **not resolved** |

**Reference K0, pass 1 only, at the list price (bill of the design divided by K0's)**

| Design | All 57 | Other 42 | Cold first request |
|---|---|---|---|
| A1 | 1.23 (0.97 to 1.50) | 1.15 | 0.65 |
| PS | 1.08 (0.78 to 1.39) | 0.84 | 0.60 |
| CA | 1.17 (0.80 to 1.95) | 1.41 | 0.60 |

**The same ratios over the cached/fresh price ratio r at the list's fresh and output prices (so the reading does not rest on one price vector)**

| Ratio | r=0.025 | r=0.05 | r=0.1 | r=0.2 | r=0.5 | r=1.0 | Cold first request |
|---|---|---|---|---|---|---|---|
| PS / A1 | 0.83 | 0.81 | 0.80 | 0.77 | 0.73 | 0.70 | 0.89 |
| CA / A1 | 1.18 | 1.13 | 1.05 | 0.93 | 0.75 | 0.63 | 1.16 |
| A1 / K0 (pass 1) | 1.19 | 1.04 | 0.85 | 0.68 | 0.52 | 0.45 | 0.65 |
| PS / K0 (pass 1) | 1.04 | 0.89 | 0.72 | 0.55 | 0.40 | 0.34 | 0.60 |
| CA / K0 (pass 1) | 1.12 | 0.93 | 0.71 | 0.50 | 0.30 | 0.22 | 0.60 |

(The real list price is r = 0.02, between the first two columns; the sweep keeps the list's fresh and output prices.)

**What drives the dollar bill [O, from the numbers file]:** at this list price output tokens are 57% to 87% of a cell's bill (A1 73% and 67%, CA 85% and 87%, K0 57%), because output costs 4 times fresh and a cached read costs 0.02 of it. In pass 1 K0 wrote 577 thousand output tokens against 912 thousand for A1 and 1006 thousand for CA, and made 8.5 requests per task against 14.5 and 12.7. Tasks at a cap were 30% of A1's and 37% of PS's pass-1 bill and 20% of K0's.

**Reading [I]:** at this list price the reference-unit picture changes. (1) **Against K0 the designs are not resolved as cheaper, and the point estimates are above 1:** A1 costs 1.23, PS 1.08 and CA 1.17 of K0's bill on the same 57 tasks, with intervals that include 1 (every interval is flagged unreliable), K0 has one pass and no spread, and the gaps from 1 (A1 23%, PS 8%, CA 17%) are no larger than the designs' own pass-to-pass spread (A1 27%, PS 36%, CA 18%). The tables suggest why: the dollar bill is mostly output, K0 writes fewer output tokens and makes fewer requests per task, and its large prompt is 0.98 cached at 0.02 of the fresh price; under the cold-first-request bound every design is below K0 (0.65, 0.60, 0.60). (2) **CA is not resolved against A1, and its point estimate is above 1** (1.19 (0.93 to 1.61); 0.95 in pass 1 and 1.53 in pass 2): CA writes more output tokens, and output is 4 times fresh here, while its input cost is lower. PS against A1 stays below 1 and not resolved (0.83 (0.60 to 1.02)). None of this is a ranking: the ratios depend on the cached-read price, on how the provider's real caching compares with ScaDS's, and on tasks at a cap.
