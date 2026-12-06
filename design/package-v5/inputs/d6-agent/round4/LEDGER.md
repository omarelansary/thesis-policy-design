# LEDGER round 4 (looks at data; status)
Nothing here is confirmatory: every FreeInference account and week, and every AppWorld cell, had been examined by me and by others before (round 3c LEDGER). All rows are estimation or descriptive.
| data | what | output | fixed before the run? | status |
|---|---|---|---|---|
| FreeInference, top-level sessions | start-of-session predictability of L, U, shares, events; splits TIME, ACCOUNT, BOTH; ridge, prediction intervals | `q1-start-predictability-output.txt` | predictors, splits (train = first 12 weekly files; accounts by a salted hash 'r4'), ridge penalty fixed in the script before the run; the idle-gap clipping was a bug fix | exploratory estimation |
| FreeInference | selection analogue: arms, rules, k grid 0.25 to 4, splits | `sel-selection-core0/5/10-output.txt` | k grid, splits, DIST rules, account-history and regression rules fixed before the first run; **post hoc: core sets K = 5, 10; D0 threshold rule; k\* by D0 bin and account dispersion** (added after seeing the K = 0 result) | exploratory; the K = 5, 10 and threshold rows are post hoc |
| FreeInference | recurrence, discovery timing, cross-session coverage vs random, add-only retention | `f2a-recurrence-output.txt` | k in 3, 5, 10, 20 and the timing cuts fixed in the script | descriptive |
| FreeInference | idle returns; DiD after compaction, dropped-turn, tool-result mutations | `q3-recovery-output.txt` | design as round 3b (windows 5 and 5); nine looks, no multiplicity adjustment | exploratory; hint only |
| AppWorld vectors (lead's CSV) | pass-to-pass noise of the same design; arm-over-A1 ratios by pass | `rb-aw-passnoise-output.txt` | no | descriptive check of R7 |
| Lead's files | read only (mandate, principles, brief, F3-lite notes, logging notes, diff of two scripts); no scripts re-run | n/a | n/a | n/a |
Looks I did not take: the first 5 to 10 requests as a predictor of final L (in-execution information); SWE-chat; Copilot; any web source.
