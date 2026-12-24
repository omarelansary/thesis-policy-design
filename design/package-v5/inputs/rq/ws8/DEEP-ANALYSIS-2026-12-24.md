# Where v0 and v1 gain, lose and get stuck (2026-12-24)

Status: draft by the lead, not audited. **Exploratory:** the questions were chosen after the results were known. Offline, no model request. Development tasks only; the held-out logs were left alone so that they stay a fair test. Scripts: `tools/rq/ws8_deep.py`, `tools/rq/ws8_deep_causes.py`; full output: `offline/deep.txt`, `offline/deep-causes.txt`.

**Names.** v0 = Predict, Search. v1 = Recall, Predict, Search, Check. Bill = new input + 0.08 × cached input + 4 × output tokens. "Returning tasks" are tasks of a kind seen once before. Ratios below 1 are cheaper; brackets are 95% bootstrap intervals over scenarios.

## 1. The answer
1. **Choosing tools is nearly exhausted.** Predictor plus search are 11% of v0's bill on DeepSeek, 6% on gpt-oss and GLM. Even perfect, free knowledge of the tools could remove little more than that directly.
2. **Recall works on a typical returning task on all three models; rare runaways hide it in the total.** See section 3.
3. **The largest avoidable cost found is not tool choice:** the model copies a long login token into about half of its tool calls. See section 4.
4. **Two blockers are outside the policy:** the server sometimes loses the cache, and the same task costs very different amounts from run to run. See sections 5 and 6.

## 2. Where v0's bill goes (92 tasks per model)
| Part of the bill | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| Doing the task (work turns) | 75% | 71% | 67% |
| Login and setup turns | 8% | 17% | 13% |
| Final turn | 6% | 5% | 11% |
| Search | 7% | 2% | 1% |
| Predictor | 4% | 4% | 5% |
| Other (cut answers, text only) | 1% | 2% | 3% |
| *By token type:* new input / cached input / output | 43 / 21 / 36 | 42 / 32 / 26 | 45 / 11 / 44 |
| Turns per task; tool calls per task | 15.8; 42 | 28.1; 26 | 9.4; 32 |
| Median model time per task, seconds | 31 (compact run) | 38 | 24 (compact run) |
| Share of the bill in the dearest 10% of tasks | 28% | 21% | 25% |
| Share of the bill in failed tasks | 15% | 72% | 7% |

- **Over the course of a DeepSeek task** the input grows from 7,000 to 39,000 tokens; the last three fifths of the turns carry 70% of the bill. Long tasks dominate: tasks with 30 or more turns cost about 7 times those with 6 to 11.
- Wall-clock time is not reported as a result: most of it is our own spacing of requests.

## 3. Recall: typical task against total
| Remembered tools / v0, returning tasks | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| Total bill (what is paid; the frozen measure) | 0.888 [0.797, 0.970] | 0.914 [0.815, 1.006] | 1.022 [0.883, 1.250] |
| Typical task (geometric mean of the per-task ratios) | 0.829 [0.755, 0.914] | 0.883 [0.788, 0.977] | 0.893 [0.822, 0.978] |
| Tasks that got cheaper | 72% | 55% | 75% |

- The typical-task figure is not a saving that anyone is billed. It says that the mechanism works and that **runaways are what stops it on GLM.** The frozen reading (supported on DeepSeek only) does not change.
- **Where it helps most:** the cheaper half of the tasks, 0.71 [0.58, 0.82] on DeepSeek, 0.87 [0.70, 1.04] on gpt-oss, 0.88 [0.79, 0.97] on GLM; the dearer half 0.95, 0.94, 1.07, none resolved. Recall removes a roughly fixed cost at the start.
- **Where it is risky on GLM:** when the remembered list lacks a needed tool, 1.19 [0.88, 1.81] (38 tasks); when complete, 0.92 [0.84, 1.00] (54). DeepSeek does not show this pattern (0.77 and 0.93).
- **v1 against v0, all 46 tasks:** typical task 0.912 [0.806, 1.030] on DeepSeek and 0.950 [0.834, 1.110] on GLM; not resolved. On DeepSeek v1 removes 11 points of predictor, search and login cost and adds 5 points of work. On GLM one task with five answers cut at the length limit adds 13 points.
- **Check** on a wrong list: GLM work −56 points, cut answers −16 points. DeepSeek +4 points for asking the predictor, +6 for extra logins, +7 for work, with nothing to repair. Check pays only where runaways exist.

