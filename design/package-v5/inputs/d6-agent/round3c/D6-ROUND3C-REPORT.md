# D6 round 3c report (D6 owner, branch v5-d6; 2026-12-05; AUTH-071 amendments 1 and 2)

Labels: [F] computed here from a named output file; [R] taken from an independent report and not re-run by me; [I] interpretation; [U] unknown. Headlines follow WD-046: **A** = total bill over total turns (pooled, ratio of sums) first, **B** = mean of per-session rates beside it. Bill proxy: cached tokens at 0.1, other prompt tokens at 1.25, output at 5 (token units, not money). All numbers are aggregates; units and null policy are named in each line. Code: `design/package-v5/tools/d6r3c_*.py`, run with the isolated environment's Python (`-I`; duckdb 2.0.1, numpy 2.5.5, pandas 3.1.2, pyarrow 26.0.1, zstandard 0.26.0; my scripts need only the standard library, the environment was used for the recount in LOG). Outputs: `c1` to `c5` files in this folder.

## 0. What changed against round 3b, and why
1. **The headline unit is back in the human's order** (A first, B beside it); my "session-weighted figure is the relevant headline" is withdrawn. It answers a different question (a random session), which is the right unit for per-task experiments and the wrong one for a deployment-cost claim.
2. **The null cached count now has a per-provider treatment** (the lead's null-semantics review), shown beside null = 0 and null excluded. The "imputed" variant is retired (it imputes from survivors).
3. **My 0.8% mutation cost was an inconsistent convention** (numerator without the null-cached events, denominator with null = 0). Under one convention at a time it is 1.0 to 1.3% of the bill (section 1.4). The "not dynamic exposure as such" reading is withdrawn for a staged policy.
4. **"Not identifiable" and "opposite signs" are replaced by "imprecise and confounded"**, with a pooled estimate and a heterogeneity test.
5. **Two power statements are withdrawn** ("unresolvable with any feasible run"; "resolvable with 70 tasks"). Power, margins and budgets are the lead's; my B7 is advisory input only.
6. The ledger now itemises the independent reports' data looks and the B4-before-B3 leakage; the log records what I did, including the restart.

## 1. The lead's corrections, one by one

### 1.1 T3/T4 sign claim: **accepted, restated**
"PS: requests down, prompt up, output up" came from the D4-GLM cell. [F] `c1-aw-tokens-output.txt`, PS over A1 (pass 1, matched tasks, ratio of means), five cells (population: AppWorld dev tasks, 57 per cell, 168 in D5; four models/routes):

| cell | requests | prompt tokens (fresh + write + read) | output |
|---|---|---|---|
| D4 GLM (ScaDS) | 0.68 | 1.36 | 1.39 |
| D5 DeepSeek (168 tasks) | 0.85 | 1.03 | 1.34 |
| DeepSeek study | 0.68 | 0.72 | 0.89 |
| main GLM | 0.63 | 0.56 | 1.04 |
| main MiniMax | 1.14 | 1.26 | 1.10 |

Requests fall in 4 of 5 cells (by 15 to 37%) and rise in one (14%); prompt tokens fall in 2, are flat in 1 and rise in 2; output rises in 4 of 5 (by 4 to 39%) and falls in one (11%). The pattern in D4-GLM holds in two of five cells. PS is a **structural arm** (search interface, staged menu, extra turns), not a menu-size contrast, so these ratios are **not evidence on menu size**. What the table supports: T3 and T4 are of the order of ±30% in these arms, their sign depends on the model and harness, and the bill ratio is the net of terms of both signs. Other arms (same file): K0 has fewer requests than A1 in 5 of 5 cells and more prompt tokens in 5 of 5; CA moves prompt down in 4 of 5.

### 1.2 "Unresolvable with any feasible run" and "resolvable with 70 tasks": **both withdrawn**
Both used the median SD (0.64) of the mean of per-task log ratios and the oracle ceiling as an achievable saving. [F] `c1-aw-tokens-output.txt`, 23 arm-against-A1 cells:

| estimand | per-task SD: min / p25 / median / p75 / max | tasks for a 95% half-width of 0.05: median (min to max) | of 0.10 |
|---|---|---|---|
| mean of per-task ln ratios (my B7) | 0.26 / 0.41 / 0.64 / 0.75 / 1.24 | 629 (104 to 2,363) | 157 (26 to 591) |
| ln of the ratio of totals (A; paired bootstrap, SD = SE·√n) | 0.39 / 0.61 / 0.97 / 1.59 / 3.09 | 1,446 (234 to 14,672) | 361 (58 to 3,668) |

The headline estimand has a median 1.6 times the per-task SD and needs about 2.3 times the tasks; in noisy cells (D5, ratio of totals SD 2.1 to 3.1) it is not reachable at a half-width of 0.05 with any plausible n; in low-SD cells (main GLM m, PS, H; SD 0.4 to 0.6) it is about 230 to 470. These are half-widths, not power; the lead's power review is the reference for 80% power and non-inferiority (about 2 to 2.7 times the tasks). **Restated:** whether a few-percent bill effect can be resolved depends on the arm profile and the estimand, from a few hundred tasks to none that is practical; I make no statement that a run is or is not worth funding.

### 1.3 Behavioural channel: **accepted; "imprecise and confounded"**
[F] `c3-b3-pooled-output.txt`, `c3-b3-information-output.txt`; FreeInference, all 267 accounts, 16 weeks (the earlier halves A and B pooled; all accounts have now been seen, so this is estimation, not confirmation).

*Dose-response* (within account x harness, OLS of session outcome on ln median definition tokens, account bootstrap): ln(requests) pooled **+0.088 (SE 0.061)**, half A +0.142 (0.106), half B −0.022 (0.071); heterogeneity z(A−B) = +1.28 (consistent with one common value; the lead's reading is right). Sessions without any definition change: +0.064 (0.053). Mean ln(1+completion): +0.031 (0.073); tool-error rate +0.002 (0.004). The slope is imprecise: **minimal detectable slope at 80% power 0.17, i.e. a 48% change in requests over a 10-fold change of D**. The methodological reviewer's criterion (|eps| below about 2% over D from 2k to 20k) is a slope of 0.0086, so the SE would have to be 20 times smaller, about **400 times the information**. Pooling cannot reach that: the median within-(account x harness) SD of ln D is only 0.08 (D barely varies inside an account), 87% of the information sits in 53 groups from 47 accounts with a within-SD of at least 0.35 (slope there +0.083), and more weeks would not change it.

*Event study* (difference-in-differences against same-harness, same-step-bin control windows; 1,132 clean events, 110 accounts): all events: tool calls per request +0.203 (SE 0.029), session ends within 20 requests +0.134 (0.040), ln(1+completion) −0.052 (0.046), tool-error share +0.027 (0.014). The small-change placebo shows nearly the same shifts (+0.203 and +0.127), so a **change event itself, whatever its size, marks a phase of the session** and the control windows do not match it: confounded. Contrasts against the placebo (joint account bootstrap): increase minus small change: ln(1+completion) −0.009 (SE 0.100), tool calls −0.024 (0.098), tool-error share −0.046 (0.017), ends within 20 −0.109 (0.047); decrease minus small change: ln(1+completion) +0.249 (0.090), tool calls +0.037 (0.101), error share +0.085 (0.060), ends +0.227 (0.127). Three of the eight contrasts are 2.3 to 2.8 SE (decrease minus small, completion 2.8; increase minus small, error share 2.7 and endings 2.3); with eight looks and no prior prediction I treat them as **hypotheses**, not findings (a shrinking block followed by longer output is the one worth a designed test). Strata (all size groups together): by type, remove-only events are followed by +0.375 more session endings within 20 requests (SE 0.097) and +0.163 ln completion (0.055), add-only by +0.077 (0.054) and −0.049 (0.060); by gap before the event, gap under 30 s: endings +0.226 (0.074), tool calls +0.156 (0.047); gap 30 to 300 s: endings +0.028 (0.021), tool calls +0.256 (0.030). Heterogeneity between halves: |z| below 1.9 in all 16 comparisons (4 outcomes x 4 groups), as noise alone would give.
**What it takes:** a within-account estimate precise to 2% needs designed variation of D (a randomised or switchback design with several-fold differences), not these logs. What the logs can still do is bound very large effects (above about 50% over a 10-fold change) and give the sign structure for the lead's design.

### 1.4 Mutation cost: **accepted; 0.8% withdrawn as inconsistent; reconciled**
[F] `c4-mutations-output.txt`. Loss = max(0, previous cached − cached) x (1.25 − 0.1) over the 4,554 tool-definition events (cause `tool_definitions`). One convention at a time (account bootstrap):

| convention | events counted | share of the whole bill | share of the input cost | gap under 30 s (bill) |
|---|---|---|---|---|
| null = 0 (also equals "null current request is a total loss") | 4,554 | **1.2% (0.9 to 1.6)** | 1.3% | 0.6% |
| null excluded (requests dropped from numerator and denominator) | 3,466 | **1.0% (0.7 to 1.5)** | 1.2% | 0.5% |
| per provider (recommended) | 4,475 | **1.3% (0.9 to 1.8)** | 1.4% | 0.6% |
| round 3b: events with both counts non-null, but null = 0 in the denominator | 3,466 | 0.8% | 0.8% | n/a |

So my 0.8% mixed two conventions and was the lowest of the family; **1.0 to 1.3% (1.3% under the per-provider rule) replaces it**. This agrees with the reproduction's 1.04% (null excluded), 1.18 to 1.28% (nulls as loss) and 0.61% (gap under 30 s: mine 0.5 to 0.6%). The 1.15% (excess over an append baseline) is a different estimand. **The replay's 0.79% is not "matched"**: it is an input-cost share, for gaps up to 300 s, against a warm-regularity counterfactual (2,627 breaks over 16 weeks); my nearest quantity (per provider, input cost, gap under 300 s) is 1.0% (0.7 to 1.5); same order, different estimands, and "matches" is withdrawn.

**Events and rates [U].** From the processed tables (duckdb, all 16 weeks) I get **4,554** events under every variant (all have a predecessor with a non-null prompt count; 74 are in nested sessions). I cannot reproduce 4,495 or the reproduction's harness rates (copilot 22, codex 9, hermes 3.5, pi 0.75 per 1,000 requests against my 24.7, 10.1, 4.7, 1.35); the reproduction's own mutation paragraph says 4,554, so both counts appear in one report; restricting to the first 10 weeks does not produce its rates. Asked of the lead in ASKS R3c-A1 (its query or definition), not blocking.

**T2 by event type** [F] (per-provider treatment; types from the exposed name lists; position of the change in the prompt is not observable because names are sorted):

| type | events | share of lost cached tokens | tokens lost per event | share of the whole bill |
|---|---|---|---|---|
| add-only | 1,492 | **16%** | 43k | 0.2% |
| remove-only | 1,836 | 48% | 103k | 0.6% |
| same names, other size | 974 | 29% | 119k | 0.4% |
| add and remove | 252 | 7% | 106k | 0.1% |

About 16 to 17% of the lost tokens come from events an append-only design could avoid in principle; **about 83 to 84% come from events that cannot be appended** (a removal, a size change or both). The harness differences are a type mix: loss as share of a harness's own bill (per provider): codex 7.3% (73% of its events remove-only), copilot 4.0% (50% add-only), openclaw 2.7%, hermes 1.6%, kilo 1.4%, opencode 0.9% (84% same-name size changes), pi 0.7%, claude-code 0.5% (round 3b, null = 0 with non-null events only: 0.12 to 4.8%). The reading "the cost of rewrite-style behaviour, not of dynamic exposure as such" is **withdrawn for a staged policy**: it holds for a policy that only adds (search-deferred loading), not for one that swaps a subset. The money part of "late changes in long sessions are expensive" remains untested.

### 1.5 Null treatment: **accepted; rerun under the per-provider rule beside the others**
Treatment (null-semantics review [R]): null = 0 for providers A, B, C and for E outside the weeks starting 06-28 and 07-05; all other nulls dropped (23,024 requests, 1.9%); `prov_hi` bounds the dropped ones from above by a warm cache (previous prompt, gap under 300 s). My dropped counts match the review's (D 13,828; E bad weeks 3,005; G 5,237; F 456; I 459; K 19). [F] `c5-b1-null-policies-output.txt`:

| quantity | null = 0 | excluded | per provider | per provider, warm upper bound |
|---|---|---|---|---|
| definitions share of the bill, **A pooled** | 5.4% (4.1 to 7.0) | 4.8% (3.7 to 6.2) | **5.1% (3.9 to 6.7)** | 5.1% (3.9 to 6.6) |
| **B session mean** | 12.5% (10.3 to 15.0) | 10.3% (8.7 to 12.2) | **11.6% (9.9 to 13.6)** | 12.6% |
| account equal weight | 9.3% | 8.1% | 9.0% (8.0 to 10.1) | 9.1% |
| request mean | 7.7% | 7.2% | 7.4% | 7.9% |
| oracle ceiling (never-called tools; "other" excluded) | 3.7% | 3.25% | 3.45% | 3.5% |
| cached share of prompt tokens, pooled | 0.942 | 0.976 | 0.951 | 0.951 |
| cached share, gap 5 to 60 min, mean per request | 0.515 (0.476 to 0.559) | 0.715 (0.689 to 0.741) | **0.525 (0.485 to 0.572)** | 0.515 |
| same, token-weighted | 0.541 | 0.767 | 0.548 | 0.541 |
| cached share, first request of a session (per request) | 0.352 | 0.533 | 0.363 | 0.352 |

The bound on the undecided rows moves the pooled share by less than 0.1 point: **the pooled headline (5.1%, range 4.8 to 5.4 over conventions) is insensitive; the session mean (10.3 to 12.6%) and the cache lifetime are not.** The "0.75" end of my lifetime range is withdrawn (it imputed from survivors); the lifetime is 0.52 to 0.55 under the recommended rule. [F] It also differs a lot by provider (gap 5 to 60 min, null = 0): A 0.37, B 0.69, C 0.49, D 0.53 (null = 0; 0.64 excluded), E 0.67; one pooled number hides a factor of two. I accept the per-provider rule as the better reading but note that its evidence for A (half of all requests) is indirect (idle-gap profile, time to first token of null rows); the dataset authors' statement would settle it [R].

**Large-D regime** [F] `c5-regime-output.txt` (by session-median definition tokens D; pooled share with account-bootstrap interval; the "17 to 29%" was a range across bins, not a pooled share):

| D bin | sessions | accounts | null = 0 | excluded | per provider |
|---|---|---|---|---|---|
| 10 to 15k | 3,921 | 128 | 6.2% (5.2 to 7.6) | 5.7% (4.8 to 6.7) | 5.8% (4.9 to 6.8) |
| 20 to 26k | 771 | 60 | 12.6% (10.8 to 14.8) | 10.9% (9.7 to 12.5) | 11.5% (10.0 to 13.3) |
| 26 to 30k | 180 | 27 | 17.1% (13.7 to 21.3) | 14.1% (12.4 to 16.0) | 14.6% (12.7 to 17.1) |
| 30 to 40k | 472 | 27 | 19.2% (15.2 to 24.7) | 16.1% (13.5 to 19.3) | 17.4% (14.3 to 21.3) |
| 40k and over | 333 | 15 | 28.6% (20.5 to 33.4) | 26.5% (19.2 to 30.4) | 27.2% (20.2 to 31.4) |
| **D at least 26k, pooled** (sessions 992, 983, 985) | 985 | 46 | 20.7% (17.1 to 24.5) | **18.2% (15.0 to 21.4)** | **19.0% (15.9 to 22.2)** |

Pooled at D at least 26k, dropping the top 1, 3, 5, 10 accounts by bill (per provider): 20.2, 18.3, 17.9, 17.7% (excluded: 16.6, 17.1, 17.0, 15.9%); account-level median 18.5% (IQR 12.1 to 24.4%, range 6.6 to 50.6%). My excluded figure equals the independent pooled 18.2%; I use 19% (16 to 22) as the headline, 16 to 21% across conventions, 6% of the bill and 22% of the definition bill. **Elasticity on ln D** +0.80 to +0.84 in all conventions (round 3b +0.80; independent +0.79). **Elasticity on ln L: −0.29 (null = 0), −0.28 (per provider), −0.25 (excluded; independent −0.24)**: the difference is the null convention (null rows are cold starts, which are over-represented in short sessions), not weighting; I report −0.28 (−0.32 to −0.24) beside +0.80. Sample restrictions (L at least 5 or 10, nested included) move it by at most 0.03. **Sensitivity** (per provider, pooled share overall | at D at least 26k): r = 0.1, w = 1.25: 5.1% | 19.0%; r = 0.25: 5.4% | 20.9%; r = 0.5: 5.6% | 21.9%; w = 1.0: 5.1% | 19.1%; definition tokens x0.8 (a tokenizer with fewer tokens): 4.0% | 15.1%; x1.25: 6.4% | 24.1%. The tokenizer scale matters most; the cache prices move the share by about 2 points at large D.

### 1.6 Ledger and log: **done** (`LEDGER.md`, `LOG.md`)
Itemised: the six independent reports and the null-semantics report with the data each looked at; the B4-before-B3 leakage (B4 over all accounts at 20:00:59, before the B3 protocol commit at 20:02:04; session-length against D relations of half B were in it; the reviews analysed the same outcomes), so half B was not unseen in the broad sense and "confirmatory" in round 3b was weaker than labelled. The script behind the tokens-per-task table is now committed (`d6r3c_aw_tokens.py`); its first block reproduces `b7-aw-tokens-per-task-output.txt` line for line. The restart: see section 5.

### 1.7 Smaller items
- Copilot: one weekend day (2026-06-06), the day I had explored before; "week" in the round-3b table was wrong. The calls without usable metadata (4.2% of calls, mean 120k prompt tokens) hold **6.6% of the whole bill (7.9% of the prompt cost)**, not "6.6% of the bill's prompt cost" (`b5` output: 0.0661 of the bill; prompt share of the bill 0.834). The weekday rerun did not finish.
- Cancellation in the regime map: the ratios are definition cost over bill, closed form predicted/measured: 0.90/0.84 = 1.07, 0.71/0.72 = 0.99, 0.66/0.62 = 1.06 (`round3/s4-regime-map-output.txt`, null = 0); "1.08" came from the first bin's share (0.134/0.124) and should have been 1.07. Bin ranges are not pooled shares (1.5).
- "K0 about three times the cache read" is 2.4 to 6.2 (K0/A1 cache read over the five cells; `c1`).
- The 4.7% at the top of the ceiling range (3.3 to 4.7%) is the independent reproduction's number [R]; mine is 3.1 to 3.7% (null = 0), 2.7 to 3.25% (excluded), 2.9 to 3.5% (per provider).
- "SWE-chat answers used as given": removed; I used none.
- **Context pressure** was not "untestable"; the logs allow descriptives [F, `c5-regime-output.txt` part 5]: 1,220,848 requests, median prompt 119k, 46.8% at least 128k, 28.6% at least 200k, 5.6% at least 500k tokens. The definitions block over the prompt: median 14.6% below 64k prompt tokens, 9.0% (64 to 128k), 6.0% (128 to 200k), 3.2% (200 to 500k), 0.9% above 500k. Compactions per 1,000 requests by session-median D: 0.2 to 0.5 below 20k, 0.8 at 20 to 30k, 0.5 at 30 to 40k, 1.2 at 40k and over (sessions with a compaction: 1.6 to 4.9% below 26k, 4.0 to 5.0% at 26 to 40k, 1.8% at 40k and over); confounded with session length and prompt size. **Can say:** the block is a large share of the prompt only in short contexts; it is a small share where the window binds. **Cannot say:** whether the block causes compaction, success after compaction, or the margin to the real window (model windows are not in the logs; a public table of windows would be needed, an outside fact I did not look up).

## 2. Optional items I chose
**(a) Within-account design for T3/T4:** done as a statement of what it would take (1.3): not reachable by pooling; needs designed variation of D (several-fold, within task) with the outcomes requests, thinking tokens and success; the logs give the sign structure and the order of magnitude of session-level noise, not the effect.
**(b) Type-resolved accounting for a staged policy** [I; arithmetic on 1.4]: a search-deferred or add-only policy corresponds to my **add-only** events (16% of lost tokens; about 1.8 request-bills lost per event); a staged policy that swaps a subset corresponds to **remove-only, same-name size change and add-and-remove** events (84%; about 4.2 to 4.9 request-bills per event: lost tokens per event x 1.15 over the mean request bill of about 28k units). The oracle saving of about 3.5% breaks even at one swap per about 120 to 140 requests (about one per 100 for the average event of 3.5 bills; the reproduction found about one per 95); the logged rate for all types is one per 270 requests (3.7 per 1,000), set by the harnesses, not by a policy. This says what a swap costs in these logs, not what a policy would do; the rate of swaps a policy induces is the unknown.

## 3. Ranked remaining uncertainties
1. **Accuracy and completion under any exposure policy:** no FreeInference quantity speaks to it; the margin and the formulation are the lead's. Needs a run.
2. **Behavioural channel T3/T4:** imprecise (400 times short of the 2% criterion) and confounded with session phase; sign differs across arms and populations; could change the sign of any net-saving claim.
3. **Transfer of the large-D regime** (46 accounts, 15 above 40k; most tool sets from one account [R]; survivorship at large D untestable; no deployment identifier; the free gateway's population).
4. **Per-event cost of a policy-driven change:** the logged events are harness behaviour, the position of the change in the real prompt is unobservable, and the provider cache behaviour is gateway-specific; the replay's 96% "avoidable" is an upper bound for additions only.
5. **Null semantics for providers D, F, G, I, K and E's two weeks:** bounded (pooled share moves less than 0.1 point; session mean and lifetime do move); the dataset authors' statement or the gateway's normalisation code would settle it.
6. **Event counts and harness rates against the reproduction (4,554 against 4,495; 1.35 against 0.75 per 1,000 for pi):** unreconciled.
7. **Transfer of AppWorld variances** (one task family; heavy tails; ratio of totals): lead's.
8. **Unit:** A and B differ by a factor of 2 (5.1% against 11.6%); both are reported; B is for per-task experiments.

## 4. Scope of each claim
| claim | population | regime | objective | estimand |
|---|---|---|---|---|
| definitions are 5.1% of the bill (4.8 to 5.4 over null conventions); 11.6% (10.3 to 12.6) session mean | FreeInference, 267 consenting accounts, free gateway, mostly open-weight models, 16 weeks | D median 7.7k, session median about 34 requests | money proxy (r 0.1, w 1.25) | A pooled; B session mean |
| 19% at D at least 26k (16 to 22; 16 to 21 across conventions); elasticity +0.80 on ln D | 46 accounts, 985 sessions, 6% of the bill | large catalogues, descriptive | same | pooled by bin; harness fixed effects |
| oracle ceiling 2.7 to 3.7% (hindsight static subset; equal weight per name) | same | typical | T1 only; not a policy bound | ratio of totals |
| cache lifetime: cached share 0.52 to 0.55 after 5 to 60 min (0.37 to 0.69 by provider) | same | idle gaps | cost | mean per request |
| tool-definition changes cost 1.0 to 1.3% of the bill; 83% of lost tokens from events that cannot be appended | same, harness-driven changes | all gaps (0.5 to 0.6% under 30 s) | T2 | loss over the bill, null-convention named |
| T3/T4 are of the order of ±30% in structural arms and of either sign | AppWorld dev, 5 cells | arms are structural | requests, prompt, output | ratio of means |
| the behavioural channel is imprecise and confounded in the logs | FreeInference | within account x harness | T3/T4 | slopes, DiD |
| the bill effect of a few percent: tasks needed range from a few hundred to impractical | AppWorld, 23 cells | per arm profile | half-width, not power | mean of ln ratios or ratio of totals |

## 5. Restart and process record (also in LOG)
After the round-3b final commit the laptop restarted once. I found the worktree clean and no analysis process; the audit found no lost output and that my `LOG.md` had one entry. That log now records every action of this round. I called the Agent tool once earlier in this session (the telemetry-docs check, which finished and was used) and in none of the round-3b or round-3c work; the human twice believed two sub-agents were interrupted and I found none; I did not open earlier transcripts (project rule), so I cannot say what the human saw, only that my files show no sub-agent output. The audit's observation of a temporary task directory created after the restart is consistent with the state checks I ran then (git status, process listing, agent list) [I].

## 6. What my data would need to say about any proposal (the lead owns the proposal)
- A per-arm SD of the bill (ratio of totals), not the median 0.64, should size any bill comparison; the cell table in `c1` is the input.
- Events and rates by type: a policy that swaps costs about 4 to 5 request-bills per swap in these logs; any run should log cache state per request so T2 can be measured rather than assumed.
- A large-D arm needs the share of the bill the block holds at that D (about 19%, 16 to 22) and an intermediate D (10 to 25k, share 6 to 12%) because break-even from P5 is already crossed there.
- The behavioural channel cannot be inferred from the logs to the needed precision (1.3); it needs designed variation of D.
- Latency: time to first token after a definition change rises with the prefix (round 3b: +0.6, +1.1, +3.9 s for prefixes of 10 to 30k, 30 to 100k, over 100k); only a run separates it from load.
