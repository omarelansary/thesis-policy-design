# R3-P4: protocol of study S1b, recurrence of called tools by account on the FreeInference Agentic Trace (written 2026-12-05 BEFORE the odd-account half was analysed)

Estimation only. Same source and slim files as R3-P1 (CC-BY-4.0; no message text; 267 pseudonymous accounts, 14 harnesses, 16 weeks; rare names used by fewer than 3 accounts are `other`). Labels [F] [I] [U]. No money, no API request. Names are not printed.

## Question (mandate item 3: does memory of earlier sessions matter, person level)
Does an account's own top-3 tool list cover a later session's tail tools better than the other accounts' top-3 (same harness), i.e. is tool recurrence personal beyond the shared vocabulary of the harness? This repeats S3 (TraceLab, 52 users, built-ins only) on a source with 267 accounts and the tools actually called, including custom and MCP-like tools (named, or masked as `other` when rare). No project ids exist here, so person against project cannot be tested.

## Definitions and split
Accounts are split by the parity of the sha256 of the account id: **even half (137 accounts, 4,885 top-level sessions) = exploration** (`s1b-fi-recurrence-exploration-even-output.txt`, **exploratory**: looked at); **odd half = confirmation**, analysed once after this protocol is committed. Tail tools of a harness = called names outside the 10 most-called names of that harness **fixed from the even accounts only**; `other` excluded; nested subagent sessions merged into their parent. Histories are conditioned on the harness and ordered by session start; seeds = top 3 by number of earlier sessions that used the name; coverage = share of the session's tail names in the seeds; paired difference own minus others per session (both lists non-empty); bootstrap over accounts, 2,000 resamples, seed 1. Frozen code: `tools/d6r3_fi_recur.py` sha256 307585d9b0f67e1fc550b56b355f784064f0040f6de80f54120fe27744969e7c.

## Predictions (set after the even half; the odd half is unseen)
- **S1b-1:** paired coverage, own minus others' seeds, at least +0.08 with the interval above 0. **Falsifier:** point below +0.04 or interval including 0. (Exploration +0.154, 0.102 to 0.216.)
- **S1b-2:** precision of own seeds exceeds that of others' seeds with non-overlapping intervals. **Falsifier:** overlapping intervals. (Exploration 0.363 against 0.223.)
- **S1b-3 (the personal part is the ranking, not the vocabulary):** the share of a session's tail names seen before in the account's own earlier sessions and in other accounts' earlier sessions differ by less than 0.05. **Falsifier:** own exceeds others by at least 0.08. (Exploration 0.857 and 0.861.)
- **S1b-4:** the share of top-level sessions with at least one tail tool is between 0.35 and 0.55. **Falsifier:** outside 0.25 to 0.65. (Exploration 0.45.)

## What I will not conclude
Anything about project-level recurrence, text-conditioned seeds, accuracy, or a bill (S1 gives the ceiling: definitions of never-called tools are about 3.7% of the pooled bill); anything for harnesses with few accounts (not stratified here); the effect of a policy that offers seeds.

## Limits stated in advance
Selection of accounts (a free gateway's consenting users); sessions reconstructed by linking; rare names masked as `other` (the long tail is partly invisible); the core per harness is the 10 most-called names of the even half, a convention; seeds by session count are one rule; sessions do not cross week boundaries, so long projects look like several sessions.
