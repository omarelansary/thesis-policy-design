# WS2 initial exposure: what a deployable rule can capture of the oracle information value (2026-12-13; AUTH-078)

Labels: [F] computed here from stored runs and ground truth; [I] interpretation; [U] unknown. All figures are **development evidence** (57 dev tasks, designer-seen; Stage C runs; no model request was made). History = train split only (90 tasks, 30 scenarios). Typical tasks = the never-capped tasks of Stage C (DS 45, gp 35 tasks, two passes); bill = (prompt - cached) + r*cached + 4*output, ratio of sums, scenario-clustered bootstrap.

## 1. Goal and deliverables
Goal: a deployable initial-exposure rule that captures as much as possible of the oracle value (A1-S/A1 0.85 DS, 0.74 gp on typical tasks) at a known cost.
- `tools/rq/policy_exposure.py` (contract v1.1; `initial_exposure`, `build_history`, `history_from_records`, predictor prompt/parse/replay, `exclude_scenarios`); test `tools/rq/tests/test_policy_exposure.py` prints ALL OK (it also checks that the module rebuilds the stored predictor prompt byte for byte and reproduces the stored H seeds of one task).
- Analyses (offline, `python3 -I -B <script>`): `extract_predictors.py` -> `predictor-rows.json` (1,098 stored predictor answers, 5 models); `a1_decomposition.py` -> `decomposition.json`; `a2_variants.py` -> `variants.json`; `a3_cost.py` -> `cost.json`; `a4_tail_and_oof.py` -> `tail_oof.json`; helpers `ws2_lib.py`.

## 2. H against A1-S per task-pass (Stage C) [F]
Typical tasks, r = 0.08 (`decomposition.json`):
| | DS | gp |
|---|---|---|
| A1-S/A1 | 0.849 | 0.739 |
| H/A1 observed | 0.970 | 0.850 |
| H/A1-S | 1.143 (1.08 to 1.26) | 1.151 (0.98 to 1.40) |
| of which predictor call | +0.057 | +0.071 |
| of which agent part (H after the call / A1-S) | 1.085 (1.02 to 1.18) | 1.080 (0.91 to 1.31) |
| agent part with an ideal cache after request 1 | 1.005 | 1.074 |
| over-declared (H declares 2.5 / 2.0 non-needed tools), missed tools per task-pass | 2.5, 0.16 | 1.9, 0.67 |
Findings:
1. **Predictor call**: one request of about 7.8k tokens (7.4k gp), 97% cached when the prefix is warm; 5.7% (DS) and 7.1% (gp) of A1-S's bill warm, **16.5% and 26% cold** at r = 0.08 (no difference at r = 1).
2. **Over-declaration costs nothing detectable**: gp task-passes with full recall have agent part 0.947 of A1-S (0.81 to 1.15); DS 1.007 with an ideal cache. A1-SP's +5.2 definitions cost 1.5% per definition on DS (0.4 to 2.7%) and 0.8% on gp (-1.4 to 2.9%); token cost alone is 0.4 to 0.6% per definition.
3. **Misses cost on gp, not detectably on DS**: gp task-passes with at least one miss: agent part 1.27 of A1-S (0.99 to 1.61), 18% more requests; DS 12 such typical task-passes, 1.11 (0.50 to 1.79), uninformative.
4. **DS "17% more requests than A1-S"** (105 pairs where both finish) is: 12 points the predictor request itself (1.170 incl., 1.052 excl.); 4 points one task-pass (383cbac pass 2: 43 agent requests against 7 for A1-S, all three needed tools declared; the trajectory shows token mix-ups after parallel logins, repeated failed calls and direct calls of an undeclared tool, i.e. agent behaviour, not exposure); the rest (+1%) is noise. On the 90 typical task-passes H's agent requests are 3.5% below A1-S (8.37 against 8.67). Partial recall gives +1.5 requests per task-pass in the all-pairs table.
5. **About 8 of the 8.5 points of DS's agent excess are provider cache-hit drift**: per-run cached share of DS ranges 0.69 to 0.98 across runs of the same arm and day (A1 included); H ran 12-12 evening to 12-13, A1 earlier. With an ideal cache after request 1 the agent part is 1.005. [I] H's DS typical-task value (0.97) is therefore understated by non-contemporaneous running, and the A1-S reference (0.85) overstated in the other direction; a contemporaneous pilot is needed.
6. **Cache and per-task arrays**: first-request cached share A1 0.78 (DS) / 0.34 (gp), A1-S 0.36 / 0.13: a per-task tool array loses the cross-task prefix on request 1 (about 3.7k fresh tokens, 3 to 4% of the bill on DS). [I] Declared definitions should go after the shared prefix (text append) if the layout allows; not tested here.

