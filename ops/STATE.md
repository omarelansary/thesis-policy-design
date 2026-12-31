# Workspace state (imported into every session; keep under 40 lines and under 6 KB)

Earlier: `ops/STATE-ARCHIVE.md`. Nothing here authorizes; read `ops/AUTHORIZATIONS.md`.

## A. Research work (V5; `v5-audit`)
- **Where the thesis stands: `ops/RESEARCH-MAP.md`, its first screen (open any line for the detail).** Aim, objectives F1 to F4, candidate contributions C1 to C5 with evidence grades, what waits on you; folded below: what remains necessary, the three-minute story. It is the only place that states the standing; do not restate it here. Each objective and claim unfolds to its investigations (`python3 -I ops/tests/map_cases.py --view F3`), each with a `Why:` and a pointer to the record that holds the evidence.
- **Work history, results, AUTH and WD ids:** the register below the dashboard; `ops/STATE-ARCHIVE.md` (the earlier narrative, verbatim); `ops/DESIGN-DECISIONS.md`. Start of the V5 package: `design/package-v5/00-README.md`. **All policy versions (v0 to v5): `design/package-v5/inputs/rq/POLICY-VERSIONS-2026-12-24.md`; all problems: `design/package-v5/inputs/rq/PROBLEMS.md`.** Frozen held-out answer: `design/package-v5/inputs/rq/results/HELDOUT-RESULTS-2026-12-18.md`; deep analysis `HELDOUT-ANALYSIS-2026-12-19.md`; candidate contributions `design/package-v5/23-candidate-contributions-draft.md`. Standing principles: `ops/RESEARCH-PRINCIPLES.md` (rules 1 to 13; **rule 13 before any comparison of runs**). Papers with quotations and what is ours: `design/package-v5/inputs/rq/literature/LIBRARY.md`. **All repairs of the policy, old and new, with their state: `design/package-v5/inputs/rq/REPAIRS.md`.**
- **Nothing is validated, approved or final.** Branches: research `v5-roadmap` (this tree), memory pilot `v5-memory-phase` (separate worktree and owner), mirrored to `v5-audit`.

## B. Standing decisions of the human (details: `requirements/REGISTER.md` section H)
- Minimise the average bill with accuracy nearly the same; no margin or budget; model-agnostic billing equation (DPR-0006).
- Headline average A, with B beside it. Estimation-only reporting (INT-T-022).
- Memory scope = memory and tool calls. A negative result is still a thesis.
- Process: research and drafted policy, then a proof-of-concept loop, then end-to-end. Earlier retrieval work stays outside.
- The university API (ScaDS) serves open-weight models only, and its proxy refuses `allowed_tools`.
- The human's `.workspace/` stays untracked and is never pushed.

## C. Operating rules
- Authorizations: `ops/AUTHORIZATIONS.md` holds AUTH-001..131 except AUTH-032 and AUTH-035 (side branches `v5-slides`, `v5-raw-records-backup`); AUTH-083 to 090 are rows of the memory branch, AUTH-092 is used by the memory session (not in its committed file); AUTH-048 to AUTH-056 are reconstructed rows (WD-DS-107 to WD-DS-114).
- Run allow-listed commands alone (WD-042/043). The guard allows only `git push [-u] origin v5-audit` and the same for the Linux branch; the human pushes anything else.
- Agents: evidence-steward, design-proposer, design-challenger; protocol `ops/PROTOCOL.md`.
- Research outputs go on a branch cut from `v5-audit` and reach it by merge, only when the human says so (WD-061).

## D. Machines and branches (operations only; not research)
- **Branch `linux-from-v5-audit--portable-guard-and-short-state` carries only the Windows/Linux switch** (AUTH-021, AUTH-022: cross-platform guard and tests, verifier fix). **Rebased onto `v5-audit` (d25e36c) on 2026-11-27**. The human force-pushes it (origin's copy differs).
- **The switch is not yet tested on Windows.** Before merging the Linux branch into `v5-audit`, run on Windows: `python tools/verify_workspace.py`, `python ops/tests/guard_cases.py`, `python ops/tests/finding_citation_cases.py` (WD-059).
- **Linux notes:** `python` must exist (symlink to `python3`); 225 WARN lines are expected (origin extracts cannot be re-verified); AppWorld and run scripts live in `~/r3-work`; API keys in `~/r3-work/.env` (the human empties it when done).

## Next action for any session
**The final test (WS21) is finished (2026-12-28): `design/package-v5/inputs/rq/ws21/RESULTS-2026-12-28.md`. Those 276 tasks are used up; so are the 168 of the second test (six agents, 3,024 runs, 29 December): `design/package-v5/inputs/rq/ws25/RESULTS-2026-12-29.md`, WD-257. **Open: the human chooses the main policy.** Strong search, 504 runs, is done: the saving is not owed to a weak search (`ws27/RESULTS-TEST-2026-12-29.md`, WD-259). The real Executor on the 168 tasks: v5 + programs is cheaper on all three models, v5 alone on gpt-oss only (`ws28/RESULTS-TEST-2026-12-30.md`, WD-264). Version 6 + step rule passed on 108 more practice tasks, ODFuse did not; the human decides (`ws33/`, WD-272). Early choice stays always on (`ws32/`, WD-271). MiniMax on hold. Code writing in the policy, 360 practice runs: neither version passes the fixed rule (`ws24/RESULTS-2026-12-28.md`, WD-249).** Answers for the paper: `ws21/ANSWERS-FOR-PAPER-2026-12-28.md`. The thesis's policy is version 5 (WD-244). What is new against 66 papers, the consultant's included: `design/package-v5/inputs/rq/literature/POSITIONING-2026-12-28.md` (WD-245, WD-247). **The full policy is the headline (WD-246); v5 + programs is the best on test tasks, v6 on practice tasks** (prices: `ws30/`). **Our names against the readers' names: `design/package-v5/NAMES.md`;** slides up to WD-269 (plan: top of `design/package-v5/20-research-roadmap.md`). Next: supervisors, then chapters. Plain names for readers; we tested about 470 tools.**
Read this file and the first screen of `ops/RESEARCH-MAP.md`, run `python tools/verify_workspace.py --quick` (it now runs the map check too; expect 5 known FAILs, none about results: `ops/RESEARCH-MAP.md` G), check `ops/AUTHORIZATIONS.md`, and work only inside an AUTH. With any result or status change: update your node (its `Obj:`, `Clm:`, `Why:` must stay true), and the objective or claim row it feeds if the conclusion moved; run `python3 -I ops/tests/map_cases.py` and act on its warnings (rule 10); if it warns the memory block is stale, run it with `--pull memory v5-memory-phase`.
