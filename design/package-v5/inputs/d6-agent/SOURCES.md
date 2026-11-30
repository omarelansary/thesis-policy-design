# SOURCES (what was read; no cap on web requests, queries generic)

Label **[P]** = what a page says, as reported by a page-reading sub-agent (web-fetch type) on 2026-11-29; **I have not re-read these pages myself**, so every [P] below is also **[A]** (agent report) until the audit. Sub-agent reports were asked for exact short quotes and "not found" where absent. Cut-off pages are flagged.

| # | URL (as read) | Read how | Cut off? |
|---|---|---|---|
| S1 | https://arxiv.org/html/2606.07909v2 (MemToolAgent) | sub-agent, full text, figures unread | no (images unread) |
| S2 | https://arxiv.org/html/2511.14650v1 (AutoTool) | sub-agent, full text, figures unread | no |
| S3 | https://arxiv.org/html/2606.00832 (Momento) | sub-agent, full verbatim | no |
| S4 | https://arxiv.org/html/2604.17886 (MPT / PRefine, v3; the PDF came back binary) | sub-agent, 3 verbatim windows | no |
| S5 | https://docs.github.com/en/copilot/concepts/agents/copilot-memory | sub-agent, full | no |
| S6 | https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/ (published 2026-01-15, updated 2026-11-12) | sub-agent, full | no |
| S7 | https://letta.com/blog/memory-blocks ; https://docs.letta.com/configuration/memory ; https://docs.letta.com/concepts/memfs (the MemGPT architecture page now returns only the landing page) | sub-agent | no |
| S8 | https://docs.mem0.ai/core-concepts/how-it-works, `.../memory-operations/add`, `.../platform/features/dream`, https://mem0.ai/research, https://mem0.ai/blog/mem0-the-token-efficient-memory-algorithm | sub-agent; research page partly empty (animated counters) | partly |
| S9 | https://code.claude.com/docs/en/memory | sub-agent | **yes**: verbatim to 39,949 of 55,328 chars (auto-memory details are a model summary) |
| S10 | https://learn.chatgpt.com/docs/customization/memories (redirect from developers.openai.com/codex/memories) | sub-agent, full | no |
| S11 | Gemini CLI docs: `docs/cli/gemini-md.md`, `docs/tools/memory.md`, `docs/cli/tutorials/memory-management.md`, `docs/cli/auto-memory.md` (github.com/google-gemini/gemini-cli) | sub-agent, full | no |
| S12 | https://help.openai.com/en/articles/8590148-memory-faq ("Memory in ChatGPT") | sub-agent, full | no |
| S13 | https://platform.claude.com/docs/en/build-with-claude/context-editing | sub-agent | **yes**: verbatim to 39,918 of 102,146 chars |
| S14 | web search snippets only (not pages): MemTool 2507.21428, "Rethinking the Role of Tool Graph Memory in Multi-Turn Tool Use" 2610.21571, Copilot third-party write-ups, Letta forum | WebSearch | snippets |
| S15 | https://arxiv.org/html/2610.21571 (tool graph memory, v1 2026-10-15) | sub-agent | verbatim to ~80k of 101k chars; appendices C.2+ summary |
| S16 | https://arxiv.org/html/2610.27524 (MemDev-Bench, v1 2026-10-20) | sub-agent | verbatim 0-79.9k and 140k-end; appendices C-G summary |
| S17 | https://arxiv.org/html/2602.08316 (SWE-ContextBench, v3) | sub-agent | full verbatim |
| S18 | https://arxiv.org/html/2602.23367 (HumanMCP) | sub-agent | partial verbatim |
| S19 | HF API metadata and README files (UserToolBench, Momento, Fable-5 traces, MCP traces v2, SWE-chat and agentic-vibecoding-traces metadata only) | curl, myself | full README of 4; metadata of 6 |
| S20 | arXiv HTML of A-Mem 2502.12110, MemTool 2507.21428, PASTE 2603.18897, SWE-Bench-CL 2507.00014, DreamBench-SWE 2608.20664, VibeMemBench 2609.23570, ChainSWE 2607.02606, UserToolBench 2608.10042, Zep 2501.13956; LangMem concepts page | sub-agent | arXiv pages cut at about 40k chars, rest model summary [S]; Zep and LangMem read in full |

Searches run so far (generic text only): MemToolAgent; AutoTool; Momento; Copilot memory; Letta memory; personalized tool selection benchmarks; coding agent session log datasets; UserToolBench; tool graph memory; MCP usage logs.
Still to read first-hand in Phase A/C: Anthropic memory tool page (the lead's audit read it; not re-read here), A-MEM, LangMem, Zep, PASTE, SWE-Bench-CL, DreamBench-SWE, MemTool 2507.21428 (2610.21571, MemDev-Bench, SWE-ContextBench and HumanMCP were read in round 2).

## Audit of 2026-11-30 (independent sub-agent, pages re-read through a small-model fetch, so quotes are extracts) [A]
Matched the MAP: Copilot (90-day default, 7 to 180 for repo facts, reset only by upvote, citation check, re-store to refresh, downvote threshold), Mem0 (ADD-only, about 7,000 tokens per retrieval, Dream non-destructive, `expiration_date`), MemToolAgent Table 5 (307,822 vs 72,345 input tokens, 4.3x, Claude 3.7 Sonnet, 50 NESTFUL queries), PRefine (8,856 tokens per session, 26 memory tokens per instance), Momento (tools used; 161 tasks, 26 tools; LIMIT 3 as default), Claude Code (200 lines or 25 KB), Letta (root files every turn), Zep (63.8 vs 55.4; 1.6k vs 115k). Corrected in the MAP: five overstatements (dynamic n per benchmark; Momento "dominated"; Anthropic memory tool staleness and six commands; Mem0 9,400 is derived; `store_memory` only in Copilot CLI) and two source notes (Mem0 dates; Letta page content). **Not re-read** (so still only [A]): Gemini idle rule, Codex gating, A-Mem 1,200 vs 16,900 tokens, S15 to S18 and S20 figures (VibeMemBench, DreamBench-SWE and others). Momento gold-set counts per task were not on the page (our own count from the dataset is in D6A-01).

S21 to S24 (2026-11-30, for D6C-01): Anthropic components-of-agent-memory page; Redis long-term-memory-architectures page; Redis MCP-tool-overload page (all sub-agent, full, [P]/[A], not re-read by me); web-search snippets only for Mem0 paper figures, Letta sleep-time, Uber/Airbnb (none found). Details in D6C-01-MARKET-VS-OURS.md.
