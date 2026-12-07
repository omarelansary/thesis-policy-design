# D6 round 4, supplementary addendum: cache behaviour of tool-definition edits on the university API (exploratory)
Date 2026-12-06. Author: D6 owner. Status: **supplementary, exploratory, one replicate; not part of the round-4 analysis and not confirmatory.**

## 0. Authorization (kept separate from round 4)
- Round 4 was run under AUTH-071 amendments 1 to 7 with a standing limit of **no university-API and no OpenRouter request**. Nothing in `D6-ROUND4-REPORT.md` used an API.
- In the session the human then wrote (paraphrase of two messages): first, to test, using the university route, "which model they offer which is working"; I asked what to test and the human chose **"Connectivity probe"** (about 10 tiny requests, no private content, cost zero); second, "run a small test on deepseek, then give me a summary of findings"; third, to preserve the experiment as this addendum and **to send no further API request for now**.
- So the two API activities below rest on those messages of the human, not on a row of `ops/AUTHORIZATIONS.md` (I cannot edit `ops/`). The lead should enter or reject the authorization. The cache test's scope (what to vary, 12 to 14 requests, synthetic content) was my reading of "a small test on deepseek" and was stated to the human before the run (cap 14). **The human may widen or narrow it.**
- No further request has been or will be sent without a new instruction.

## 1. Request accounting (all to the ScaDS endpoint, OpenAI-compatible, `/models` and `/chat/completions`)
| activity | GET /models | chat requests | HTTP 200 | HTTP 429 | other |
|---|---|---|---|---|---|
| connectivity probe, 3 runs | 3 | 4 | 4 | 0 | 0 |
| cache test, replicate 1 | 0 | 6 | 6 | 0 | 0 |
| cache test, replicate 2 | 0 | 6 | 0 | 6 | 0 |
| **total** | **3** | **16** | **10** | **6** | **0** |
Cap agreed for the cache test: 14; used 12. Probe cap: about 10; used 7 (3 GET + 4 chat). Cost to the human: none (the route is free). Failed requests were not retried.
Tokens sent: 36 + 73 + 19 + 22 in the probe; about 4.2k per cache-test request (about 25k for replicate 1; replicate 2 was rejected before processing).

## 2. Connectivity (exact model and route)
- Route: the university API (ScaDS), OpenAI-compatible; model list on 2026-12-06 had 15 entries (names in `addendum-scads-outputs.txt`).
- Chat models that answered a one-word request with 200: `deepseek-ai/DeepSeek-V4.1-Flash` (0.4 s), `openai/gpt-oss-120b` (0.2 s), `google/gemma-4-26B-A4B-it` (0.2 s), `alias-reasoning` (0.4 s).
- **`zai-org/GLM-5.3` (the D4 model) and MiniMax-M3 are not in the list today.** Untested: the embedding, speech, image and vision entries and `alias-vision`, `alias-image-generation`, `alias-stt`, `alias-ha`. A model that answers a one-word request is not shown to be adequate for a benchmark.

## 3. Cache test: design
- Model `deepseek-ai/DeepSeek-V4.1-Flash`, `/chat/completions`, `temperature` 0, `max_tokens` 8, `tool_choice` "none", user message "Reply with the word ok. Do not call any tool."
- Prompt: system text of about 800 tokens that starts with a random nonce (so earlier cache entries cannot match), then 20 synthetic tool definitions of about 150 tokens each (`tool_0` to `tool_19`; name, a repeated description, two string parameters). Everything is synthetic.
- Six requests in this order: (1) base, cold; (2) base again; (3) base plus one tool appended at the end; (4) as 3 again; (5) one new tool inserted at the front; (6) tool 10 replaced by an edited version. Cached tokens were read from `usage` by the script's rule: the field `prompt_cache_hit_tokens` if present, otherwise `prompt_tokens_details.cached_tokens`; I did not record which of the two the route returned (the output does not show it). `prompt_cache_miss_tokens` was not returned.
- No hypothesis or prediction was written down before the run; the design was chosen to probe the F2a premise (an appended definition keeps the cached prefix) against two edits that a prefix cache should break. This is exploratory.

