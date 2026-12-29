# v5 + programs with the smarter search: 90 practice runs
Plan and prediction: `PROTOCOL-PRACTICE-2026-12-28.md`. Program `tools/rq/ws27_practice.py`, numbers `summary-practice.json`. 30 practice tasks x 3 models, against the same agent without the smarter search on the same tasks (`../ws24/`). Bill in thousand units per task, nothing carried over between sessions.

| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| solved of 30, with / without | 28 / 28 | 24 / 27 | 21 / 21 |
| bill per task, with / without | 52.6 / 50.4 | 34.8 / 34.1 | 25.4 / 28.8 |
| bill, difference % | +4 [-12, +26] | +2 [-23, +21] | -12 [-20, -0.4] |
| searches by meaning in 30 tasks | 32 | 19 | 7 |
| tasks in which it was used at all | 9 | 6 | 3 |

- **By the rule: passed, at its limit.** No fault, all 58 searches answered in the joined order, 73 against 76 of 90 solved (the rule allows 3 fewer).
- **No improvement is shown.** The prediction held: bill within 15%, solved within 3 on each model.
- **The differences are mostly chance.** Nine tasks changed their result; in eight of them the new search was never used. The same holds for gpt-oss's lower bill: 7 searches in 30 tasks cannot explain 12%, although the interval stays below 0.
- [I] This also shows how much one run per task varies: with nearly the same agent, 6 of 30 results changed on gpt-oss.

**Consequence.** The smarter search may enter a later version. The claim is: "a stronger search was built in and tried; the policy searches in few tasks, and no difference was seen". Not: "it improves the policy". The version measured on the 168 tasks is the one without it.

## Comparable runs
COMPARABLE with the remedy the check names (`compare_check.py`): same tasks and models; the shares of text found in the server's memory differ, so the bill with nothing carried over is used. The plan said "of the same day"; GLM's runs were a day later than those it is compared with, because the server limited requests.
