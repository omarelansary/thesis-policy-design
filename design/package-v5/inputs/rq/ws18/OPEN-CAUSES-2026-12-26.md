# Why version 4 still fails: all 45 failed runs, read
Lead, 2026-12-26 (INT-T-226, AUTH-102). Stored runs, no request. One reader; causes are my judgement [I], counts are [F]. Scripts: `tools/rq/ws18_{open,think,falserefusal,date,stops2,overwrite}.py`. The 60 tasks were partly picked because version 3 failed on them, so the shares do not hold in general.

## 1. The causes
| Cause | DeepSeek (9) | GLM (4) | gpt-oss (32) | Can a policy repair it? |
|---|---|---|---|---|
| Own reading: half of the request forgotten, wrong source, album counted as one song, wrong address, stock not checked | 1 | 2 | 16 | no general repair known |
| **Many equal changes, one per step** (43 songs, 55 files) | 0 | 0 | 6 | **yes, not designed yet** (repair 13) |
| File or folder left behind | 4 | 1 | 0 | none that worked |
| Attachment added a second time: the draft shows none although the thread carries it | 3 | 1 | 0 | no: the app's answer hides it |
| Date guessed, clock not in the list | 0 | 0 | 3 | **yes:** clock always loaded |
| Draft text overwritten without reading it | 0 | 0 | 3 | perhaps; rare elsewhere |
| Stop before the order seen and ignored | 0 | 0 | 2 | perhaps: clearer words |
| Invented values (card numbers, a file with placeholder text) | 0 | 0 | 2 | partly (repair 9) |
| Step limit after a long look for a missing fact | 1 | 0 | 0 | no |

**The main result:** in version 4 the missing tool is no longer the main cause. Of gpt-oss's 32 failures 16 are its own reading. This is why more tools reached did not mean more tasks solved.

## 2. A fault of our own [F]
The refusing stop (part of version 3) answers "nothing has been changed since" although a change ran earlier **in the same step**: it takes note of changes only when the step is over. GLM changes a cart and looks at it in one step.
- Version 4: 8 of 34 refused reads of GLM were wrong, in 3 runs, all solved but with extra steps. One run (`dc5c5c6_1`) looped around it.
- Version 3: 0 of 299 refused reads in 837 plus 180 runs, but the same code, shown by a direct call. **The reported numbers of version 3 are not touched.**
- Repair: a changing call clears the memory at once, not at the end of the step. A change to version 3's part, so it belongs to the next version; version 3 stays frozen.

This explains part of new problem 16 (GLM repeats reads more). Most of the rest (18 refusals) is one run in the known loop (problem 7): the wanted tool was not in its list. It got out after 8 steps by using `tools__call`.

## 3. The clock [F]
Version 3, 279 tasks, gpt-oss, tasks that need the date:
| | Runs | Used the clock | Solved |
|---|---|---|---|
| clock in the start list | 38 | 38 | 21 |
| clock not in the list | 31 | 7 | 5 |

Without it gpt-oss takes a guess: in 9 of the 24 runs that never used it, it names a year of our own time ("today is 2026-12-25 (system date)"). We send no such date; it probably comes from the server's own prompt [I]. The tasks play in 2023. **This backs the repair without a new test.** Comparison of different tasks, so the difference in solved tasks is not its effect; only 5 of 279 runs lacked nothing but the clock.

## 4. Correction: the stop before an order [F]
I reported 5 of 6 wrong carts corrected. My count accepted a removal at any later time. Counted up to the order: **4 of 6** (GLM 2 of 2, gpt-oss 2 of 4). In the other two gpt-oss ordered again at once; it reads the stop like an error ("Possibly need to call again?"). No correct order was lost, as before.
