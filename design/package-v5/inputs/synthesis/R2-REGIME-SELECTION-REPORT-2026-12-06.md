# Researcher report R2: regime variables and pre-execution selection (2026-12-06)

**Provenance.** Final report of a fresh-context subagent (general-purpose) launched by the lead under AUTH-071 amendment 3 (INT-T-114), launch 2 of at most 6. It was briefed with questions, not conclusions (the brief is summarised in `../../../../ops/AUTHORIZATIONS.md` amendment 3; the full prompt is not stored). Read-only; no API; web searches 6 of 12 allowed, snippet level. The text below is its report **verbatim** (model output; the harness indent is removed); it is evidence of what the researcher reported, **not a verified fact**. The lead has not re-run any of its numbers; its one computation is in `scripts/regime/taskpred.py` (copied unchanged from the session scratchpad). The researcher noticed the lead's round-4 brief to D6 in the repository (`../d6/D6-ROUND4-BRIEF-2026-12-06.md`); it was not told about it. The lead's reading and what is adopted is in the synthesis (`SYNTHESIS-2026-12-06.md`), not here.

---

REGIME VARIABLES AND PRE-EXECUTION SELECTION: report of the independent researcher (AUTH-071 amendment 3). Nothing here is a decision.

Labels: [F] fact in a named committed file, [R] a reviewer's number the lead has not re-run, [O] my own computation, [P-snippet] prior art read at snippet level, [I] interpretation, [U] unknown.

Method and limits:
- I read the D6 round 3, 3b, 3c and 3d reports and outputs, the D6 reviews, documents 04 and 19, the calc outputs, A0, GROUPB and the 2026-11-20 transcript.
- I did one new computation, on the committed AppWorld vectors only (dev tasks, D5 excluded, no held-out split). The script is `/tmp/claude-1000/s/323883559803/scratchpad/regime/taskpred.py`.
- I used 6 of the 12 web searches.
- One shell command was blocked by the guard for containing `..`. I did not route around it and reissued it with absolute paths.

## 1. Regime variables

Here "start" means known at session start, from the prompt, the user, the role or account history. "Mechanism-dep." means the variable changes with the mechanism itself.

