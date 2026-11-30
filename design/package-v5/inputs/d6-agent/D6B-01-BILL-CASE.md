# D6B-01: Phase H, the bill case (a design only; nothing here was run or paid; no provider decision)

**Status:** draft 1, 2026-11-30, written after the DeepSeek half of P-A (D6A-05); **GLM-5.3 results are pending and can change section 1**. Labels: [F] computed from our files, [I] interpretation, [U] unknown. Estimation only.

## 1. Which approach is standing
**S (candidate): a task-keyed, append-only store of the tools that earlier sessions called (non-core tools only), keyed by the text of the new task (nearest earlier sessions of all users, own and others pooled), seeds m = 3 to 5 declared next to the core tools at the first task turn (V5 M2), written after gated successful sessions only (V5-R13), with the staleness and renewal rules of V5-R14.** It is V5's own design with two changes found here: the key is the task text (not the user), and the pool is open from the start (no per-user cold start).
Evidence for [F]: offline, the task kind predicts the needed tools in ATRBench, AppWorld train/dev (h 0.90 with a same-template sibling, 0.32 to 0.37 cold) and Momento (D6A-02, -04, -01); the user key adds nothing beyond the task key except where the generator built personal rules in; append-only counts are the best write rule. Model pilot (DeepSeek, D6A-05): M (the text-keyed store) raised the final hit by +0.25 (+0.21 to +0.30; replicate 2 +0.29) over no seeds and by +0.12 (+0.05 to +0.20) over an equal-size placebo, cut the search rate by 0.13, harmed 3%. Earlier, group B (c) (`groupb/GROUPB-RESULTS.md`): sibling seeds cut searches from 4.1 to 0.8 per task and gave a bill ratio of **0.91 (0.80 to 1.02) on MiniMax-M3 and 0.91 (0.76 to 1.06) on GLM-5.3, not resolved**, 38 tasks, one pass.

**Not standing, and why:**
| Approach | Why it does not go to a bill test |
|---|---|
| User-keyed own store beyond the task key (V5-R15 "own first") | P5 on ATRBench: O − X +0.020 (−0.035 to +0.079), not resolved from an equal-size placebo; AppWorld user_freq h 0.09 (D6A-04; below the placebo because the store is empty for 56% of tasks, and AppWorld has no habit-bearing users, so it is uninformative about the user axis); UserToolBench below placebo (D6A-01). Only on ATRBench test sessions, where rules were built in, is there an edge (+0.11 to +0.13 over equal-size others) |
| Naive most-used list | L gives +0.08 over N, below M and (by point estimate) below the placebo, and costs about 200 more tokens than N (not resolved) (D6A-05); h measured 0.10 |
| Overwrite, 10-session expiry, dynamic m, own/pooled blend | worse than or equal to append-only counts with a cold-start switch (D6A-02 and addendum) |
| Mem0/Letta/Zep-style fact memory, MPT/PRefine session summaries, MemToolAgent | token costs of 4x input (MemToolAgent) or about 8.9k tokens per write (PRefine) against a seed block of about 30 to 250 tokens; they store facts, not the tools called (MAP, sections 5 and 6) |
| SWE-chat and other real-user logs | gated or unavailable (ASK A-1 not accepted); no real-user source was available to me: **this is the largest unknown (section 5)** |

## 2. Expected effect on the bill [I]
- Anchor 1 (measured, group B (c)): ratio 0.91 on siblings (h about 0.66 of declared seeds needed: 128 of 194 [F]); 0.84 and 0.83 (0.75 to 0.95; 0.71 to 0.91) on the 28 sibling tasks outside the pilot. Anchor 2 (arithmetic, `d6a_bill_case.py`, tool-block share only): with h = 0.72 (two thirds of tasks with an earlier sibling) the seeds save 0.2 to 0.3 of the tool-block bill; with h = 0.35 (no sibling) 0.03 to 0.08; below h\* (0.15 to 0.37) they cost.
- **Expected whole-bill ratio S/A1 on a mix of 2/3 sibling and 1/3 cold tasks: about 0.92 to 0.96 [I]** (the group B (c) figure diluted by cold tasks, whose h is half). The effect is below A1's own pass-to-pass spread (3.3% MiniMax, GLM not shown here) and about as large as the half-width of group B (c)'s interval, so **even if real it may not be resolved by 57 tasks**; this is a prediction, stated before any run.
- Anchor 3 (P-A, DeepSeek): the measured cost advantage of M over N was entirely in output tokens of a long-thinking model; the input part was +54 (+41 to +67) per session (D6A-05). [I] That mechanism may not carry to a session of 12 requests with growing context, and the bill test is exactly the check.
- Cache: seeds are declared once per task, after the fixed core prefix, so the prefix stays shared across tasks; the seed block costs fresh input once per task at 1.25 (cache write) and is read at r afterwards (the arithmetic of `calc/memory_seed.py`). A seed set that differs between tasks breaks any prefix sharing beyond the core: group B's H had that limit.

