# WS3: condition-dependent configuration (RQ programme, AUTH-078; 2026-12-13)

Labels: [F] computed from the stored Stage C runs or quoted from a cited page, [I] interpretation, [U] unknown. **Everything computed here is development evidence**: the 57 dev tasks, designer-seen, 19 scenario clusters (13 to 17 for the never-capped estimand), so intervals are unreliable at this size; nothing here is validated on held-out tasks.

## 1. Goal and deliverables
A route-level rule `deployment_config(route, model)` saying which layout (message with wrapper calling = A1; array with native calling = TA) and whether to use initial exposure (H-like), with the evidence: break-even surfaces with intervals, the preferred region per choice, unresolved regions, and sourced parameters of real routes.
- `tools/rq/policy_config.py` (+ `tools/rq/tests/test_policy_config.py`, prints `ALL OK`). Section-3 interface; extra keyword arguments `exposure_variant="h_like"`, `control_variant="off"`, `mode="resolved"|"point"`.
- `ROUTES.md`: sourced route parameters (URL, access date, quoted passage).
- `ws3_map.py` (grid, break-evens, preferred region, route points, regret), `ws3_rule_eval.py` (score of the shipped rule), `build_policy_table.py` (injects the evidence table into `policy_config.py`). Outputs in `out/`: `grid.csv` (4,800 rows: model, estimand, contrast, cache, premium, weight, r, ratio, 95% interval, status), `breakeven.csv`, `preferred.csv`, `routes.csv`, `sensitivity.csv`, `regret.json`, `rule_eval.json`, `rule_eval_point.json`, `accuracy.json`, `check.json`. `scratch/` is not evidence.

