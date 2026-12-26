# What a leaner version 5 would bring: prediction from stored runs
Lead, 2026-12-26, written before anything of version 5 is built or run. Asked by the human. Script: `tools/rq/ws18_predict5.py`. All values are derived; none is a measurement of version 5.

**Assumed version 5:** version 3 plus the stop before an action that cannot be undone, the help after a refused id, and the small defects. No fresh prediction on repeated tasks, no list of other tools.

| Against version 3, all 279 known tasks | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| Runs in which a kept repair would act | 3 (1%) | 17 (6%) | 55 (20%) |
| of these failed: the most that can be won | 0 | 9 (3 points) | 33 (12 points) |
| **Solved, predicted** | **no change** (91%) | **0 to +3 points** (from 85%) | **+4 to +9 points** (from 55%) |
| **Bill, predicted** | **about 0** | **about 0** | **3 to 6% lower** |

## How it was calculated
- **Solved, gpt-oss:** about 21 of the 60 test tasks were affected. Picked by today's version 3 and compared with its old runs: 12 against 8 solved. Picked by the old runs and compared with today's: 12 against 2. That is 18% to 48% of the affected tasks, times their share of 20%. In the 38 runs without either problem version 4 won nothing (16 against 17).
- **Bill, gpt-oss:** runs with a refused id carry 15% of version 3's bill; version 4 lowered the bill of such runs by 41% in the test, partly by chance (picked for going wrong). The stop changed the bill little.
- **Bill, DeepSeek and GLM:** the kept repairs did not act on DeepSeek and in 3 of 60 runs on GLM. What is left of version 4's rise without its two dear parts (+4% [-10, +19] and +15% [-4, +38]) is therefore read as chance, not proven.

## Limits
- gpt-oss's gain may partly come from the two parts that would be taken out; they ran together.
- The affected runs are mostly orders on Amazon. On tasks without orders and ids the gain is near zero.
- **Hard to prove:** between two runs of version 3, 14 of 60 gpt-oss tasks change by chance. To show +6 points about 500 task pairs are needed, +4 points about 1,100; for GLM's +2 points about 2,300.