## 3. Predictor variants scored offline (`variants.json`) [F]
Recall = needed non-core tools declared / needed (dev, `required_apis.json`; the oracle arms use the same set); needed tools per task 3.7 (dev), 3.9 (train).
(a) **Stored predictors** (dev, as run, cap 20 including core lines): recall / declared / tasks with a miss:
DS (H) 0.929 / 6.0 / 21%; DS (ps) 0.922 / 6.1 / 22%; gpt-oss (H) 0.844 / 5.0 / 44%; GLM-5.3 (H, ps) 0.905 to 0.918 / 4.8 to 5.1 / 26 to 30%; MiniMax-M3 (H, ps) 0.944 to 0.963 / 7.0 to 7.2 / 11 to 15%. Bootstrap half-width about 0.06. Repeated calls differ in 278 of 389 repeated (model, task) groups: the recall is a distribution, not a constant. Systematic misses (DS H): `phone__get_current_date_and_time` (26 of 97 needs), `venmo__show_payment_cards` (11 of 13), `venmo__show_profile`, `phone__search_contacts`.
(b) **No-model retrieval** (BM25 of the instruction against name, description and parameters): top 12 / 20 recall 0.46 / 0.59 (dev), 0.55 / 0.63 (train, leave-scenario-out). With the history prior (retrieve): k = 12 recall 0.72 (train OOF) / 0.75 (dev); k = 16 0.82 / 0.87; k = 20 0.86 / 0.89 (declared 12 to 20, of which 9 to 17 over-declared; 38 to 51% of tasks still miss).
(c) **Train-history priors**: `core` (fixed top-m train tools; m = 2: date and contacts) recall 0.16 at 2 declared; `hist` (naive-Bayes posterior from instruction words, scenario-weighted counts; trigger 0.4) recall 0.40 (train OOF) / 0.48 (dev) at 3.7 / 3.3 declared (1.5 to 2.1 over-declared). 25 of 210 dev needed-tool instances (12%) never occur in train, which caps any history rule at 0.88.
(d) **Unions on the stored answers** (`model_plus`: model + history companions + history-triggered tools, cap 14; `retrieve_plus`: model + BM25/prior top k): DS (H) recall 0.929 -> 0.941 (trigger 0.5) / 0.962 (0.2) at +0.9 / +2.3 declared; gp (H) 0.844 -> 0.926 / 0.944 at +1.2 / +2.7; GLM 0.905 -> 0.923 to 0.945; MiniMax 0.944 -> 0.964 to 0.977. Companion rules (scenario support >= 3, confidence >= 0.7) add little beyond the triggers. `retrieve_plus` k = 4 gives +0.003 (DS) / +0.014 (gp) for +2.3 / +2.5 tools: not worth it.
Tail check (`tail_oof.json`): in the DS runaway scenario 37a8675 (22% of A1's DS bill) needs date, contacts, create_transaction, payment_cards; the stored predictor covers 54%, `model_plus` 54% (payment_cards never occurs in train), retrieval 50%. [I] H's partial tail removal there is not improved by any variant tried; the other DS cap-prone scenarios are covered 71 to 100% by the model.

## 4. Cost model and expected bill (`cost.json`) [F computed from the model, I as forecast]
V(t) = S(t) * (1 + c_def * over + rho * m) + P(r). S(t): A1-S bill of the task-pass; over: non-needed declared tools; m: miss term, (1-kappa) * missed/needed + kappa * [any miss]; rho = sum(A1)/sum(S) - 1 (DS 0.18, gp 0.35 at r = 0.08; 0.29, 0.49 at r = 1), i.e. an all-missed task costs A1's price; P(r): measured predictor call. Central c_def 1.0% of S, kappa 0.5, warm predictor; envelope over c_def 0.4/1/2%, kappa 0/0.5/1, warm/cold. **Validation on H** (model fed H's actual over/miss): DS 0.92 against observed 0.97 (the cache-drift gap of item 5), gp 0.85 to 0.92 (kappa 0 to 1) against 0.85: error about 0.05.
Typical tasks, V/A1 (central; scenario-bootstrap 95%; envelope over cost parameters), share of the oracle gap (1 - V/A1)/(1 - S/A1) in brackets:
| Variant | DS r = 0.08 | DS r = 1 | gp r = 0.08 | gp r = 1 |
|---|---|---|---|---|
| A1-S oracle (reference) | 0.849 | 0.774 | 0.739 | 0.670 |
| `model` (H as run) | 0.92 (0.84 to 1.00; env 0.91 to 1.05) [51%] | 0.86 (0.76 to 0.96) [60%] | 0.88 (0.77 to 1.02) [45%] | 0.81 (0.68 to 0.94) [57%] |
| `model_plus` trigger 0.5 | 0.93 [48%] | 0.87 [60%] | **0.86 (0.74 to 1.01; env 0.83 to 1.05) [53%]** | **0.79 (0.64 to 0.93) [64%]** |
| `model` with a cold predictor | 1.02 | 0.86 | 1.02 | 0.81 |
| `hist` (no model, 3 to 4 declared) | 0.96 (0.86 to 1.04) [25%] | 0.94 [26%] | 0.92 (0.77 to 1.09) [32%] | 0.91 [28%] |
| `retrieve` k = 12 / 16 (no model) | 0.97 / 0.98 [22 / 14%] | 0.91 / 0.91 [40 / 39%] | 0.94 / 0.94 [23 / 24%] | 0.92 / 0.91 [26 / 29%] |
| `core` m = 2 | 1.00 | 0.99 | 0.98 | 0.97 |
Out of fold by scenario (leave one dev scenario out, choose the candidate with the lowest modelled bill on the others): model-based family DS 0.923 (always `model`), gp 0.865 (`model_plus` 0.5 in 11 of 13 folds); no-model family DS 0.972 (`hist`), gp 0.917; all deployable candidates including A1: DS 0.923, gp 0.861 at r = 0.08 (DS 0.867, gp 0.788 at r = 1). [F] Observed H (stored runs, no cache-drift correction) captured 20% (DS) and 58% (gp) of the gap.
[I] **What fraction of oracle value is plausibly capturable**: about 45 to 55% at r = 0.08 and 55 to 65% at r = 1 with a warm model predictor (a typical-task saving of 7 to 14% against A1 at r = 0.08, 14 to 21% at r = 1); 25 to 30% from history alone with no model request. The remaining gap is the predictor call (5 to 7% warm) plus residual misses, not over-declaration. A realised H on DS is likely between the 0.97 observed and 0.92 modelled.
[I] **Is a model predictor worth its call?** Yes if its prefix is warm or r is high: it beats the best no-model rule by 4 points (DS) and 3 to 5 (gp) at r = 0.08 and by 8 to 10 at r = 1, and it is the only variant that reads the catalogue for apps the history has not seen. **No when the prefix is cold at r = 0.08**: the call costs 16 to 26% of the bill and the saving is gone (V/A1 about 1.02). When cold, the no-request `hist` rule is cheaper than the model (DS 0.96 against 1.02, gp 0.92 against 1.02).
Whole bill: the tail is outside this model (the A1 DS runaways are 43% of its bill). H removed most of scenario 37a8675's loop; variants that raise recall do not add to this on the dev tasks.

