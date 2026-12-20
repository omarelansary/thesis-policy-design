---
type: "literature-reading-note"
status: "Six papers read through fetch agents on 2026-12-20 (AUTH-091, named sources). Quotes and numbers were copied by the agents from the arXiv HTML; they are NOT hash-verified EXT extracts and have not been checked against the PDFs. Anything the agent only summarised is marked [Sm]. Prior-art claims, not facts about our work."
authorization: "AUTH-091; INT-T-170"
---
# What six directly relevant papers actually say (primary reading, 2026-12-20)
Labels: [V] verbatim in the page text the agent read; [Sm] model summary of an unread span; [lead] lead's arithmetic from the paper's own numbers.

## 1. CacheRouter, arXiv 2608.22708 (v2, 3 Dec 2026; preprint; BUPT and others)
- [V] Design: the main model keeps a fixed core tool set plus one router pseudo-tool; the router (a second model request) picks one long-tail tool; "Retrieved definitions never enter the main-model tool list." Selection by keyword ranking of tool metadata (top 5) then an LLM; per execution round, on demand.
- [V] Cost metric: input tokens only, with an assumed hit-to-miss price ratio of 1:50; "Output charges, tool services, and infrastructure are excluded."
- [V] Evidence is small: model DeepSeek-V4-Flash only; 30 questions (4 needed routing), 51 registered skills, 11 tools in the functional runs; one run per condition, no seeds, no intervals; success read from traces by the authors; baselines "predate the final select_tools and RAG-tool fixes".
- [V] Table 5 (30 questions): cache-hit/miss input tokens CacheRouter 1,092,096 / 40,734; full disclosure 2,225,280 / 81,168; append-only progressive disclosure 915,712 / 92,084; no disclosure 268,160 / 22,203. Completion 30/30, 29/30, 30/30, 5/30.
- [lead] Under the paper's own 1:50 weighting (B = misses + hits/50): CacheRouter 62,576; append-only 110,398; full disclosure 125,674. This reproduces the paper's "50.2% below full disclosure, 43.3% below append-only". It also shows the append-only design is 12% cheaper than full disclosure on input charge although it has 2.26 times CacheRouter's miss tokens.
- Relevance: the nearest published cache-aware tool-disclosure design on the same model family. It hides definitions from the main model; our policy exposes predicted definitions as appended text. Not a head-to-head comparison anywhere. Unread: PDF; Appendix B only as [Sm].

## 2. Don't Break the Cache, arXiv 2601.06007 (v2, 31 Jan 2026; PwC; preprint)
- [V] Benchmark DeepResearch Bench; four closed-API models (GPT-5.2, Claude Sonnet 4.5, Gemini 2.5 Pro, GPT-4o); 40 sessions per condition; the baseline poisons the prefix with a UUID; cost from token counts and provider prices (cached, uncached, writes). Headline "41-80%" is 41.4% to 79.6% in Table 1 (Table 2 reaches 81.4%).
- [V] The tool-set statement ("any change to the available tool set invalidates the cached prefix", section 5.1) is a **stated mechanism with no experiment behind it**: no condition changes the tool definitions; tool count was never varied (only calls per session). No open-weight model, no DeepSeek, no vLLM. No intervals; no limitations section.
- Consequence: our Stage A probe measures what this paper only asserts, on open-weight models.