## 4. The login token
AppWorld requires an `access_token` argument of about 155 characters in most calls (53 to 58% of calls). The model writes it out each time. A fit of output tokens on argument length explains 99 to 100% of the variance on DeepSeek and GLM: one token string is about 117 and 108 tokens, on gpt-oss about 79 (rougher fit).
| | DeepSeek | gpt-oss | GLM |
|---|---|---|---|
| Share of all output tokens | 34% | 28% | 37% |
| Share of the bill, all copies (written, first re-sent, then cached) | 13% (18% in the compact run) | 9% | 17% (18%) |

Replacing the token by a short name that the harness fills in would remove most of this without touching the tool list or the cached prefix. **Caveats:** estimated with behaviour unchanged, not tested. It would help the default agent as well, so it is an addition beside the tool policy, not part of its saving. It is partly a property of this benchmark: systems that handle login outside the model do not pay it.

## 5. Blocker outside the policy: lost cache
On 22 December, 6.2% of DeepSeek requests found more than half of their known text missing from the cache, at random (6 to 8% whatever the pause before the request). After about 19:00 UTC this fell to 0 and stayed there through the compact run. gpt-oss: 5.4%, still present when its run ended. GLM: 4.1%, ending about when the server restarted (06:00 UTC, 23 December). [I] This points to the server, not to the policy.
- **Size:** 18% of v0's bill on DeepSeek, 21% on gpt-oss, 13% on GLM (0% and 7% in the compact run). That is larger than most savings we test.
- **Effect on conclusions:** versions were interleaved, so ratios move little. With no lost cache Recall would be 0.911 [0.822, 0.990], 0.908 [0.814, 0.990] and 1.036 [0.887, 1.283]. For *remembered tools and steps* on DeepSeek the interval would then include 1 (0.877 [0.757, 1.012]), so that saving is less secure than remembered tools alone.

## 6. Blocker in measuring: the same task, twice
v0 ran twice on the same 46 tasks.
| | DeepSeek | GLM |
|---|---|---|
| Second run / first run, total bill | 0.777 | 0.901 |
| – with no lost cache | 0.945 | not computed |
| Typical factor between two runs of one task | 1.30 | 1.13 |
| Tasks whose outcome changed | 3 of 46 | 2 of 46 |
| Paired tasks needed to see a 10% saving in the typical task (v0 against v1, 80% power) | about 125 | about 170 |
| – in the total bill | about 350 | about 1,360 |

A 46-task run can therefore show repaired disasters, not savings of 5 to 10%. Improvement by small feedback runs works for the first kind only.

## 7. Success and failure patterns
- **DeepSeek and GLM: the same few tasks fail in every version.** 85 of 92 and 83 of 92 tasks were solved in every run (wrong-memory versions aside). The rest are mostly misread tasks (a wrong amount in `60d0b5b`, a wrong song set in `3ab5b8b`) or long feeds that hit the 50-turn limit (`2a163ab`). Tool choice does not repair these. A failed DeepSeek task costs about 4 times a solved one.
- **gpt-oss: a different problem.** It makes exactly one call per turn (100% of turns); DeepSeek and GLM batch 2 or more calls in about 45% of turns. On the 22 tasks where DeepSeek needed more than 60 calls it solved 2, and 16 hit the 50-turn limit. Of its 52 failures, 31 are finished but wrong; in 23 of those a listed needed tool was never called (against 18 of its 40 solved tasks). [I] It stops too early or runs out of turns.
- **Successful pattern on all models:** few turns, calls in batches, and the tools known before the first request.

## 8. Where to invest
| Option | Room (share of v0's bill; rooms overlap, do not add) | Verdict |
|---|---|---|
| Short name instead of the login token | 9 to 17% on every model | **First.** Cheap to build, no cache risk. Report it separately and give it to the default agent too |
| Stop repeated cut answers and slow loops (GLM) | decides whether Recall pays on GLM: total 1.02 against typical 0.89 | **Second.** A small third alarm |
| Better tool choice, more memory about tools | at most 11 / 6 / 6% direct | Stop here |
| General lessons, a rule per model | none shown | Stop here |
| Misread tasks | few on DeepSeek and GLM | Outside a tool policy |
| One call per turn on gpt-oss | explains much of its long-task failures | A limit to report |
| Repeated work as a small program | work turns are 67 to 75% of the bill | Future work, the largest open area |

## 9. Limits
Exploratory; one benchmark; one server; returning tasks are variants of a known scenario. The login-token and no-lost-cache figures are calculations that hold behaviour fixed. Group comparisons in section 3 are descriptive and small.
