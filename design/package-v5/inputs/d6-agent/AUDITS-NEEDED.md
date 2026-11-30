# AUDITS NEEDED

1. `MAP-V5-VENDORS-PAPERS.md` + `SOURCES.md` (2026-11-29): all [P] claims come from sub-agent page readings; an auditor should re-read at least Copilot docs (expiry rules), Mem0 blog (ADD-only), MemToolAgent Table 5 (tokens), PRefine Table 15 (write tokens), Momento (gold counts), and the "not found" claims for tool-call recording.
2. `D6A-01-SOURCE-LIMITS.md` + `tools/d6a_source_limits.py` (2026-11-29): recompute recurrence on UserToolBench and Momento with own code; check the claim that Momento sessions hold no tool calls and that UserToolBench rows' toolsets are scenario-shared.
3. `D6A-02-OFFLINE-STORE-RESULTS.md` + `tools/d6a_atr_store.py` + outputs (2026-11-29): recompute coverage and h with own code; check the core exclusion, the prequential pool position, the dyn rule, the "two runs disclosed" statement and the claim that identical-text removal leaves the templated result.
4. `D6A-04-APPWORLD-STORE.md` + `tools/d6a_appworld_store.py` (2026-11-29): recompute with own code (train+dev only); check the stratum definition, the chance catalogue (64) and that no test-split file is read.

**2026-11-30:** items 1 to 4 were audited by independent sub-agents (see LOG.md; findings applied). Still to audit once written: D6A-06 (GLM P-A results), D6B-01 final, D6-FINAL-REPORT.md (the lead audits the report). Not re-read by anyone: Gemini idle rule, Codex gating, A-Mem token figures, S15 to S18 and S20 figures.
