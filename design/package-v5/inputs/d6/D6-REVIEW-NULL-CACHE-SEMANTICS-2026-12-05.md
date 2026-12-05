# What a NULL cached-token count means in the FreeInference Agentic Trace (independent researcher; filed by the lead, 2026-12-05)

Provenance: fresh-context researcher under AUTH-071 amendment 2 (INT-T-111), commissioned because the human asked that the undocumented null treatment be settled semantically, not by sensitivity analysis. It computed on the 16 processed weekly request files (1,222,199 requests), scanned the raw trace files, read the dataset card and about six public documentation pages, and did not read any other researcher's report (so its agreement with the science review below is independent). Scripts and a DuckDB copy are in its scratch folder (not committed). The lead has not re-run these numbers. Labels: [F] measured, [P] read in a source, [I] interpretation, [U] unknown. All numbers are aggregates.

## Headline
[I] **The null does not have one meaning; it depends on the provider and, for E, on the week.** Providers A, B (early weeks), C and E (outside two weeks) behave as "field omitted when nothing was read from cache": treat null as 0. Providers D, F, G, I, K (and E in two bad weeks) behave as "usage not reported": exclude those rows from cached-share and bill calculations, or bound them. Null as 0 is right for the providers that carry most of the null mass (A is 69% of null prompt tokens), wrong for D and for E's two bad weeks. **The 0.72 obtained by excluding nulls is mostly selection bias: it drops exactly the cold rows.**

## 0. What the data and sources say
- [F] The parquet has `cache_read_tokens` only; no cache-write field. Other usage columns: prompt tokens, completion tokens, ttft_ms, finish_reason, stream. In the raw trace files `provider_tokens.cached` is always present as null, 0 or a positive number, never absent: the release does not preserve "key absent" against "key null", so that distinction cannot be recovered.
- [F] 58,886 requests (4.8%) null; 5,335 (0.44%) explicit zero; 1,158,000 positive; positive reports never exceed the prompt tokens.
- [P] The dataset card and `tree.json` say nothing about missing usage fields; no paper PDF in the local folder (not found in the places looked).
- [P] Public documentation (about six pages): none states what a null means in this gateway. Anthropic documents `cache_read_input_tokens` with 0 as the no-hit value. The OpenAI Responses guide describes `cached_tokens` without presence behaviour. DeepSeek documents hit and miss token fields (presence not stated). vLLM returns `usage.prompt_tokens_details.cached_tokens` only if started with `--enable-prompt-tokens-details` (streaming also needs `stream_options.include_usage`); SGLang only with `--enable-cache-report` (default False). [I] A self-hosted open-weight backend can omit the field by design; a backend that omits zero is plausible but documented by no source fetched.

## 1. Per-provider verdict
| prov | n | null | explicit zero | verdict | treatment |
|---|---|---|---|---|---|
| A (deepseek-v4-flash, qwen3.6-35b) | 606,060 | 5.59% | 0.02% | omitted when no cache read; almost no explicit zeros | null = 0 |
| B (glm family) | 342,922 | 0.05% | 1.07% | weeks 05-17 to 06-07 omit-zero (nulls 0.6 to 1.7%, zeros 0%); from 06-14 explicit zeros and nulls vanish | null = 0 (only 174 rows) |
| C (minimax) | 103,714 | 1.61% | 0.15% | weeks 05-17 to 06-07 omit-zero (nulls 3.6 to 12%, zeros 0%); from about 06-14 explicit zeros appear and nulls fall under 1% (residual nulls look cold) | null = 0 |
| D (12 models) | 111,275 | 12.4% | 1.23% | usage missing, episodic, persistent within sessions; reports explicit zeros, so not an omit-zero provider | exclude; bound 0 to the shared-prefix length |
| E (kimi-k2.7-code) | 39,547 | 7.95% | 0.00% | mix: in weeks 06-28 and 07-05, 3,005 of 3,144 nulls are missing usage that looks warm; other weeks nulls rare (0.0 to 3%) and cold-like | null = 0 outside those two weeks, exclude inside |
| F | 12,310 | 3.7% | 1.65% | mixed, undecided; null TTFT intermediate | exclude (456 rows) |
| G (8 models) | 5,237 | 100% | none | never reports (weeks 05-17 to 06-27) | exclude |
| I, K | 459, 19 | 100% | none | never reports | exclude |
| H, J | 544, 112 | 0.9%, 13.4% | 0%, 19.6% | too few rows (5 and 15 nulls) | exclude (under 0.05% of requests) |
Nulls in G, I, K have non-null prompt and completion tokens.

