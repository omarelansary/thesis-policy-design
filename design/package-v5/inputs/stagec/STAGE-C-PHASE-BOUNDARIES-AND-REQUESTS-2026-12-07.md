# Stage C: proposed execution boundaries and aggregate requests (lead, 2026-12-07; for the human's approval; nothing here is authorised)

**What this is.** The next executable phase after Stage A, in the form of Stage A's boundaries (INT-T-124), for the human to approve, narrow or widen. The scientific design is `design/package-v5/22-stage-c-translation-and-behaviour.md` (read its sections 2 to 4 first if at all). **No request has been sent; none is authorised by this file.** Preparation continues under AUTH-075 (offline only).

## 1. What the phase is, in four lines
AppWorld dev tasks (the 57 used in all earlier studies) run through the university route on **DeepSeek-V4.1-Flash** and **gpt-oss-120b**, never pooled, with the arms A1 (definitions delivered as text; the baseline), **TA** (definitions appended to the tools array; the native-layout comparator), A1-S, A1-SP, X0 (the behavioural factorial), K0 (reference, one pass) and H (the earlier staged hybrid), interleaved by chunk. It answers: does Stage A's cache mechanism translate into a task-level bill difference, does the layout change accuracy, and what does a search tool add behaviourally. Exploratory: no accuracy margin, dev tasks already seen by arm designers.

## 2. Requests: the arithmetic (attempts counted including failures; no retries by the harness beyond AppWorld's own two, which are counted)
Measured per-task-pass requests from stored runs: A1 12.6 to 14.5 (DeepSeek), K0 8.5, H 11.4 successful requests; the others are estimates (TA 13.5; A1-S and A1-SP 11; X0 9.5). gpt-oss is unmeasured (reasoning model; same estimates used, with a larger reserve).
| Block | Task-passes | Requests per model (estimate) |
|---|---|---|
| C0 live calibration: 6 tasks (2 scenarios), 7 arms, one pass | 42 | about 460 |
| C1 core: A1, TA (2 passes x 57 each) | 228 | 1,539 + 1,539 |
| C1 core: A1-S, X0 (2 passes) | 228 | 1,254 + 1,083 |
| C1 core: K0 (1 pass) | 57 | 485 |
| C1 second tier: A1-SP (2 passes) | 114 | 1,254 |
| C1 second tier: H (2 passes) | 114 | 1,300 |
| **Base total per model** | | **about 8,900** |
| Reserve: reruns of interrupted tasks (about 10%), harness refusals, a model-specific surprise | | 1,800 (DeepSeek), 2,300 (gpt-oss) |
| **Proposed ceiling per model** | | **10,700 (DeepSeek-V4.1-Flash) and 11,200 (gpt-oss-120b)** |
**Aggregate: 21,900 attempts through 2026-12-11.** The ceiling is not a target: C0 may show that a model is unusable (then its allocation is released) or that requests per task differ from the estimates (the lead reports the revised projection at the gate and does not exceed the ceiling without the human). If the ceilings prove insufficient for a scientifically necessary part, the remaining evidence requirement is reported separately. Time [I]: about 8 hours of request time per model at three processes each (about 12 on gpt-oss under its 20 requests/min limit); start by 2026-12-08 to fit the window with margin.

## 3. Proposed boundaries (as for Stage A, unless stated)
1. **What:** the plans of section 1 on `https://llm.scads.ai/v1` only, the two models, AppWorld dev tasks (local task text stays local); the lead owns execution, calibration, scheduling, rotation, reruns, failure handling, analysis and interpretation.
2. **Gate (the human's acts, as in Stage A):** a phase authorisation file per model made by the human (model, base URL, kinds, arms, request ceiling above, interval floor 8 s per process, at most three processes per model, no retries, expiry 2026-12-11) and the key file the human already made (`~/.e-probe/scads.key`). **The earlier runner script sources `~/r3-work/.env` and is not used**; the Phase C runner reads the key file only. The lead does not read the environment file.
3. **Order and the gate after C0:** C0 first (ceiling 700 per model). **The lead decides at the gate, by the declared criteria (22, section 4.5), whether C1 starts per model** and reports the C0 result and the revised projection to the human in a few lines; no approval is requested for a go that meets the criteria. A model failing VC5 is dropped from accuracy-bearing contrasts (its TA and A1 cache results may still run if they remain informative, within its ceiling).
4. **Rate limits and failures:** no retries by the harness; an HTTP 429 stops that model's processes; wait at least max(Retry-After, 120 s); resume once with doubled spacing; a second 429 stops that model pending a report; 400/401/403/404 stop after one attempt and are diagnosed; three consecutive failures stop. The limit headers are read once at C0 from the first response's headers (no extra request).
5. **Stop and report to the human:** a validity criterion VC1 to VC3 failing in a way that cannot be repaired within the phase; 80% of a model's ceiling used with the base blocks incomplete; a model disappearing or drifting; anything outside the phase; a consequential methodological change (documented before later evidence is relied on).
6. **To resolve independently:** every routine decision (chunk and arm order, reruns, repair blocks, stop and resume, interpretation, the choice of whether to run a third pass for an arm whose flip counts demand it within the ceiling).
7. **Not authorised:** commercial APIs and any expenditure (Stage B stays a separate decision), other models or routes (including gemma-4-26B-A4B-it and alias-reasoning, which D6 saw but nobody has sized), the confirmatory studies, E2's graded sizes, E3, E6 to E10, any accuracy margin, any push.

## 4. What is already prepared (AUTH-075, offline)
The TA arm in `tools/v5_phasec.py` (mock tests pass); the mechanical prediction `tools/e4_translation_prediction.py` (predictions P1 to P4 fixed in `22`, section 4.3); the D6 reconciliation (`inputs/e0e1a/D6-F2481AA-RECONCILIATION-WITH-STAGE-A-2026-12-07.md`). Still to build before the first request (offline, the lead's work): the live gate and key-file runner, the block scheduler, the arm configurations (oracle seeds, padding, size-20 KS), the contrast analysis and the C0 report template.

## 5. What the human does to approve
Say which boundaries are approved (or change them). Then, as in Stage A, the lead writes a short list of steps for the human's two acts (the two phase files) after the gate code exists and has passed its tests; the lead sends nothing before those files exist.
