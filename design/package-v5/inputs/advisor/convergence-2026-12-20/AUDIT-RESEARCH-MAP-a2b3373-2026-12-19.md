# Audit of ops/RESEARCH-MAP.md, commit a2b3373 (branch v5-roadmap) - evidence auditor, 2026-12-19
Read-only. Map as of a2b3373 read via `git show`; test run on HEAD (ddbcad4), whose map differs by 3 lines (the WS7 node, closed). Phase B outcome files were NOT read (standing rule), so Phase B detail numbers beyond ops/STATE.md are unverified.

## Assessment (formed before reading the lead's)
Verdict: USEFUL AND MOSTLY ACCURATE; four corrections needed, none fatal. The structure, the "Where we stand" block and the owner/fold design are good.
Test: `python3 -I ops/tests/map_cases.py` -> ALL OK: 58 nodes, 0 fail, 0 warn. It checks structure and that pointed-to paths exist; it does not check that a node's words match its record.

## Completeness
- Present: all W-ids except W-02, W-14, W-16, W-26, W-32. W-02 (inside W-18), W-16 (a done step), W-26 (= the G0b questions in E), W-32 (superseded) are covered in substance. W-14 (Executor investigation, closed by the human) has no node.
- Absent: the older hypotheses HYP-0001 to 0014 (roadmap 4.5: 14 falsifiers), HYP-0019, HYP-0021 (STATE lists 0021 open); ER9. 
- Memory pilot: nodes complete; the key-credit decision (an open human action) is not listed in E.

## Scientific accuracy
1. WRONG FLAG (important): node M-1, node G-last and the request text say the M1-M5 notes, the M6 synthesis, the decision brief and the literature folder exist only in the auditor's scratchpad. They are tracked in the memory branch since commit 45b078a (AUTH-083): m1..m6, DECISION-BRIEF, lit/; checked byte-identical (8 of 8 files; lit 9 vs 10 files, the scratchpad has one more). Fix: point to `mem:design/package-v5/inputs/mp/evidence/m1-inventory.md` etc. and delete the "can be lost" line. Still uncommitted in the memory worktree (git ??): NOVELTY-CHECK, PUBLISHING-PLAN, AUDIT-859ed81, AUDIT-94171e3, PRICE-CHECK, SUPERVISOR-OUTPUT-INSTRUCTIONS, price-check/ - the map cites four of them as `mem:` pointers and marks only the novelty one as uncommitted.
2. "Where we stand" item 1 drops a qualifier carried by ops/STATE.md: DeepSeek pol/a1 "0.92 resolved (not under E7)". The map says "resolved cheaper". Also it describes the test as "exposing a model-predicted tool subset" while STATE's pol/a1 is policy v0 = exposure plus, on DeepSeek only, the runaway guard. Headline numbers 0.919 / 0.904 / 0.709 agree with STATE's rounded 0.92 / 0.90 / 0.71.
3. Memory node numbers match my notes: 0.25 vs 0.27; 13.8 / 21.5 / 29.0; -3% to +2%. Not found in my notes: "-6.6% to +3.3% under the measured-credit assumption" (check at its source).
4. Memory full-run node carries volatile counts ("62 chunks, about a tenth"). Read-only status now: 392 of 3,107 task-runs valid (12.6%), ledger $5.85 (16.7% of the $35 cap), primary-b8 245 of 480, 0 holds of 8. Stale within hours; prefer a pointer to `mp_driver.py status`.
5. D5 "capped tasks carry 51% of A1's bill": matches D5-RESULTS.md:36, which labels it post hoc, aggregate, not pre-registered; the map omits the label.
6. Verified true: AUTH-082 differs between the two branches (collision); AUTH-089 and AUTH-090 rows uncommitted in the memory worktree; 11 ahead / 36 behind now (34 at a2b3373); 267 accounts and 4.1 to 7.1 (roadmap row F1); W-10 numbers; Stage C numbers; thesis-question source.

## Usability
- 145 lines, 23 KB, 58 nodes; 11 lines over 400 characters, longest 725. Folds work only in rendered Markdown; raw text is hard to read. Suggest a 300-character line limit and pointers instead of numbers.
- The S: vocabulary is declared as four words but many nodes use "n/a", "interim", "see M", "no scientific result by design"; the test does not check it.
- N: is misused on worktree and decision lines (core with S: n/a).
- Best part: "Where we stand" (5 items), and E (waiting on the human).

## Synchronization
- Works: HEAD ddbcad4 changed the WS7 node in the same commit as its record (rule 1 in practice).
- Gap A: the check cannot see drift of words against records (finding 2 would pass).
- Gap B: `mem:` paths are checked against files on disk, so uncommitted files pass (finding 1).
- Gap C: `--pull memory v5-memory-phase --dry` FAILS today: the memory branch has no ops/RESEARCH-MAP.md and is 36 commits behind. Until the memory session adds the file, the memory block is lead-written, which rule 2 forbids except as a stated bootstrap (the block says so). The pull code writes nothing under --dry (read: ops/tests/map_cases.py:132-135).
- Gap D: id collisions (AUTH-082, INT-T-161 to 165) are listed in E but nothing enforces renumbering at merge.

## Fixes, smallest first
1. Correct M-1 and G-last (finding 1); add the tracked paths.
2. Restore "(not under E7)" and "policy v0 incl. guard on DeepSeek" in "Where we stand" 1.
3. Replace live counts in RUNNING nodes by a pointer.
4. Make the check WARN on `mem:` paths that are untracked.
5. Add W-14, one line for HYP-0001 to 0014 (pointer to roadmap 4.5), HYP-0019 and 0021, ER9.
6. Bootstrap the memory session: copy the map file to its branch and commit only its block.
