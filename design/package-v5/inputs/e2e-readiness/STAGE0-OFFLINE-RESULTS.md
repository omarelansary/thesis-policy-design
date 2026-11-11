# Stage 0 offline results (AUTH-037, 2026-11-10): free checks, no model request, counts only
Produced by `design/package-v5/tools/ranker_recall.py` (committed) and short inline computations recorded here with their inputs. Task text and
queries stay local. [O] = computed by the lead from the files named; the reviewer-free numbers below were not produced by a model.

## 1. Distractor structure of the catalogue (recomputed directly; corrects revision 3 of `18`)
Inputs: `~/r3-work/aw-root/data/api_docs/function_calling/*.json` (data 0.2.0), `datasets/{train,dev}.txt`, `tasks/*/ground_truth/required_apis.json`.
- 473 definitions in 11 apps: amazon 75, api_docs 4, file_system 26, gmail 48, phone 30, simple_note 17, splitwise 65, spotify 92, supervisor 6, todoist 56, venmo 54.
- Apps with a required API in some train or dev task: file_system, phone, simple_note, spotify, venmo, supervisor = **225 definitions**.
- **Apps with none: amazon, gmail, splitwise, todoist = 244 definitions** (plus api_docs 4) = 248 of 473 (52%). Revision 3 quoted 229 (amazon 66, gmail 42), copied from a
  reviewer's fact-check without recomputation; both per-app figures were wrong. Searchable (non-core) definitions: 458 (P1's catalogue, api_docs included); 214 in apps
  some task needs, 244 not.
- **Only 72 of the 473 definitions are required by any train or dev task.** Mean needed non-core APIs per task 3.82; mean apps per task (excluding supervisor) 1.53.
  Tasks per needed-app set: spotify only 66; phone+venmo 36; file_system+phone 9; phone only 6; phone+spotify 6; 9 other sets of 3.

