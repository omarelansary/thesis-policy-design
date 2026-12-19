# WS6: deep analysis of the Phase B held-out runs (shared brief for all WS6 agents)

**Goal.** Extract every scientifically useful piece of information from the held-out runs, so that the thesis can explain **what the policy does, why, where, on which model, and how sure we are**. The frozen headline numbers exist (`inputs/rq/results/HELDOUT-RESULTS-2026-12-18.md`). Do not restate them. Explain them, stress-test them, and find what they hide.

The human's instruction (2026-12-19): dig into every opening, use every piece of information, look from different perspectives, go beyond the pre-declared box. Write science, not administration.

## Study in one paragraph
AppWorld test_challenge, 139 scenarios × 3 variants = 417 tasks, one pass, temperature 0.
- **Models:**
  - DeepSeek-V4.1-Flash (`deepseek`, a design model);
  - gpt-oss (`gptoss`, a design model);
  - GLM-5.3-Flash (`glm`, a generality check; not used to develop the policy).
- **Arms:**
  - `a1`: the default. All tools of the task's apps are declared in a text layout.
  - `pol_nocon` (DeepSeek) = "H": message layout, plus a predictor call (the request with `n_tools == 0`). The predictor call chooses a small declared tool set ("seeds" plus login and supervisor tools). The agent can reach other tools through `tools__search` and `tools__call`. This is the exposure module.
  - `pol`: exposure plus the `guard-safe` execution control on DeepSeek, which stops a run at step 44, at a reference bill of 600k, after 20 all-error requests or after 4 text-only requests. On gpt-oss and GLM, `pol` has control off.
  - `pol_noexp` (DeepSeek, first 20 scenarios): A1 plus control only.
  - `pol_forcectl` (gpt-oss and GLM, first 20 scenarios): pol with control forced on.
- **Definitions:** `inputs/rq/POLICY-V0-2026-12-13.md`, `inputs/rq/ws1/`, `ws2/`, `ws3/` READMEs, `tools/rq/policy_exposure.py`, `policy_control.py` and `policy_config.py`.
- **Bill** = (prompt − cached) + r·cached + w·output, with reference values r = 0.08 and w = 4. A contrast is the ratio of sums over matched task-passes. Intervals are scenario-clustered percentile bootstrap, B = 2000, seed 20261213. Reuse `tools/rq/eval_analyze.py` (`ratio_ci`, `acc_diff`); import it and do not edit it.

## Data (read-only)
- **`inputs/rq/ws6/data/taskpasses.jsonl`:** 3,091 rows, one per (model, arm, task), selected exactly as the frozen loader selects them. It reproduces the frozen ratios exactly.
  - Outcome and run: success, tests passed/failed/num_tests, klass (completed/capped/policy_stop), terminated, policy_stop (reason, step).
  - Bill and tokens: bill, fresh, cached, completion, reasoning, pred_n, pred_bill (predictor-call bill).
  - Steps, timing and requests: steps, seconds, latency_sum, n_ok, n_err.
  - Tools: called_names, apps_called, declared_names, seeds, seeds_called, searches, no_matches, undiscovered_names, recall, routes, surface, friction_calls.
  - Policy: policy_info, policy_control (decision counts).
  - place_order flags.
  - Task: instruction text, ground-truth metadata (gt_difficulty, gt_num_apps, gt_num_apis, gt_num_api_calls, gt_num_solution_code_lines).
  - `folder` points to the run folder.
- **`inputs/rq/ws6/data/calls.jsonl`:** one row per request: prompt, cached, completion, reasoning, n_tools, n_items, finish reason, tool_calls names, latency, ts and status (error rows included).
- **Raw run folders:** `inputs/pilot/local/runs-rq-heldout/<folder>/`.
  - Folder-level files: `events.jsonl` (every tool call, its route and whether it was shown before), `queries.jsonl` (tools__search queries), `trace/calls.jsonl`.
  - Per task, under `experiments/outputs/<folder>/tasks/<task>/logs/`:
    - `environment_io.md`: the readable trajectory of code and environment output;
    - `lm_calls.jsonl`: full prompts and responses; large, so read selectively;
    - `api_calls.jsonl`.
  - Task data through the `data` link: `data/tasks/<task>/specs.json` and `ground_truth/` (test_data.json and metadata.json).
- **Development (train) runs** for dev-versus-held-out comparisons: `inputs/pilot/local/runs-rq-train/`. Development estimates are in `inputs/rq/ws1..ws4` (for example `ws4/power-dev-*.json` and `ws2/README.md`) and in `inputs/rq/live/pilot-report-ds-gp.json`.

## Rules (short)
- **Offline only.** Send no model or API request. Python standard library only (no numpy), run with `python3 -I`. Install nothing.
- **Where to write:** only inside your own folder `inputs/rq/ws6/<your-ws>/`, for scripts, JSON outputs and `REPORT.md`. Do not edit run folders, `data/`, frozen files, other workstreams' folders or `tools/`.
- **What not to read:** never `~/r3-work/.env` or `~/.e-probe/`. Do not leave the workspace except through the run folders' `data` link (AppWorld task data).
- **No commits.** The lead integrates and commits.
- **Labelling:** these analyses are post hoc and exploratory. Say so **once** in the report header, then write the science. Distinguish clearly:
  - measured [O];
  - interpreted [I];
  - oracle (uses outcomes or hindsight) versus deployable (could be decided before the task runs).
- **Numbers:** give every number with n and, where it is an estimate, a scenario-clustered 95% interval. Accuracy differences are paired.
- **Self-checks:** be adversarial with your own findings. Ask whether a result is driven by a few tasks, by place_order, by the 2026-12-18 network switch (DeepSeek and gpt-oss tasks after 08:41Z), by timing, or by missing cells.
- **No margins:** do not adopt an accuracy margin. Where helpful, report against 0.05, 0.075 and 0.10.

## Report format (`inputs/rq/ws6/<ws>/REPORT.md`, at most about 350 lines)
1. **Key findings:** numbered; each one sentence with its number and interval, then one line on what it means.
2. **Method:** brief, with the exact scripts to rerun.
3. **Results in detail:** tables.
4. **Threats and checks:** what could make each finding wrong, and what you checked.
5. **Implications for the research question:** whether a per-model policy can lower the bill at nearly unchanged accuracy, and why or why not.
6. **Openings left:** what this data cannot answer, and what a minimal further experiment would settle it.
