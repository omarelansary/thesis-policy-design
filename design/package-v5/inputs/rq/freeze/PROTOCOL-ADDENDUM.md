# Held-out protocol addendum: policy v0 arms, contrasts and reading rules (lead, 2026-12-13; part of the frozen set)

Supersedes `ws4/PROTOCOL-DRAFT.md` section 2 (arms) and fixes the items of its section 11 that the lead or the human has decided. Everything else in the draft protocol stands (estimands, sampling, validity, stop and restart rules, analysis outputs). Estimation only: no accuracy margin is chosen.

## 1. Decided items
- **Policy v0** (`POLICY-V0-2026-12-13.md`): message layout; exposure = the model predictor (`model`) with train-history demonstrations (`train-history-v0.json`); control `guard-safe` on DeepSeek, `off` on gpt-oss.
- **Best simple fixed alternative (BSF)** = H, realised as arm `pol_nocon` (same exposure module, control off), chosen on development data (WS3: best fixed configuration over the condition grid on both models, 19 of 19 folds).
- **Environment:** sqlmodel 0.0.44 (Option B; AUTH-079; `inputs/rq/env/`): place_order works in 147/147 train/dev worlds; AppWorld task verification 147/147. The place_order sensitivity analysis is still reported (descriptive).
- **Passes:** 1. **GA** (ablation scenarios) = 20, the first 20 of the permutation. **G**: the human's decision after the pilot (recorded in the manifest).
- **No calibration slice** of test_challenge is reserved; nothing of test_challenge is read before the freeze except the id list.

## 2. Arms and run prefixes
| Model | Arm (label) | Prefix | Scenarios | Meaning |
|---|---|---|---|---|
| DeepSeek | `a1` | `scds-c1` | all G | default |
| DeepSeek | `pol_nocon` | `scds-c1` | all G | H (BSF): exposure only |
| DeepSeek | `pol` | `scds-c1` | all G | policy v0: exposure + guard-safe control |
| DeepSeek | `pol_noexp@scds-c1x` | `scds-c1x` | first 20 | control alone |
| gpt-oss | `a1` | `scgp-c1` | all G | default |
| gpt-oss | `pol` | `scgp-c1` | all G | policy v0 (= H on gpt-oss: exposure only) |
| gpt-oss | `pol@scgp-c1f` | `scgp-c1f` | first 20 | the rejected alternative: exposure + guard-safe control forced on |

## 3. Pre-declared contrasts (numerator / comparator; matched task-passes)
- DeepSeek: **`pol/a1`** (policy against the default; primary), **`pol/pol_nocon`** (policy against the best fixed mechanism; primary: does adding the per-model control beat H?), `pol_nocon/a1` (exposure alone), `pol_noexp@scds-c1x/a1` (control alone, first 20 scenarios).
- gpt-oss: **`pol/a1`** (policy = H against the default; primary), `pol@scgp-c1f/pol` (forced control against the chosen policy, first 20 scenarios: checks the per-model choice).
- Commands: `python3 -I tools/rq/eval_analyze.py analyze --runs inputs/pilot/local/runs-rq-heldout --prefix scds-c1 --arms a1,pol_nocon,pol,pol_noexp@scds-c1x --contrasts pol:a1,pol:pol_nocon,pol_nocon:a1,pol_noexp@scds-c1x:a1 --passes 1 --out inputs/rq/results/heldout-dsflash.json`; for gpt-oss `--prefix scgp-c1 --arms a1,pol,pol@scgp-c1f --contrasts pol:a1,pol@scgp-c1f:pol`.

## 4. Reading rules (fixed before the run; descriptive labels, no margin chosen)
For each contrast: **bill** "resolved cheaper" if the 95% scenario-clustered interval of the aggregate bill ratio (r = 0.08, output weight 4) lies entirely below 1, "resolved dearer" if entirely above 1, otherwise "not resolved"; the same label is reported for the never-capped-task stratum and across the price sweep. **Accuracy**: the paired success difference with its 95% interval, and for each candidate margin m in {0.05, 0.075, 0.10} whether the lower bound exceeds -m ("loss bounded at m") or not.
**The RQ statement for a model** is assembled from the primary contrasts only: (a) does the policy resolve cheaper than the default, with the loss bounded at which candidate margins; (b) on DeepSeek, does the policy resolve cheaper than the best fixed mechanism (H) with the loss bounded; (c) on gpt-oss, the forced-control check reports whether the rejected component would have saved money and at what accuracy cost. "Selection according to strengths is supported" is written only if (a) holds on both models and either (b) holds on DeepSeek or (c) shows the rejected component to be harmful or useless on gpt-oss; otherwise the statement reports which parts hold. Not resolved is reported as not resolved; no post hoc stratum, model pooling or margin choice changes the statement.

## 5. Order of analysis
Operational checks only during the run. After all planned tranches (or a resource stop): the analysis above, then an independent audit by a fresh agent, then the initial answer. Any analysis beyond this file is labelled exploratory.
