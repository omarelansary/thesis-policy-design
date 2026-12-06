# Handover to the independent research advisor: what changed since commit 779cb99 (lead, 2026-12-06)

**Purpose.** The advisor's last known state is commit `779cb99` (2026-12-05 17:49: six independent D6 reviews filed, the lead's synthesis, round 3b delegated to D6) plus the human's later instructions on accuracy preservation, power, budgets and null cached counts (`requirements/intake/2026-12-05-user-methodology-ownership-formulation-margins-nullcache.md`, INT-T-111). This note reconstructs what is consequential from there to `4afc2e8` (2026-12-06 10:12), on branch `v5-groupb` (nothing pushed). It is written for a critical reader who does not have the conversation. It contains no new analysis; every number is taken from a committed file named beside it. Nothing here changes the research direction, and no work was interrupted to write it (nothing is running).

**Labels.** [F] computed or measured in the named file; [R] reported by an independent agent and not re-run by the lead; [I] interpretation; [U] unknown; [P] proposal, not decided; [H] a decision of the human. "Confirmed" below means reproduced by a second implementation or audit, never "validated".

**Standing frame (unchanged).** Thesis question: whether a staged tool-exposure policy (a small changing subset of definitions offered, the rest behind search, optional memory seeding) lowers the average bill at nearly the same accuracy. Working formulation (INT-T-111): accuracy preservation is an essential condition, **explicitly not frozen**; no margin, budget cap, route, primary-versus-constraint choice or final policy has been chosen by anyone. Headline A (pooled ratio of totals) with B (session mean) beside it (WD-046, REQ-U22-08). Estimation-only reporting (INT-T-022). A negative result is still a thesis.

---

## 1. How the scientific picture changed (eight points)

