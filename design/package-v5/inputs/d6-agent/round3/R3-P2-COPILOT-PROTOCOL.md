# R3-P2: protocol of study S2, Layer-0 accounting on the GitHub Copilot coding-agent traces (written 2026-12-05 BEFORE the five confirmation days were opened)

Estimation only. Source: Azure Public Dataset release `ghcp-coding-agent-2026` (CC-BY; Liu et al. 2026, arXiv 2608.00101): 301,026 uniformly sampled non-enterprise Copilot agent sessions of 2026-06-01 to 2026-06-07; metadata only (no text, no user or account ids, anonymised model and tool names). Re-downloaded by me into my own `local/copilot/` (sha256 of all seven archives equals the lead's manifest). Labels [F] [P] [I] [U]. No money, no API request.

## Question (mandate items 1 and 2; a second, unseen source for the question S1 asks of FreeInference)
In the largest public log of one production coding agent, how is the bill split between the system prompt, the carried history, tool results and output, how much of it sits in long sessions, how does an idle gap change the cached share, and what does that imply for the share an exposure policy could ever touch? **No tool-definition segment is recorded** (the lead's sample; unknown whether definitions sit inside System), so System share is an **upper bound** for the definitions share in this harness.

## Data split
- **Exploration: 2026-06-06 and 2026-06-07** (weekend; 21,803 sessions, 731,107 calls, 45 shards). Used to write and debug the code and to set the predictions. The lead also looked at a 3,000-session sample of 2026-06-06 (schema, segment types, System size, cached share); recorded in the ledger. Output: `s2-cp-exploration-weekend-output.txt` (**exploratory**).
- **Confirmation: 2026-06-01 to 2026-06-05** (Monday to Friday), opened for the first time by one run of `tools/d6r3_cp_analyze.py` after this protocol is committed. Weekdays differ from weekends, so this is also a test of robustness under a shift.
- Frozen code: `d6r3_cp_analyze.py` sha256 99b782b1dd41368ed9b31772dbcb053d89f51effc73e404711dc5b1fa2416719. No user ids exist, so the bootstrap resamples **shards** (random partitions of uniformly sampled sessions), 2,000 resamples, seed 1, ratio of sums; sessions of one (unknown) user may be correlated [U].

## Accounting
Per call: c* = min(cached, prompt); cost = c*·r + (prompt − c*)·w + 5·completion; grid (r, w) ∈ {(0.1, 1.25) primary, (0.1, 1.0), (0.05, 1.25)}. Prompt segments are ordered by `sequenceId`; the first c* tokens are cached (prefix cache), so each segment's cost is allocated in order, with segment tokens scaled to the provider's prompt tokens. Gap = the call's start minus the previous call's end in the same session (includes tool time).

## Predictions (weekend exploration seen; weekdays unseen)
- **S2-1 (the system block is small):** pooled System share of the bill at (0.1, 1.25) below 8%. **Falsifier:** the interval's lower end above 10%.
- **S2-2 (the carried conversation dominates):** History + FunctionCalls together at least 50% of the pooled bill. **Falsifier:** below 40%. (Exploration 65.6%.)
- **S2-3 (long sessions carry the bill):** sessions of 61 or more calls carry at least 60% of the bill. **Falsifier:** below 45%. (Exploration 71%.)
- **S2-4 (cache):** pooled cached share of prompt tokens between 0.80 and 0.93. **Falsifier:** outside 0.75 to 0.95. (Exploration 0.886.)
- **S2-5 (idle gaps):** in the gap bins 300 to 3,600 s the mean cached share is at most 0.45 and at least 0.35 below the 0 to 30 s bin. **Falsifier:** difference below 0.20. (Exploration 0.30 against 0.91.)
- **S2-6 (shift):** median calls per session on weekdays within ±30% of the weekend median (10). **Falsifier:** outside ±50%.
- **S2-7 (definitions ceiling by length):** the System share in sessions of 1 to 15 calls exceeds that in sessions of 61 or more, with non-overlapping intervals. **Falsifier:** overlapping intervals. (Exploration 7.2% against 3.8%.)
- Reported, not predicted: tool-call frequencies, distinct names, failed-call share, first-call prompt sizes, all grid points, gap shares.

## What I will not conclude
Anything about accuracy or outcomes; anything about harnesses other than this one; a definitions share (only a ceiling); recurrence of any person (no user ids); a net effect of any policy.

## Limits stated in advance
One vendor and harness (Visual Studio family), non-enterprise, one week, anonymised models and tools; the provider's cached count and the (unknown) cache lifetime; write ratio unobservable; shards as clusters approximate session sampling.
