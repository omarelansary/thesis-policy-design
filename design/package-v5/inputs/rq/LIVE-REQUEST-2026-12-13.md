# Consolidated live execution request for the RQ programme (lead, 2026-12-13; under AUTH-078; NOT authorised until the human approves)

**What is asked:** model requests on the university route (ScaDS; free; no commercial expenditure) for (A) a development pilot on train tasks and (B) the held-out test on a seeded subset of AppWorld test_challenge, both models (DeepSeek-V4.1-Flash, gpt-oss-120b) in parallel, with the ceilings, stop rules and freeze step below. Plus one decision on the environment (section 4).

## 1. What will be tested (policy v0; `POLICY-V0-2026-12-13.md`)
DeepSeek: message layout + model predictor declaring tools up front (`model`, as H in Stage C) + runaway control `guard-safe`. gpt-oss: the same without control (no safe rule found). Compared with **A1** (the default) and **H** (the best single fixed mechanism on development data), at the aggregate bill (runaways included; headline), the two-part report, and accuracy against candidate margins (none chosen). Condition dependence (price ratio, write premium, output weight, cold/warm cache) is computed from the held-out bills.

## 2. Phase A: development pilot (train split; never used for evaluation)
- **Tasks:** 10 train scenarios (30 tasks), seeded; 1 pass.
- **Arms:** DeepSeek A1, H, POL; gpt-oss A1, H, H + guard-safe.
- **Purpose (operational and pre-declared only):** the policy arm runs live as designed (policy decisions, stops and predictor calls in the trace; analysis code runs on the folders); measured requests per task-pass by arm; 6-process throughput at today's limits; the DeepSeek control's stops (pre-declared rule: if a guard-safe stop hits a task whose H twin succeeded, the lead reports to the human before phase B; no retuning).
- **Budget:** DeepSeek about 1,300 requests, gpt-oss about 2,700; ceilings 2,000 and 3,500 attempts. **About 4 to 6 hours.**

## 3. Phase B: held-out test (test_challenge; `ws4/PROTOCOL-DRAFT.md` with the arms of `POLICY-V0` section 2)
- **Freeze first:** policy modules and parameters, harness, protocol, seeded sample and analysis code hashed into a manifest committed before the first held-out request; no outcome is looked at before all planned tranches finish.
- **Sample:** a seeded permutation of the 139 scenarios, whole scenarios, in tranches of 20; 1 pass; arms of one task scheduled adjacently in seeded order; both models in parallel, 6 processes each.
- **Arms:** DeepSeek A1, H, POL on all G scenarios, A1 + guard-safe on the first 20. gpt-oss A1, H on all G, H + guard-safe on the first 20.
- **Size options** (requests at Stage C rates x 1.3 for difficulty x 1.05 overhead; hours at the measured 6-process rates, central (slow to fast)):

| Option | Tasks | DeepSeek requests / hours | gpt-oss requests / hours | What it can establish (WS4 power, development variance, inflated) |
|---|---|---|---|---|
| G = 40 | 120 | about 7,100 / 24 (32 to 15) | about 11,200 / 25 (35 to 19) | accuracy loss bounded at 0.10 with power of only about 0.5 to 0.7; a 10% typical-task bill saving not reliably detectable |
| **G = 80 (recommended)** | 240 | about 13,100 / 44 (59 to 28) | about 20,300 / 45 (64 to 34) | accuracy loss bounded at 0.10 (power about 0.8 to 0.86); a 10% typical-task bill saving detectable (needs about 70 and 84 scenarios); DeepSeek whole-bill ratio only to about +-23% |
| G = 139 (all) | 417 | about 22,400 / 75 | about 35,000 / 78 | 0.075 boundable (power about 0.8); 0.05 not boundable in one pass at any size |
- **Stop rules:** the run proceeds tranche by tranche and may stop early **only on resources** (ceiling or time), never on outcomes; the analysis uses completed tranches. Ceilings: 1.25 x the planned requests per model. Route drift (provider, limits or price change): stop that model and report. Harness failures rerun up to 2 times; missing cells reported with a bound.
- **Then:** analysis with `eval_analyze.py`, an independent audit, and the initial answer.

## 4. Decision needed on the environment: the sqlmodel bug
Every test_challenge task needs Amazon or Gmail; our sqlmodel 0.0.48 makes every Amazon `place_order` fail (issue 229). WS4's rough estimate: about 75 affected tasks of 417 (18%; range 19 to 150; speculative). Affected tasks fail in every arm and may loop until a cap, which inflates runaways and would let control look good for an environment reason.
- **Option B (recommended):** install sqlmodel below 0.0.45 in the AppWorld venv `~/r3-work/venv` (a download from PyPI; only 0.0.48 is cached locally), then the zero-request check (`check_issue_229.py` flow on a train/dev world: fails under 0.0.48, orders under the pin) and the harness mock tests again, before phase A. Environment identical for all arms.
- **Option A:** run as is; headline over all tasks; pre-declared arm-symmetric sensitivity analysis excluding every task in which any arm called `place_order`.

## 5. Timeline (if approved now; central)
Phase A 4 to 6 h, freeze about 1 to 2 h, phase B about 45 h for G = 80 (both models in parallel), analysis and audit 4 to 6 h: **about 2.5 days to an initial answer**; slow throughput about 3.3 days. The 72-hour target holds only at central throughput or better; the design is not reduced to fit it.

## 6. Run commands
[to be filled from WS5's `ws5/README.md`: phase files without keys, driver invocations, ceilings]

## 7. What the human is asked to approve
1. Phase A as in section 2.
2. Phase B as in section 3 with G = 80 (or another option), after the freeze, without a further approval unless phase A triggers the pre-declared report.
3. Option A or B for sqlmodel (B means one package install in the AppWorld venv).