## 3. TRACER, arXiv 2610.21267 (15 Oct 2026; Microsoft; preprint)
- [V] Method: per step, a trie over the run's own tool-call prefix plus an embedding blend, fallback to vector search over the whole registry when the state is unseen or the scores are flat; needs logged successful trajectories (retail turns from other models' public leaderboard runs; telecom synthetic or in-house).
- [V] No dollars ("does not expose per-call cost, so we report no dollar figure"); no occurrence of caching; not stated whether candidates go in the tool array or the prompt. Cost = prompt tokens injected per step.
- [V] Free-running end-task success exists for two OpenAI models only, on the Mixed Tau2 family: GPT-5.4 is below the full registry at 8 of 12 budgets and reaches parity (58.3 against 58.2 at k = 30) only at the largest; GPT-5.4-mini gains +13.7 to +15.2 on the large registry, where its own full-registry baseline is weak (39.3). Most cells are single runs.
- [V] **Cold start was not run**: "a registry with no usage history has no trie to consult and every step falls to the vector fallback" is a stated limitation. The "38 points" figure is a different quantity: presenting the full registry on out-of-trie steps "would raise it by 38 points on average" (accuracy on those steps, Table 16). It is not a cold-start result.
- Unread: PDF; final part of Table 23.

## 4. ETAPP, arXiv 2503.00771 (v2, 12 Apr 2025; CAS; preprint)
- [V] 800 test cases (50 instructions times 16 LLM-generated profiles), 33 functional tools in 9 categories, simulated sandbox. The "9-day interaction history" is tool-side data the tools read (schedule, mail, health, workouts), not a record of which tools the user called. Scoring by a GPT-4o judge on procedure, personalization and proactivity.
- [V] **No ablation removes the history or the profile**; it cannot show that history helps tool choice. No cost, token-cost, latency or caching measurement except one prompt-size count (3,444 against 2,393 tokens for all against needed preference text).
- Consequence: not prior art on returning-user tool recurrence. Unread: appendix prompts and examples.

## 5. ToolSpectrum, arXiv 2505.13176 (v2, 22 May 2025; ACL 2025 Findings per the abstract page)
- [V] 1,000 single-turn instances (450 profile, 220 environment, 330 both), 9 domains; profiles, instructions and gold tool calls generated by GPT-4o; "preference" is a sentence of app-use history in the profile text. Metric F1 against the generated gold, four levels (app, API, required and optional parameters); best models score about 0.30 on app selection when profile and environment are combined.
- [V] No cost, token or caching measurement beyond a context-length limitation. Evidence that personalization helps rests on GPT-4o-judged win rates (a figure with no numbers in the text; the judge also generated the gold).
- Consequence: background on personalised tool choice, not evidence about tool memory or bills. The paper's two code links disagree.

## 6. Tool-Prune, arXiv 2612.12523 (8 Dec 2026; single author; self-published library)
- [V] Prunes a catalogue to top-5 by retrieval before the model call; reports that per-query pruning in the tool array raises cost "2.5x to 3.6x" in Claude Code (Sonnet 5.5) because cache writes jump from about 10.1k to about 36k tokens per task; recommends pruning "at session/domain boundaries or ahead of deferred tool registries". Not derived in the text (the agent's check: 0.041 to 0.101 dollars is about 2.5 times, 0.029 to 0.104 about 3.6 times).
- [V] Table 4, 443 BFCL tools, Sonnet 5.5, 500 live sessions: stock deferral 88%, 0.042 dollars per task; all 443 schemas upfront 86%, 0.037; pruned top-5 then deferred 90%, 0.022 (the paper's "-48%" is against stock deferral, with overlapping accuracy intervals); pruned top-5 upfront 0.108. On 60 tools, "pruning buys nothing".
- [V] No per-token prices, no description of how dollars were computed, no cost intervals; stub MCP server and single-call routing tasks, not multi-step tasks with a checker.
- Relevance: the nearest published result for "choose a small list once, ahead of deferral, and the bill falls", with a different selector (retrieval), harness, models and task type.

## What the reading changed in the consultant's novelty notes (for the record)
- TRACER "without history it does about 38 points worse": not a cold-start result (above).
- ETAPP "personalised tool invocation, 9 days of history per user": the history is tool-side data, with no ablation.
- CacheRouter "a small changing list can cost more than a large fixed one": in its data the append-only list is cheaper than loading everything on input charge (110,398 against 125,674); it costs more than the fixed-list router (62,576).
