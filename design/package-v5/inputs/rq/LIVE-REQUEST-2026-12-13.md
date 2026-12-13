# Consolidated live execution request for the RQ programme (lead, 2026-12-13; under AUTH-078; NOT authorised until the human approves; proposed id AUTH-079)

**What is asked:** model requests on the university route (ScaDS; free; **no commercial expenditure**) for (A) a development pilot on train tasks and (B) the held-out test on a seeded subset of AppWorld test_challenge. Both models (DeepSeek-V4.1-Flash, gpt-oss-120b) run in parallel, with the ceilings, stop rules and freeze step below. One environment decision is also needed (section 4).

## 1. What will be tested (policy v0; `POLICY-V0-2026-12-13.md`)
**Policy v0 (POL).** Message layout plus the model predictor, which declares tools up front (exposure `model`).
- DeepSeek also gets runaway control `guard-safe`: stop at step 44, at a 600k-token bill budget, after 20 all-error requests or after 4 text-only requests.
- gpt-oss gets no control, because no safe rule was found.

**Comparators.**
- **A1:** the default.
- **H:** the best single fixed mechanism on development data. It is implemented through the same module as `pol_nocon`, whose predictor prompt reproduces Stage C's H byte for byte.

**Reported measures.**
- Aggregate bill, runaways included: the headline.
- The two-part report (typical-task cost; runaway rate and cost).
- Accuracy, against candidate margins 0.05, 0.075 and 0.10. None is chosen.
- Condition dependence: price ratio, write premium, output weight and cold or warm cache, all computed from the held-out bills.

## 2. Phase A: development pilot (train split; never used for evaluation)
- **Tasks:** 10 of the 30 train scenarios, all 3 tasks each, 30 tasks in all. The scenarios are a seeded draw (`plans/pilot-train-tasks.json`). 1 pass.
- **Train history:** built with leave-one-scenario-out (`--loo-history`). The train history is `train-history-v0.json` (sha256 `006602d9...`).
- **Arms and plans:**
  - DeepSeek: `a1`, `pol_nocon` (H) and `pol` (`plans/pilot-dsflash.json`).
  - gpt-oss: `a1` and `pol` (= H under v0; `plans/pilot-gptoss.json`), plus `pol` with control forced on (`--policy-mode v0_forcectl`, phase label `c1f`; `plans/pilot-gptoss-forcectl.json`).
- **Purpose (operational, and pre-declared):**
  - The policy arms run live as designed: decisions, stops and predictor calls appear in `trace/policy.jsonl`, and `eval_analyze.py` runs on the folders.
  - Measure requests per task-pass by arm, and throughput at today's limits.
  - Confirm that two driver processes sharing one phase directory behave correctly.
  - Pre-declared rule: if a DeepSeek guard-safe stop hits a task whose H twin succeeded, the lead reports to the human before phase B. Nothing is retuned.
- **Budget:** about 1,300 DeepSeek and 2,700 gpt-oss requests. Phase-file ceilings are 2,000 and 3,700 attempts; processes 3 for DeepSeek and 3 + 1 for gpt-oss. **About 4 to 6 hours.**

## 3. Phase B: held-out test (test_challenge; `ws4/PROTOCOL-DRAFT.md` with the arms of `POLICY-V0` section 2)
- **Freeze first:** policy modules and parameters, the harness, the train history, the protocol, the seeded samples (`eval_sample.py`), the plans and the analysis code. All are hashed into a manifest under `inputs/rq/freeze/`, committed before the first held-out request. The task-file hashes go into the phase files. No outcome is looked at before all planned tranches finish.
- **Sample:** a seeded permutation of the 139 scenarios, taking whole scenarios in tranches of 20, 1 pass. The arms of a task chunk are interleaved in a rotated order.
- **Arms:**
  - DeepSeek `a1`, `pol_nocon` (H) and `pol` on all G scenarios, using 4 processes.
  - DeepSeek ablation `pol_noexp` (control alone) on the first 20 scenarios, using 2 processes concurrently.
  - gpt-oss `a1` and `pol` on all G scenarios.
  - gpt-oss ablation `pol` with control forced on, on the first 20 scenarios.
  - Plans: `plans/heldout-*-DRAFT.json`. Phase drafts: `plans/phase-DRAFT-rq-heldout-*.json`.
- **Size options** (requests at Stage C rates × 1.3 for difficulty × 1.05 overhead; hours at 6 processes per model, central (slow to fast)):

