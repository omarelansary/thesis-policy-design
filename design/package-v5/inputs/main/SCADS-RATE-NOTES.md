# Workload and rate figures for a ScaDS limit request (lead, 2026-11-13; offline calculation from our own traces, no model request)

**Source:** the local run traces (pilot, extension and the first three main-study cells; `tools/` scripts, outputs `inputs/main/local-*.json`, git-excluded). The harness sends **one request at a time** (sequential). Figures are estimates [S] except the observed rates, which are measured [O]. **Caveat:** ScaDS is a different route from the OpenRouter route all numbers come from (other serving stack, caching and reasoning options, a proxy that refuses `allowed_tools`): treat any ScaDS run as its own experiment; the dollar bills of this study depend on OpenRouter's cache pricing.

## Remaining main study (AUTH-040: A1, PS, CA; 57 dev tasks; two passes; both models; 33 of 36 cells left)
| | Requests | Input tokens (prompt, incl. cached) | Output tokens | Time sequentially at the observed rate |
|---|---|---|---|---|
| MiniMax-M3 | about 3,200 | about 60 M | about 2.4 M | about 9 h |
| GLM-5.3 | about 3,900 to 4,300 | about 44 to 50 M | about 1.6 M | about 9 h |
| Optional: K0 on all 57 tasks x 2 passes (not planned) | MiniMax 1,200; GLM 1,000 | MiniMax 105 M; GLM 79 M (about 90% cacheable) | 1.1 M; 0.5 M | |
The records of what has been spent: the OpenRouter account has used about $69 in all so far; the remaining main study is about $25 to 27 at its prices. I cannot reproduce a $170 total from the records; if it includes extra arms (K0 on all tasks, memory arms, test_normal), tell me which and I will add them.

## Per-request sizes and observed single-stream rates (what the harness sends today)
| Model, arm | Requests per task | Mean prompt tokens | 95th percentile / largest prompt | Mean output tokens | Mean latency (95th) | Requests/min | Input tokens/min | Output tokens/min |
|---|---|---|---|---|---|---|---|---|
| MiniMax A1 | 10.8 | 16,000 | 47,000 / 74,000 | 1,000 | 11 s (51 s) | 5.2 | 84k | 5.3k |
| MiniMax PS | 9.3 | 12,600 | 41,000 / 65,000 | 1,200 | 14 s (48 s) | 4.0 | 51k | 5.0k |
| MiniMax CA | 14.3 | 25,000 | **213,000 / 245,000** | 250 | 5.5 s (12 s) | 10.1 | 254k | 2.6k |
| GLM A1 | 12.5 | 9,300 | 23,000 / 40,000 | 460 | 9 s (33 s) | 6.4 | 60k | 2.9k |
| GLM PS | 12.5 | 18,000 | 86,000 / 126,000 | 600 | 10 s (33 s) | 5.9 | 108k | 3.6k |
| GLM CA | 12.6 | 7,400 | 13,000 / 16,000 | 80 | 2.4 s (4 s) | 22.5 | 166k | 1.7k |
`max_tokens` is 16,384 on every request. The code agent's history is not truncated, so a few MiniMax tasks reach prompts of 200,000+ tokens: **the context window must be at least about 256k for MiniMax CA** (about 130k covers everything else).

## Sustained average rate needed to finish in a given time (one model)
| Finish in | MiniMax | GLM |
|---|---|---|
| 24 h | 2.2 req/min, 42k input + 1.7k output tokens/min | 3.0 req/min, 35k + 1.1k |
| 48 h | 1.1 req/min, 21k + 0.8k | 1.5 req/min, 17k + 0.6k |
| 72 h | 0.7 req/min, 14k + 0.6k | 1.0 req/min, 12k + 0.4k |

## A request that covers it (suggested wording for the human, per model)
Up to **30 requests/min** and **500,000 tokens/min** (input + output) sustained, **4 concurrent requests**, prompts up to **256k tokens** and outputs up to **16k tokens** per request; total volume about **70 M tokens (MiniMax) and 55 M tokens (GLM)** over 2 to 3 days (add 105 M and 79 M only if K0 is included). A tighter floor that still works at one request in flight: **10 requests/min and 300,000 tokens/min**, prompts up to 128k (256k for MiniMax CA).
