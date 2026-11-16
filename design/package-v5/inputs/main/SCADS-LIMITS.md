# ScaDS (university API) limits, measured (AUTH-041, INT-T-067; 2026-11-16; free probe, 25 tiny requests, no spend)

**How:** the API is a LiteLLM proxy (version 1.106.9) and reports its own limits in the response headers (`x-ratelimit-model_per_key-*`) and in `/model/info` (context sizes). The raw outputs are `SCADS-LIMITS-RAW.json` and `SCADS-LIMITS-RAW2.json` (a key-derived identifier in one 429 message was redacted). Limits are **per key and per model** [O, 2026-11-16]; they may change.

| Model served | Requests/min | Tokens/min | Parallel | Context (input) |
|---|---|---|---|---|
| zai-org/GLM-5.3 | **2** | 3,000 | 4 | 524k |
| zai-org/GLM-5.3-Flash | 60 | 10,000 | 8 | 1,049k |
| deepseek-ai/DeepSeek-V4.1-Flash | 60 | 10,000 | 6 | 1,049k |
| MiniMaxAI/MiniMax-M3.1-Flash | 30 | 20,000 | 6 | 1,049k (output 65k) |
| openai/gpt-oss-120b | 20 | 4,000 | 4 | 131k |
| Qwen/Qwen3.8-27B | 120 | 20,000 | 8 | 262k |
| mistralai/Mistral-Large-4 | 20 | 6,000 | 4 | 524k (output 65k) |
| meta-llama/Llama-3.3-70B-Instruct | 250 | 12,000 | 8 | 65k |
| google/gemma-4-26B-A4B-it | 30 | 15,000 | 8 | 262k |

- **The token limit does not count input tokens.** A 3,236-token prompt lowered the remaining-token counter by about 18 (the three tiny requests' outputs), not by 3,000 (DeepSeek test). Our requests carry 10,000 to 250,000 prompt tokens; only the **requests per minute** and the **parallel limit** bind. (Earlier GLM runs with 69k-token prompts at 2 per minute went through, consistent with this.)
- **GLM-5.3 is the bottleneck: 2 requests per minute.** At our remaining workload of about 2,600 to 2,800 requests (minimum checkpoint) that is at least **21 to 24 hours**, and about 33 to 36 hours for the full plan, before reasoning latency and errors (earlier ScaDS GLM arms took 12.7 to 33.6 hours per 57-task arm).
- **MiniMax-M3 is not served any more** (only MiniMax-M3.1-Flash, a different model); the OpenRouter study's MiniMax-M3 cannot be replicated here.
- **DeepSeek-V4.1-Flash is served** at 60 requests per minute and 6 parallel: the whole three-arm, two-pass study (about 4,000 requests) is limited by speed, not by the quota (about 9 hours sequentially, about 3 hours with three requests in flight).
- No limit increase is available (the administrator said other users share the service), and none is needed for a study sized to the figures above.
- Caveats from earlier probes (P0 and P5-A, `10-p0-university-api-reading.md`, `18-e2e-readiness.md`): ScaDS reports cached tokens (prefix caching works), so token counts and the cache-priced bill can be computed with reference prices; our notes record GLM-5.3 there as 4-bit with the reasoning effort fixed at maximum and `allowed_tools` refused, so it is a **different route from the OpenRouter runs** and is reported separately, never pooled.