| Variable | Known before / start / only during / mechanism-dep. | Evidence | Implication |
|---|---|---|---|
| Baseline definition size D and catalogue size N | **Before (static configuration)** | Variance of ln D is 64% between harnesses, 29% between accounts within a harness, 7% within an account. 82 to 85% of sessions have constant D, and 95% of requests at D of 26k or more sit in sessions that already started there [R, LARGE-CATALOGUE]. Within-(account x harness) SD of ln D is 0.08 at the median; 146 of 341 groups have SD under 0.05 [F, c3-b3-information]. | The strongest known-beforehand variable. The share rises as D^0.8 [F, c5-regime]. |
| D under a policy | **Mechanism-dep.** | A staged policy changes D by design. The share of sessions that change tool count is 14.6% [R]. | Name "baseline D" in any rule. |
| Provider, model, price ratios r, w, o | Before | Provider lifetimes range from 0.37 to 0.74 [F, round3d §2]. Calc D-04 shows the break-evens depend on searches per session, session length and K, "not on the price ratios". The README corrects this as too strong [F, 04-design L123]. | Known, but the price-to-cache mapping is incomplete. Null semantics are unresolved for providers D, F, G, I, K [F, 3c §3]. |
| Harness append vs rewrite | Before, with a gap | Names are sorted, so the position of a change is unobservable [F, B2]. Events retaining at least 0.2 of the cache range from 8% (codex) to 74% (copilot). Loss is 0.12 to 4.8% of a harness's own bill [F]. | Observable as a retention profile, not by name. It decides whether swaps are cheap. |
| Model | Before | H accuracy against A1: -0.158 on MiniMax, +0.009 on GLM, +0.061 on DeepSeek [F, A0 §3; 19 §2]. K0/A1 requests: 0.53 (GLM), 0.59 (DeepSeek), 0.95 (MiniMax) [F, 19 §2]. | The model is known, but its mapping to effect is only known afterwards. This is the cleanest case for calibration. |
| Task type and task text | At start | Per-task effect concordance across 4 cells: see below. | Weakly usable. |
| Memory availability, user identity, role | At start | Own-history top-3 covers 0.58 of later tail tools, against 0.28 for others' history. Own earlier sessions contain 0.915 of a session's tail names, against 0.784 [F, R3-R4, odd half]. | Known. A new account has no seed. |
| Recurrence realised in this session | Only during | 56% of sessions use at least one tail tool [F]. | Predictable in expectation from account history. Realised seed precision h is known only afterwards. |
| Session length L | **Only during** | Median 34 requests, p90 192; 88% of the bill sits in the 34% of sessions with 61 or more requests [F, s1]. Elasticity of the share on ln L is -0.28 [F]. | Not predicted by anything I can see (§3). It drives the share, so it is the key unknown. |
| Requests, searches, tool calls per task | During and mechanism-dep. | Searches per task: A1 3.6, H 0.47 [F, A0]. PS/A1 requests 0.63 to 1.14 [F, 3c]. D-01's break-even n* moves from 12 to 22 to 57 as discoveries per session go 1, 3, 10 [F, calc]. | The most decision-relevant behavioural variable. |
| Behavioural response (T3, T4) | Mechanism-dep. | K0 prompt tokens are 2.3 to 5.3 times A1's. CA output ranges 0.20 to 2.15 times [F, 3d §4]. The FreeInference slope is imprecise (+0.088, SE 0.061), 400 times short of the 2% criterion [F]. | Cannot be read off logs. It needs designed variation. |
| Idle gaps and cache lifetime | Gap: during. Lifetime: before, but poorly documented. | Cached share after a 5 to 60 min gap is 0.52 to 0.55 pooled, 0.37 to 0.74 by provider [F]. The cold-start rate depends on cross-user traffic, not one user [F, 04 §2]. | The gap is not predictable per session. Deployment-level traffic is the relevant variable. |
| Accuracy sensitivity (cost of a missed tool) | Partly at start (task), mostly unknown | No FreeInference quantity speaks to it [F, 3c §3.1]. The AppWorld noise floor is d of about 0.14 [F, aw-vectors]. | No regime evidence at large D. |
| Context window | Before | Not in the logs. 47% of requests have prompts of 128k or more [F]. | A public table would be needed. |
| Swap rate under a policy | Mechanism-dep. | Logged rate is 1 per 270 requests, set by the harnesses. The saving breaks even at one swap per 120 to 140 requests [F, 3c §2b]. | Unknown for a policy. |

[O] Task-level predictability in AppWorld dev. These are 57 tasks, the same in all four cells, so the cells are not independent. They are exploratory and not held out.
- Per-task ln A1 bill is highly concordant across the 4 model/route cells: Spearman 0.67 to 0.87.
- Per-task ln(arm/A1) bill concordance across cells is moderate for K0 (0.26 to 0.43) and CA (0.29 to 0.66).
- For PS (-0.11 to 0.19) and H (-0.10) it is about zero.
- Within one cell, per-task arm effects between pass 1 and pass 2 give Spearman 0.74 to 0.84 for CA but -0.01 to 0.43 for PS.
- A1 task size from another cell predicts the sign of K0/A1 and CA/A1 (Spearman median -0.48 and -0.52). This is partly mechanical: K0 cost is nearly fixed per task, and A1 appears in both the predictor and the ratio.
- Reading [I]: task size is partly predictable from history, but only after a prior run of the same task. The PS and H effects are not predictable per task.

## 2. Mechanisms by information required

