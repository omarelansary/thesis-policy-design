# Policy versions, frozen 2026-12-24 (approved by the human, INT-T-182)

| | v0: the main policy | v1: extension for repeated tasks |
|---|---|---|
| Steps | Predict, Search | Recall, Predict, Search, Check |
| Harness arm | `pol_nocon` (no execution control). The version first run held-out, `pol`, also had a control step on DeepSeek; the two are a tie, 0.973 [0.918, 1.037] | `pol_full` |
| Evidence | held-out, 417 tasks per model, against the default agent: DeepSeek 0.947 [0.899, 0.995] (with the control step 0.919 [0.868, 0.975]), gpt-oss 0.904 [0.817, 1.006], GLM 0.709 [0.634, 0.792] | development tasks only, against v0: 0.938 [0.784, 1.155] DeepSeek, 1.122 [0.868, 1.587] GLM; no saving and no harm shown on average |
| What may be claimed | a lower bill on DeepSeek and GLM, no loss of accuracy shown | Recall lowers the bill of returning tasks on DeepSeek; Check limits the damage of a wrong memory on GLM |

**v1 as frozen, the same for every model.**
1. *Recall:* the new task text is compared with stored ones (TF-IDF similarity). At 0.5 or more, the tools that task used are declared and the predictor is not asked. No steps or lessons are added as text.
2. *Predict:* otherwise the predictor names the tools; they are declared once at the start and the list never changes.
3. *Search:* always available for a missing tool.
4. *Check:* (a) 10 or more calls of one tool in a request with at least 80% empty or repeated: one message, at most 3 per task, and an output limit of 4,096 tokens afterwards; (b) a search within the first 5 requests after a Recall: the predictor is asked once and its additions are shown as text.

**Code** (first 16 characters of SHA-256): `v5_policy.py` 42a07a9a8d43bdce, `rq/run_hooks.py` 5649c0467330b315, `rq/policy_waste_guard.py` 46b9797fe9093a1e, `rq/policy_exposure.py` 94d21b58bf7bc858, `rq/policy_config.py` cc81b7d7defaa0e0, `rq/ws8_memory.py` 94b3958114d23a80.

**Departure from a frozen rule, by the human's choice.** Protocol section 10 keeps Recall for DeepSeek only. The human wants one policy for every model (INT-T-181, INT-T-182). The saving is still claimed on DeepSeek only.

**Frozen means** no further change under these names; a change makes a version 2. It does not mean validated: v1 has no held-out test and has not been compared with the default agent directly.