## 2. Evidence
**Time to first token per 1,000 prompt tokens** (independent test; step > 0, 20 to 150k prompt tokens, same provider and model; a real cache hit should shorten TTFT). Median ms per 1k, null / cold (hit ratio under 0.1) / warm (at least 0.9); cold_frac = estimated share of null rows that look cold:
| prov | null / cold / warm | cold_frac | reading |
|---|---|---|---|
| A | 79 / 73 / 6 | 0.99 | null rows are cold |
| C (minimax-m2.7 alone) | 98 / 113 / 46 | 0.89 | null rows are cold |
| D | 40 / 87 / 44 | about 0 | null rows are warm |
| E | 47 / 119 / 44 | 0.09 | mostly warm (bad weeks) |
| F | 48 / 130 / 41 | 0.25 (0.04 for the kimi model alone) | mostly warm, minority cold |
| B | 162 / 117 / 77 | n/a | few nulls; TTFT barely separates cache states: weak evidence |
By week: A's nulls are cold-like in every week (77 to 103 against warm 4 to 16, cold 55 to 106); E's nulls in 06-28 and 07-05 look warm (38 and 45 against warm 33), in other weeks cold (84 to 206 against warm 30 to 57).
**Idle gap since the previous request in the session:** A's null share rises from 2.5% (under 30 s) to 20% (30 s to 5 min), 55% (5 to 30 min), 61% (30 min to 2 h), 85% (over 2 h); 63% at step 0; TTFT rises in step: the signature of omit-when-no-read after cache expiry. E: 7.6% under 30 s, 13% at 5 to 30 min, 47 to 49% after 30 min. C early weeks: 7%, 15%, 46%, 77% (null rows cold-like TTFT 95 to 105 against warm 37 to 46). B early weeks: null 20% at step 0 and 27% after 30 min; later weeks explicit zero 21% at step 0 and 34% after 30 min: the early null share matches the later explicit-zero share, so early null is probably the same event in a different format [I; TTFT cannot confirm]. **D's null share is nearly flat in the gap (12%, 12%, 17%, 24%, 27%) while its explicit zeros rise steeply (0.7%, 2.7%, 12%, 22%, 26%): D reports zeros on a miss, so its nulls are a different event.**
**Persistence:** P(null | previous request in session null) is 0.98 for D, 0.95 for E, 0.85 for F, 0.38 for A, 0.25 for C, 0.03 for B; P(null | previous not null) under 3% everywhere (0.3% for D and E): D, E, F nulls come in session-long or episode-long blocks; A looks tied to cold starts and idle gaps. Weekly: E week 07-05 is entirely null (2,201 of 2,201), 06-28 10%; D 63% null in week 07-19, 6.7 to 33% elsewhere; A 46.5% null in week 06-14 (mostly cold-like), about 1% in 06-21 to 07-05. Null share varies by harness within a provider (D: copilot 29%, hermes 9%), confounded with week and gap.
**Prefix relationship** (D, E, F; 14 of 16 weeks; two failed on memory): for reported rows with gap under 5 minutes the cached tokens are about 1.0 times the token length of the block-prefix shared with the previous request (D 1.02, E 1.01, F 1.01); null rows in those providers share as much prefix with the previous request as reported rows. [I] For D and E (and F less) nulls are warm hits the gateway did not record, not zero reads (the prefix shows a hit was possible, not that it happened).
**Co-occurring fields:** other usage fields present on nearly all null rows; ttft_ms null on 285 of D's 13,828 nulls (2.1%); completion_tokens = 0 much more common on null rows in D (about 10%), E (about 15%), F (about 20%), G (about 53%): aborted or error responses where usage was also missing, a minority; median completion tokens on null rows lower in D, E, F (106 / 60 / 5 against 205 / 160 / 91). finish_reason shares similar for null and reported rows ("stop" has a somewhat higher null rate in A: 10% against 5% for "tool_calls", fitting cold starts after idle). Stream is true for virtually every row: streaming alone cannot explain the pattern.
**Position and prompt size:** A step 0 63% null, steps 1 to 2 7%, 3 to 9 6%, 10 and later 4.8%; B step 0 0.9% null with 20.7% explicit zero; D step 0 20% null with 18.8% zero. Null requests have smaller prompts than reported ones in A (86k against 141k) and D (76k against 139k).
**Copilot trace** (days 2026-06-06 and 06-07 only; metadata only): 731,107 calls; `cached` positive on 91.7%, explicit 0 on 5.5%, null on 2.8%; when `cached` is null, prompt, completion and total are null too (5,269 of 5,273 Success-result nulls in a 40-file check), the rest on UserCancel, Failure, UserFault results (status codes such as BadRequest, PaymentRequired); `cached_pct` null when `cached` is null and 0 when `cached` is 0. [I] In Copilot null means "no usage record at all" (cancelled, failed or uncaptured call); zero is a real miss. Unlike FreeInference, where prompt and completion tokens are present on null rows.

