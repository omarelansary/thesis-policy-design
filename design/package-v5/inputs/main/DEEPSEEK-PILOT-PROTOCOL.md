# DeepSeek-V4.1-Flash pilot on ScaDS: protocol (AUTH-042, INT-T-068 and INT-T-070; written 2026-11-16 before any ScaDS model request)

**Status:** a feasibility check, not a study. It asks whether a third model, served free by the university API, can run the four designs (K0, A1, PS, CA) on AppWorld at all, and what the token pattern looks like. It makes **no accuracy-equivalence claim**, is **never pooled** with the OpenRouter models, and decides nothing by itself: a full DeepSeek study (decision D3) is the human's. Nothing from test_normal is read.

## Route and model
ScaDS (a LiteLLM proxy, version 1.106.9), model `deepseek-ai/DeepSeek-V4.1-Flash` (context 1,048,576 tokens; limits per key 60 requests per minute, 10,000 output tokens per minute, 6 parallel; `design/package-v5/inputs/main/SCADS-LIMITS.md`). A different route from the OpenRouter runs (other serving stack, no provider pin, the model's own default reasoning behaviour, no cost field): its results are reported on their own.

## Harness
`design/package-v5/tools/v5_pilot_scads.py` (a patched copy of the pinned OpenRouter harness; run script `design/package-v5/tools/run_scripts/pilot_run_scads.sh`); runs in `design/package-v5/inputs/pilot/local/runs-scads/`, ledger `.../local/ledger-scads.jsonl` in **reference units, not money**. Credentials from the environment only. The arms, prompts, tool rules and records are the same code as the main study's.

## Design
- **Tasks:** the 15 pilot tasks (`design/package-v5/inputs/pilot/PILOT-TASKS.json`), the default task file of the harness. **One pass.** **Arms:** A1, PS, CA, K0 (run in this order, one process per arm).
- **Settings:** temperature 0, seed 100, step cap 50, `max_tokens` 16384, `tool_choice` auto, parallel calls allowed, shipped AppWorld prompts, the code agent with its compatibility fix, no reasoning parameter sent.
- **Pacing and limits (AUTH-042):** one request in flight; at least 8 seconds between requests (at most 7.5 per minute, under the 10 allowed); at most **900 requests in all** (the ledger counts them; at the cap the run stops cleanly and unfinished tasks are reported, not looped); a 70-second wait after any HTTP 429; stops on HTTP 401, 402 or 403, two failed calls in a row, two task exceptions, a spend (reference-unit) cap of 0.75 per task and 40 in all; a tool count that breaks the arm's rule (K0 469, A1 17, PS 1 to 20 after one predictor call, CA 0).
- **Smoke:** the first task of the A1 cell is the smoke test. If the API rejects a request parameter (HTTP 400), the run stops; a parameter may be removed only by a written amendment to this file before the run is repeated.
- **Reruns:** tasks that crashed or were cut by a provider error are rerun once (`-r2`); the first attempt is kept and excluded; a second failure is reported as missing.

## Price rule (decided without a web search)
The pilot **always** reports tokens per request and per task, cached tokens and cached share, output tokens, requests and steps. A **dollar bill** is reported **only** if the human names a price (fresh input, cached input and output per million tokens) or accepts a reference taken from the API's own cost headers (`x-litellm-response-cost-*`, not recorded by the harness); otherwise no dollar figure is given. Ratios between arms are shown in **fresh-token equivalents** at cached/fresh price ratios of 0.025, 0.05, 0.1, 0.2, 0.5 and 1.0 (output weighted 4, an assumption stated, not a price), so the shape does not depend on a price. The reference units of the ledger (1, 0.1 and 3 per million tokens) exist only to stop loops and are never reported as money.

## Pass rules (fixed now; each gets a number and a verdict in the results note)
- **R1** At least **90%** of the 60 task-runs (15 tasks x 4 arms) finish, after one rerun, without a crash or a provider error (a run that ends at a step or cost cap counts as finished).
- **R2** Every successful request reports token counts **and cached tokens** (`prompt_tokens_details.cached_tokens` present).
- **R3** The model uses the tool formats: A1 wrong-call share (calls to discovered tools outside the wrapper, unknown names, bad arguments, over all calls) **under 20%**; PS predictor list readable (at least one valid API besides `supervisor.complete_task`) in at least **90%** of tasks; CA runs at least one code block in at least **90%** of tasks.
- **R4** No arm ends more than **20%** of its tasks at the per-task cost cap or the 50-step cap.
All four true: **the pilot passed**. If one fails, the results note says which and why, and DeepSeek is **not** recommended for the full study without a fix.

## What is reported (counts only; task text stays local)
Per arm: tasks run and passed (evaluator), requests, steps, prompt, cached and output tokens, cached share, tasks capped, A1 friction and recall, PS predicted-set size and recall, CA code steps. K0 against the other arms in fresh-token equivalents (pass rules aside). The first requests' latency and the number of 429s. A list of every incident.

## Limits stated in advance
15 tasks, one pass, one run per cell: no interval, no ranking; a smaller served model may loop or fail more for reasons unrelated to the designs; the route differs from OpenRouter's; the reference-unit ledger is not money; the results say nothing about GLM-5.3 or MiniMax-M3.

## Amendment after the independent audit AU2 (2026-11-16, before any ScaDS request; the audit's ten findings were checked against the code and applied)
- **Exact command per cell:** `design/package-v5/tools/run_scripts/pilot_run_scads.sh --tag dsp-<arm> --arm <a1|ps|ca|k0> --model deepseek-ai/DeepSeek-V4.1-Flash --price 0.2,0.02,0.6 --global-cap 40 --min-interval 8 --out-tokens-per-min 7000 --max-requests-total 900` (default task file = the 15 pilot tasks). One cell at a time (the run script holds a lock). The ledger is created once with `--init-ledger`.
- **Reference units:** the price is 0.2, 0.02 and 0.6 per million tokens (fresh input, cached input, output), chosen only so that the per-task stop of 0.75 does not cut a K0 task of about ten 80,000-token requests for price reasons. Tasks stopped at the cost cap are reported **split by whether their cached share was low or normal**.
- **R2 is tested from `trace/calls.jsonl`:** every ok row carries `cached_field` (`cached_tokens`, the DeepSeek-native `prompt_cache_hit_tokens`, or `absent`); R2 passes only if no ok row says `absent`. Also checked after the run: every response's `model` field names DeepSeek-V4.1-Flash.
- **R1:** an HTTP 400 now stops the run at once (the smoke rule); a task that ends as `ended_without_complete` after a request error is **not** counted as finished. A usage object with zero tokens is a spend anomaly and stops the run.
- **Pacing:** besides the 8-second gap, a sliding window keeps output tokens below 7,000 per minute (the key allows 10,000; the earlier probe measured only tiny outputs). The harness refuses live settings above AUTH-042 (gap under 6 seconds, more than 900 requests, more than 8,000 output tokens per minute).
- **Privacy:** the run records no longer store the base URL. `console.log` and `lm_calls.jsonl` of ScaDS runs may contain text from error messages (a 429 message carried a key-derived identifier): they stay local and are **not read into reports or notes**.
- **PS:** the benchmark's predictor always adds `supervisor.complete_task`, so at least one tool is declared; R3's PS measure counts tasks with at least two declared tools.

## Incident record and fix (2026-11-16, first attempt of cell A1)
The first attempt of the A1 cell (`dsp-a1`, now kept as `dsp-a1-aborted-frozen-clock`, 7 requests, all successful) stalled for 30 minutes after a reply of 7,750 output tokens: the output-token pacing window used the wall clock, and **AppWorld freezes the wall clock inside a task**, so the entry never aged out and the loop slept forever. No request was sent during the stall. The process was stopped by hand. **Fix:** all pacing uses the harness clock (`now()`, os.times based), and the token-window wait is bounded (at most 3 waits of up to 65 seconds). The smoke test of this attempt did pass (parameters accepted, model name correct, cached-token field present, a tool call returned). The aborted attempt's 7 requests count toward the 900; its task is rerun from the start in the new attempt; the attempt is an incident, not a task-run, in R1.
