# Evidence auditor's notes for pilot P (copied 2026-12-16)

**Record class: SUM (researcher-written summaries and working notes). Unverified until checked against EXT.** Nothing here is a finding (FND), a requirement or an authorization. Nothing in these files approves a design or a run.

## Provenance
- Written by the **evidence auditor session** (a separate Claude session working for the human), 2026-12-16, in that session's scratchpad `/tmp/claude-1000/s/917952554576/scratchpad/mp/`.
- Copied byte for byte into this folder on 2026-12-16 by the build session (lead) at the human's request, relayed in the evidence auditor's message `MESSAGE-FOR-BUILD-SESSION-EVIDENCE-2026-12-16.md` (not copied; it is the instruction, not evidence). Every copy was compared with its source (`cmp`) after copying. `SHA256SUMS` lists every copied file (all of them except this README and the sums file itself; the `m3b/README.md` is a copied file).
- No file was edited. Paths written inside the notes point into the auditor's scratchpad (and `REPO` = `/home/omar/Documents/thesis-policy-design`); they do not exist in this repository.
- Existing byte copies in `../ref/` (m1-inventory.md, m3-design.md, m3b-feasibility-corrected.md, sim_b.py) stay as they are; the same three notes appear here again as part of the full set.

## Status lines
- `DECISION-BRIEF-2026-12-16.md` **v2 was checked by an independent auditor** (`DECISION-BRIEF-AUDIT.md`); the **12 corrections were applied**.
- `P0-PROTOCOL-DRAFT-2026-12-16.md` is **SUPERSEDED**: the human chose OpenRouter instead of the university route, and the cache probe (`probe/PROBE-RESULTS.md`) already answered the cache question on that route. The file is kept unedited as a record only.
- **Probe results** (`probe/`): one OpenRouter provider (Inferact vLLM), synthetic one-token requests, about $0.018 in total; **NOT the university route** and not DeepSeek's own API.
- **Recurrence results** (`recur/RECURRENCE-RESULTS.md`): **gold calls only**; the gold answers were read, so **VehicleMemBench and MCP-Persona are not clean confirmatory sets**.

## Contents (78 files, about 2.4 MB)
| Path | What it is |
|---|---|
| `00-CHARTER-2026-12-16.md` | the evidence auditor's charter and rules |
| `DECISION-BRIEF-2026-12-16.md`, `DECISION-BRIEF-AUDIT.md` | the decision brief for the human (v2) and its independent audit |
| `AUDIT-CP2-AND-BENCHMARK-2026-12-17.md` | the evidence auditor's own checkpoint-2 audit of commit 67e2c97 (87 of 87 tests re-run independently) and its benchmark reconsideration; copied 2026-12-17, relayed in `MESSAGE-FOR-BUILD-SESSION-RULES-2026-12-17.md` (not copied; its content is intake INT-T-156 and WD-167) |
| `AUDIT-CP3-2026-12-17.md` | the evidence auditor's checkpoint-3 audit of commit c496f13 (131 of 131 tests, no blocking defect; re-priced estimate; two should-fix items); copied byte for byte 2026-12-17 (cmp-verified), relayed in `MESSAGE-FOR-BUILD-SESSION-FINAL-BUILD-2026-12-17.md` (not copied; its sections 1 and 2 are INT-T-157) |
| `AUDIT-CP4-2026-12-17.md` | the evidence auditor's checkpoint-4 audit of ef692b8 and 7bbc522 (186 of 186 tests, no blocking defect; findings F1 to F4); copied byte for byte 2026-12-17 (cmp-verified), relayed in `MESSAGE-FOR-BUILD-SESSION-CP4-FIXES-2026-12-17.md` (not copied; its section 1 is INT-T-159) |
| `AUDIT-CP5-2026-12-17.md` | the evidence auditor's re-check of f661bf4 (199 of 199 tests, pass) and its provider check of 17 Dec ($0.0012, Inferact vLLM list unchanged, bill equals the list price); copied byte for byte 2026-12-17 (cmp-verified), relayed in `MESSAGE-FOR-BUILD-SESSION-SMOKE-GO-2026-12-17.md` (not copied; its sections 2 and 3 are INT-T-160) |
| `AUDIT-SMOKE-2026-12-17.md` | the evidence auditor's audit of the first smoke (aa808d6): PASS, recomputed from the ledger and traces; findings S1 to S5; copied byte for byte 2026-12-17 (cmp-verified), relayed in the message that is INT-T-161 |
| `AUDIT-SMOKE2-2026-12-18.md` | the evidence auditor's audit of smoke 2 (dff3adc): PASS for safety, money and records, findings T1 to T6 and S5; copied byte for byte 2026-12-18 (cmp-verified), relayed in the message that is INT-T-162 |
| `BUILD-PLAN-P-2026-12-16.md` | the build plan for pilot P (same text as intake INT-T-152) |
| `P0-PROTOCOL-DRAFT-2026-12-16.md` | superseded P0 protocol draft |
| `m1-inventory.md`, `m2-recurrence.md`, `m3-design.md`, `m3b-feasibility-corrected.md`, `m4-power-population.md`, `m5-challenge.md`, `m6-synthesis-and-authority-draft.md` | the numbered working notes |
| `lit/` | literature notes L1 to L5, evidence summary, benchmark comparison, first audit |
| `probe/` | OpenRouter cache probe: results, scripts, `probe-run*.jsonl` and `.log` |
| `recur/` | `RECURRENCE-RESULTS.md` and `code/` (the two recurrence scripts) |
| `m1/`, `m3/`, `m4/` | outputs and scripts the notes cite: m1 store listing and model-size output; m3 simulator, report scripts and feasibility JSON; m4 power and population scripts. There is no `m2/` folder in the source. |
| `m3b/`, `m5b/` | corrected simulator and tables (including `results_all.json`, 1.7 MB); brute-force and power checks |

## Not copied (on purpose)
- `recur/vmb/` and `recur/mp/`: downloaded public gold files (VehicleMemBench `qa_*.json`, MCP-Persona `en_release_data.json`); `RECURRENCE-RESULTS.md` names their source.
- `m3/__pycache__/` (compiled files), any `.env`, key or secret file (none found; the copied files were also searched for key patterns).
- The message file itself.
