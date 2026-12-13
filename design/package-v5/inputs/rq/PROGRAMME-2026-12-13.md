# RQ programme: from current evidence to an initial defensible answer (lead, started 2026-12-13; AUTH-078, INT-T-133)

**RQ (working form, the owner's words):** can mechanisms be selected or combined according to their respective strengths to reduce total agent cost while maintaining accuracy, and how? A simpler answer (one configuration, or none better than the default) is an acceptable outcome. Provisional planning target: 72 hours; the critical path below says whether it is feasible.

## 1. What the answer must contain (necessary evidence)
| # | Required for the answer | Status before this programme |
|---|---|---|
| R1 | A **deployable** policy, specified before evaluation (every input available at its decision point; no ground-truth tool lists, no outcomes) | candidates exist (A1 default, H, layout by route); no frozen policy |
| R2 | A **held-out** comparison of that policy against the default (A1) and against the best simple fixed alternative, on tasks never used for development, both models, paired | missing: Stage C is dev-only and designer-seen |
| R3 | **Cost**: the aggregate bill (headline, runaways included) and the two-part report (typical-task cost; runaway incidence and cost), price sweep, cold and warm first request, scenario-clustered intervals | method exists (Stage C closure) |
| R4 | **Accuracy**: paired difference with interval, reported against the candidate margins 0.05, 0.075, 0.10 (the owner and supervisors choose; until then estimation only) | method exists |
| R5 | **Attribution**: which component of the policy contributes what (an ablation of each component the policy contains, on the same held-out tasks) | missing |
| R6 | **Condition dependence**: where the answer changes with route price, cache state and model | partial (Stage C sweep, dev only) |
Strengthens afterwards (not on the critical path): a third model; a second benchmark; vendor-hosted deferral (Stage B, needs money); more passes for per-task heterogeneity; E2 graded catalogue sizes.
No longer justified on present evidence (re-openable on new evidence): per-task switching between layouts as a selector target (no stable target, bounded at a few percent); the full catalogue K0 as a policy candidate at this catalogue size (1.7 to 3.7 times A1 on typical tasks); TA with native array append as a default on discounted-cache routes.

## 2. Populations (contamination control)
- **Development:** the 57 dev tasks (all stored runs) and the 90 train tasks (live development runs, if authorised; ground truth of train usable as deployment history).
- **Held-out evaluation:** **test_challenge** (417 tasks; never run here). Nobody reads its instructions, ground truth or outcomes before the policy code and the protocol are frozen and hashed. Its task ids may be used for sampling. A random scenario-clustered subset, drawn by a seeded procedure written into the protocol, may be used if the full set does not fit the resources.
- **Not used for confirmation:** test_normal (D5 used it once, aggregate reporting only) and the dev tasks (designer-seen). The D5 runs are not used for development either.
- Known caveat: the sqlmodel issue breaks amazon `place_order`; affected tasks fail in every arm (paired design keeps the comparison fair; the count is reported).

## 3. Policy interface (all workstreams build to this; pure Python 3, standard library only, no network, deterministic; evaluable offline on stored trajectories and pluggable into the harness)
Package `design/package-v5/tools/rq/`; each module has an offline test in `tools/rq/tests/`. Version 1 of the contract (change only through the lead):
- `policy_config.deployment_config(route: dict, model: str) -> dict`. `route` keys: `r` (cached-read price / fresh input price), `write_premium` (cache-write price / fresh input price; 1.0 if none), `output_weight` (output price / fresh input price), `cache_warm_expected` (bool: whether requests of consecutive sessions are expected to share a warm prefix). Returns at least `{"layout": "message"|"array", "exposure": "none"|"<variant name>", "control": "off"|"<variant name>", "control_params": dict, "exposure_params": dict, "why": str}`.
- `policy_exposure.initial_exposure(instruction: str, catalogue: list[dict], history: dict, params: dict, predictor=None) -> {"declare": list[str], "predictor_used": bool, "why": str}`. `catalogue`: the deployment's tool definitions (name, app, description, parameters; AppWorld's 469 non-`api_docs` definitions). `history`: deployment statistics built only from the train split's tasks and ground truth (built by `policy_exposure.build_history(train_dir) -> dict`, saved as JSON). `predictor`: optional callable `prompt:str -> text` supplied by the harness (a live model call) or by an offline replay of stored predictor outputs; the module builds the prompt and parses the answer. Must never read dev or test ground truth, or any evaluator output.
- `policy_control.Controller(params: dict)` with `before_request(state: dict) -> {"action": "continue"|"stop"|"inject", "message": str|None, "max_tokens": int|None, "reason": str}`, called before every agent request. `state` keys: `step` (agent requests so far), `prompt_tokens`, `cached_tokens`, `output_tokens` (cumulative), `last_output_tokens`, `calls` (list, oldest first, of `{"name", "args_sha", "error": bool, "output_chars", "search": bool}`), `declared_n`, `elapsed_s`. Never sees the evaluator or ground truth. "stop" ends the task (the harness records it as a policy stop; AppWorld scores whatever state exists). "inject" appends `message` as a user turn before the request. `max_tokens` (optional) caps that request's output.
- The harness copy `tools/v5_policy.py` imports these three; arm `pol` uses all three, ablation arms switch one off at a time; stubs (`exposure none`, `control off`) reproduce A1 exactly.

