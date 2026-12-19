# WS7: follow-up runs after the held-out analysis (AUTH-082, INT-T-162; 2026-12-19)
Three runs on the university route, sized from `results/HELDOUT-ANALYSIS-2026-12-19.md` section 14 (step 0).
1. **Predictor recall screen** (`tools/rq/ws7_predictor_screen.py`; `screen/`): predictor-only calls on 144 train+dev tasks (true required APIs known), three candidates.
   Probe: `chat_template_kwargs: {"thinking": false}` turns DeepSeek-V4.1-Flash reasoning off on this route (`screen/probe.json`).
   Result (`screen/score.json`): DeepSeek with reasoning recall 0.949 (full 83%), 4,081 bill units per call; **reasoning off 0.902 (67%), 1,040 units**; gemma-4-26B 0.822 (47%), 1,399 units. Chosen for run 3: DeepSeek, reasoning off (better recall and lower cost than gemma).
2. **Static-exposure arm on GLM** (`plans/ws7-glmflash-static.json`; tags `scgl-st9-pol-*`): first 20 held-out scenarios (frozen ablation task file), policy mode `static` = the 9 most needed train tools for every task, no predictor, control off.
3. **Cheaper predictor on DeepSeek** (`plans/ws7-dsflash-predcheap.json`; tags `scds-pc-pol-*`): first 30 held-out scenarios (`heldout-first30-tasks.json`), policy v0 with `--predictor-extra-body {"chat_template_kwargs": {"thinking": false}}` (predictor request only).
Code changes (additive; default behaviour unchanged; all RQ tests pass): `tools/rq/policy_config.py` mode `static`; `tools/v5_policy.py` options `--policy-mode static`, `--predictor-extra-body`, audit field `extra_body_keys` in `trace/calls.jsonl`.
sha256 before: v5_policy.py a4d2ef5114509d124fa53198b84ce64f6d98ffbbe8241985bc25b94eb0cffc76, policy_config.py 92d558339626b9c0953f711972c24e7199b98afe4bb870f60d0bdcd4a92a855f (after: recorded in each run's run-meta.json).
Comparison basis: the phase B A1 / pol runs on the same tasks (14 to 18 Dec); time drift between the runs is a stated limitation (GLM's default failure rate drifted during phase B).
