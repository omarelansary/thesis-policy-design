# D5: the held-out run on AppWorld test_normal (DRAFT protocol; prepared offline 2026-11-24; AUTH-061, INT-T-090)

**Status: DRAFT. Nothing of D5 has been run. No test split's task, id list or result was opened.** The preparation is complete and tested on dev data with the mock model (no request, no key, no spend). **A run needs the human's explicit go-ahead (a new AUTH row and `inputs/d5/G0.json`); the driver refuses to start without it** (`plan_preflight.py g0`: checked). Estimation only; never pooled with other routes or studies. Investigation and costs: `D5-INVESTIGATION-2026-11-24.md`.

## Question
Do the dev-set conclusions about tool-access designs (A1 fixed surface with search/call wrappers, PS predicted subset, CA code agent; optionally K0 all tools declared) hold on **tasks that no design choice was made on**? One model, one route, one pass: **DeepSeek-V4.1-Flash on the university API** (free; complete on dev, `../deepseek/DEEPSEEK-RESULTS.md`), arms A1, PS and CA (K0 only if the human adds it), the settings of the DeepSeek study unchanged.

## The benchmark's rule, and how this design keeps it
AppWorld's README (copy: `appworld-README-20261124.md`, lines 941 to 945): "**Test Normal & Challenge: Use it only for testing your agent and getting the aggregate score. Do not (i) look into these tasks or their task-wise evaluation reports and (ii) do any error analysis or hyperparameter tuning on it, either via parameter grid search or manually by tweaking prompts, giving hints and seeing what works.**" What the prepared code does about it:
- **Frozen before any test task:** arms, prompts, tool rules, step cap 50, temperature 0, seed, pacing and prices are those of the DeepSeek study (dev); this draft changes none of them. **No change after seeing any result**; a failed or odd run is reported, not tuned away.
- **No ground truth, none read:** the required-API list exists only for train and dev. The D5 harness reads it only with `--split dev` and without `--no-ground-truth`; the driver always passes `--no-ground-truth`. Statistics that need it (recall, tools needed, needed-in-array) are recorded as null. **KS is refused.** (Test: with the flag the harness opens fewer ground-truth files; AppWorld's own reads on a dev task remain.)
- **No task-wise evaluation:** a task is scored with `evaluate_task(save_report=False)`; the run folder keeps only a running aggregate (`evaluation.json`: ids scored, number passed, scoring errors). **No per-task outcome is stored anywhere in our files.** (Consequence: no per-task success list, no flip count, no success-based breakdown, no cost per passed task by task.)
- **No task-derived text stored by us:** no console log (null device), no query log, no tool-name lists, no exception text. **Not under our control:** AppWorld itself writes the run's own logs and end-state databases under `<run>/experiments/outputs/` (its evaluator needs the databases); they hold task text and agent code. **They are never opened by a person and no script of ours reads them.** `runs-d5/` is closed to reading except through `d5_state.py` and `d5_analyze.py`.
- **Aggregate-only analysis:** `d5_analyze.py` prints totals, ratios of totals and intervals; no task id, no per-task value, no breakdown by app or tools needed, no list of capped tasks (tested: the output holds no task id).

## Prepared files (offline tests: `tests/test_d5_harness.py` 20 checks, `tests/test_d5_plan.py` 18 checks, all pass)
| File | sha256 (first 16) |
|---|---|
| `tools/v5_pilot_scads_d5.py` | `b188938f6052c589…` |
| `tools/d5_state.py` | `f69c96ca2c30632a…` |
| `tools/d5_tasks.py` | `c986723fc3300fbf…` |
| `tools/d5_analyze.py` | `86f3c341edf5a1bd…` |
| `tools/run_scripts/d5_plan.sh` | `2c3afda1b7932ea1…` |
| `tools/run_scripts/pilot_run_scads_d5.sh` | `4e051325ce6a2dd4…` |
| `tools/run_scripts/d5_resume.sh` | `13bce460fdaeda9a…` |
| `tools/run_scripts/d5_stop.sh` | `46673118799bc958…` |
| `tools/run_scripts/d5_status.sh` | `032244c24b8eb8c4…` |
| `tools/tests/test_d5_harness.py` | `daf5835f64d92b4c…` |
| `tools/tests/test_d5_plan.py` | `785c7a13972560df…` |
`v5_pilot_scads_d5.py` is a scripted copy of D4's harness (50 changed or added lines; changes listed in its docstring; the generator checked 24 exact replacements). Own ledger `local/ledger-scads-d5.jsonl` (reference units, not money) and runs folder `local/runs-d5`; own lock `/tmp/scads-d5.lock`, which D4 does not use (see "Concurrency").

## Design of the run (to be confirmed by the human)
- **Tasks:** the 168 `test_normal` tasks, taken from the split's own id list at run time, grouped into scenarios by the id string (three tasks per scenario, no file opened), seeded shuffle, **3 chunks of 56**, by `d5_tasks.py` (tested on dev: deterministic, scenarios whole). One pass. Cells: chunk x arm, arms rotated; tags `d5-ds-<arm>-c<chunk>`.
- **Resumable as D4:** a task is done when recorded without an exception and scored; resume in a new attempt folder; stop file `local/D5-STOP`; commands `d5_resume.sh`, `d5_stop.sh`, `d5_status.sh`; crashes rerun twice then listed as missing.
- **Pacing:** the DeepSeek study's: at least 8 s between requests, output tokens under 7,000 per minute, at most 7,500 requests and 150 reference units in all. Expected: about 1.5 to 2 times the dev study's per-arm time, so **1 to 2 days** for A1, PS and CA.
- **Prices (assumption; the route is free):** 0.2 / 0.02 / 0.6 dollars per million tokens (fresh, cached, output), as in the DeepSeek study; every ratio is also shown over the cached-price ratio and for a cold first request.

## Analysis (fixed now; `tools/d5_analyze.py`)
Per arm: tasks done, **tasks passed as a running total** (only the aggregate), requests, steps and tokens per task, cached share, tasks at a cap, failed calls, bill totals. PS and CA against A1 as ratio of totals over the tasks both completed, with the scenario bootstrap, the price sweep and the cold bound. **Reading rules:** one pass, so no S and no F; the "not resolved" rule of the main study cannot be applied in full; statements are descriptive ("same side of 1 as on dev or not"); a success difference is shown as counts, not classified; nothing is called cheaper, better or equivalent; the dev numbers are shown beside, not pooled (different tasks).

## Decisions the human must take before a run (none is taken here)
1. **Authorization to run** (route, arms, whether K0 is added, the limits above) and `G0.json`; then `pins-update` and `--init-ledger` (not done).
2. **sqlmodel issue 229:** our sqlmodel 0.0.48 is affected: `place_order` of the amazon app fails; the issue names 8 test_challenge tasks, **unknown for test_normal**. Options: (a) accept and state it (affected tasks fail for every design alike: success rates are biased down, the comparison between designs less so); (b) install `sqlmodel<0.0.45` (a software install; dev would have to be re-verified). My view: (a).
3. **Per-task bills for the bootstrap:** the analysis uses our own per-task token logs (no task text, no outcome). The rule forbids looking into tasks and task-wise *evaluation* reports; I read the bills as outside it, but this is a judgement the human (and the supervisor) should confirm.
4. **Official aggregate score:** the benchmark's task goal completion and scenario goal completion are **not** computed (the second needs per-scenario outcomes). If wanted for comparability with the leaderboard, a final aggregate-only call can be added (open question: whether `evaluate_tasks` on the whole split needs more than we store).
5. **Test data ready?** `~/r3-work/aw-root-tn` holds the test_normal data (not opened). Whether its evaluation programs are unpacked and runnable (the README says the protected parts are encrypted bundles) is **unknown** and can be tested only with a real test task, i.e. by the run itself; a failure would show as scoring errors (counted, not hidden).
6. **Concurrency with D4:** the two runs use different models and locks, but whether the university API limits requests per key or per model is unknown; a short trial (10 minutes) would settle it. Until then run D5 after D4 or accept possible slowdown.

## Limits stated in advance
One benchmark, one model, one free route, one pass, aggregate outcomes only; test_normal (168 tasks, 56 scenarios), not test_challenge; the sqlmodel issue; the bill uses an assumed price table; no real users, no long sessions; whether the benchmark's usage rule is kept in every respect is the human's and the supervisor's judgement, not a verified fact.

## Amendments
**Amendment 1 (2026-11-25, written after cell `d5-ds-ca-c0` stopped; operational, no experimental setting changes; recorded in WD-112).** Two bookkeeping defects were found when the CA cell on chunk 0 reached the harness's per-run safety cap of 800 requests (task 54 of 57; 53 tasks done): (1) the driver treated that stop as a stop it does not resume; the cap is per process and a resume is a new process, so `d5_state.py` now classifies "calls reached --max-calls" as a clean stop (resume at once, no penalty), exactly like the stop file; (2) the end-of-run block of the harness (inherited from the pilot harness and D4) scored tasks that never ran, which produced 3 phantom scoring errors and 3 phantom entries in the scored list of that folder; it now scores only tasks that were recorded without an exception; `d5_analyze.py` subtracts such phantom entries from the old folder (scored ids that are not recorded) and counts only real scoring errors. The pass counts were never affected. No setting, prompt, arm, price or cap changed; the per-run cap of 800 stays. Changed files re-pinned (`pins-update`); two checks added to `tests/test_d5_harness.py` (22 checks, all pass) and the driver checks (18) pass. D4's copy of the end-of-run block has the same latent defect but it only wastes a call and writes to a field D4 does not read; D4 is not touched.