## 5. Behaviour on unseen apps (test_challenge) [F, I]
AppWorld's test_challenge consists of the tasks that need an API of at least one designated unseen app, Amazon or Gmail (paper, section 3.4; checked: train and dev tasks need only spotify, phone, venmo, file_system and simple_note; todoist and splitwise also never occur; Amazon 75 and Gmail 48 of the 469 definitions); its tasks need more APIs (10.5 against 8.2 on average) and apps (2.0 against 1.5). Test_challenge scenario ids are disjoint from train and dev.
- `model`: unaffected in kind (the predictor reads the catalogue descriptions); its recall on Amazon and Gmail [U]. Dev recall by app of the DS predictor varies 0.82 (venmo) to 0.99 (spotify), so app-dependence is large.
- `core`, `hist`, companions, history prior and naive-Bayes terms: **cannot propose any tool of an unseen app**. Leave-app-out stress test (history without the train tasks needing the app, scored on dev tasks needing it): `hist` recall 0.00 to 0.08 for spotify, venmo, phone; `core` 0.00 to 0.03. They can still supply the seen-app helpers that transfer (date and contacts tools of the phone app, which most tasks use).
- `retrieve`: falls back to catalogue-text BM25 for unseen apps (no prior penalty): leave-app-out recall at k = 16 is 0.45 to 0.71 (app's own tools 0.11 to 0.71) against 0.87 with history. Treat 0.4 to 0.6 recall at 16 declared as the unseen-app figure.
- `model_plus`: the history terms add helpers only; on unseen apps it equals `model` plus a few phone helpers. [I] Dev scoring therefore **overstates** every history-based variant on test_challenge; the model variants are the only ones whose dev figures plausibly transfer, and harder tasks (more needed tools) lower recall further [U].
- A1 and A1-S references transfer unchanged; with more needed tools per task the oracle gap and the cost of misses grow [U].

## 6. Recommendation (proposal, not a decision)
- Exposure default: `model_plus` with trigger 0.5, nb_gamma 0.6, companion_conf 0.9 (recall-favouring operating points beyond it do not pay), predictor = the agent's own model, prompt as in `build_predictor_messages` (AppWorld api_predictor format; 3 train demonstrations); `none` (A1) when the predictor prefix is cold at low r; `hist` as the no-request fallback. Choice of the operating point rests on a modelled objective and a small dev set: [U].
- Parameters (k, w_prior, w_nb, trigger, gamma, thresholds) were set by looking at train leave-one-scenario-out and dev results together in an exploratory grid; the out-of-fold figures above are therefore mildly optimistic for retrieve/hist.

## 7. Limits [U]
Dev only, 19 dev scenarios, designer-seen; recalls of stored predictors come from non-contemporaneous runs with repeated calls; the cost coefficients are weak (c_def 0.4 to 2%, miss costs between per-tool and per-task forms); the model reproduces H within 0.05 only; the tail is not modelled; cache state of the live route unknown.

## 8. What only a live pilot can measure
1. Predictor recall and declared count on train tasks with the deployment model and prompt (including test_challenge-like Amazon/Gmail tasks, if train cannot supply them: [U] how); recall without reasoning output (the stored DS call emits about 570 completion tokens, mostly reasoning; a shorter output would cut the call cost; GLM on OpenRouter emitted 59).
2. Cached share of the predictor prefix across sessions on the real route (warm or cold decides section 4); first-request cache loss of a per-task array against text-appended definitions.
3. Cost per over-declared definition and per miss, with contemporaneous A1, A1-S-like and `model`/`model_plus` arms (provider cache drift is as large as the effects).
4. Whether an unseen-app task is solved with `model` declarations and what a miss costs there; any effect on accuracy (not examined here; no margin chosen).
5. `exclude_scenarios`: train pilots must pass the task's scenario (module honours it; tested).
