# Workspace state (imported into every session; keep under 40 lines and under 6 KB)

Earlier versions: `ops/STATE-ARCHIVE.md`. Nothing here is an authorization; read `ops/AUTHORIZATIONS.md`.

## A. Research work (V5; `v5-audit`)
- **V5 audit** (AUTH-020): conceptual package; start at `design/package-v5/00-README.md`. Working draft V5-R = DPR-0007, plus V5-R17 (provisional). Nothing is validated, approved or final. Benchmark register `17`.
- **Probes R1-R3, GLM-5.3 on ScaDS** (AUTH-024 to AUTH-027): done, merged, pushed (77357c1).
- **P5 done** (AUTH-028; WD-073, WD-079): break-even between 10 and 30 tools; D-01 kept, D-01h added for vendor-hosted search.
- **P3 closed** (AUTH-029; WD-074 to WD-076): models search uninstructed; V5-R17 adds a stop for a missing tool, provisional.
- **P2 done** (AUTH-030, AUTH-031): OpenAI, $12.69; server-enforced offering at a fixed prefix kept the cache; no accuracy difference detected, small effects not excluded. P2b ($5.78, OpenRouter GMICloud; ScaDS could not finish it): GLM-5.3 followed the instruction-only subset fully; HYP-0018 kept open (WD-077 to WD-080, WD-084).
- **P1 and P4 done by the lead while the human was away** (AUTH-033, WD-086): P1 ($11.39): role memory saves about one search per session; no bill effect shown; per-user memory loses on gold. P4 ($5.39, short tasks): clearing old tool results cost x2.06 (x2.66 where it fired); accuracy difference not detected. HYP-0017 and HYP-0021 stay `proposed`.
- **End-to-end readiness** (AUTH-036 to AUTH-058, WD-090 to WD-109; branch `v5-groupb`; `design/package-v5/18-e2e-readiness.md`, proposals only): **Main study DONE 2026-11-17** (`inputs/main/MAIN-RESULTS.md`): designs 0.16 to 0.41 of K0; PS, and CA on MiniMax, against A1 not resolved; CA about half of A1 on GLM. **DeepSeek study DONE 2026-11-18** (`inputs/deepseek/DEEPSEEK-RESULTS.md`): PS, CA against A1 not resolved; K0 comparison depends on the cached-price ratio. **Group B (D2) closed complete-case 2026-11-24** (`inputs/groupb/GROUPB-RESULTS.md`): H no resolved advantage over A1; seeds below 1, not resolved; KS-120 above A1; 33 KS-120 tasks missing (GMICloud left OpenRouter; `CHECKPOINT-2026-11-21.md`). **D4 DONE** (`inputs/d4/D4-RESULTS.md`, `D4-PASS2-RESULTS.md`): two passes, PS/A1 1.36, CA/A1 0.78, unresolved. **D5 DONE** (`inputs/d5/D5-RESULTS.md`): PS/A1 1.17, CA/A1 1.21; vs K0 depends on the price. D6 (AUTH-068, AUTH-069, WD-125, WD-126): review `inputs/d6/D6-MEMORY-REVIEW-2026-11-29.md` (audited); **D6 owner, branch `v5-d6`**: rounds 1-3d done, merged into `v5-groupb` 2026-12-06 (AUTH-071, WD-130 to WD-133). Plan: `inputs/main/CANONICAL-PLAN.md`.
- **AUTH-067 done, audited, pushed in `v5-audit` (da9856b):** K0 on GLM, D6 pilot, D5 pass 2 (`inputs/d4`, `d6`, `d5`: `*-RESULTS.md`).
- **Answers of 2026-11-07** (INT-T-023, INT-T-024): `17` section 9 postponed; research question entered as pointers (`requirements/THESIS_QUESTION.md`; that file and the answers file are on `v5-audit`); Executor closed for now (WD-069). Still open: the workbook (no `openpyxl` on Linux); Q-U15, Q-U25, Q-U27; the supervisor's verdict on V5 (Q-J31, Q-J32; Q-J33 only for an Executor baseline).
- **A0 DONE 2026-12-06** (AUTH-072, WD-132 to WD-134; audited twice): staged stand-in H on DeepSeek, 57 dev tasks x2; 1,628 of 2,400 requests; `inputs/a0/A0-RESULTS.md`: H/A1 bill 0.82 (0.69 to 1.01), 0.93 if the refused first attempt counts; accuracy +0.06, no loss shown; unresolved; exploratory, stand-in; options: `19-…designs.md`.
- **The lead's to-do list:** `ops/OPEN-TASKS.md` (not an authorization).

## B. Standing decisions of the human (details: `requirements/REGISTER.md` section H)
- Minimise the bill on average over turns and sessions, with accuracy nearly the same; no margin or budget; model-agnostic billing equation (DPR-0006).
- Headline average A, with B beside it. Estimation-only reporting (INT-T-022).
- Memory scope = memory and tool calls. A negative result is still a thesis.
- Process: research and drafted policy, then a proof-of-concept loop, then end-to-end. Earlier retrieval work stays outside.
- The university API (ScaDS) serves open-weight models only, and its proxy refuses `allowed_tools`.
- The human's `.workspace/` stays untracked and is never pushed.

## C. Operating rules
- Authorizations: `ops/AUTHORIZATIONS.md` holds AUTH-001 to AUTH-072 except AUTH-032 and AUTH-035 (side branches `v5-slides`, `v5-raw-records-backup`); AUTH-048 to AUTH-056 are reconstructed rows (WD-DS-107 to WD-DS-114).
- Run allow-listed commands alone, never chained (WD-042, WD-043). The guard allows only `git push [-u] origin v5-audit` and the same for the Linux branch; the human pushes anything else.
- Agents: evidence-steward, design-proposer, design-challenger; protocol `ops/PROTOCOL.md`.
- Research outputs go on a branch cut from `v5-audit` and reach it by merge, only when the human says so (WD-061).

## D. Machines and branches (operations only; not research)
- **Branch `linux-from-v5-audit--portable-guard-and-short-state` carries only the Windows/Linux switch** (AUTH-021, AUTH-022: cross-platform guard and tests, verifier fix). **Rebased onto `v5-audit` (d25e36c) on 2026-11-27** (AUTH-066, WD-120). Not pushed. The human force-pushes it (origin's copy differs).
- **The switch is not yet tested on Windows.** Before merging the Linux branch into `v5-audit`, run on Windows: `python tools/verify_workspace.py`, `python ops/tests/guard_cases.py`, `python ops/tests/finding_citation_cases.py` (WD-059).
- **Linux notes:** `python` must exist (symlink to `python3`); 224 WARN lines are expected: origin extracts cannot be re-verified there; AppWorld and the run scripts live in `~/r3-work` (outside the repository); the API keys are in `~/r3-work/.env`, which the human empties when done.
- **Open for the human:** whether Bash `git commit` should ask first again.

## Next action for any session
Read this file, run `python tools/verify_workspace.py --quick` (on `v5-audit` expect the settings-file FAIL and 3 literature-summary FAILs; the Linux branch's verifier fix removes the last 3), check `ops/AUTHORIZATIONS.md`, and work only inside an AUTH.
