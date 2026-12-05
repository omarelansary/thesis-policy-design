# B3 protocol: observational look at the behavioural channel (T3 trajectory length, T4 per-request content) in the FreeInference trace (written 2026-12-05 BEFORE half B was analysed)

Estimation only; non-causal by design. Source and slim files as R3-P1 (CC-BY, no text; 267 pseudonymous accounts). Labels [F] [I] [U]. No money, no API request. Code: `tools/d6r3b_fi_b3_behaviour.py` sha256 576dad3d7051693e3b52ba933a3c525068ee7004cd8492004ea9632843e460ac (the file that produced the exploration output; unchanged since). Split: accounts by parity of sha256 of "b3|" plus the account id; **half A = exploration** (`b3-exploration-A-output.txt`, looked at); **half B = confirmation**, run once after this commit. This split is independent of the parity split of S1b (different salt), but every account already contributed to S1, so the confirmation is of a new question, not of new data.

## Question
The methodological review asks whether menu size changes trajectories or per-request content (the sign of T3 and T4), a question I earlier declared unidentifiable from logs and did not look at. Two observational designs, both associations:
1. **Event study** at tool-definition changes inside a session (windows of 5 requests before and 5 from the event, clean of other changes, idle gap under 300 s), difference-in-differences against control windows from sessions without a change (same harness and step bin). Groups by the size change of the definition block: increase (post/pre ≥ 1.2), decrease (≤ 1/1.2), small change (the placebo: the prefix is changed but the size hardly). Outcomes: ln(1 + completion tokens) per request; tool calls per request; tool-error share of calls; session ends within 20 requests of the event.
2. **Dose-response** within account × harness (and × first model): slope of session outcomes on ln(median definition tokens).
**What would change my mind** about the "no large behavioural effect at logged D" reading: a placebo-contrast for increases that excludes 0 with |point| ≥ 0.10 for completion tokens or tool calls, or a within-account slope of ln(requests) on ln D that is negative with an interval below 0 (a smaller menu lengthening sessions would be the sign the reviewer's mechanism needs the other way round).

## Predictions (set after half A; half B unseen)
- **B3-1:** increase minus small change, for ln(1 + completion) and for tool calls per request: |point| < 0.10 and both intervals include 0. Falsifier: either interval excludes 0. (A: −0.036 (−0.208 to +0.193); −0.010 (−0.163 to +0.247).)
- **B3-2:** increase minus small change, tool-error share and end-within-20: both points negative. Falsifier: either point ≥ 0. (A: −0.061 (−0.110 to −0.024); −0.132 (−0.263 to −0.008).)
- **B3-3:** decrease minus small change: at least 3 of the 4 points positive. Falsifier: 2 or fewer. (A: all four positive, all intervals include 0.)
- **B3-4:** within account × harness, slope of ln(requests) on ln D at least +0.05 with the interval above 0. Falsifier: interval includes 0. (A: +0.142 (+0.042 to +0.439).)
- **B3-5:** slope of mean ln(1 + completion) on ln D has a negative point. Falsifier: point ≥ 0. (A: −0.055 (−0.152 to −0.017).)
- **B3-6:** slope of the tool-error rate on ln D: |point| < 0.01 with the interval including 0. Falsifier: |point| ≥ 0.01 with the interval excluding 0. (A: −0.002 (−0.019 to +0.004).)

## What I will not conclude
Any causal effect of menu size; anything about accuracy, success or abandonment (the logs have no outcome; sessions that fail before a request leave no trace); anything about append-capable architectures (all harnesses here rewrite or the provider re-prefixes; see B2); anything for catalogues not in the logs.

## Limits stated in advance
Changes in the tool set coincide with phase changes of the work (plan to act, start or end of a subagent, MCP server connect), which the small-change placebo only partly absorbs (the placebo's own DiD is positive for tool calls, +0.17, and for ending within 20 requests, +0.15); D varies little within an account-harness (7% of the variance of ln D), so the dose-response is identified from few groups (197 in A); event counts per account are concentrated.