## 2. Method
- **Bill** [F by construction]: `F + r*C + (p-1)*W + w*O` per task-pass, F = fresh input tokens, C = cached tokens, O = output tokens, W = tokens written to a cache at premium p, w = output weight. The data are the Stage C traces (`stagec_analysis.load`; loader, pair statistics and accuracy function reused unchanged). Reproduction check (`out/check.json`): at r = 0.08, p = 1, w = 4 the ratios equal the closure's to three decimals for both estimands and both models (DS TA/A1 0.812 and 1.204; H/A1 0.677 and 0.970; gp TA/A1 1.171 and 1.234; H/A1 0.950 and 0.850).
- **Write premium approximation**: W_i = min(fresh_i, cached_{i+1} - cached_i), the part of request i's fresh tokens that the next request of the same task reads back ("where the trace shows a new cached prefix"); the last request of a task writes nothing (lower bound). Upper-bound variant: premium on every fresh token (`sensitivity.csv`). The premium raises TA's bill more than A1's (TA re-writes after array changes); the variant matters only at p = 2: break-even r* of TA/A1 on typical tasks DS 0.56 (seen) against 0.92 (all), gp 0.37 against 0.58.
- **Cache state**: warm = as observed (the shared prefix is read from the cache); cold = the first request of every task fully fresh (H: its predictor call and first agent request fresh), as in the closure. [U] The cached counts are those of the ScaDS routes; another route's block size, lifetime or minimum would report other counts (see 6).
- **Estimands**: aggregate (runaways included; headline) and never-capped tasks (the 45 DS and 35 gp tasks no Stage C arm capped).
- **Intervals**: bootstrap over scenarios (B = 2000, seed 7, one draw shared by every cell of a contrast). "Resolved" = interval excludes 1 AND the distance from 1 exceeds the larger pass-to-pass bill spread S of the two arms (the closure's reading rule; S from `closure-*.json`; applied at every cell, a simplification). "excl1_within_S" = interval excludes 1 but not by more than S: not called resolved.
- **Grid**: r in {0.025, 0.05, 0.08, 0.10, 0.15, 0.25, 0.35, 0.5, 0.75, 1.0} x premium {1, 1.25, 2} x output weight {1, 2, 4, 8} x cache {warm, cold}; contrasts TA/A1, H/A1, H/TA, A1-S/A1 (oracle reference, never a choice) and K0/A1 (pass 1 only; reference). Break-even r* = (y0 - x0)/(xc - yc) is exact (the bill is linear in r); its interval is the percentile range among bootstrap resamples that cross in (0, 1], with the share crossing reported.

## 3. Results
### 3.1 Accuracy first [F] (`out/accuracy.json`; paired, 114 task-passes)
| Contrast | DS diff (95%) | gp diff (95%) | Flag |
|---|---|---|---|
| TA - A1 | +0.061 (0.000, 0.132); 9 against 2 discordant | **-0.096 (-0.184, -0.009)**; 3 against 14; net -5 and -6 per pass | gp TA **flagged** (excluded from the gp menu) |
| H - A1 | +0.061 (-0.018, 0.149) | 0.000 (-0.114, 0.123) | none |
Flag rule: interval upper bound below 0, or point difference at or below -0.05 (the candidate margins are not decided; this is a flag, not a margin). The DS differences equal the difference in capped task-passes (closure section 4).

### 3.2 Break-even surfaces (warm; point and 95% range) [F, development]
Output weight 4, premium 1 unless stated; "cheaper above r*" means the design is cheaper at higher cached prices.
| Contrast | DS typical tasks | gp typical tasks | DS aggregate | gp aggregate |
|---|---|---|---|---|
| TA/A1 | **r* 0.43 (0.23 to 0.65)**, TA dearer below (1.26 at r = 0.025, 1.20 at 0.08, 0.87 at 1.0) | **0.28 (0.11 to 0.72)** (1.38, 1.23, 0.82) | none in (0,1]: TA cheaper at every r (tail); at w = 1: 0.08 (0.01 to 0.29) | 0.29 (0.08 to 0.85) (1.29, 1.17, 0.89) |
| H/A1 | 0.015 (0.003 to 0.27): about 1 at r = 0.025 (0.995), 0.97 at 0.08, 0.92 at 0.25, 0.82 at 1.0 | none: below 1 at every r (0.87 to 0.80) | none: 0.70 to 0.59 | none: 0.95 to 0.94 |
Effects of the other axes [F]: premium 2 moves TA's typical-task break-even to 0.56 (DS) and 0.37 (gp) and TA's DS aggregate ratio at r = 0.08 from 0.81 to 0.88; H/A1 moves little with the premium (DS aggregate 0.68 to 0.72). A higher output weight lowers TA/A1 (DS aggregate 1.00, 0.91, 0.81, 0.72 at w = 1, 2, 4, 8; the DS bill is 57% output) and raises gp H/A1 slightly (0.93 to 0.97). Cold start: TA unchanged; H loses its saving at low r (DS typical 1.045 at r = 0.08, gp aggregate 1.04) and recovers above r about 0.25 (DS) and 0.5 (gp).
Status counts over the 120 cells per model, estimand and cache state (`preferred.csv`): gp typical tasks, warm: H resolved cheaper in 95 cells, A1 default in 25; gp aggregate: **no cell resolves anything** (H below 1 by point in all 120 warm cells and 75 cold). DS aggregate warm: H resolved in 60, TA in 21, A1 default 39; in the 54 of those cells where both TA and H are resolved cheaper than A1, TA against H is never resolved; DS typical tasks warm: H resolved in only 10 cells (r near 1), A1 default 110. TA is never preferred over H by a resolved margin; it is resolved alone in 2 cold DS aggregate cells.

### 3.3 Preferred region [I]
- **A1 (message layout, no exposure)** is preferred, or nothing is resolved, at the lowest prices (r at or below 0.05) on both models, on cold starts at r below about 0.25 (DS) or 0.5 (gp), and wherever a cheaper candidate carries an accuracy flag.
- **H (message layout + initial exposure)** is the best fixed choice over the grid on both models (chosen in 19 of 19 folds, both estimands) and is resolved cheaper on warm caches at r from about 0.08 up on DS (aggregate; typical tasks only at r of about 0.5 and above) and on gp typical tasks. Its gp aggregate saving (0.94 to 0.95) is not resolved anywhere.
- **TA (array layout)** is the cheaper layout only at r above about 0.3 to 0.4 (typical tasks, output weight 4), and there it is not resolved against H; on gp it is flagged. At low r (the discounted-cache routes: DeepSeek official, Fireworks, OpenAI, Anthropic, Gemini) it is dearer on typical tasks by 15 to 40%.

### 3.4 "Choose by condition" scored as regret against the best fixed configuration [F, development]
Grid mean of (bill of the configuration used / bill of A1), each cell a ratio of sums; menu {A1, TA, H} after the accuracy flag (gp: {A1, H}); out of fold = leave one scenario out, rule and fixed choice re-derived on the other scenarios, scored on the held-out scenario (coarse grid of 32 cells for the shipped rules; 240 cells for the point-estimate rule). Regret = rule minus the best fixed configuration chosen in the same fold (always H in 19 of 19 folds).
| Rule | DS aggregate | DS typical | gp aggregate | gp typical |
|---|---|---|---|---|
| always A1 | 1 | 1 | 1 | 1 |
| always H (best fixed) | 0.707 | 0.956 | 0.965 | 0.876 |
| always TA | 0.798 | 1.136 | 1.113 (flagged) | 1.143 (flagged) |
| shipped rule, mode "resolved" (out of fold) | 0.918; regret +0.211 (0.009 to 0.376) | 0.962; +0.006 (-0.050 to 0.055) | 0.991; +0.026 (-0.055 to 0.102) | 0.966; +0.090 (0.008 to 0.175) |
| shipped rule, mode "point" (out of fold) | 0.794; +0.087 (-0.010 to 0.170) | 0.951; -0.006 (-0.035 to 0.019) | 0.968; +0.002 (-0.023 to 0.026) | 0.883; +0.007 (-0.021 to 0.036) |
| point-estimate argmin per cell, 240 cells, no S rule (`regret.json`; best fixed 0.694, 0.949, 0.964, 0.869 on this grid) | 0.720; +0.026 (0.007 to 0.042) | 0.946; -0.003 (-0.027 to 0.018) | 0.970; +0.006 (-0.018 to 0.026) | 0.876; +0.007 (-0.004 to 0.022) |
In-sample (all 240 cells, optimistic): per-cell best of menu DS 0.690 / 0.936, gp 0.958 / 0.867; the "resolved" rule 0.798 / 0.941 and 0.967 / 0.905; "point" 0.753 / 0.936 and 0.958 / 0.872.
[I] On these data **condition-dependence buys nothing over a single fixed choice**: no condition-based rule beats always-H out of fold (regret is zero or positive; negative values are inside the interval), and the per-cell oracle is within 0.005 of always-H on DS aggregate. What the condition map adds is not a better average but a statement of **where H's advantage is resolved and where it is not** (low price, cold start, gp aggregate). The conservative "resolved" mode keeps A1 where nothing is resolved and pays for that (up to +0.21 on the DS aggregate, which is the tail); the "point" mode follows the point estimates and costs little. Which to ship by default is the lead's or the owner's choice [U]; the default here is "resolved" because it never leaves A1 without a resolved saving.

## 4. The rule implemented (`policy_config.py`)
Inputs: `r`, `write_premium` (default 1.0), `output_weight` (default 4.0, flagged), `cache_warm_expected` (default false = cold, conservative); `model` mapped by name (`deepseek` to the DS evidence, `gpt-oss` to gp). For TA and H the ratio against A1 on both estimands with a scenario bootstrap from the embedded per-scenario bill components (no stored runs needed at call time; deterministic; about 0.2 s per call). A candidate qualifies if its accuracy is not flagged for the model, it is resolved below 1 on at least one estimand (mode "resolved"), and its point ratio is below 1 on both. Neither qualifies: A1 (`layout: message`, `exposure: none`). H qualifies (or both and TA does not beat H on both estimands, resolved on one): `layout: message`, `exposure: <variant>`. TA qualifies and beats H: `layout: array`. `control` is returned as given (default `off`): WS1 owns it. **Unknown model: each Stage C model decides and a candidate is returned only if both agree**, otherwise A1 (conservative default, as approved). Values outside the evaluated range (r 0.02 to 1, premium 1 to 2, weight 1 to 8) are extrapolated by the linear bill model and flagged. **H with the array layout has no data and is not in the menu (untested).**
Resulting decisions (default mode, `deployment_config`, output weight 4 unless stated; "H" = message layout with exposure; DS | gp):
| Route (r, p, w) | warm cache | cold start | How certain [I] |
|---|---|---|---|
| DeepSeek official (0.02, 1.0, 4.0) | A1 | A1 | H points below 1 (aggregate DS 0.70, upper 1.01; gp 0.96 to 1.09) but unresolved; TA dearer on typical tasks (1.27 DS, 1.40 gp). Below the grid's lowest r (0.025): extrapolated. |
| Fireworks gpt-oss-120b (0.10, 1.0, 4.0); OpenAI GPT-5.6+ 30 min and Anthropic 5 min (0.10, 1.25, 4.0) | H | A1 | warm: DS aggregate 0.67 to 0.68 (upper 0.98) resolved only marginally; gp typical 0.85 (upper 0.995) marginal; cold flips to unresolved on both |
| Anthropic 1 h (0.10, 2.0, 4.0) | DS A1, gp H | A1 | the premium moves DS H to 0.717 (upper 1.009) |
| Groq (0.515, 1.0, 2.15), DeepInfra (0.514, 1.0, 4.6) | H | H | resolved on typical tasks both models; TA is below 1 by point on typical tasks (0.90 to 0.98) but unresolved, and flagged on gp |
| Gemini 3.8 Flash (0.10, 1.0, 5.0); Gemini 4 from 2027-01-12 (0.05, 1.25, 5.0) | DS H, gp A1 | A1 | gp H typical upper bound 1.001 / 1.012: unresolved; **the minimum cacheable prompt is 4,096 tokens, close to A1's whole first prompt (about 3.9k tokens in the gp trace): the cache may not apply at all [U]** |
Reference-route parameters the rule uses are only those in ROUTES.md; Anthropic and OpenAI output weights were not retrieved (4 assumed) and no route's cache block size, lifetime or minimum was simulated.

## 5. What is and is not established
- [F] On typical tasks TA is dearer than A1 for r below about 0.3 to 0.4 and cheaper above, on both models, moving up with the write premium; the DS aggregate TA advantage at low r is the tail (closure). [F] gp loses accuracy under TA (3 against 14 discordant).
- [F] H is below 1 by point at every grid cell on gp and at every aggregate cell and, on typical tasks, at every cell with r above about 0.05 on DS (warm); resolved only where stated; unresolved on gp aggregate, and cold starts remove it at low r.
- [F] The best fixed configuration over the grid is H on both models; condition-based switching does not beat it out of fold.
- [I] Real routes: the DeepSeek official route (r = 0.02) sits at the low end where nothing is resolved; the discounted vendors (r 0.05 to 0.10) sit where H is marginally resolved warm and not resolved cold; the half-price hosts (Groq, DeepInfra; r about 0.51) sit where H is resolved and TA is at best equal.
- [U] Whether any of this holds on held-out tasks or on those routes' own cache behaviour.

## 6. Limits
Development evidence on 57 designer-seen tasks, 19 clusters, two passes; the 50-step cap fixes the bill of every runaway, so the aggregate depends on it; the S rule is applied at every cell although S was measured at r = 0.08 on whole bills; results near an interval edge (several "resolved" cells have an upper bound within 0.02 of 1) flip with the seed; cached counts are the ScaDS routes' (a route with a different minimum, block or lifetime reports other counts, and TA's cache loss after an array change differs by route: gp kept more of the prefix than the Stage A rule assumed); the write-premium model is an approximation (lower and upper variants given); prices are the cited pages' as read on 2026-12-13 through a summarising fetch tool; H with the array layout, A1-SP-like padding and per-task switching are not in the menu; the out-of-fold scoring re-derives the choice per scenario fold but not the bootstrap interval of the regret.

