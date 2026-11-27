# D6 pilot on ATRBench: does a user's earlier tool use help a model choose tools from a large catalogue? (protocol written 2026-11-27 before any request; AUTH-067, INT-T-096)

**Status:** a small pilot on the university API, owned by the lead under the human's delegation ("test pilots using the university AI to understand which source is more reliable"). **Estimation only. The personas of ATRBench are synthetic; the released episodes are used as released (no task is written by us); nothing here is a result about real users.** Source: ATRBench (`github.com/BUPT-GAMMA/ATRBench`, code Apache-2.0, personas CC BY 4.0), public data files downloaded over HTTPS (3.8 MB: episodes, tool ontology and evaluator source; **nothing cloned, installed or executed from it**), kept in the git-ignored `design/package-v5/inputs/pilot/local/d6/`.

## What the offline analysis found first (no model; `tools/d6_atrbench_recurrence.py`) [F]
20 personas, 284 test sessions. The gold tool of a test session was used in the **same persona's learning sessions in 71%** of cases, **in another persona's in 61%**, by chance (a random tool of the 48 used) 60%. Split: rules with evidence in the learning sessions (205): **99% against 77%** (partly by construction); rules without evidence (79): **0% against 20%** (by construction). Each persona's learning sessions use a median of 29 tools; **each test session offers only its domain's tools (median 13), and the gold tool is among them in 284 of 284**. So the benchmark itself never makes a model choose among all 74 tools.

## Question
If the model had to choose among the **whole 74-tool catalogue** (a larger search space than the benchmark gives), **does a list of the tools the same user's earlier sessions used help it name the tool the session needs, compared with no list and with another user's list?** The ceiling is the benchmark's own domain-restricted setting.

## Design
- **Units:** the 284 test sessions of the 20 released episodes; for each, the session's **instruction** (as released) and the **gold tool** (`labels.task_success.required_actions[0].tool`).
- **Four conditions per session** (same prompt frame; the model answers with a JSON list of up to 3 tool names, most important first): **A** the 74-tool catalogue (name and description) and the instruction; **B** A plus "the tools this user's earlier sessions used" (the persona's own set, names only); **C** A plus another persona's set (placebo: a different persona chosen by a fixed seed, never the same); **D** the instruction with only the tools the session offers (the benchmark's own domain-restricted surface; the ceiling).
- **Model and settings:** `deepseek-ai/DeepSeek-V4.1-Flash` on the university API (free), temperature 0, seed 100, `max_tokens` 1,500. **At most 1,500 requests in all** (the design needs 1,136); at least 12 s between requests; stop on HTTP 400, 401, 402, 403 or two failed calls in a row; 429 waits 70 s.
- **Resumable:** results are appended per (session, condition); a restart skips what is done; a stop file ends a run cleanly. Offline mock mode for tests.
- **Measures:** hit@1 (the first named tool is the gold tool) and hit@3 (the gold tool is among the named). **Contrasts (paired, per session):** B against A (does the user's list help), **B against C (does the *own* list help beyond any list)**, D against A (the value of domain restriction). Persona-clustered bootstrap (20 clusters, 2,000 resamples) for the 95% intervals; reported separately for the sessions whose rule has evidence in the learning sessions (205) and those without (79; the gold tool is never in the own list there, by construction). **No equivalence claim; intervals are flagged as small-cluster (20 personas).**
- **Reading rule fixed now:** a contrast is called a difference only if its interval excludes 0; otherwise "not resolved". The pilot can show that history cannot help (a ceiling effect: A already near 1) or that it helps only where the benchmark built the recurrence in; it cannot show that real users behave so.

## Limits stated in advance
Synthetic personas whose recurrence is partly built in by the generator; the instruction text decides much of the answer (the pilot may sit at a ceiling); one model on one free route; one pass; first-named-tool scoring is not the benchmark's own metric (it needs the learning phase with a simulated user and closed models); the catalogue prompt is ours; no token-bill claim (memory is made of names only; the prompt sizes are logged for an offline estimate).

## Amendments
(none yet)
