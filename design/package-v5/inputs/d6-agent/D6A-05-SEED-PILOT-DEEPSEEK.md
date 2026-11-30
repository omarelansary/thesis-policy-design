# D6A-05: P-A seed pilot, DeepSeek-V4.1-Flash (protocol D6A-03 + Amendment 1)

**Status:** results of one model, written 2026-11-30. **GLM-5.3 is still running; its results are a separate note and are never pooled with these.** Estimation only. ATRBench is synthetic. Everything below is under the amended prompt, which tells the model to search only for a tool it needs and that is not listed (an instruction; uninstructed, 37 of 38 answers searched). Labels: [F] computed from our files, [I] interpretation.

**What was run [F].** 284 released test sessions (244 with a non-core gold tool, 40 with a core gold tool); arms N (core only), O (own domain store, m=3), M (label-free text store, 10 nearest learning sessions, m=3), X (placebo: equal-size random sessions of other personas), L (naive list). Replicate 1: all five arms, 2,611 requests. Replicate 2: arms N and M only, 1,087 more requests (total 3,698 of the 4,800 cap; plus 75 set aside in the smoke run, which count toward the 40,000). Outputs: `d6a-seedpilot-ds-output.txt` (the protocol analysis; produced by one run, then a **second run of the same script only to save its output to a file**: the numbers on the key lines are identical), `d6a-seedpilot-ds-cost-ci.txt` and `d6a-seedpilot-ds-misses.txt` (**two exploratory addenda, not in the protocol**, added after seeing the first output: a paired interval for the cost, and a count table of wins and losses; both use the protocol's analysis code unchanged).

## Results on non-core sessions (n = 244; persona-clustered bootstrap, 20 clusters; replicate 1 unless stated)
| arm | final hit | search rate | tokens per session | prompt tokens |
|---|---|---|---|---|
| N | 0.451 (0.415 to 0.490) | 0.963 | 2,925 | 900 |
| O | 0.602 (0.551 to 0.654) | 0.902 | 2,619 | 996 |
| M | 0.705 (0.652 to 0.760) | 0.836 | 2,471 | 971 |
| X | 0.582 (0.520 to 0.645) | 0.902 | 2,819 | 999 |
| L | 0.529 (0.477 to 0.587) | 0.914 | 3,131 | 1,075 |

Paired differences (hit; rescue/harm = sessions arm right and N wrong / N right and arm wrong): O−N +0.152 (+0.098 to +0.204), 46/9; **M−N +0.254 (+0.209 to +0.303), 70/8; replicate 2: +0.291 (+0.237 to +0.343), 77/6**; X−N +0.131 (+0.061 to +0.198), 45/13; L−N +0.078 (+0.026 to +0.132), 34/15; **O−X +0.020 (−0.035 to +0.079), not resolved**; **M−X +0.123 (+0.053 to +0.199)**, 49/19. The 40 core-gold sessions are all hit in every arm (no effect possible; seeds only add 60 to 240 tokens per session there).

## Predictions of D6A-03 against the result
| | prediction | observed [F] | verdict |
|---|---|---|---|
| P1 rescue | O and M each +0.05 to +0.15 over N; falsifier both below +0.03 | O +0.152, M +0.254 / +0.291; N's hit 0.45 (< 0.85) | **holds; M above the predicted range** |
| P2 search avoided | fall of at least 0.10 for O and M; falsifier below 0.05 | O −0.061 (−0.114 to −0.013), M −0.127 (−0.167 to −0.084); replicate 2 M −0.090 | **M holds, O does not reach 0.10 (above the falsifier line)**. The search rate stays 0.84 to 0.96 in every arm even with the instruction |
| P3 tokens | M vs N not resolved; with 250-token definitions the seed arms cost more unless h > h\* | tokens −454 per session (M); cost (r = 0.05) M−N −2,569 (−3,937 to −1,145), replicate 2 −2,601 (−3,746 to −1,571); with definitions scaled to 250 tokens still −2,030 (−3,399 to −624) | **prediction wrong in direction**: the seed arm is cheaper, and stays cheaper after the scaling. See the next section for why this does not carry over to V5's bill |
| P4 harm | below 5% for O and M; falsifier 8% or more | O 3.7%, M 3.3% (replicate 2: 2.5%) of non-core sessions | **holds** |
| P5 naive list and placebo | L−N and X−N within ±0.03 and below O−N, M−N; falsifier X or L at or above O or M | X−N +0.131, L−N +0.078; **O−X +0.020 not resolved** | **fails for O against X** (X is as good as O); holds for M (M−X +0.123) and L is below both |

Measured seed use [F]: h (share of offered seeds named in the final list) O 0.314, M 0.390 (0.358 to 0.426), X 0.292, L 0.102; the gold tool was among M's seeds in 133 of 244 sessions and named in 119 of those. The offline h\* range for K=3 was 0.15 to 0.37 (`calc/memory_seed.py`), so M's h is above it and O's is inside it. [I] The h in this pilot is a measure of naming, not of the tool-block bill, and the comparison with h\* ignores that the model names at most 3 tools.

## What the cost result does and does not say
- [F] Where the cost saving comes from (`d6a-seedpilot-ds-cost-ci.txt`): M−N, replicate 1: output part −2,623 (−3,991 to −1,200) and input part **+54** (+41 to +67); with definitions scaled to 250 tokens the input part is +594. **All the saving is in completion tokens.** The seeded prompt is a little longer than N's.
- [I] DeepSeek-V4.1-Flash writes long reasoning before its answer (about 2,000 completion tokens per session in N (tokens per session minus prompt tokens)). When the needed tool is listed, it reasons less and avoids part of the second request. That is a property of this naming task with this model (and its output price weight 5), not the effect V5 asks about (tool definitions in the prompt prefix across a whole multi-turn session). **I make no claim about V5's bill from this table.** What it supports is narrower: seeding a likely tool shortens the model's work to find it. The same outcome would need to be checked with a model that does not think at length, and on the real session bill (Phase H).
- [F] The placebo shows the same direction but weaker: X−N cost −958 (−2,138 to +182), not resolved; O−X −992 (−1,987 to +53), not resolved; M−X −1,611 (−2,475 to −795), resolved.

## Where the seeds win and lose (Phase G; `d6a-seedpilot-ds-misses.txt`)
- [F] M, replicate 1: gold among the seeds in 133 sessions: 51 rescued, 1 harmed, 13 still missed, 68 hit by both. Gold not among the seeds in 111 sessions: 19 rescued, 7 harmed, 51 missed by both. So **most of the gain comes from sessions where the seed contained the gold tool**, but there is a net gain of +12 sessions (+0.11) even where it did not.
- [F] The placebo and the naive list show the same kind of net gain with the gold absent: X +10 net in 164 sessions (+0.06), L +13 net in 211 (+0.06). [I] Showing any three extra tools (a longer list, more query context) seems to raise the hit a little, independent of whether the seeds are right. This is a non-specific part of the gain and is a reason the placebo X, not N, is the control for the size of the specific effect.
- [F] Run-to-run noise: for the same session and arm, the hit differed between replicate 1 and 2 in 34 of 244 sessions (0.139) for N and 15 (0.061) for M. Temperature 0 does not make this route deterministic. Single sessions are not interpretable; the contrasts are over 244 sessions.
- [F] M's harm cases are 8 (rep 1) and 6 (rep 2) of 244; 7 and 5 of those had gold not among the seeds, so a harm here is mostly the model picking a seed instead of searching for a tool that was not there (not checked by reading the answers; [I]).

## What this changes for the narrow question
1. [F, one model] A **text-keyed store over the nearest earlier sessions of everyone (M)** beats no memory and beats an equal-size placebo on whether the needed tool ends up named; the **user-keyed own store (O) is not resolved from the placebo (X)** though both beat no memory; the naive most-used list (L) is worst of the seeded arms and adds tokens. This agrees with the offline results (D6A-02, D6A-04): the task key carries the information, the user key adds little.
2. [F] Harm is small (about 3%) for the task-keyed arms.
3. [I] The gain to the bill depends on how the model spends its output, and this pilot cannot separate that from V5's tool-block saving. Phase H must measure the whole session bill on the benchmark with a cache-priced model; a naming pilot cannot decide it.
4. Next: GLM-5.3 results (separate note); then Phase H design. Falsifiers of the H-set: H1 and H6 stand; H3 (append-only) not tested here; the P5 falsifier fired for O against X, so "the user's own history helps beyond others' history" is **not supported** on this source (and ATRBench is the source where personal rules were built in).

## Limits
Synthetic personas and a benchmark-given domain label for O and X; one gold tool per session, scored as named, not executed; the harness search is a deterministic TF-IDF; one model; output-heavy reasoning model; free route and time of run; the amended prompt tells the model how to search; two replicates only for N and M; the interval is over 20 persona clusters, so it ignores run-to-run noise beyond what resampling captures.
