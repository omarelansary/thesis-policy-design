# Workspace state (imported into every session; keep under 40 lines and under 6 KB)

Earlier versions: `ops/STATE-ARCHIVE.md`. Nothing here authorizes; read `ops/AUTHORIZATIONS.md`.

## A. Research work (V5; `v5-audit`)
- **V5 audit** (AUTH-020): conceptual package; start at `design/package-v5/00-README.md`. Working draft V5-R = DPR-0007, plus V5-R17 (provisional). Nothing is validated, approved or final. Benchmark register `17`.
- **Probes R1-R3, P1 to P5, P2b done**: see `ops/STATE-ARCHIVE.md` (HYP-0017, 0018, 0021 open).
- **End-to-end readiness** (AUTH-036 to AUTH-058, WD-090 to WD-109; branch `v5-groupb`; `design/package-v5/18-e2e-readiness.md`, proposals only): **Main study DONE 2026-11-17** (`inputs/main/MAIN-RESULTS.md`): designs 0.16 to 0.41 of K0; PS, and CA on MiniMax, against A1 not resolved; CA about half of A1 on GLM. **DeepSeek study DONE 2026-11-18** (`inputs/deepseek/DEEPSEEK-RESULTS.md`): PS, CA against A1 not resolved; K0 comparison depends on the cached-price ratio. **Group B (D2) closed complete-case 2026-11-24** (`inputs/groupb/GROUPB-RESULTS.md`): H no resolved advantage over A1; seeds below 1, not resolved; KS-120 above A1; 33 KS-120 tasks missing (GMICloud left OpenRouter; `CHECKPOINT-2026-11-21.md`). **D4 DONE** (`inputs/d4/D4-RESULTS.md`, `D4-PASS2-RESULTS.md`): two passes, PS/A1 1.36, CA/A1 0.78, unresolved. **D5 DONE** (`inputs/d5/D5-RESULTS.md`): PS/A1 1.17, CA/A1 1.21; vs K0 depends on the price. D6 (AUTH-068, AUTH-069, WD-125, WD-126): review `inputs/d6/D6-MEMORY-REVIEW-2026-11-29.md` (audited); **D6 owner, branch `v5-d6`**: rounds 1-3d done, merged into `v5-groupb` 2026-12-06 (AUTH-071, WD-130 to WD-133). Plan: `inputs/main/CANONICAL-PLAN.md`.
- **A0 DONE 2026-12-06** (AUTH-072, WD-132 to WD-134; audited twice): stand-in H on DeepSeek, 57 dev tasks x2, 1,628 requests; `inputs/a0/A0-RESULTS.md`: H/A1 bill 0.82 (0.69 to 1.01), 0.93 if the refused first attempt counts; accuracy +0.06, no loss shown; unresolved; exploratory, stand-in.
- **Roadmap** (INT-T-115 to 121, AUTH-071 am. 4-10, WD-137 to WD-152; observation closed; controlled designs `21-controlled-experiments-conditional-designs.md`; `v5-roadmap`): `20-research-roadmap.md` rev 3 + errata (sections 14, 15); general review cycle CLOSED by the human (reopen single questions on new evidence only). Accuracy preservation is an essential constraint (margin undecided). **Standing principles: `ops/RESEARCH-PRINCIPLES.md`.** Notes: `inputs/synthesis/`; supervisor discussion `inputs/supervisors/`; D6 mandate `inputs/d6/`; logging install `inputs/logging/`.
- **Stage 0, A done** (AUTH-073, 074; WD-145 to 150; `inputs/e0e1a/STAGE-A-RESULTS-...`): text-appended definitions keep the cache, tool-array changes lose it (gpt-oss all); A1 already is the text layout. **Stage C CLOSED 2026-12-13** (AUTH-075 to 077; WD-151 to 157; `inputs/stagec/STAGE-C-CLOSURE-2026-12-13.md`, audited): DeepSeek whole-bill ratios tail-driven; never-capped tasks at r = 0.08: TA/A1 1.20, 1.23 (cheaper at equal prices), A1-S 0.85, 0.74, H 0.97, 0.85 (not resolved), K0 1.7, 2.0. Next: owner decisions, `STAGE-C-ASSESSMENT-FOR-ADAPTIVE-POLICY-2026-12-13.md` sections 6, 7.
- **RQ programme** (AUTH-078 to 081, WD-158 to 162; `inputs/rq/`): FROZEN (`inputs/rq/freeze/`, G = 139); **phase B RUNNING** (`inputs/rq/live/`; events: DESIGN-DECISIONS, INT-T-141 to 157). 17 Dec 20:18Z matched: GLM 417 (done), gpt-oss 317, DeepSeek 198 of 417. Runs go through eduVPN since 18 Dec 08:41Z (INT-T-159; API campus-only from 11:00Z); `live/vpn-guard-20261218.sh` pauses them if the tunnel drops or the session nears expiry (human re-authorizes about every 15 h); end by 20 Dec; unfinished: prefix rule. Then analysis, audit, answer, stop.
- **The lead's to-do list:** `ops/OPEN-TASKS.md` (not an authorization).

## B. Standing decisions of the human (details: `requirements/REGISTER.md` section H)
- Minimise the average bill with accuracy nearly the same; no margin or budget; model-agnostic billing equation (DPR-0006).
- Headline average A, with B beside it. Estimation-only reporting (INT-T-022).
- Memory scope = memory and tool calls. A negative result is still a thesis.
- Process: research and drafted policy, then a proof-of-concept loop, then end-to-end. Earlier retrieval work stays outside.
- The university API (ScaDS) serves open-weight models only, and its proxy refuses `allowed_tools`.
- The human's `.workspace/` stays untracked and is never pushed.

## C. Operating rules
- Authorizations: `ops/AUTHORIZATIONS.md` holds AUTH-001..076 except AUTH-032 and AUTH-035 (side branches `v5-slides`, `v5-raw-records-backup`); AUTH-048 to AUTH-056 are reconstructed rows (WD-DS-107 to WD-DS-114).
- Run allow-listed commands alone (WD-042/043). The guard allows only `git push [-u] origin v5-audit` and the same for the Linux branch; the human pushes anything else.
- Agents: evidence-steward, design-proposer, design-challenger; protocol `ops/PROTOCOL.md`.
- Research outputs go on a branch cut from `v5-audit` and reach it by merge, only when the human says so (WD-061).

## D. Machines and branches (operations only; not research)
- **Branch `linux-from-v5-audit--portable-guard-and-short-state` carries only the Windows/Linux switch** (AUTH-021, AUTH-022: cross-platform guard and tests, verifier fix). **Rebased onto `v5-audit` (d25e36c) on 2026-11-27** (AUTH-066, WD-120). Not pushed. The human force-pushes it (origin's copy differs).
- **The switch is not yet tested on Windows.** Before merging the Linux branch into `v5-audit`, run on Windows: `python tools/verify_workspace.py`, `python ops/tests/guard_cases.py`, `python ops/tests/finding_citation_cases.py` (WD-059).
- **Linux notes:** `python` must exist (symlink to `python3`); 225 WARN lines are expected (origin extracts cannot be re-verified); AppWorld and run scripts live in `~/r3-work`; API keys in `~/r3-work/.env` (the human empties it when done).

## Next action for any session
Read this file, run `python tools/verify_workspace.py --quick` (on `v5-audit` expect the settings-file FAIL and 3 literature-summary FAILs; the Linux branch's verifier fix removes the last 3), check `ops/AUTHORIZATIONS.md`, and work only inside an AUTH.
