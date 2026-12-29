# Which form of the worked examples Executor gets: result
AUTH-122. Rule fixed before the runs: `ADDENDUM-LESSONS-2026-12-29.md` (its time, 23:15, is wrong: it was written about 23:08, before the first of these runs). 81 runs: 9 development tasks x 3 forms x 3 models, all finished, frozen files unchanged. Nine tasks only; this chooses a form and shows nothing about Executor against other agents.

| Form | Solved of 9: DeepSeek / GLM / gpt-oss | Solved of 27 | Bill per task, thousand units | Bill against "translated", mean of three |
|---|---|---|---|---|
| translated | 6 / 5 / 0 | 11 | 94.0 / 65.9 / 47.9 | 1.00 |
| none | 8 / 7 / 0 | 15 | 97.4 / 71.7 / 63.4 | 1.15 |
| **with search** | 8 / 7 / 3 | **18** | 77.8 / 50.4 / 35.5 | **0.78** |

**Executor gets "with search", on all three models.** It has the most solved tasks, and also the lowest bill. My first translation did hold Executor back, as suspected; without this check the comparison would have been unfair to it. The prediction was right (most solved with search, gain on gpt-oss); DeepSeek and GLM gained as well.

**Fault check of the chosen form (27 runs):** all ended by the agent itself, no program paused, 20 of 380 programs ended with an error (1, 3, 16). The error answers on gpt-oss that were read are faults in the model's own programs (syntax, a field that does not exist); logins work. One kind of task (3ab5b8b) makes up 6 of the 9 failures; its first task also fails with AppWorld's own solution, through Executor and directly alike (seen in the check with `ws28_equal.py`, 29 December). No fault of the connection was found, so nothing was changed.

**Main practice runs:** 90, the same 30 tasks as planned, with this form: `main/FROZEN-main.json`, program `tools/rq/ws28c_run.py`. The plan with the translated examples (`plans-main/`) was never started and is replaced. Predictions and the meaning of each outcome stay as written in the protocol; they were made for the translated form and are not adjusted to these nine tasks.

## Comparable runs
The three forms differ only in the examples: same tasks, models, limits and connection, run within three and a half hours, nothing carried over in the bill. COMPARABLE for the choice of a form; not compared with any other agent here.

## Broken first start of the main runs (30 December, 00:38 to 00:41)
The driver works on two task lists per model at once, so six runs wanted a copy of Executor and three copies existed. Runs without a copy ended before any request to the model and were stored as unsolved; all of gpt-oss was hit. The fault check had one list and could not show it. Stopped by the lead; everything of that start is set aside, unread (`runs-ws28-broken-start`, `main/live-broken-start`), also the few DeepSeek and GLM runs that had worked. Repair: six copies, prepared by the same unchanged program. The frozen files are unchanged. The analysis now refuses runs in which the model was never asked.
