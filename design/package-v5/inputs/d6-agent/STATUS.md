# STATUS (keep at most 40 lines)

- Started: 2026-11-29. 10-day limit: 2026-12-09. **Finished 2026-11-30 (stop condition a: one approach has a case and a designed bill run, nothing run).**
- Branch: `v5-d6` (worktree /home/omar/Documents/thesis-d6); no sub-branches (P-A, both models, ran on `v5-d6`).
- **Final report:** `design/package-v5/inputs/d6-agent/D6-FINAL-REPORT.md` (charter section 8). Start there.
- **Done:** Phases A to H. Map (`MAP-V5-VENDORS-PAPERS.md`, `SOURCES.md`), hypotheses with outcomes (`HYPOTHESES.md`), offline tests (D6A-01, -02, -04), P-A seed pilot protocol (D6A-03), DeepSeek results complete (D6A-05, 3,698 requests, two replicates for N and M), GLM-5.3 results **partial** (D6A-06: 142 of 284 sessions; the university API returned 403 from 04:04 UTC on 2026-11-30), bill-case design (D6B-01; nothing run, no money).
- **Audits (independent sub-agents, own code):** D6A-05; D6A-01/02/04; MAP and SOURCES; D6A-06 and D6B-01. Findings applied (LOG.md). Not re-read by anyone: Gemini idle rule, Codex gating, A-Mem token figures, some later-round paper figures (still [A]). The final report itself is for the lead to audit.
- **Update 2026-12-02:** P-B note pilot finished and written up (`D6C-03`; DeepSeek only, all cells in); final report section 7 added. No job is running. Audit of D6C-01 and D6C-03 not done.
- **Asks open:** A-2 (money and provider for the bill test; GMICloud no longer serves the models), A-3 (GLM-5.3 403 on the university API). A-1 (SWE-chat) declined.
- **Budget used:** university API about 10,150 of 40,000 requests (P-A about 5,100; P-B note pilot 5,046, DeepSeek) (DeepSeek 3,698, GLM 1,348, 75 set aside in the smoke run); web: about 13 searches and sub-agent page readings (no cap); public data about 18 MB of 20 GB; money $0.
- **If GLM access returns:** `design/package-v5/tools/d6a_loop.sh glm zai-org/GLM-5.3 35 --reps 1` resumes (no loop is running now); then analyse once more with `~/r3-work/venv/bin/python design/package-v5/tools/d6a_seedpilot_analyze.py design/package-v5/inputs/pilot/local/d6a/seedpilot/glm`, disclose it as a second analysis, and supersede D6A-06.