## 4. Cache test: measurements (replicate 1; token counts)
| step | prompt | cached | uncached | cached share |
|---|---|---|---|---|
| 1 base, cold | 4,159 | 0 | 4,159 | 0.00 |
| 2 base again | 4,159 | 4,096 | 63 | 0.98 |
| 3 append at end | 4,316 | 4,096 | 220 | 0.95 |
| 4 append again | 4,316 | 4,288 | 28 | 0.99 |
| 5 insert at front | 4,316 | 960 | 3,356 | 0.22 |
| 6 edit tool 10 | 4,160 | 2,560 | 1,600 | 0.62 |
- Every cached count is a multiple of 64 (4,096, 4,288, 960, 2,560), which suggests 64-token blocks. [O]
- The request that appended a definition read the prior prefix from cache at its first sight (step 3). [O]
- Cached tokens in steps 5 and 6 fall to roughly the length of the unchanged prefix (about 960 = the system text and the start of the tools; about 2,560 = up to tool 10), as a prefix cache predicts. That the template places the tools after the system text is my inference from these counts, not read from documentation. [I]

## 5. Rate-limit failures
Replicate 2 (six requests, issued two seconds apart, a few seconds after replicate 1) returned HTTP 429 `litellm.RateLimitError: Rate limit exceeded for model_per_key` for every request. I did not read the limit headers in that run and did not retry (the request cap and the instruction not to continue). The limit per key appears to be a rolling token or request budget (the earlier AUTH-041 probe measured the route's per-model limits; I did not re-read it). Consequently the test has **one replicate**, and I do not know whether the 64-token granularity and the cached amounts repeat.

## 6. Limitations
- One replicate, one model, one route, one prompt shape; synthetic tools; no variation of tool count, description length, placement of the tools relative to the system text, or idle gap.
- The cache of a shared route may be affected by other users' traffic and by time since the previous request (all requests here were within a few seconds). Retention after minutes (the FreeInference gaps of 30 s or more) is not tested.
- Not measured: the discovery overhead k, accuracy, behaviour, reasoning tokens, output tokens, price (the cached-read price on this route is unknown to me; the bill proxy of the report uses 0.1 and 1.25 as stated assumptions).
- This tests the mechanism that F2a needs (an appended definition does not invalidate the prefix) on one route; it does not show that an append-only policy lowers a session's bill.
- Relation to the observational finding of round 4 (about 37% of add-only events kept at least 0.9 of the cache on FreeInference): the two routes differ; the contrast suggests that the premise is route-specific, which is the claim I made in the report, not a measured difference between routes.

## 7. Files
`d6r4_scads_probe.py` and `d6r4_scads_f2a_probe.py` (in `design/package-v5/tools/`; credentials from the environment only; as run, the probe's candidate list was edited between runs, this copy takes it from the command line), and `addendum-scads-outputs.txt` (verbatim console output with the key-identifier string redacted). Neither the key nor the key file's content is in any committed file.

## 8. For the lead (integration and independent assessment)
1. Decide whether the two API activities are covered by an AUTH row and, if not, record them as human-instructed work outside AUTH-071.
2. Assess independently: replicate once when the limit allows (a new instruction is needed); vary the position of the tools relative to the system text; add a gap of 60 s, 300 s and 3,600 s between a request and the appended request to test the retention that the FreeInference result suggests is often lost; read the limit headers before the run.
3. If F2a is carried into a design, the append-only premise should be re-measured on the actual route, since the evidence on routes differs (FreeInference: the prefix was kept in a minority of add-only events; P2 on OpenAI concerned a fixed prefix, a different manipulation; this route: kept for an append in one short-gap replicate).
