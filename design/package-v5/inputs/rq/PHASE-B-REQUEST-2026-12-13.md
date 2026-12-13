# Phase B (held-out evaluation): sample size, models, ceilings and autonomous execution rules (lead, 2026-12-13; INT-T-139; proposed AUTH-081; part of the frozen set)

Not authorised until the human approves. Free route only (university API); no commercial expenditure.

## 1. Sample size: G = 139 (all test_challenge scenarios, 417 tasks), one pass; ablations on the first GA = 20 scenarios
**Basis: measured pilot variance (train, 10 scenarios; `inputs/rq/live/pilot-report-ds-gp.json`), scaled by 1/sqrt(G) for scenario-clustered intervals [I].**
| Contrast (pilot, 10 clusters) | estimate | SE (10 clusters) | projected 95% half-width at G = 80 | at G = 139 |
|---|---|---|---|---|
| DeepSeek pol/a1, bill | 0.88 | 0.092 | about 0.064 | about 0.049 |
| DeepSeek pol/pol_nocon, bill (does control add to H?) | 0.97 | 0.056 | about 0.039 | about 0.030 |
| gpt-oss pol/a1, bill | 0.91 | 0.070 | about 0.049 | about 0.038 |
| DeepSeek pol − a1, success | +0.067 | 0.044 | about 0.031 | about 0.024 |
| gpt-oss pol − a1, success | 0.000 | 0.050 | about 0.035 | about 0.027 |
Reasons for the whole population, not a subsample:
1. **The primary DeepSeek question (policy against H) concerns an effect of a few percent** (pilot 0.97; WS1's development estimate for control 0.85, interval 0.73 to 0.97). At G = 80 the projected interval (about ±0.04) cannot resolve it; at G = 139 (about ±0.03) it may. The pilot's train tasks are easier and had no expensive runaways; the held-out tasks are harder and DeepSeek's bill is tail-driven (Stage C, WS4), so the real intervals will be wider than projected. Less than the full set would make the primary comparison uninformative by design.
2. **No accuracy margin is chosen**, so the accuracy result is the interval itself; its width should be as small as the population allows. The projected half-widths (about 0.024 to 0.027 at G = 139, wider on harder tasks) are reported against every candidate margin without adopting one.
3. **Larger is not available:** 139 scenarios is the whole held-out population; a second pass was not chosen (WS4: cross-task variance dominates; pass-to-pass spread is reported from earlier studies).
4. **Cost and time are not the reason:** requests are free; at measured throughput (section 4) the run takes about a day, within the planning target but not chosen for it.
5. **Ablations stay at GA = 20** (secondary, component attribution; WS4's design), nested as the first 20 scenarios of the same permutation.
**Order and early stops:** tasks run in the seeded permutation order, all arms of a model interleaved per scenario chunk. If any stop (ceiling, route loss, expiry) ends a model early, the analysis uses the longest prefix of scenarios complete in all of that model's arms; this is still a random sample of the population.

## 2. Models: DeepSeek-V4.1-Flash, gpt-oss-120b and, by the approved rule, GLM-5.3-Flash
Chosen by availability on the free route and by their role, never by results: DeepSeek and gpt-oss carry the policy's per-model choice (control on / off); GLM-5.3-Flash is a model v0 was not designed on (generality). gpt-oss stays regardless of its lower accuracy. **GLM's inclusion is decided by the rule approved in INT-T-137** (`GLM-REQUEST-2026-12-13.md` section 3), applied when GLM's pilot ends, operationalised before that: (1) at most 2% error rows; (2) usage with cached counts reported; (3) at most one task-pass with a harness exception; (4) projected held-out hours (measured attempts per task-pass x 1.365, at the measured per-process throughput x the planned processes) not above the slower of DeepSeek and gpt-oss; machine 5-minute load average below 3.5 once all drivers run (else the lead lowers GLM's processes and re-applies (4)). GLM's pilot accuracy and bill ratios are not criteria. **Known [F]: GLM's A1 loops at the step cap on train (model behaviour; section 8 of the GLM request)**; its A1 arm is kept for a fair, matched comparison and its step-cap rate is reported beside every GLM contrast.

## 3. Arms, requests and ceilings (conservative)
Planned attempts per task-pass = pilot attempts x 1.365 (1.3 harder held-out tasks x 1.05 retries); arms that loop at the cap are bounded at 55. Ceilings = 1.25 x planned (`tools/rq/freeze.py`).
| Model | Main arms (417 tasks) | Ablation (60 tasks) | Planned attempts | Phase ceiling |
|---|---|---|---|---|
| DeepSeek | a1, pol_nocon (H), pol | pol_noexp (control alone) | about 20,800 | about 25,960 |
| gpt-oss | a1, pol (= H) | pol with forced control | about 36,100 | about 45,090 |
| GLM-5.3-Flash | a1, pol (control off) | pol with forced control | about 37,200 (a1 at the cap 55, pol 30: conservative, pilot incomplete) | about 46,560 |
Exact values are written by the freeze into `inputs/rq/freeze/` (plans, phase files, manifest). Ceilings are maxima, not targets.

## 4. Throughput and duration [F: pilot; I: projection]
Measured per driver process: about 4.9 (DeepSeek), 5.0 (gpt-oss), 4.2 (GLM) attempts per minute. Processes: DeepSeek 5 main + 1 ablation (route 6 parallel), gpt-oss 5 + 1 (6), GLM 7 + 1 (8). Projected main-plan hours: DeepSeek about 13, gpt-oss about 22, GLM about 20; all concurrent: **about one day**. Route limits are dynamic (2026-12-07 they fell to 2 to 10 per minute): a fall lengthens the run and does not stop it; the phase files expire 2026-12-20.

## 5. Freeze and independence
Before any held-out request: `tools/rq/freeze.py --G 139 --models <models>` hashes the frozen files (policy modules, harness, driver, analysis and sampler code, train history, protocol draft and addendum, this request, plan drafts), derives the seed from them, writes the task files, final plans, phase files and the manifest; `--check` is run before every (re)launch. Only the test_challenge id list is read before the freeze. During the run the lead reads operational signals only (request counts, error rows, termination types, STOP flags); success outcomes and bill ratios are not computed until every planned run has ended or stopped.

## 6. Autonomous execution rules (what the lead does without asking)
- **Routine (resolve and continue):** transient route errors, rate-limit falls, harness STOP flags caused by the route (resume after the cause clears), driver or machine restarts (resume from the ledger; completed task-passes are kept), lowering processes for machine load.
- **Infrastructure defect in a frozen file:** fixed only if it affects all arms of a model equally and touches no policy decision; the affected task-passes are rerun for all arms of that model; recorded as a deviation with a new manifest. Anything else: stop that model and report.
- **Stop and report (no continuation):** a projection above a plan ceiling (authorization limit); a model withdrawn from the route (analyse the completed prefix); any risk to held-out independence; any need to change the policy, arms, sample or reading rules (consequential scope).
- **After the runs:** the analysis of `freeze/PROTOCOL-ADDENDUM.md`, an independent audit by a fresh agent, the initial RQ answer, then stop for the human's review. No accuracy margin is adopted and no non-inferiority claim is made.

## 7. Record: operationalising GLM's criterion 4 (21:36Z, before GLM's pilot ended; disclosed in full)
`tools/rq/glm_rule.py` first computed GLM's planned attempts from the conservative ceiling placeholder (pol 30 per task-pass), giving 17.8 projected hours against gpt-oss's 17.4 (fail). Section 3 defines planned attempts from **measured** pilot rates (x 1.365, cap-looping arms bounded at 55); the placeholder exists only because the pilot was incomplete when the ceilings were set. The lead fixed the rule to section 3's definition with GLM's **final** measured rates and committed it before the pilot ended; the interim value at that moment was 15.2 hours (pass). Both interim values were seen before the fix; the reason for the fix is the written definition, not the interim result. The criterion concerns duration only; no success or bill figure enters it.
