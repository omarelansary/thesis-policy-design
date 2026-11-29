# STATUS (keep at most 40 lines)

- Started: 2026-11-29. 10-day limit: 2026-12-09.
- Branch: `v5-d6` (worktree /home/omar/Documents/thesis-d6). No sub-branches yet (P-A is the first model pilot; see D6A-03).
- Done: Phase A first pass (MAP, SOURCES); Phase C first sources (D6A-01: UserToolBench, Momento not fits; SWE-chat gated: ASK A-1); Phase B (HYPOTHESES, committed before runs); Phase D offline (D6A-02: H1, H2, H3, H6 hold; H4 unresolved; H5 mixed); P-A protocol D6A-03 committed (ce58578) before the first request.
- Running: P-A smoke on DeepSeek (first 10 sessions, `inputs/pilot/local/d6a/seedpilot/ds`), to check the search rate before the full run. One session showed the model searched in every arm even when the needed tool was core.
- Next: if search rate is about 100% in every arm, amend the protocol (written before more requests) and rerun; then P-A on GLM (35 s interval); then analysis script `d6a_seedpilot_analyze.py`; more Phase C reading (HumanMCP, 2610.21571, MemDev-Bench, SWE-ContextBench, A-MEM); Phase H design.
- Budget used: web requests: ~12 searches + 4 page-reading sub-agents (no cap); university API requests: 10 (smoke) + running; per pilot cap 4,800 (limit 5,000); total 40,000; data downloaded: about 17 MB of 20 GB.
- Audits needed: AUDITS-NEEDED.md (items 1 to 3).
