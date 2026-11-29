# AUDITS NEEDED

1. `MAP-V5-VENDORS-PAPERS.md` + `SOURCES.md` (2026-11-29): all [P] claims come from sub-agent page readings; an auditor should re-read at least Copilot docs (expiry rules), Mem0 blog (ADD-only), MemToolAgent Table 5 (tokens), PRefine Table 15 (write tokens), Momento (gold counts), and the "not found" claims for tool-call recording.
2. `D6A-01-SOURCE-LIMITS.md` + `tools/d6a_source_limits.py` (2026-11-29): recompute recurrence on UserToolBench and Momento with own code; check the claim that Momento sessions hold no tool calls and that UserToolBench rows' toolsets are scenario-shared.
