# D6 final report (AUTH-069; branch `v5-d6`; written 2026-11-30 by the independent D6 agent for the lead and the human as final auditors)

Estimation only. Labels: [F] counted or computed from our files, [P] what a page or paper says (page readings are by sub-agents and were spot-audited, see section 6), [I] interpretation, [U] unknown, [A] unverified agent report. "Not resolved" means an interval contains the null. Per model and per source, never pooled. **No money was spent, no provider chosen, nothing pushed or merged.**

## 1. One page summary
**Narrow question:** when a user returns over several sessions, which way of remembering earlier sessions and tool calls, and of writing and updating that memory, lowers the average bill of deciding which tools to offer, at nearly the same accuracy, against no memory and the naive alternatives; and what is the best reuse or tweak of an existing design?

**Answer as far as the evidence goes [I]:**
1. **Key the memory by the task, not by the user.** The kind of task predicts the needed tools on every source I could read (ATRBench, AppWorld train/dev, Momento); a per-user tool list is at or below an equal-size placebo of other users' history (AppWorld, UserToolBench, ATRBench in-domain chance). In the model pilot on ATRBench (DeepSeek-V4.1-Flash, 244 sessions with a non-core gold tool) a text-keyed store of the nearest earlier sessions of everyone (M) raised the share of sessions in which the needed tool ended up named by **+0.25 (+0.21 to +0.30; replicate 2 +0.29)** over no seeds and by **+0.12 (+0.05 to +0.20)** over an equal-size placebo, with harm in 3% of sessions. On GLM-5.3 (partial run, 142 sessions of 284; 6 to 16% of sessions truncated unequally across arms) the same contrasts are +0.26 (+0.20 to +0.33) and +0.18 (+0.07 to +0.28), and +0.20 (+0.14 to +0.26) for M−N without truncated sessions. The user's own domain store (O) beat no seeds (+0.15 and +0.16) but **was not resolved from the placebo** (DeepSeek +0.02, −0.04 to +0.08; GLM +0.08, 0.00 to +0.17, and +0.05, −0.04 to +0.15 without truncated sessions).
2. **Write rule: append-only counts** (V5-R13, and Mem0's 2026 ADD-only). Overwrite and expiry after 10 sessions lose coverage on ATRBench (−0.10 to −0.12 at m = 3); decay over 3 sessions costs 0.04 prequentially; a write gate changes nothing. Staleness rules (V5-R14) could not be tested: no source here has tools that change.
3. **Cold start:** use the own history only when it holds at least 3 same-domain sessions, else the pooled one; it keeps most of the own edge on test sessions (−0.02) and pure pooling wins prequentially. Blend weights are not better; do not tune one on a synthetic source.
4. **Small m (3 to 5), non-core only.** m = 10 loses offline; dynamic m is not resolved.
5. **The bill:** seeded sessions were cheaper in the pilots, **but all of the saving sat in the model's output tokens** (M−N bill-shaped cost per session, DeepSeek −2,569 (−3,937 to −1,145) with an input part of +54; GLM-partial −3,213 (−4,590 to −2,009) with an input part of +14): the model thinks less and searches less when the needed tool is listed. A naming pilot with a long-thinking model cannot tell what the seeds do to V5's whole-session bill, and the group B memory-seed test measured **0.91 (0.80 to 1.02) on MiniMax-M3 and 0.91 (0.76 to 1.06) on GLM-5.3, not resolved**.

**Worth a bill test:** one approach, **S = task-keyed append-only store with a pooled start, m = 3 to 5, seeds at the first task turn**, in a staged test with a placebo arm (section 5; $3 to $4 for the first stop-or-go pass, $24 for 57 dev tasks, $82 for 147 train+dev tasks, all my estimates; it needs the human's money and provider decision, ASK A-2). Expected whole-bill ratio **roughly 0.90 to 1.00 [I]** (no measured basis beyond group B (c)'s 0.91 and an unmeasured cold third), which may not be resolvable by 57 tasks even if real.
**Not worth a bill test:** user-keyed own store beyond the task key; the naive most-used list; overwrite, expiry, dynamic m and blends; model-written session summaries (about 9k tokens per write [P]); fact-retrieval blocks (about 7k tokens per call [P]).
**Unknown [U]:** whether real users repeat task types (every source here is synthetic or curated; the one real-user source, SWE-chat, was not available); whether the saving survives a model that does not think at length; whether the effect on the real session bill is above the pass-to-pass spread of the baseline (3 to 16%).

## 2. V5 against vendors and papers (full table: `MAP-V5-VENDORS-PAPERS.md`; pages in `SOURCES.md`)
| Idea | Who [P] | V5 | Decision here |
|---|---|---|---|
| Append-only memory, no in-place update | Mem0 went ADD-only in 2026 (blog); V5-R13 | same | **reuse**; offline: best write rule |
| Verify a memory against current state before use; expiry 90 days (7 to 180), reset by an upvote not by retrieval | Copilot Memory | V5-R14 (renewal only by a call the seed did not cause) | **reuse**; not testable on our sources |
| Hard size cap on the memory block | Claude Code (200 lines or 25 KB), Letta block limit | seeds are m tools | **tweak**: a small cap on m (3 to 5) |
| Dynamic number of retrieved items | MemToolAgent (peak of the similarity derivative; per-benchmark peak) | none | **tweak**: not resolved offline; dropped |
| Record the tool-call sequence | MemToolAgent, AutoTool (graph) | rule-based record of tools called | **reuse** (no vendor page found records tool calls as memory: only "not found in the pages read"); V5's rule-based write costs 0 model tokens against about 9k (PRefine, Mem0) |
| Retrieved whole entries / fact blocks | MemToolAgent (input tokens 4.3x), Mem0 (about 7k per retrieval) | name-list seeds (about 30 to 250 tokens) | **drop**: too costly for a bill goal |
| Model-written summaries of sessions | PRefine/MPT (8,856 tokens per session) | none | **drop** |
| Key by user | most vendors; V5-R15 "own first" | own first, pool later | **change**: key by task, pool from the start with an own-first rule only when the own history is long enough (cold-start switch) |
| Tool graph guidance | AutoTool; tool graph memory paper (random guidance keeps most of the gain) | none | **not adopted**; supports using a placebo arm |

## 3. Source map (details: `D6A-01`, `D6A-04`, MAP section 5)
| Source | Who uses it | Limits found [F] | Used? |
|---|---|---|---|
| ATRBench (20 synthetic personas, 852 sessions, 74 tools in 6 domains of 7 to 17 non-core tools; one scored label per test session) | lead's review; model pilot P-A | synthetic; templated across personas (65% of sessions share text); personal rules built into test sessions; domain label given | **yes** (offline and model pilot) |
| AppWorld train + dev (147 tasks, 49 templates of 3) | main studies; offline store here | recurrence built in; supervisors differ within a template (no user axis); 41 of 49 templates have identical non-core API sets (twin ceiling: sibling h 0.90) | yes (offline); test splits never opened |
| Momento (161 tasks, 89 users, 26 tools) | the paper (summaries, no tool calls in past sessions) | 72 scored tasks, no intervals, ties in dates; not a top-m measure | offline only: no personal edge |
| UserToolBench (10 personas x 30 rows) | the paper | each row brings its own small toolset; own history below placebo (0.18 against 0.38) | offline only: not a fit |
| SWE-chat | n/a | gated (terms); not accepted | no (ASK A-1 declined) |
| Fable-5 traces, MCP traces v2, HumanMCP, MCP-Atlas, PEToolBench, SyFI TraceLab | various | too small, synthetic, no users, or metadata unreadable | not used |

## 4. Hypotheses and outcomes (`HYPOTHESES.md` status table; per model; counts of rescue and harm)
| | Prediction (before the run) | Result [F] | Verdict |
|---|---|---|---|
| H1 task-keyed store | coverage about 0.5 at m = 3, over in-domain chance | ATRBench test 0.488, +0.244 over chance at m = 3, −0.129 at m = 10; AppWorld h 0.90 (sibling) and 0.32 (cold) | holds at m = 3 and 5; fails at 10 |
| H2 pooled after cold start | within 0.03 of own on test | −0.020 (−0.046 to 0.000) | holds for the cold-start switch |
| H3 write rule | append-only within 0.03 of the best; expiry loses little | append-only best; expiry loses 0.10 to 0.12; decay 3 costs 0.04 prequentially; gate none | append-only stands; the expiry prediction was wrong |
| H4 dynamic m | +0.05 precision | test +0.028 (not resolved); prequential +0.10 precision | not resolved |
| H5 h against h\* | h 0.30 to 0.45 | model pilot h: DeepSeek M 0.39, O 0.31, X 0.29, L 0.10; GLM M 0.42, O 0.34, X 0.28, L 0.11; h\* 0.15 to 0.37 (K = 3) | mixed; M at or just above the top of the range |
| H6 naive list fails | below in-domain chance | ATRBench 0.045 against 0.081; pilot L weakest | holds |
| P-A P1 rescue | O, M +0.05 to +0.15 | DeepSeek O +0.152, M +0.254 (46/9 and 70/8 rescue/harm); GLM-partial O +0.160, M +0.258 (27/8 and 35/4) | holds (M above the range) |
| P2 search avoided (fall of 0.10) | M and O | DeepSeek M −0.127 (replicate 2 −0.090), O −0.061; GLM-partial M −0.075, O −0.050 (not resolved) | M met in one replicate on one model only |
| P3 tokens not resolved | | resolved saving in both models, all in completion tokens | prediction wrong |
| P4 harm below 5% | | DeepSeek 3.7% (O), 3.3% (M); GLM-partial 6.7% (O), 3.3% (M) | holds except O on GLM |
| P5 naive list and placebo within ±0.03 | | X−N +0.131, L−N +0.078 (DeepSeek); +0.075 and +0.059 (GLM-partial, not resolved); O−X +0.020 and +0.084 | the ±0.03 clause fails; the falsifier does not fire; O not resolved from X; M beats X on both |
Limits: synthetic personas; one scored tool per session, named not executed; deterministic TF-IDF search; about 10% (DeepSeek) and 6% (GLM) of answers hit the 4,000-token cap and score as misses (excluding them leaves the contrasts unchanged on DeepSeek); GLM covers 11 of 20 personas, one replicate; the amended prompt tells the model to search only when needed (uninstructed, 37 of 38 smoke answers searched).

## 5. Bill case for the standing approach (full design: `D6B-01-BILL-CASE.md`; nothing run)
- **Test:** AppWorld train+dev (147 tasks, 49 of them cold by construction; tier 1 uses the 57 dev tasks), arms A1 (rerun), S, placebo P, optional naive list; two passes; MiniMax-M3 and GLM-5.3 at the main study's prices (0.24 / 0.048 / 0.96 and 0.70 / 0.13 / 2.2 dollars per million tokens); per model. **GMICloud no longer serves either model, so provider and money are the human's decision (ASK A-2).**
- **Cost [calculation]:** about $3 to $4 for tier 1 pass 1 on MiniMax (a stop-or-go step), $24 for tier 1 (57 dev tasks, 3 arms, 2 passes, both models, with 25% reserve), $82.5 for tier 2 (147 tasks, 4 arms).
- **Expected effect [I]:** whole-bill ratio S/A1 roughly 0.90 to 1.00 (group B (c) 0.91 on siblings, diluted by an unmeasured cold third; it also moves with the cached-price ratio); of the size of A1's own spread (3.3% MiniMax, 6.7% GLM), so possibly unresolvable at 57 tasks and marginal at 147.
- **Falsifier:** S/A1 point estimate at or above 0.97 on both models, or S/P includes 1 with P/A1 at or below S/A1, or success below A1 by more than the flip count. Supported only if S/A1 is below 1 with the interval excluding 1, S/P below 1, and success not lower.
- **Against:** group B (c) already measured sibling seeds (not resolved); the saving in the pilots was in output tokens of long-thinking models; the placebo recovers part of the gain; every source is synthetic and AppWorld has a twin ceiling; no real-user data.

## 6. Audits, asks, budget, next steps
- **Audits (independent sub-agents with their own code; findings applied, logged in `LOG.md`):** (1) D6A-05: all numbers matched; corrections: the P5 falsifier did not fire (I had said it did), P3 wording, P2 only in replicate 1, truncation caveat, non-specific-gain claim withdrawn to "not separable from noise". (2) D6A-01/02/04: headline numbers reproduce; 12 corrections (precision per offered 0.755 not 0.717; AppWorld cannot test a user axis; twin ceiling; UserToolBench claims labelled [S]; blend table reading). (3) MAP and SOURCES: core vendor and paper claims matched; five overstatements corrected; Gemini idle rule, Codex gating, A-Mem token figures and several later-round figures not re-read (still [A]). (4) D6A-06 and D6B-01: GLM numbers all matched; corrections: the 403 retries were 27 automatic calls (not "no probing"); truncation is unequal across arms (N 16%, M 7% of GLM sessions) and O−X shrinks to +0.045 (−0.035 to +0.153) without truncated sessions; the "non-specific gain" is not separable from noise on either model; the 0.92 to 0.96 bill prediction had no derivation and became roughly 0.90 to 1.00; costs are on the old provider's prices.
- **ASKS open:** A-2 (money and provider for the bill test), A-3 (GLM-5.3 returned 403 from 04:04 UTC on 2026-11-30; the GLM pilot is partial). A-1 (SWE-chat) was declined.
- **Budget used:** university API about 5,100 of 40,000 requests (DeepSeek 3,698 logged attempts, GLM 1,348, 75 set aside in the smoke run); each pilot under its 5,000 cap; web: about 13 searches and sub-agent page readings (no cap); public data about 18 MB of 20 GB; money $0.
- **With more time:** (a) finish GLM when access returns and replicate the DeepSeek second replicate; (b) a naming pilot with a model that does not think at length, and on AppWorld; (c) a real-user source (SWE-chat or logs from the thesis's own users) to test whether tasks repeat in kind; (d) tests of staleness (a source with changing tools) for V5-R14; (e) the bill test of section 5 if the human provides the money and provider.
