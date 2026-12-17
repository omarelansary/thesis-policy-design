# Literature evidence summary for the memory phase (evidence auditor, 2026-12-16)

Sources: L1 to L5 (searchers) and AUDIT-1 (re-fetch of 18 key claims from primary pages), all in this folder. Confidence labels: **A** = re-fetched from the primary page by an independent auditor and matches; **S** = one searcher's fetched report, not re-checked (summarising fetch tool, so quotes may be paraphrased); **U** = snippet only or not found. Nothing here is a finding of this workspace; "not found" means not found in the stated places and queries, never "does not exist". No claim is adopted into the repo.

## 1. What the literature settles
| # | Statement | Source | Conf. |
|---|---|---|---|
| 1 | On Anthropic, the prefix is tools, then system, then messages; modifying tool definitions invalidates the entire cache; default lifetime 5 minutes; caches are not shared across organizations (and are isolated per workspace on the Claude API) | Anthropic prompt-caching doc | A |
| 2 | On Anthropic, deferred tools are appended inline as a tool_reference block, the prefix is untouched and caching is preserved | Anthropic tool-use caching doc | A |
| 3 | Since Sep 2026 (beta, Claude API, not Sonnet 5, with caveats) tools can be added or changed in a mid-conversation system message "without editing tools or invalidating the prompt cache"; editing the tools array still invalidates the entire conversation cache | Anthropic release notes and doc | A |
| 4 | On OpenAI, cache reuse needs the whole rendered prefix to match; tool search injects discovered tools at the end of the context; changing the list invalidates the cache from that point | OpenAI guides | A (client-mode placement unchecked) |
| 5 | DeepSeek's docs say a hit needs a full match with a cache prefix unit, best effort, cleared after hours to days; they say NOTHING about tool definitions, minimum length or per-user isolation | DeepSeek kv_cache page | A |
| 6 | DeepSeek-V4.1-Flash-1214 prices: cache hit $0.003 vs miss $0.15 per 1M input tokens off-peak (ratio 0.02); peak is twice off-peak (01-04 and 06-10 UTC, Mon-Fri) | DeepSeek pricing page | A |
| 7 | Prompt caching cut agent API cost by 41-80% (DeepResearch Bench; GPT-5.2, Sonnet 4.5, Gemini 2.5 Pro, GPT-4o; 40 sessions per condition); any change to the tool set invalidates the prefix | Don't Break the Cache, 2601.06007 | A |
| 8 | Through OpenRouter's default shared credentials caches can be shared across accounts; direct access isolates them; bring-your-own-key restores isolation | CacheProbe 2605.30613 | A |
| 9 | Observation masking about halves cost on SWE-bench with solve rate about equal (Qwen3-Coder 480B $1.29 to $0.61, 53.4% to 54.8%); the paper's cost basis is partly list prices without a hit/miss distinction (for Qwen3-32B) | Complexity Trap 2508.21433 | A |
| 10 | ACON cuts peak tokens by 26% on AppWorld (9.93k to 7.33k, accuracy 56.0 to 56.5) and up to 54% on QA; its dollar costs exclude input caching | ACON 2510.00615 | A |
| 11 | A cache-aware harness-optimisation study reports cost ratios 0.65-0.85 (up to 35% saving), accuracy ratio 0.97, and warns that compressing context without regard to cost is "likely to have zero or negative cost benefits" | 2611.12122 | A |
| 12 | Anthropic's 84% (context editing, 100-turn web search) and 98.7%/85% (code execution with MCP, tool search) are vendor claims in tokens, with no baseline, cache or dollar statement | Anthropic posts | A (84%); S (98.7%, 85%) |
| 13 | Stored tool-transition memory seldom beat baselines and cost over twice the LLM calls (cost counted in calls, no cache) | 2610.21571 | A |
| 14 | MERIT meters tokens and dollars of memory operations (23,440 episodes, $42.57); its memory stores facts; caching not mentioned; its catalogue is about 16 tools | 2609.05441 | A |
| 15 | PEToolBench (7,454 tools, 12,000 instances) uses LLM-simulated histories and reports accuracy only | 2502.18980 | A |
| 16 | VehicleMemBench has 111 executable APIs, 150 personas, 500 queries and deterministic state-comparison scoring; its history is synthetic dialogue of preferences | 2603.23840 | A |
| 17 | Six Pitfalls (Reischl & Feurer, 2612.15434) says resolving +/-5% takes about 170 paired tasks and +/-3% about 470 "after scaling the interval by 1/sqrt(n)" from one 31-task A/A; the 170 is a CI half-width target, not an 80%-power equivalence plan (equivalence at that noise needs about 370 per L4's arithmetic) | L4 (two fetch passes) | S |
| 18 | "Failure to reject is not equivalence" and three-way verdicts (separable / equivalent / undetermined) are supported by Lakens 2017, Singh 2026, Liu et al. 2026 | L4 | S |

## 2. What was NOT found (stated queries and places; see each Lx file)
1. No paper that offers a returning user's earlier tools up front, compares it with on-demand tool search, and reports billed cost with cache accounting (L1: about 12 searches and 20 fetches).
2. No source supporting about 80% saving of the dollar bill from storing or offloading tool results with the cache counted and accuracy kept (L5). Nearest dollar-and-cache measurement: 0.65-0.85 of baseline (row 11 above). The 80% that exists is the provider's own prompt cache versus none (row 7).
3. No measured live-agent comparison of cache hits for changing tool definitions in an arXiv or peer-reviewed source (L1, L2); the 84% vs 22% figure is from a simulation-based paper (A: not measured on live agents).
4. No independent measurement of hit rates for per-user prefixes, nor of cross-session reuse of a per-user block (L2). One practitioner post (ProjectDiscovery, S) reports hit rate 7% with per-user variables mid-prompt and 74-84% after moving them later; internally inconsistent figures; Anthropic only.
5. No DeepSeek statement on whether tools are in the cached prefix (A). The workspace's own Stage A measurement is the only evidence for the chosen model.
6. No benchmark meeting all four criteria (recurring users, 100+ tools, executable automatic scoring, token logging) (L3).
7. No published practical rule for equivalence margins or sample size for clustered LLM-agent cost contrasts (L4). Cost papers claim "unchanged" or "not resolved" without a margin.
8. No per-user tool-recurrence rates from real logs in the academic hits (L1); the two real sources remain SWE-chat and FreeInference.

## 3. What this changes in the memory-phase notes
| Note statement | Effect |
|---|---|
| M3/M5: cross-session reuse of a seed block in a first user message is unsupported | Still unsupported by any literature; vendor docs support only prefix-match logic; DeepSeek's docs are silent; each AppWorld task has its own persona in the system message, so the shared prefix is the tools array only. Needs a measurement, not a source |
| M3: seeds as text after the cached prefix keeps A1's prefix | Consistent with Anthropic, OpenAI and Google docs (A); DeepSeek not documented (workspace Stage A only) |
| New design option | Anthropic's mid-conversation system-message tools (beta, A) is a vendor-supported cache-safe way to add tools; it is Claude-API-only (not Sonnet 5), so not the open-weight route used here; text-append stays the vendor-neutral choice |
| Supervisor's "around 80%" | Not supported as a bill saving from offloading; supported only as the prompt-cache effect or as a token (not dollar) claim by a vendor. Our 2.1x increase from clearing agrees in direction with docs and with 2611.12122; no source reproduces its size |
| Price ratio | DeepSeek documents r about 0.02 (hit/miss), below the reference r=0.08; the workspace's r sweep includes 0.025. Effect on break-even not recomputed here |
| M4's N tables | Six Pitfalls' 170 and 470 are CI-width numbers; consistent with M4's equivalence N once the criterion is stated. Each cited number must name its criterion |
| M4's rule | Sits stricter than any found cost precedent; the three-way verdict structure (separable/equivalent/undetermined) has support in Liu et al. (S) |
| Seed stability | Two meanings (bootstrap seed: Six Pitfalls found a "significant" result at B=5,000 that was null at B=200,000; run seed: pass@1 spread 2.2-6.0 pp in agentic evals, S). A bootstrap-reseed gate and run-repeat reporting are both defensible additions |
| Novelty | The question appears unmeasured in the stored and searched literature (not found in the stated places); a thesis may say so only with that qualifier |

## 4. Benchmarks found (L3, S unless noted)
Nearest candidates: VehicleMemBench (A) and MCP-Persona (A, tool count about 140, server count inconsistent, partly LLM-judged). Neither has user recurrence of earlier tool use. Using either would be a new population and scope (a human decision; adopting a published benchmark is different from manufacturing tasks, but it changes the study). PraxisMemBench (20 users x about 25 sessions, MCP domains, synthetic, tool count and license unverified) has the right shape but is unverified. Real trace sets (ACT-2.5B, Trace Commons, Trajector, FreeInference) lack outcomes or a user link.

## 5. Open items for the auditor
Not re-fetched: L1's PrefTool, PTR, ToolMem, Mem2ActBench, Momento; L5 rows 3, 6, 7, 8, 9, 12, 13-16; L2 rows 11, 14-16; L3 rows other than VehicleMemBench and MCP-Persona; L4's Lakens, Singh, Liu, Kotawala, Bjarnason, Mustahsan, Kapoor entries. Treat them as S until audited. A DeepSeek-specific measurement of tool-array change and of per-user first-turn blocks is the only way to close items 3-5 of section 2 for the model in use.
