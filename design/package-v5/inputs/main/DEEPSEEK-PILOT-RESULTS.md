# DeepSeek-V4.1-Flash pilot on ScaDS: results (AUTH-042, INT-T-068 and INT-T-070; 2026-11-16)

**What this is:** the feasibility pilot of `DEEPSEEK-PILOT-PROTOCOL.md`: 15 pilot tasks, one pass, four designs, a third model on the free university API. Counts only (`design/package-v5/inputs/main/deepseek-pilot-results.json`, `tools/deepseek_pilot_analyze.py`). **One run per cell, no interval, no ranking, no accuracy-equivalence claim, never pooled with the OpenRouter models.** No dollar figure is given (no price has been named; see the price rule).

## 1. The pass rules (fixed before the run) [O]
| Rule | Measure | Result | Verdict |
|---|---|---|---|
| R1 finished | task-runs finished without a crash or provider error, of 60 | **60 of 60**; request errors 0; 0 HTTP 429 | pass |
| R2 usage and cached tokens | successful requests with the cached-token field absent; model name | **0 of 719** absent; every response names `deepseek-ai/DeepSeek-V4.1-Flash` | pass |
| R3 tool formats | A1 wrong-call share (under 20%); PS tasks with at least two tools declared (at least 90%); CA tasks that ran code (at least 90%) | **2.9%**; **100%**; **100%** | pass |
| R4 caps | share of tasks ending at the cost cap or the 50-step cap, by arm (at most 20%) | A1 6.7% (one task at the step cap), PS 0%, CA 0%, K0 0% | pass |
**All four rules hold: the pilot passed.** The first attempt of cell A1 was an incident (a stalled pacing loop, fixed; protocol, "Incident record"), not a task-run.

## 2. Counts per design [O]
| Design | Tasks | Passed (evaluator) | Requests | Requests per task | First-request prompt (mean) | Prompt tokens | Cached share | Output tokens | Tasks at a cap |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 15 | 10 / 15 | 211 | 14.1 | 4,935 | 4.40 M | 0.84 | 241 k | 1 |
| PS | 15 | 12 / 15 | 175 | 11.7 | 7,824 | 3.06 M | 0.81 | 173 k | 0 |
| CA | 15 | 13 / 15 | 212 | 14.1 | 3,165 | 1.55 M | 0.81 | 413 k | 0 |
| K0 | 15 | 11 / 15 | 121 | 8.1 | 74,985 | 9.99 M | 0.95 | 117 k | 0 |
Total 719 requests in this pilot (719 successful, plus the 7 of the aborted attempt: below the cap of 900). The largest single prompt was 115,765 tokens (an A1 task that ran to the step cap with a very long history, and K0). The largest single reply reached the limit of 16,384 output tokens.

## 3. Shape of the cost against K0, independent of any price [O, with an assumption stated]
Fresh-token equivalents = new input tokens + r x cached input tokens + 4 x output tokens (the factor 4 for output is an assumption, not a price), as a ratio to K0, for several cached/fresh price ratios r:
| Design | r = 0.025 | 0.05 | 0.1 | 0.2 | 0.5 | 1.0 |
|---|---|---|---|---|---|---|
| A1 | 1.43 | 1.26 | 1.05 | 0.83 | 0.61 | 0.51 |
| PS | 1.06 | 0.93 | 0.77 | 0.60 | 0.44 | 0.36 |
| CA | 1.59 | 1.35 | 1.06 | 0.76 | 0.45 | 0.31 |
Reading [I]: on this route K0's prompts are **95% cached**, and the cheaper the cache read, the less K0 costs; so **the order of the designs depends on r**. At r = 0.1 K0, A1 and CA are about level (1.05 and 1.06 of K0) and PS is lower (0.77); at r = 0.2 all three are below K0 (0.83, 0.61, 0.76); at a very cheap cache (0.025) K0 is the cheapest. This differs from the OpenRouter pilot (A1 about 0.35 of K0 at the real prices there) because here K0's cached share is higher (0.95 against 0.84 to 0.90 there), and A1 and CA make more requests and write more output than K0 (A1 241 k and CA 413 k output tokens against 117 k for K0; A1 also needed more new input: 0.72 M against 0.54 M tokens); ScaDS' cache behaviour is its own. With one pass and 15 tasks this is **a shape, not a ranking**.

## 4. What the pilot supports and does not [I]
- **Supports:** DeepSeek-V4.1-Flash on ScaDS can run all four designs on AppWorld with the pinned code, with the cached-token counts the bill needs; no rate-limit trouble at 8 seconds between requests; a full DeepSeek study is **feasible** (about 4,000 requests, free, 8 to 9 hours sequentially).
- **Does not support:** any cost or success ranking; any claim about price (none named); any statement about the OpenRouter models (different route, other cache behaviour, no provider pin); accuracy (10 to 13 of 15 passed per design in one pass; a repeat was not run).
- **Caveats:** the aborted first attempt; the reference-unit ledger is not money; K0's cached share is high, which narrows the apparent gap and is a property of this route.

## 5. Decision for the human (D3)
Run a full DeepSeek study (57 dev tasks, four designs or three, two passes; free; about 8 to 9 hours per pass-sequence; a new AUTH needed), or stop here and report the pilot as a feasibility result? **My recommendation:** run it after the main study, with K0 included (the cache-driven gap makes K0 informative on this route) and with a price named by you (or a stated sweep) for the dollar view. Not started.