## 3. Undecidable, and what would settle it
[U] Whether A, B-early, C and E-normal null is exactly 0 or "below a small threshold" (null TTFT equals that of rows under 10% cached). [U] Whether a D (or F) null is a hit that equalled the full prefix (safe bound: 0 to the shared-prefix length). [U] The cause of the bad weeks (E 06-28 and 07-05, D 07-19 and nearby, A 06-14) and of the change in B and C around 06-14 (no gateway log or provider config in the release). [U] Whether G, I, K ever return the field. **The single fact that would settle it:** the gateway's usage-normalisation code, or a statement from the dataset authors of the form "`provider_tokens.cached` is null when the upstream response had no usage detail; the field is omitted when 0"; failing that, the provider-level behaviour (backend type; whether the provider returns `cached_tokens: 0`). Asking the authors is an outward-facing step that needs the human.

## 4. Recommended protocol statement (the researcher's)
"`cache_read_tokens` / `provider_tokens.cached` is null on 4.8% of requests and has no single meaning. For providers A, B, C and for E outside weeks 06-28 to 07-11 we treat null as 0, because null rows have cold-cache latency, null frequency rises with idle gap, and these providers almost never report explicit zeros. For D, F, G, H, I, J, K and for E in weeks 06-28 and 07-05 we treat null as 'not reported': those rows are excluded from cached-share and bill calculations, or bounded between 0 and the shared-prefix token count. We report the cached-share bound explicitly. No null is imputed with a model."

## 5. Headline quantities under the recommended treatment [F]
(A, B, C null as 0; E null as 0 except weeks 06-28 and 07-05 excluded; D, F, G, H, I, J, K nulls excluded; 2 rows with prompt_tokens = 0 dropped.)
| quantity | null = 0 | exclude all nulls | recommended |
|---|---|---|---|
| cached share of prompt tokens, all rows (token-weighted) | 0.9415 | 0.9763 | 0.9511 |
| mean per-request cached share, all rows | 0.9141 | 0.9603 | 0.9316 |
| cached share, 5 to 60 min idle gap (mean per request) | 0.515 | 0.715 | **0.526** |
| cached share, 5 to 60 min idle gap (token-weighted) | 0.541 | 0.768 | 0.548 |
| cached share, gap under 5 min (token-weighted) | 0.956 | 0.983 | 0.965 |
| first request in session (token-weighted) | 0.463 | 0.635 | 0.468 |
Null rows carry 3.57% of all prompt tokens (A 69%, D 19%, E 4%, G 4.5%). For 5 to 60 min gaps per provider, mean cached share null = 0 against excluded: A 0.365 vs 0.825 (10,078 rows), B 0.693 vs 0.698, C 0.492 vs 0.552, D 0.532 vs 0.642, E 0.673 vs 0.789: excluding nulls overstates cached share mostly because of A. [U] The pooled definitions share (5.4% against 4.8%) and the mutation cost were not recomputed (definitions not known to the researcher); qualitatively, nulls that are cold reads (A, C, B-early, E-normal) must be counted as uncached, and excluding them understates the bill; nulls in D and E-bad weeks should be bounded or excluded.
Caveats: provider letters are anonymised and may mean different backends at different times; the TTFT test is confounded by load and prompt size (limited by comparing within provider and model, a 20 to 150k range and by week); the prefix join covers D, E, F and 14 of 16 weeks.

## Lead's reading (provisional)
- This settles the semantics as far as the release allows and **independently agrees with the science review**: for provider A (half of all requests) null = 0; D6's 0.75 end of the cache-lifetime range rests on imputing from survivors. The recommended per-provider treatment gives cached share after 5 to 60 minutes of 0.526 to 0.548, essentially the null = 0 value; the pooled share is insensitive.
- It also shows why the three-corpora comparison is fragile: in Copilot a null is a missing usage record, in FreeInference a mixture, so "cached share after a gap" is not the same quantity across corpora until the treatment is stated per corpus.
- The residual uncertainty (D, E-bad weeks, F, G, I, K: about 1.6% of requests, 3.57% of prompt tokens in total across all nulls, of which A's omit-zero rows are the majority) can be bounded and is small for the headline; it needs the dataset authors only if exact values at D matter.
- Action for the protocol: all FreeInference quantities must state the per-provider treatment; D6 and the lead rerun the headline shares, idle-gap shares and mutation cost under it (D6 may do this inside round 3c; the lead will reconcile).