## 2. Ranker recall (BM25, names + descriptions + parameter descriptions, top 3: the ranker of P1 and P3)
Study 2 (the model's own queries, P1 no-memory runs r1 and r2, GLM-5.3 on GMICloud, appended discovery; 78 sessions, 294 queries, 294 needed non-core APIs):
- **Replication check:** re-running BM25 on the recorded queries reproduces the set of APIs P1 actually discovered in **78 of 78 sessions**.
- **Discovery recall:** 273 of 294 needed APIs were discovered by search = **0.929**; **59 of 78 sessions (0.756)** discovered every needed API (the reference list is not a necessity set,
  so a session may still succeed without the rest).
- **Per query:** the top 3 contain a needed API in **0.820** of queries on the full catalogue and **0.830** on the catalogue restricted to apps some task needs. The identical top 3
  come back in 0.694 of queries; **10.1% of result slots (89 of 882)** go to never-needed apps. **The unrelated half of the catalogue does not flatter search on these queries; if anything it
  costs about one point of hit rate.** 3.77 searches per session.
- **Over-discovery:** only 273 of 819 discovered definitions (0.333) are on the reference list; two thirds of what search returns is not needed (the price of top-3 results as text).
Study 1 (the whole instruction as one query; a rough bound, since an agent composes several queries): mean recall of needed APIs at k = 3, 10, 20 is 0.290, 0.466, 0.573 on the full
catalogue and 0.281, 0.492, 0.611 on the restricted one; all needed APIs in the top k for 0.054, 0.143, 0.197 of tasks (both catalogues alike).
**Limits:** one model, one route, the appended form; the queries are a model's, so another model may query differently; the reference list is incomplete as a necessity set.

## 3. Catalogue-size sweep on AppWorld (declared extension with real definitions; apps added in a fixed order, supervisor core always present)
Eligible = tasks whose required apps all lie inside the declared subset.
| Declared definitions | Last app added | Eligible tasks | Scenarios | Dev tasks |
|---|---|---|---|---|
| 98 | spotify | 66 | 22 | 27 |
| 152 | venmo | 66 | 22 | 27 |
| 182 | phone | 114 | 38 | 51 |
| 208 | file_system | 132 | 44 | 54 |
| 225 | simple_note | 147 | 49 | 57 |
| 281, 346, 394, 469 | todoist, splitwise, gmail, amazon | 147 | 49 | 57 |
**Reading [I]:** from 225 to 469 definitions the same 147 tasks apply and only never-needed apps are added: a clean size sweep with real definitions and no synthesis, but it adds
distractors only. Below 98 definitions at most about 6 tasks remain per app set (file_system only 3, simple_note only 3, phone only 6), so **AppWorld cannot measure the break-even region
(10 to 30 tools) with usable task counts**; that region stays stub-based (P5-A).

## 4. test_normal and issue #229
- The local data (`~/r3-work/aw-root/data`, version 0.2.0) holds only `datasets/train.txt` and `dev.txt` (147 task folders). The source repository has run configs for `test_normal` but no data;
  AppWorld's README obtains it with `appworld download data`: a network download, which CLAUDE.md does not permit the lead to make (constraint to be lifted only by the human).
- **#229** (open, created 2026-09-27; title only in the stored scout record, no body): "sqlmodel>=0.0.45 rejects naive datetimes: every amazon `place_order` fails". The environment (`~/r3-work/venv`) has `sqlmodel 0.0.48`
  (pinned in `~/r3-work/constraints.txt`), inside the affected range. **Attempted locally with zero model requests** (`tools/check_issue_229.py`, a throwaway world per task): for 40 train and dev tasks the amazon login, product
  search, add-to-cart and `place_order` calls are reachable, and **all 40 worlds hold an expired payment card** (adding a card goes through a simulated payment service that rejected card details I supplied), so **no order could be
  placed and #229 could not be exercised**; constructing AppWorld's `Order` model outside a database context fails for an unrelated reason. Result: **inconclusive**, not "settled". Train and dev tasks use no amazon API; test splits do.
  Using test_normal would need the data download and, if the failure is real, sqlmodel pinned below 0.0.45 (the Windows part 2 environment had 0.0.10): both the human's. #230 (open): evaluation of three test_challenge tasks (`988af8e_*`)
  calls a nonexistent method. #218 and #203 open. (The script wrote a throwaway experiment folder `stage0-issue-229-check` under the local AppWorld root, outside the repository.)

## 5. D-01 at AppWorld's measured parameters (`calc/regime_bill.py` functions; inputs below)
d = (76,070 first-request tokens - 4,700 tool-free base) / 469 = 152 tokens per definition; core 15; r = 0.2; searches per session D = 3.8 to 3.9 (P1 none arm, 171 searches in 44 sessions); K = 3; T = 8, 10, 12.
- Tool-block bill ratio deferral / expose-all = **0.088 to 0.102**.
- Composed with the tool block's share of the all-tools bill (58 to 68%, ASSESSMENT 9) and the rest unchanged, the predicted whole-bill ratio is **about 0.38 to 0.48**, against a measured 0.457 for
  AppWorld's predictor arm on MiniMax (a different method) and about 0.36 in the cross-route P1 against R3-GLM comparison (different tasks, route and effort). This is an arithmetic expectation to be
  tested, not a result: it assumes unchanged accuracy, step counts and output.

## 6. API-granular catalogue subsets (`tools/api_subset_sweep.py`; counts only)
64 distinct non-core APIs are needed by some train or dev task. Declaring the most frequently needed ones (greedy by frequency; the 15 core definitions are always declared in addition) and counting the tasks all of whose needed APIs are covered:
| Chosen non-core definitions | Tasks fully covered | Scenarios | Dev tasks |
|---|---|---|---|
| 10 | 12 | 4 | 6 |
| 20 | 39 | 13 | 12 |
| 30 | 64 | 22 | 30 |
| 40 | 99 | 34 | 39 |
| 60 | 142 | 48 | 56 |
| 64 | 147 | 49 | 57 |
**Reading [I]:** real definitions reach the 10 to 30 band at API granularity (declared sizes of 25 to 45 with the core). The subsets are oracle-selected (every declared definition is needed by some task), so distractors are all relevant
and search difficulty is atypical; with 13 to 22 scenarios the intervals would be wide. They test the cost side of the break-even on real tasks, not search under realistic confusability. (A different greedy rule, by coverage per added
definition, covers more tasks at the same size; a reviewer's version gave 27, 48 and 68 tasks at 10, 20 and 30.)

## 7. Reproducible precision simulation (`tools/bill_analysis/design_precision.py`)
Plug-in simulation from the MiniMax-M3 R3 pair (all 469 definitions against AppWorld's predicted subset, reasoning on; 57 tasks, 19 scenarios, two runs per arm); median half-widths over 120 simulated studies per cell, bootstrap B = 500:
| Scenarios | Tasks | Runs | Success difference, half-width (points) | Bill ratio |
|---|---|---|---|---|
| 19 | 57 | 1 / 2 | 10.5 / 7.5 | +32% / -24% ; +25% / -20% |
| 30 | 90 | 1 / 2 | 8.3 / 6.4 | +24% / -19% ; +19% / -16% |
| 44 | 132 | 1 / 2 | 7.2 / 5.1 | +19% / -16% ; +16% / -14% |
| 49 | 147 | 1 / 2 | 6.8 / 5.0 | +18% / -15% ; +15% / -13% |
| 56 | 168 | 1 / 2 | 6.5 / 4.6 | +18% / -15% ; +14% / -12% |
Limits: the contrast is the R3 pair, not K0 against A1; resampling 19 scenarios cannot add variance they lack (the 44-scenario figure is the 19-scenario heterogeneity scaled down: 7.5 x sqrt(19/44) = 4.9); train and test are assumed to vary like dev; percentile intervals undercover below about 30 clusters;
about ±0.2 points of simulation noise. An independent checker reproduced the table exactly.

## 8. Gaia2 (web-read claims; model-read, not EXT; fetched 2026-11-10; unreviewed 2026 preprint and vendor pages)
- Repository `https://github.com/facebookresearch/meta-agents-research-environments`: "This project is licensed under the MIT License." (code); no data licence on the page; "ARE supports multiple AI model providers through LiteLLM" (with a local endpoint option); "a comprehensive suite of 800 dynamic scenarios across 10 universes"; tool delivery, offline determinism and cost recording: not on the page.
- Dataset card `https://huggingface.co/datasets/meta-agents-research-environments/gaia2`: "The Data is released CC-by 4.0 and is intended for benchmarking purposes only."; "Gaia2 contains a single validation splits of 800 scenarios."; "The truth data is available for the `validation` split"; leaderboard runs: "Submit for automated evaluation against hidden oracle events."; "Please help us keep this benchmark strong by not training on this evaluation data."
- Paper `https://arxiv.org/html/2602.11964` (first 100,000 of 145,000 characters read): "Gaia2 consists of 1,120 human-annotated scenarios"; "10 distinct universes in the Mobile environment, with 101 tools each"; "The environment provides tools and notifications via system prompts"; "ARE is a research platform for creating simulated environments"; cost estimates from Artificial Analysis pricing data; prompt caching not on the part read.
Reading [I]: HR5 (licence for local benchmarking use) is met; tools arrive through system prompts, so a fixed surface means modifying ARE's agent loop; offline operation with a local model is not stated; the verifier uses LLM rubrics for free text.

## 9. test_normal downloaded (INT-T-062; separate root `~/r3-work/aw-root-tn`, data 0.2.0, 198 MB; counts only; never used for pilot development)
Splits present: train 90, dev 57, test_normal 168, test_challenge 417 tasks. test_normal: 56 scenarios of 3 tasks; no `required_apis.json` (ground truth hidden: `answer.json`, `evaluation.py`, `metadata.json`, `private_data.json`, `public_data.json`, `test_data.json`).
Task-structure counts from `metadata.json` (num_apps, num_apis, num_api_calls, difficulty) against train and dev:
| Split | n | Apps per task (mean; 1/2/3 apps) | APIs per task (median) | Solution API calls (median; mean) | Difficulty 1/2/3 |
|---|---|---|---|---|---|
| train | 90 | 1.40 (60/24/6) | 8 | 38; 51.8 | 36/36/18 |
| dev | 57 | 1.37 (36/21/0) | 8 | 34; 56.0 | 30/24/3 |
| test_normal | 168 | 1.62 (78/75/15) | 8 | 30; 33.7 | 57/48/63 |
**Reading [I]:** test_normal uses more apps per task and a harder difficulty mix but shorter solutions; the median API count per task matches. Whether it uses amazon, gmail, splitwise or todoist cannot be told without reading task content (not done). Its floor is unmeasured. #229 applies to any amazon task in it.

## 10. Memory-informed offering: ceiling and natural recurrence (see `MEMORY-EVALUATION-ANALYSIS.md`)
Search-only requests are 22.9% of requests and 14.9% of the bill in P1's 79 no-memory sessions (median session 11.1%, p90 28.9%). Per-user history recall of needed non-core APIs: 0.20 across scenarios (49 of 242; 36 of 64 returning sessions without overlap), 0.96 among earlier sibling tasks of a scenario (362 of 374; 98 sessions in 49 scenarios, 37 users).