## 3. Planned test (to be run only on the human's word)
- **Source:** AppWorld **train + dev** (147 tasks, 49 scenarios of 3 tasks each; the test splits are not opened; AUTH and the benchmark rule: reporting only). The 57 dev tasks of the main study can be tier 1.
- **Order and store:** for each pass a random task order (fixed by seed); the store holds only the successes of earlier tasks of the same run (prequential), so ≈ 2/3 of tasks have a sibling and 1/3 are cold (exactly 49 cold of 147, one per scenario; stratified reporting). Seeds: nearest earlier tasks by TF-IDF of the instruction, m = 3 (and a second arm with m = 5 only if the budget allows).
- **Arms:** A1 (the main study's fixed surface, no memory; **rerun on the same provider and date as the other arms**, prices and behaviour differ by provider); **S** (the candidate); **P** (placebo: seeds of the same number drawn from random tasks of other scenarios, so the seed block costs the same); optional **L** (naive list). Same harness as group B (pinned copy, strict ledger, step cap 50, per-task stop at $0.75, stops on HTTP 401/402/403).
- **Models and prices to assume [F, from group B; provider to be confirmed]:** MiniMax-M3 0.24 / 0.048 / 0.96 dollars per million tokens (fresh, cached, output); GLM-5.3 0.70 / 0.13 / 2.2. **GMICloud, the pinned provider, no longer serves either model** (group B, 2026-11-24): choosing another provider changes prices and behaviour and is the human's decision (ASK A-2). Per model, never pooled.
- **Passes:** two per arm (A1's pass-to-pass spread is 3.3% on MiniMax, so one pass is not enough to read a 5% to 9% ratio).
- **Cost [calculation; per-task A1 bill from group B: MiniMax $1.332 / 57 = $0.0234, GLM $1.868 / 57 = $0.0328; arms assumed to cost about as much as A1]:**
  | Tier | Tasks | Arms | Passes | MiniMax | GLM | Both + 25% reserve |
  |---|---|---|---|---|---|---|
  | 1 (dev only) | 57 | A1, S, P | 2 | $8.0 | $11.2 | **$24** |
  | 2 (train + dev) | 147 | A1, S, P, L | 2 | $27.5 | $38.5 | **$82** |
  A staged start is possible: tier 1, pass 1 only, MiniMax only, is $2.7 to $4; a stop rule below ends it if S/A1 is not below 1.
- **Resolving power [I]:** group B (c) had 19 clusters and a half-width of about ±0.11; with 49 scenarios as clusters about ±0.07, and a little less with two passes. Tier 1 cannot resolve 0.93; tier 2 might. The estimate stays an estimate: "not resolved" if the interval holds 1 (INT-T-022).

## 4. Falsifier (written before any run)
S is **not worth keeping as a bill design** if, per model (tier 2, both co-primary estimates, cluster bootstrap over scenarios), any of these holds: (a) S/A1 has a point estimate at or above 0.97, or its interval is above 0.9 and the saving in the cold stratum is zero or negative; (b) S/P includes 1 and P/A1 is at or below S/A1 (the saving is non-specific: any three extra tools do it); (c) successes of S fall below A1 by more than the larger flip count F (tasks whose outcome changes between passes). It is **supported** only if S/A1 is below 1 with the interval excluding 1, S/P is below 1, and (c) does not fire, on at least one model, with the other not reversed. A stop rule for staged use: after tier 1, pass 1, if S/A1 on the first model is above 1.0 and P is not above it, stop and report.

## 5. Cases against and unknowns
1. [F] Group B (c) already measured the nearest thing (sibling seeds) and found 0.91, not resolved. The new test adds the cold-start pool, the text key and a placebo; it cannot add power cheaply.
2. [F] ATRBench and AppWorld are synthetic or curated. Recurrence is built in (AppWorld has 3 tasks per template); real users' recurrence is unmeasured: UserToolBench and Momento show no personal recurrence beyond the task type (D6A-01). If real users do not repeat task types, h falls to the cold level (0.32 to 0.37), near h\*, and the saving to zero.
3. [F] The placebo recovered about half of the hit gain in P-A (X − N +0.13 against M − N +0.25 on DeepSeek), so some of any gain is non-specific (X is a domain-matched history of other users, not an empty control; the audit found its seeds hold the gold in 33% of sessions).
4. [I] In P-A the cost advantage sat in output tokens of a model that thinks at length; on a model with short outputs the saving may vanish or reverse (input part +54 tokens per session).
5. [U] GLM-5.3 results of P-A are pending; if they disagree in sign with DeepSeek, section 1 changes.
6. [U] Real-user logs (SWE-chat) were unavailable; a bill test on synthetic recurrence is an upper bound on the effect of the task key.
