# D6: the second benchmark search, aimed at what the first one missed (2026-11-27; AUTH-067, INT-T-096)

**Status:** one agent (24 of 25 allowed web requests, nothing downloaded or installed, no key, generic queries; model output), told first what the register and the first search (`D6-BENCHMARK-SEARCH-2026-11-26.md`) already covered. **Checked by the lead:** only PrefTool (see below); everything else is the agent's reading of abstracts, repository pages and search snippets and is **unverified**. Labels: **[A]** the agent's report, **[F]** read by the lead, **[I]** inference.

## Result [A]
**Nothing was found that the first search missed and that has real users, ordered sessions and a large tool catalogue together.** The register's conclusion (L214, L293) stands. The new items fall in two groups: a tool catalogue without per-user ordered sessions, or personal histories with a small toolbox.
| Candidate | What it has | What it lacks | Fit for D6 |
|---|---|---|---|
| **MCP-Persona** (2606.02470; GitHub `wwh0411/MCP-Persona`) | about 139 simulated tools over 18 MCP servers, persona-grounded tasks, open on GitHub (MIT badge) | ordered sessions per persona (not stated); synthetic; 173 tasks | medium-low (a possible larger catalogue; history would have to be constructed) |
| **ASTRA-bench** (2603.01357, Apple) | 5 synthetic protagonists with histories of 384 to 592 scenarios each | only 27 generic tools; chronology not stated; code and data licence not stated | low |
| **JARVIS-Bench** (NeurIPS 2026) | real participants, 28 to 44 days of self-tracking logs | no tool calls; release unconfirmed | low |
| **MEMDRIFT** (2605.24941) | audit of 6,062 real MCP tools on 288 servers | no user or session structure | low (a possible source of tool definitions) |
| **Exgentic agent-llm-traces**, **DeepNLP function-calling set**, **hf-mcp-server test logs** | session ids and some timestamps | no user id (traces of benchmark runs or unlabelled queries); tiny | low |
| **CRM-Agent-Bench**, **CRMArena-Pro**, **MEMTRACK**, **ToolAtlas** | CRM or software-development agent tasks; tool-side memory (ToolAtlas) | no cross-session user history | low |
| **PrefTool** (repository `Swlker7/PrefTool`) | **[F, lead]** code for an anonymous submission; its dataset is **PEToolBench** (HF `travisxu/PEToolBench`) | counts, history and time order not stated on the page; code needs `pip install` and training | **PEToolBench was already triaged out by the register (L160)**: nothing new |
Seen but not opened [A]: HorizonBench, LifeSim-Eval, Memora, pi-Bench, ClawGym-Trajectory, OpenClawBench, TOUCAN, MCP-Flow, LiveMCPBench, MCP-Bench (250 tools), MCP-Atlas, MCPMark: large catalogues or many trajectories but no user dimension on the pages seen; private MCP telemetry (Cloudflare, Glean, Grafana) is not public.
**By gap [A]:** (1) MCP benchmarks have no user dimension (MCP-Persona is the only persona-flavoured one); (2) enterprise and CRM pages show no cross-session user history; (3) 2026 personal-assistant benchmarks: ASTRA-bench (27 tools) and JARVIS-Bench (no tools); (4) no public real-usage log with user ids, timestamps and tool names outside coding agents; (5) **no benchmark measures tool recurrence or "tool memory" across sessions**.

## What this means [I]
The search space is exhausted at the level the web search reaches: **ATRBench remains the only released source with persistent personas, ordered sessions and gold tool calls**, and it is synthetic; the real-user options (SWE-chat, AgentLogs) have small generic tool sets. The first pilot therefore runs on ATRBench (`D6-ATR-PILOT-PROTOCOL.md`); a real-user pilot would need the human to accept SWE-chat's terms on Hugging Face.
**Limits:** summarising fetch tool and snippets only; many 2026 identifiers appear only in search results; licences of the new candidates' code and data are not verified except where stated.