## 7. Transfer to the held-out split (test_challenge: apps unseen in train and dev; harder) [I, none tested]
- **Expected to transfer**: the direction of the price dependence of the layout (TA dearer at low r, from the cache loss after array appends, a mechanism rather than a task property); the gp accuracy loss under TA (model behaviour; verify); the ordering "A1 default where nothing is resolved".
- **Expected to move**: H's size. Its predictor sees only the instruction and catalogue for unseen apps, deployment history from train is less informative, recall (0.93 DS and 0.85 gp on dev) may fall, and harder tasks raise the runaway share, which dominates the DS aggregate (information removed one discovery-loop scenario on dev; whether that recurs is [U]). The break-even r values and every "resolved" label are dev-sample numbers and should not be carried over.
- **Not expected to transfer**: the specific intervals and the 19-cluster resolved/unresolved pattern.

## 8. What the live development pilot must check
1. Whether the route actually reports cached tokens for A1's prefix (Gemini's 4,096 minimum, route block sizes) and what cache lifetime it gives: the `cache_warm_expected` input must be measured, not assumed.
2. Whether the cached share and cache loss after a tool-array change on the target route match Stage C (TA's mechanism).
3. H's recall and over-declaration on train tasks with the WS2 predictor, and the cold-start cost of the predictor call.
4. Write premium and output weight as billed (invoice reconciliation), and TA's accuracy on gpt-oss again if it is ever considered.
5. Re-run `ws3_map.py` and `build_policy_table.py` when new matched arms exist; the rule is only as good as its table.