## 4. Workstreams (independent agents with goals; the lead integrates)
| WS | Goal (measurable) | Owner | Reads | Writes | Depends on |
|---|---|---|---|---|---|
| WS1 Execution and runaway control | A deployable in-execution control that lowers the aggregate bill on stored dev trajectories without losing successes: taxonomy of runaways and expensive trajectories; detectors evaluated by counterfactual truncation (bill saved, successes lost, false-stop rate) out of sample by scenario; output-token and call-count levers; `policy_control.py` | agent | all stored dev-task runs (Stage C, A0, DeepSeek study, D4, group B, main) | `inputs/rq/ws1/`, `tools/rq/policy_control.py` | nothing |
| WS2 Initial exposure | A deployable exposure rule that captures as much as possible of the oracle information value: H against A1-S decomposition; predictor variants evaluable offline (deployment-history priors from train, recall-favouring operating points, the stored predictor outputs); expected bill and recall per variant; `policy_exposure.py` | agent | stored runs; train ground truth; dev ground truth for offline scoring only | `inputs/rq/ws2/`, `tools/rq/policy_exposure.py` | nothing |
| WS3 Condition-dependent configuration | A route-level configuration rule: the map of layout, H and controls over (r, write premium, output weight, cache state, model) with intervals; sourced parameters of real routes (documentation); `policy_config.py` | agent | stored runs; public documentation | `inputs/rq/ws3/`, `tools/rq/policy_config.py` | nothing |
| WS4 Evaluation design and statistics | A frozen-able evaluation protocol: estimands, arms (default, policy, best simple fixed alternative, component ablations), held-out sampling, passes, power and precision for both models from Stage C variance components, analysis code tested on synthetic data, stopping and validity rules | agent | Stage C closure files, earlier protocols | `inputs/rq/ws4/`, `tools/rq/eval_*.py` | nothing (arms finalised with the lead) |
| WS5 Execution infrastructure and integration | A runnable, tested harness for the policy and the evaluation: `tools/v5_policy.py` (copy of the Stage C harness with the three hooks), support for the test_challenge data root, limiter at measured limits, driver with interleaving, offline tests on train tasks with mock servers; throughput model and phase-file drafts | agent | Stage C code and ledgers | `tools/v5_policy.py`, `tools/rq/run_*`, `tools/tests/test_policy_*`, `inputs/rq/ws5/` | interface (section 3); plugs WS1 to WS3 modules in as they land |
| Lead | Integration decisions, the critical path, the live authorisation request, the final policy freeze with WS4, the answer | lead | everything | `inputs/rq/` top level, ops | all |

## 5. Resources (measured from Stage C's stored headers and traces; no new request)
- Limits seen (per key, shared): DeepSeek full tier 60 requests/min, 6 parallel, 20,000 output tokens/min (most hours since 12-09; 12/4/80k at 22 UTC), earlier daytime tier 2/min with 429s (12-08 to 12-11); gpt-oss 40/min, 6, 16,000 (night and part of the day) and 10/min, 2, 4,000 (07 to 09, 11, 14 to 15, 17 to 19 UTC). [U] whether today's limits match; the first live responses will tell.
- Achieved with 3 processes: DeepSeek median 220 requests/hour (max 470), gpt-oss 320 (max 600). DeepSeek is bound by output tokens (about 1,150 per request: about 17 requests/min at the full tier); gpt-oss by requests and parallel slots.
- Requests per task-pass (dev): DeepSeek about 9 to 15, gpt-oss about 24 to 29; test_challenge tasks are harder: [U] until a pilot.

## 6. Critical path (provisional; hours from start)
1. 0 to about 12: WS1 to WS5 in parallel. The lead drafts the live authorisation request as soon as WS4's sizing and WS5's harness exist.
2. About 8 to 14: **live request A (development pilot)** on train tasks: implementation check of the policy arm and calibration of WS1/WS2 settings on live behaviour; both models.
3. About 14 to 30: pilot runs; policy frozen and hashed; protocol frozen (WS4) and hashed.
4. About 30 to 60: **live request B (held-out evaluation)** on test_challenge (full or seeded subset), interleaved arms, both models in parallel (separate limits).
5. About 60 to 72: analysis, independent audit, the initial answer.
Feasibility [I]: the held-out run sets the length; at the achieved rates a 3-arm, 1-pass run on 200 tasks needs roughly 8,000 to 12,000 DeepSeek and 15,000 to 20,000 gpt-oss requests, about 20 to 40 hours per model in parallel if the full tiers hold and 6 processes run; the full 417 tasks would not fit 72 hours with ablations. WS4 sizes it properly; the plan is not narrowed to fit the target without saying so.

## 7. Decisions that stay visible (not dependencies)
Accuracy margin (estimation until decided); which models carry the thesis (default: the two Stage C models); whether a third model strengthens the answer (GLM-5.3-Flash and MiniMax-M3.1-Flash are listed on the route); the live authorisations; Stage B money.

## 8. Log
- 2026-12-13: programme started; INT-T-133, AUTH-078; route model list read (both Stage C models listed); WS1 to WS5 launched.