| Mechanism | Needs beforehand (static) | Needs at start | Needs only observable during or mechanism-dependent |
|---|---|---|---|
| K0 (static full catalogue) | N, D, window, r | none | Searches per session for the comparison with A1. Behaviour matters (K0 prompt 2.3 to 5.3 times). |
| A1 (search on demand) | N, D, r, search mode (client or server), K | none | Discoveries per session (n* 12 to 57) and L. |
| PS / H (predicted subset) | N, model | Task text. Predictor recall was 0.92 to 0.95 in A0 and GROUPB. | Accuracy per model, which is not predictable. |
| CA (code agent) | Model, harness | Task | Highly variable behaviour (output 0.2 to 2.15). No regime rule is supportable. |
| Memory seeds | Break-even h* (0.15 to "never"; D-02), K, r | Account history, role | Realised h and L. Seed precision is the unknown. |
| Staged swaps | Harness append capability, cache lifetime | Task | Swap rate, remaining L. Shrinking breaks even only after about 240 to 290 remaining requests [R, architectures and cache-replay]. |
| Clearing and compaction | Window, tool-result share (39.8% of prompt tokens) | none | L and prompt size. P4 showed clearing costing x2.06 [F, STATE]. |
| Caching architecture | Provider, TTL, null semantics, harness | none | Idle gaps, cross-user traffic. |

The only quantities known with confidence beforehand are static: N, D, provider, model and harness. The dominant unknowns (L, searches per session, behavioural response, realised recurrence) are not.

## 3. What the committed evidence says about predictability

Found:
- **D from account or harness.** D is set per account and deployment and is nearly constant within a session (above).
- **L against D.** Median L runs 22 to 40 across D bins with no trend [R, LARGE-CATALOGUE Q4]. Low-D sessions in D-varying account/harness pairs are shorter (median 16 against 44), probably subagents or task type [R].
- **Recurrence from account history.** Own history beats others' by +0.30 (0.17 to 0.45) in the odd half and +0.15 in the exploration half [F, R3-R4].
- **Share from D and L.** The closed form predicts the share by length bin to within one point, but "each session predicted from its own D, S0, h, o" [F, R3-R5 §1]. It uses realised L and h, so it validates the arithmetic, not a pre-execution prediction.

Cannot compute:
- Per-session FreeInference and Copilot tables are not committed (local and ignored). I could not compute R-squared of L, share or event count on start-of-session variables.
- By-harness L, and L conditional on account history, are not in the committed outputs I read.
- The lead's round 4 brief to D6 (Q1, Q2) asks exactly this. It is unanswered, and no `round4/` folder exists.
- The fraction of the variance of L explained by D, harness and account is therefore [U].

## 4. Retrospective identification against prospective selection

- **Retrospective.** A regime is defined from outcomes or realised behaviour (for example "D at least 26k", or session length). Problems:
  - The threshold was chosen after seeing the data. The B4 analysis ran before the B3 protocol commit, so half B was not unseen [F, 3c §1.6].
  - A regime defined by realised L is circular, because L responds to the mechanism.
  - Survivorship is untestable [R].
  - The 46 accounts above 26k are concentrated: 229 of 240 tool sets belong to one account [R].
  - It identifies where a mechanism helped, not whether a rule would have chosen it.
- **Prospective.** The rule, its inputs and its threshold are fixed before execution. Inputs must be observable at decision time. It is evaluated on accounts, tasks, weeks or deployments not used to choose it. The outcome is the realised bill and accuracy under the rule, against a default and against the hindsight best (regret).
- **What each establishes as a contribution.**
  - Retrospective: a descriptive regime map, where the definition share and the oracle ceiling are large (5.1% pooled, 19% at D of 26k or more).
  - Prospective: a validated selection rule, or a negative result that none beats the default.
  - The two are different claims; the first does not imply the second.

## 5. Candidate forms of "select beforehand"

