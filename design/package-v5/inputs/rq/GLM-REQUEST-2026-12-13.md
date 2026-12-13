# Adding GLM to the RQ programme: assessment and execution request (lead, 2026-12-13; INT-T-136; proposed AUTH-080; NOT authorised until the human approves)

## 1. Availability [F]
The university route serves **`zai-org/GLM-5.3-Flash`** only. `zai-org/GLM-5.3`, used in D4 (2026-11-24/25, A1/PS/CA/K0 on dev), is no longer listed (model list read 2026-12-13, GET only). D4's GLM evidence is therefore about a different model: it may suggest scale (A1 on dev: 14.9 requests per task-pass, 104 of 114 successes), but it is not development evidence for GLM-5.3-Flash. Whether GLM-5.3-Flash returns tool calls, cached-token counts and rate-limit headers on this route is **[U]** until its first requests.

## 2. Scientific value [I]
- **An out-of-sample model.** Policy v0 was designed on DeepSeek and gpt-oss evidence. For any other model, v0's construction rule is fixed in advance: message layout, the model predictor, **control off** (WS1 found control thresholds do not transfer across models; DeepSeek's rule lost successes on the GLM-5.3 and MiniMax dev data). GLM-5.3-Flash therefore tests whether the policy **as a deployable rule** generalises to a model it was not tuned on, which is the strongest available evidence on generality within this programme's budget.
- **A third regime.** DeepSeek is accurate with rare expensive runaways; gpt-oss is weaker with long serial trajectories. A third model of a different family shows whether the exposure saving and the per-model control choice depend on the regime.
- **Limits.** One model of one more family; a negative GLM result means "the default construction does not transfer to this model", not "the mechanisms fail". gpt-oss stays in the programme unchanged; its weaker accuracy is itself part of the evidence on limits.

## 3. Coverage
- **Pilot (train; the same 30 tasks; one pass), concurrent with the running gpt-oss pilot** (DeepSeek's pilot is finished, so its processes are free): arms `a1` and `pol` (v0 = exposure only for GLM), plus `pol` with control forced on (`v0_forcectl`; phase label `c1f`), which checks v0's "control off" choice for an unseen model, as for gpt-oss. The first `a1` chunk (3 tasks) runs first and serves as the probe: tool calls, usage and cached counts, limit headers; the rest starts only if it is clean.
- **Budget:** about 450 (`a1`) + 360 (`pol`) + 360 (forced control) requests if GLM-5.3-Flash resembles GLM-5.3 (14.9 per task-pass); plan ceilings 1,100 (main) and 600 (forced control); phase-file ceiling **1,700 attempts**; 3 + 1 processes; about 2 to 3 hours.
- **Held-out participation (decided now, outcome-blind):** GLM joins phase B with the gpt-oss arm structure (`a1` and `pol` on all G scenarios; forced control on the first 20) if the pilot shows (1) tool calling works with at most 2% error rows, (2) usage including cached counts is reported (else the bill cannot be computed and GLM is excluded), (3) at most one task-pass with a harness exception, and (4) the projected held-out hours at the measured rate do not exceed the slower of DeepSeek and gpt-oss, with the machine's load average below 3.5 with all processes running (4 cores). GLM's accuracy and bill ratios in the pilot are **not** criteria. If GLM joins, its plans enter the frozen set; the freeze happens after the GLM pilot. The held-out request count for GLM is about 240 x (15 + 12) x 1.365 + 60 x 12 x 1.365, about **9,800 requests** at G = 80 (to be rescaled with the pilot's rates).

## 4. Concurrency [F, I]
The route's limits are per model (DeepSeek and gpt-oss ran in parallel with separate limits in Stage C and today). The machine has 4 cores; load average about 1 with 3 to 6 processes running today. The GLM pilot adds 4 processes while gpt-oss's 3 run. Held-out: 6 + 6 (+ GLM 4 to 6) AppWorld processes is the load to watch (criterion 4). Nothing running is interrupted.

## 5. Ready offline [F]
Driver entry `glmflash` (tag prefix `scgl`); plans `plans/pilot-glmflash-DRAFT.json`, `plans/pilot-glmflash-forcectl-DRAFT.json`; phase draft `plans/phase-DRAFT-rq-pilot-glmflash.json`; gate check accepted offline for `a1`, `pol` (control off) and forced control (guard-safe); driver self-test ok.

## 6. What the human is asked to approve (proposed AUTH-080)
1. The GLM-5.3-Flash pilot as in section 3 (ScaDS only, free; ceiling 1,700 attempts; the lead places the phase file).
2. The pre-declared inclusion rule for the held-out run (section 3); GLM's held-out size follows the human's phase-B decision on G.