1. **The logs say more about the size of the token term than about the policy.** The FreeInference results of D6 round 3 survive reproduction on the headline: tool definitions are about 5% of the pooled bill (5.1%, 4.8 to 5.4 across null conventions; session mean 11.6%; about 19% at definition size D of 26,000 tokens or more) [F, `inputs/d6-agent/round3c/c5-b1-null-policies-output.txt`; `round3d`]. What did **not** survive is the way round 3 framed it: "oracle ceiling 3.7%" is the direct token term T1 on fixed trajectories for a static hindsight subset, not a ceiling for a changing subset; "negative result for typical regimes" and "do not fund runs" were retracted by D6 itself (round 3b section 2, round 3c section 0).
2. **The accuracy and behavioural terms (T3, T4) remain unmeasured.** Round 3b first called the behavioural channel "not identifiable" (dose-response signs flip between halves); round 3c replaced that by "**imprecise and confounded**" after pooling: dose-response of ln(requests) on ln D +0.088 (SE 0.061); minimal detectable slope at 80% power 0.17 (a 48% change in requests over a tenfold change in D); a 2% criterion would need about 400 times the information; the event study is confounded because a change event, whatever its size, marks a phase of the session (the small-change placebo shifts outcomes almost as much) [F, `round3c/c3-*`]. One contrast clears a Bonferroni threshold for 8 looks (decrease-minus-small-change on completion, z 2.77 against 2.73) and none for the 51 looks actually made; D6 treats it as a hypothesis [F, `round3d/d5-looks-output.txt`]. Consequence [I]: only a designed experiment can speak to accuracy and behaviour; the logs can bound very large effects only.
3. **Cache mutation cost is real but small and architecture-specific.** Tool-definition changes cost 1.0 to 1.3% of the bill under one convention at a time (1.2%, 0.9 to 1.6, null = 0); by harness from 0.12% (Claude Code) to 4.8% (Codex); about 83% of the lost tokens come from events that cannot be appended (removals, size changes, add-and-remove), so for a staged policy the cost is not specific to rewrite-style behaviour [F, `round3c/c4-mutations-output.txt`; WD-131]. An independent replay reproduces the cached share (0.958 against 0.941) and the loss at definition breaks (0.505 against 0.503; 0.79% of input cost) [R, `D6-REVIEW-CACHE-REPLAY`].
4. **The null cached count has no single meaning.** The reproduction only matched when null was read as zero, which the protocol had not stated. The semantics review found a per-provider answer: null = 0 for providers A (50% of requests), B, C, and E outside two weeks; exclude or bound D, F, G, H, I, J, K [R, `D6-REVIEW-NULL-CACHE-SEMANTICS`]. Under that rule the pooled share barely moves (4.8 to 5.4%) but the session mean (10.3 to 12.6%) and the cache lifetime do: cached share after 5 to 60 minutes idle is 0.525 (0.485 to 0.572), not "0.51 to 0.75", and by provider 0.37 (A), 0.69 (B), 0.49 (C), 0.64 (D), 0.74 (E) [F, `round3d` section 2 after D6's own correction of a mixed-convention sentence]. Open: the gateway's normalisation code or the dataset authors, an outward-facing question that is the human's.
5. **Accuracy is the binding constraint on what can be established, and the arithmetic of margins is now explicit.** From the existing paired AppWorld data [R, `D6-REVIEW-POWER-COST`; lead's synthesis; challenge reproduced the bootstrap half-widths to about 0.01]: the 57-task studies resolve accuracy only to about ±0.10 to 0.165; non-inferiority needs 2 to 2.7 times the tasks of an interval half-width; **margins of 0.05 or tighter are not reachable in AppWorld train+dev (pool at most 132 to 147 tasks)**; an estimation-only reading needs far fewer (73 tasks for ±0.10 at success rate 0.9; 170 at 0.7). The bill ratio cannot be resolved below about 15 to 20% at these sizes (19 scenario clusters; simulated coverage 0.81 to 0.92). The break-even identity m ≤ s·g (relative accuracy loss at most relative saving) separates "economic viability" from "accuracy maintained" and can disagree with it in either direction [R, `D6-REVIEW-FORMULATION-MARGINS`, snippet-level external evidence only].
6. **No existing arm is the thesis policy.** The only staged-like arm held (H: a predictor picks up to 20 tools, then A1's surface; tools array constant within a task) had a bill about 1.0 of A1 on two models and lost 0.158 accuracy on MiniMax (interval excludes zero), none on GLM [F, `inputs/groupb/GROUPB-RESULTS.md`]. It tests a one-shot subset, not subset swaps or cache mutation.
7. **A0, the cheapest free test of H on the one route that costs no money, is done** (section 5): no accuracy loss shown (Delta +0.061, +0.009 to +0.123), bill ratio below 1 in point estimate and not resolved (0.82 or 0.93 depending on one runaway task). That is what the prior predicted (document 19 section 0 item 4: "a saving at maintained accuracy is unlikely by prior"); it does not move the thesis position by itself.
8. **Several of the lead's own earlier statements were wrong and were corrected** (section 6): the headline order, the mutation-cost specificity, a covariate-variance claim, a request-count estimator in A0. The process (independent fresh-context review of every substantial step, then a dated correction with the original wording kept) is part of the evidence about reliability.

---

## 2. Decisions and authorizations since 779cb99 (all by the human unless stated)

| Id | Date | What | Rationale as recorded |
|---|---|---|---|
| INT-T-110 (known to the advisor) | 12-05 | D6 continues in the same window; isolated environment, AppWorld vectors, four SWE-chat queries approved; merge of `v5-d6` after audit-4 corrections; no push | concerns are questions, D6 keeps scientific ownership |
| **INT-T-111**, AUTH-071 amendment 2 | 12-05 | Lead owns formulation, margins, power, null-cache semantics, provisional designs and conditional budgets; accuracy preservation an essential condition (not frozen); no margin or budget chosen; no paid or API execution | avoid arbitrary margin/budget; investigate implications first |
| INT-T-112 | 12-05 | Reword the audit text; human installs D6's isolated environment; guard scratch exemption widened for Linux | operations; guard patch proposed by the lead, applied by the human (`1816e56`) |
| **INT-T-113**, **AUTH-072** | 12-05 | Authorise Option A0 and implementation of the staged arm on DeepSeek: at most 2,400 university-API requests, no money, exploratory, at most 3 read-only audit launches | cheapest accuracy look; reuses baselines |
| Not decided (human's) | open | Margin or grid; k; accuracy primary or constraint; route and request cap; opening a held-out split; thesis framing; Options A, B, C of document 19; the dataset-author question; D5 per-task use; the 33 missing KS-120 tasks; supervisor verdict (Q-J31, Q-J32) | |

Two process facts a critical reader may want: the lead merged `v5-d6` into `v5-groupb` (`bdea0f6`) under AUTH-071 amendment 1(e), no push; and three pushes remain the human's (`v5-groupb`, `v5-d6`; the Linux branch needs a force push and is untested on Windows).

---

## 3. Evidence added by D6 (independent owner of cost-side and memory evidence)

| Round | Files (`inputs/d6-agent/…`) | What it established or retracted |
|---|---|---|
| 3b (12-05) | `round3b/D6-ROUND3B-REPORT.md`, `B-DESCRIPTIVE-RESULTS`, `B3-*`, `B7-EXPERIMENT-PROPOSAL` | Accepted reviewers' corrections (ceiling scope, 15.4 GB, "no corpus has 26k tokens" **wrong**: 46 to 48 accounts, 992 to 1,017 sessions). Found its own errors: null counted as zero without saying so; Copilot 93.3% was its own denominator; units. Share rises with D (elasticity +0.80, 0.71 to 0.88, on ln D; −0.29 on ln L); D ≥ 26k: 6% of the bill, 22% of the definition bill, top 5 accounts 54%. Latency +0.6 / +1.1 / +3.9 s at a definition change for prefixes of 10 to 30k / 30 to 100k / ≥100k. Experiment proposal: large-D anchor study (LD) with predictions and falsifiers; B3 predictions B3-4 and B3-5 falsified [F, D6's own outputs; audit 5 re-ran 5 of 6 scripts byte-identical]. |
| 3c (12-05) | `round3c/D6-ROUND3C-REPORT.md` | Headline order restored (A first). Per-provider null rule adopted. Mutation 0.8% withdrawn as an inconsistent convention (1.0 to 1.3%). T3/T4 "sign" claim restated: PS against A1 over five cells: requests fall in 4 of 5 (15 to 37%), prompt tokens fall in 2, output rises in 4 of 5; PS is a structural arm, so not evidence on menu size. Two power statements ("unresolvable", "resolvable with 70 tasks") withdrawn. |
| 3d (12-06) | `round3d/D6-ROUND3D-REPORT.md` | 4,495 and 4,554 events are two windows (weeks 2 to 16 and all 16; week 1 holds 59), not a filter difference as the lead's audit guessed (**the lead's explanation was wrong; correction filed**); D5 is test_normal and is removed from dev medians (20 dev cells: median SD of per-task ln ratio 0.56, ~474 tasks for a half-width of 0.05, ~118 for 0.10; ratio of totals 0.83, ~1,074 and ~268); provider lifetimes corrected; looks counted (51 + 19). |

Integrity: audit 5 of round 3b found **no evidence of loss in a machine restart** (clean worktree, unbroken reflog, five of six scripts byte-identical) and eight corrections, mostly overreach in D6's sizing and the oracle ceiling [R, `D6-AUDIT-5-ROUND3B-INTEGRITY`]. Audit 6 of round 3c (13 findings, none a transcription error; one lead explanation wrong, corrected) [`D6-AUDIT-6-ROUND3C`].

Memory part (unchanged by these rounds, for completeness): `d6-agent/D6-ROUND2-REPORT.md` section 0: rule-written records raise accuracy over no memory for a returning user; only tool seeds (−2,563 units per session) and an overwrite preference file (−661) also lower the bill; model-written notes and summaries do not beat their rule-written counterparts; nothing about real users.

---

## 4. Evidence and proposals owned by the lead

**Independent reviews commissioned (fresh context, briefed with questions not conclusions; all `inputs/d6/D6-REVIEW-*`):** formulation and margins (snippet-level external reading only; FDA/ICH documents were unreadable, so regulatory statements are secondary); round 3b science; power and cost from existing paired data (inline stdlib computations, **no saved scripts**: the guard then refused a scratch write; the lead has not re-run them; the challenge reproduced the bootstrap half-widths); null cached-count semantics. Together with the six already known.

**Document 19, revision 2** (`design/package-v5/19-provisional-experimental-designs.md`): options only. Formulation implemented: paired success difference Delta against a declared grid of margins, pooled bill ratio A with B beside it, break-even shown separately. Options: **A0** (staged arm only against stored DeepSeek A1/K0), A (full paired study at a chosen margin), C (cache architecture and lifetime probe on the university route, about 1,000 requests), B (catalogue dose-response, lower priority). An independent challenge (17 challenges, five changing conclusions; `D6-CHALLENGE-OF-DESIGNS-19-2026-12-05.md`) led to: costs recomputed at 38.4 requests per task-triple; the separate pilot dropped; A0 added; Option C rewritten against probes already held; an exhaustive 3×3 reading grid; estimation-only sizing; D5 per-task figures excluded from planning. The lead's account of which uncertainties need runs is in `D6-LEAD-SYNTHESIS-EXPERIMENTS-2026-12-05.md` (a proposal; the lead corrected it twice after reviews: headline order; the baseline covariate gives about 0.8 to 1.0 of the variance for arm-against-baseline contrasts, not 0.33).

---

## 5. A0: the one new experiment (AUTH-072; `inputs/a0/`; start with `README.md`)

**Design.** Staged stand-in S (= arm H) on DeepSeek-V4.1-Flash, ScaDS (free in money), 57 AppWorld dev tasks, two passes, plus an A1 drift control on 10 tasks; compared with the stored DeepSeek-study baselines (A1 two passes, K0 one pass, PS, CA; run 2026-11-17 to 18). Reading grid fixed in advance: margins 0.05 to 0.20 × (accuracy M/H/U, bill B−/Bu/B+); estimation only; exploratory (dev tasks seen); reference-unit prices (0.2/0.02/0.6) with a list-price view. 1,628 of 2,400 requests; all 57 tasks present in both passes.

**Results [F; recomputed independently from raw traces: every bill and accuracy figure reproduced]:**

| Quantity | Value |
|---|---|
| A, bill ratio S/A1 (57 tasks), with the re-rolled task | 0.818 (0.689 to 1.010); list price 0.813 (0.674 to 1.005) |
| A, counting the refused first attempt of task `37a8675_2` | 0.929 (0.710 to 1.195); list price 0.932 (0.693 to 1.243) |
| B (per-task) geometric mean | 0.817 |
| Delta, success difference S − A1 | +0.061 (+0.009 to +0.123); H 51.5, A1 48.0 successes per pass of 57; flips 3 and 4, so by the study's rule F not distinguishable from noise |
| Grid | accuracy M (lower bound above −m) at all five margins, bill Bu; this label follows from the positive point estimate (half-width about 0.057), not from a narrow interval |
| Successful requests per task | 11.39 against 13.55 (about 16 to 19% fewer); searches 0.47 against 3.6 per task |
| S/K0 | 0.560 (0.444 to 0.715) in reference units; **0.870 (0.670 to 1.205) at list price**: price-dependent |
| S/CA | 0.833 (0.647 to 1.030); list price 0.683 (0.516 to 0.882); accuracy unresolved at margins up to 0.10 |
| S/PS | 1.035 (0.755 to 1.514); Delta 0.000 |

**What it supports [I]:** no loss of accuracy is shown for a one-shot predicted subset on this route; no bill saving is shown. **What it does not:** anything about swaps, cache mutation, long sessions, other models (H lost 0.158 on MiniMax), real prices, or a margin.

**Events during the run (all recorded in `A0-PROTOCOL.md` amendments and WD-132 to WD-134):** the reference-unit cap was raised from 15 to 40 because the harness sums all earlier traces (31.35 units), before any request; a runaway generation loop (a 260,803-token prompt, then HTTP 400) stopped the plan once and led to a dated rule ending such a task as a failed `refused_400` task (the 100,000-token threshold was chosen after seeing the failure; low leverage here; the re-roll of the first attempt is the consequential choice, hence two co-headlines); two analysis bug fixes (control bootstrap over tasks; request counts exclude unbilled HTTP 429 retries, which had made H look 12% rather than 16 to 19% lighter in requests and had produced a spurious "possible drift in requests"). The December period shows about 120 429 retries in H against 1 in the stored A1, and two refusals in about 124 task runs against none in about 285 in November [F]; the cause is [U]. Drift control: 10 tasks, successes 9 against 9 and 10; successful requests ratio 1.00 (0.90 to 1.12); bill ratio 1.52 (0.875 to 1.78) driven by one refused task, 1.08 without it (post hoc); inconclusive for the bill.

Audits: recomputation and claims audit, filed verbatim in `inputs/a0/audit/`; nine claims findings, all applied in `A0-RESULTS.md` revision 2; raw records (1.8 GB, git-ignored, on the human's machine) are covered by `A0-RAW-MANIFEST.json` and a committed copy of the ledger.

---

## 6. Corrections, withdrawals and rejected hypotheses (what is no longer asserted)

| Claim | Who | Status |
|---|---|---|
| Oracle exposure ceiling 3.7% bounds the benefit; "negative result for typical regimes; do not fund runs" | D6 round 3 | Narrowed to the direct token term T1; the rest retracted by D6 |
| "No corpus has a 26,000-token catalogue" | D6 round 3 | **False** (FreeInference 46 to 48 accounts, ~1,000 sessions, 5.6% of requests; concentrated) |
| Session-mean as the relevant headline | D6, lead synthesis, lead's message | **Reversed the human's order**; restored A first, B beside (WD-046) |
| Mutation cost specific to rewrite-style behaviour (1.2%, later 0.8%) | D6, lead | 0.8% was an inconsistent convention; 1.0 to 1.3%; ~83% from non-appendable events |
| Null cached count as zero without saying so; later "imputed" | D6 | Per-provider rule; imputation retired (biased by survivors) |
| T3/T4 sign "PS: requests down, prompt up, output up" generalised from one arm | D6 | Holds in 2 of 5 cells; PS is a structural arm |
| "Unresolvable with any feasible run" / "resolvable with 70 tasks" | D6 | Both withdrawn; depends on arm profile and estimand |
| "Behavioural channel not identifiable", "opposite signs" | D6 3b | Replaced by "imprecise and confounded" (pooled) |
| Baseline covariate gives three times fewer pairs | lead | Wrong: ~0.8 to 1.0 of the variance for arm contrasts |
| 4,495 vs 4,554 events differ by a transition filter | lead (audit 6) | **Wrong**; two windows (D6 was right) |
| "Possible mild drift in requests +5 to +10%" in A0 | lead | Withdrawn: it came from 429 retry rows |
| "A0 first attempt excluded per the DeepSeek rule" | lead | Misapplied; both treatments now co-headlines |
| Predictions B3-4 and B3-5 (round 3b) and S1b-3 (round 3) | D6 | Falsified, reported as such |

No hypothesis in `hypotheses/` changed status in this period; HYP-0017 and HYP-0021 stay `proposed`.

---

## 7. Current position and open uncertainties

**Position.** The thesis question is still open. Token-term evidence says the direct saving from reducing definitions is small in typical regimes (about 5% of the pooled bill, a few percent oracle) and larger in a rare large-catalogue regime (about 19% of the bill at D ≥ 26k, concentrated in a few accounts); the net effect of a changing subset depends on three terms nobody has measured (cache mutation, about 1% in logs; behaviour; accuracy). The only direct staged-like test (A0) shows no accuracy loss and an unresolved bill on a free route with one stand-in arm. Charter and contribution are provisional.

**Largest uncertainties [U].**
1. Whether any design can resolve a 15% bill effect at maintained accuracy within the available pool (≤132 to 147 tasks) and the remaining ScaDS requests (about 23,300 before A0 per the power review, about 21,700 after its 1,628); the arithmetic says estimation-only yes at ±0.10 accuracy, margin-based no below ~0.10 to 0.15.
2. Whether the stored baselines are comparable (weeks old; the route behaved differently in December).
3. Null cached-count semantics for provider A (half of requests) rest on indirect evidence (idle-gap profile, time to first token).
4. Whether a cache-preserving architecture (append) exists in practice; unmeasured except by vendor claims.
5. Real users: the memory evidence is from synthetic worlds; no real-user source.
6. Whether the supervisor accepts the framing (Q-J31, Q-J32).

**What a critical advisor should test first [I].** (a) Whether "accuracy as an essential condition" with a margin-free, estimation-only report is a defensible primary formulation or hides a decision; (b) whether the A0 reading ("no loss shown") is over-read given 6 discordant tasks and a weak baseline; (c) whether the pooled bill headline A is the right estimand given its heavy-tailed sensitivity to single runaway tasks (one task moves A by 0.11); (d) the lead's dependence on subagent reviews whose external evidence is snippet-level and whose scripts were not saved.

---

## 8. Weak parts the lead already knows (to be re-checked, by agreement with the human)
- `inputs/a0/a0-results.json` still contains `cells.*.requests_per_task` that count 429 retry rows; the corrected figures are in `..._ok_only` fields. Not regenerated, to keep the output as produced.
- The A0 co-headline 0.82 / 0.93 hinges on one task; neither is preferred.
- The power review and the formulation review: no saved scripts, snippet-level external reading; the challenge reproduced the bootstrap half-widths, not the full tables.
- The A0 control (10 tasks) is a gross alarm only; the leave-one-out figure (1.083) is post hoc.
- Raw A0 records exist only on the human's machine (hashes committed).
- The memory part has no cross-round summary; round 2 report is the best single source.
- Nothing here has been pushed.

## 9. Source index (all under `design/package-v5/` unless stated)
`inputs/d6-agent/round3b|3c|3d/*-REPORT.md` and output files; `inputs/d6/D6-REVIEW-*.md` (ten reviews), `D6-AUDIT-5-…`, `D6-AUDIT-6-…`, `D6-LEAD-SYNTHESIS-EXPERIMENTS-2026-12-05.md`, `D6-CHALLENGE-OF-DESIGNS-19-2026-12-05.md`; `19-provisional-experimental-designs.md`; `inputs/a0/` (`README.md`, `A0-PROTOCOL.md`, `A0-RESULTS.md`, `audit/`); `requirements/intake/` INT-T-111 to INT-T-113; `ops/DESIGN-DECISIONS.md` WD-129 to WD-134; `ops/AUTHORIZATIONS.md` AUTH-071 (amendments 1 and 2), AUTH-072; `ops/STATE.md`.