| Form | Requires | Existing evidence |
|---|---|---|
| Fixed thresholds from the billing equation (D-01, D-02) | Static N, D, r, and an assumed discoveries and L | P5 on GLM: measured break-even 10 to 30 tools. D-01 overstated deferral's cost at 10 tools (1.29 against 1.03 to 1.06) [F, 04 L105]. Hosted search missed by 2.2 to 7.9 times (D-01h). |
| Conservative defaults | A safe arm per region | Above a few hundred tools deferral is cheaper "under every variant computed" [F, 04 §1.1]. Below about 2k D the share is 0.5%, so nothing is saved [F]. |
| Short per-deployment pilot (calibration) | Pilot tasks on the deployment, an interval, a stop rule | Option A0 and the drift control exist. The pilot fits the supervisor's DSI-style suggestion [F, transcript]. Single-route drift remains. |
| Online and adaptive selection with regret | Repeated sessions, switching cost | None in the repo. Switching costs cache (above). |
| Fallback to default when a variable is uncertain | An uncertainty flag and a default | Null semantics and model-dependent signs argue for it. No test. |

## 6. Where no predictive model is needed [I]
- N or the tool block exceeds the window: forced deferral.
- N above a few hundred tools: deferral is cheaper under every computed variant, so the open issue is accuracy, not selection.
- D below about 5k (share at most 1.4%): expose all, nothing worth selecting.
- Memory seeds for a new account: nothing to seed.
- Never shrink within a session unless remaining L is far above the 240 to 290 break-even.
- Static per-deployment configuration (document 04's S1 and S2), not per request.

A model, pilot or adaptive rule matters only in the middle band: roughly 10 to 60 tools, 5 to 26k D, and uncertain discoveries per session. In typical regimes the pooled ceiling is 3 to 5%, which is below AppWorld's measured behavioural swings [F, R3-R5 §2].

## 7. Prior art [P-snippet]
- Pre-execution routers choose one model per query before running (RouteLLM, Hybrid LLM). Cascades (FrugalGPT) escalate after observing output.
- OOD evaluation: routers lose accuracy on held-out datasets or domains, and simple kNN is more robust (arXiv 2505.12601, 2609.34736, RouterXBench 2602.11877).
- Pre-selecting tools by retrieval: secondary and vendor figures (13% to 43% selection accuracy in RAG-MCP, from Red Hat's summary). An industry model puts the static-list break-even at about 25 to 28 tools, consistent with P5. These are not verified against the original papers.
- Context management: observation masking roughly halves cost against a raw agent (Lindenbauer et al., 2508.21433), but the snippet gives no map of when it pays.
- Caching: "Don't Break the Cache" (2601.06007) found that the strategy maximising cost saving is not always the one maximising latency, and that caching only stable content was most consistent.
- Cost-aware bandits for choosing LLM configurations with regret exist (2608.04333, PromptWise).
- Not found in 6 searches: joint pre-execution selection among tool-exposure, memory and compaction mechanisms.

## 8. What a prospective claim needs, and what the evidence supports
Needs:
- A rule fixed in writing before data, using only inputs observable before execution.
- Evaluation on units not used to define it (account, week or deployment splits, or new tasks).
- Realised bill (A first, B beside it) and accuracy under the rule, against a default and against the hindsight best.
- Pre-declared reading statements and estimation-only reporting.

Existing evidence can support:
- A retrospective regime map. D is static and the share is well characterised.
- Arithmetic break-evens, validated for share given realised parameters.
- Evidence that behavioural variables dominate in AppWorld.
- That model, harness and null conventions change the sign.

It cannot support:
- A validated rule.
- Prediction of L or searches per session.
- Accuracy at large D.
- Effects of a changing-subset policy. H holds its array constant within a task, so A0 and GROUPB cannot test swaps [F, 19 §0.4].

## 9. Open uncertainties
- Predictability ceilings for L, share and event count from start variables (round 4 Q1).
- Held-out performance of any D threshold.
- Model windows, per-tool token sizes and null semantics for five providers.
- The transfer of a free-gateway population to deployments.
- The swap rate a policy induces.
- Comparability of the historical A0 baseline: drift control bill ratio 1.518 (0.875 to 1.776) [F, A0 §5].

## 10. Not checked
- Per-session FreeInference and Copilot tables, SWE-chat and raw data.
- Original papers (snippet level only).
- The reviewers' [R] numbers, which I did not re-run.
- The held-out test split.

Provenance: all files named above are committed under `/home/omar/Documents/thesis-policy-design/design/package-v5/`.