| Option | Tasks | DeepSeek requests / hours | gpt-oss requests / hours | What it can establish (WS4 power, development variance, inflated) |
|---|---|---|---|---|
| G = 40 | 120 | about 7,100 / 24 (32 to 15) | about 11,200 / 25 (35 to 19) | accuracy loss bounded at 0.10 only with power of about 0.5 to 0.7; a 10% typical-task bill saving not reliably detectable |
| **G = 80 (recommended)** | 240 | about 13,100 / 44 (59 to 28) | about 20,300 / 45 (64 to 34) | accuracy loss bounded at 0.10 (power about 0.8 to 0.86); a 10% typical-task bill saving detectable (needs about 70 and 84 scenarios); DeepSeek whole-bill ratio only to about ±23% |
| G = 139 (all) | 417 | about 22,400 / 75 | about 35,000 / 78 | 0.075 boundable (power about 0.8); 0.05 not boundable in one pass at any size |

- **Stop rules:**
  - The run proceeds tranche by tranche and may stop early **only on resources** (ceiling or time), never on outcomes. The analysis uses completed tranches.
  - Ceilings are about 1.25 × the planned requests: DeepSeek 16,450 and gpt-oss 25,500 for G = 80, scaled for other sizes.
  - If the route drifts (provider, limits or price changes), that model stops and the lead reports.
  - A harness failure is rerun up to 2 times. Remaining missing cells are reported with a bound.
- **Then:** analysis with `eval_analyze.py`, an independent audit, and the initial answer.

## 4. Decision needed on the environment: the sqlmodel bug
Every test_challenge task needs Amazon or Gmail, and our sqlmodel 0.0.48 makes every Amazon `place_order` fail (issue 229). WS4 roughly estimates about 75 affected tasks of 417: 18%, range 19 to 150, speculative. Affected tasks fail in every arm and may loop until the cap. That inflates runaways, and runaway control would look good for an environment reason.
- **Option B (recommended):**
  1. Install `sqlmodel==0.0.44` into the AppWorld venv (`~/r3-work/venv`). It's a PyPI download; only 0.0.48 is cached locally. AppWorld requires `sqlmodel>=0.0.19`, and the installed pydantic 2.12.5 and SQLAlchemy 2.0.55 are within its requirements. Compatibility with 0.0.44 is unknown until checked.
  2. Run a zero-request check: the `check_issue_229.py` flow on a train or dev world. It should fail under 0.0.48 and place an order under 0.0.44.
  3. Re-run the harness's offline suite (147 checks).
  4. If anything fails, revert to 0.0.48 and take Option A.
- **Option A:** run as is. The headline covers all tasks, and a pre-declared arm-symmetric sensitivity analysis excludes every task in which any arm called `place_order`.

## 5. Timeline (if approved now; central)
| Step | Time |
|---|---|
| Option B and its check | about 1 h |
| Phase A | 4 to 6 h |
| Freeze | about 1 to 2 h |
| Phase B (G = 80, both models in parallel) | about 45 h |
| Analysis and audit | 4 to 6 h |

That is **about 2.5 days to an initial answer**, and about 3.3 days at slow throughput. The 72-hour target holds only at central throughput or better. The design is not reduced to fit it.

## 6. Run commands (from the workspace root; keys never pass through the lead)
**Human, once approved:**
1. Copy each phase draft to `~/.e-probe/` under its own name, without `-DRAFT`: `cp design/package-v5/inputs/rq/plans/phase-DRAFT-rq-pilot-dsflash.json ~/.e-probe/rq-pilot-dsflash.json`, and the same for each other phase draft. Check the `auth` and `expires` fields. These copies are the operational gate.
2. Make sure `~/.e-probe/scads.key` exists with mode 600.

**Lead:**
1. `python3 -I design/package-v5/tools/rq/tests/test_harness_policy.py` (offline).
2. `python3 -I design/package-v5/tools/rq/run_drive.py plan <plan>` for each plan.
3. `python3 -I design/package-v5/tools/rq/run_drive.py run <plan>` for each plan, in the background.
4. `run_drive.py status <plan>` and the operational checks only (requests, errors, cached share, policy stops).

For phase B, the lead first writes the freeze manifest and the two task files (`eval_sample.py`). It then fills the `task_file_sha256` fields in the plans and in the phase drafts. The human then copies the four held-out phase files.

## 7. What the human is asked to approve
1. **Phase A** as in section 2 (AUTH-079 part A).
2. **Phase B** as in section 3, with G = 80 or another option. It runs after the freeze without a further approval, unless phase A triggers the pre-declared report.
3. **Option A or B** for sqlmodel. Option B means one package install in the AppWorld venv, which the lead may then perform.
