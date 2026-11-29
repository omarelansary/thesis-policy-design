# LOG (dated decisions and loops)

## 2026-11-29
- Read start prompt, CLAUDE.md, STATE.md, AUTH-067/068/069, the charter. Ran `verify_workspace.py --quick`: 4 FAIL as STATE.md predicts (settings file + 3 literature summaries). Created this folder.
- Phase A, first pass. Decision: read primary pages through web-fetch sub-agents (four in parallel: MemToolAgent+AutoTool; Momento+MPT; Copilot+Letta+Mem0; Claude Code/Codex/Gemini/ChatGPT/context editing). Their reports are [A] until audited; I did not re-read the pages. Result: `SOURCES.md`, `MAP-V5-VENDORS-PAPERS.md` (draft 1).
- Findings that change my plan: (1) no vendor page records tool calls as memory, so V5's tool record is our own; (2) vendor token figures are for fact retrieval (Mem0 ~6.8k per call; MemToolAgent 4.3x input), so a seed must be a short name list; (3) MPT scores arguments of one fixed call, not tool choice, and has very high built-in recurrence: not a fit; (4) Momento: gold tool sets and user/session counts not found on the page; HF dataset to be checked in Phase C; (5) Copilot: expiry reset by upvote, not retrieval (V5-R14 already says this); (6) Mem0 went ADD-only in 2026 (V5-R13 consistent).
- Noted new leads: 2610.21571 (tool graph memory), 2507.21428 (MemTool). Next: Phase B draft hypotheses (offline-first), and Phase C source search in parallel.
