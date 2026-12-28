# All problems: state, root causes, what is left and why
Kept by the lead; one place, updated whenever a cause is found, refuted or closed (INT-T-216, AUTH-097). Last change 2026-12-26. Repairs: `REPAIRS.md`. Version 4 was built and tested (WS18); version 5 is built, frozen and tested beside version 3 on 60 practice tasks (WS20): gpt-oss 36 against 29 solved and a lower bill; DeepSeek and GLM about the same solved and probably some percent dearer (`ws20/RESULTS-2026-12-26.md`).

## 0. Status board (read this first)
**28 December:** the final test on 276 untouched tasks is done (`ws21/RESULTS-2026-12-28.md`). It tested version 5 as a whole: cheaper than the default with more solved tasks on all three models. It did not test single repairs, so the states below stay as they are.

State on 2026-12-26, after the short test of version 4, the searches of the same day and the reading of all 45 failed runs of version 4 (`ws18/OPEN-CAUSES-2026-12-26.md`). **No problem is solved; that needs untouched held-out tasks.** Repairs: `REPAIRS.md`.
Failed runs of version 3, 279 tasks, as DeepSeek / GLM / gpt-oss (practice and part 1 together).

### 0a. Open and repairable
| No. | Problem | Failed runs | Root cause | What version 4 showed | Repair now | Next step |
|---|---|---|---|---|---|---|
| 1 | Needed tool never found | 3 / 7 / 75 | the list looks complete; gpt-oss hardly searches | names in view: nowhere in view 26 to 7 runs, not more tasks solved, bill +3.5 to 5.4% | names in view without arguments; own texts and search stop failed their tests (`ws19/RESULTS-2026-12-26.md`). **New part of the cause:** the search was silent about tools the agent already has (searched for in 20 of 339 runs of gpt-oss, 9 of DeepSeek, 0 of GLM); it names them now, 41 of 41 in the replay | WS20: tasks of this group 6 against 3 of 9 on gpt-oss, equal on the others; the names do not make DeepSeek and GLM look around more (`ws20/WHY-DEARER-2026-12-26.md`) |
| 1b | The clock, most missed tool | part of 1 | not in the list; then the date is guessed | same | always loaded | **backed by stored runs**, no test needed |
| 6 | Steps run out on many equal changes | 0 / 0 / 16 | gpt-oss sends one call per step on every server tried, also with `required` | **6 of its 32 failures, the largest repairable cause left** | a list in `tools__call` (13): used in 75 of 95 stored steps, no more wrong changes than one by one. Built: every item is tried, finished items are named | **eased (WS20):** a list in 28 of 28 such runs of gpt-oss, runs at the limit 5 to 1, steps 1,323 to 813; solved in this group 7 against 6 of 15 |
| 4 | Ordered with other things in the cart | 0 / 6 / 12 | the call does not show what it acts on | 4 of 6 wrong carts corrected (not 5) | keep the stop; it now says which items the agent did not add: 18 of 18 against 15 on stored stops | **eased (WS20):** foreign items cleared after 15 of 15 stops; tasks with a full cart: gpt-oss 7 against 4 of 12, GLM 7 against 5 |
| 3 | Made-up ids | 0 / 1 / 23 | the refusal does not say where ids come from | runs with a refused id 17 to 4 | keep | none before the next full run |
| 9 | Our own silent faults | rare | an unknown field or page size was not reported | code tests passed | keep | none |
| 9b | Five rows taken as all (new, from 10) | 11 runs of gpt-oss in WS20, all failed | list asked for without a page size, the default of 5 comes back full | - | proposed: fill in the tool's largest page size. **Not a general cause:** other tasks -0.05 [-0.22, 0.12] | parked: not tested, needs a yes |
| **16** | GLM repeats reads (new) | - | **a fault of ours:** the refusing stop overlooks a change made in the same step (8 of 34 refusals); most others are loop 7 | seen | **stop corrected** for a next version: the 8 wrong refusals gone, 420 right ones unchanged in the replay | none before the next full run |

### 0b. Open, no repair now
| No. | Problem | Failed runs | Why no repair | What could reopen it |
|---|---|---|---|---|
| 5 | File left behind | 13 / 4 / 0 | told about it, DeepSeek still does it; partly strictness of the benchmark | - |
| 7 | Loops on unlisted tools | 0 / 7 / 0 | GLM sends only listed names on 8 servers; the sentence on `tools__call` helps in 7 of 14 steps and got one run out; 1 against 1 run is too few to tell | goes with 1 |
| 2 | Memory copies incomplete lists | part of 1 | the repair cost more than it brought; on gpt-oss a fresh prediction is incomplete too (20 of 40 lists complete) | - |
| **17** | Text overwritten unread (new) | 0 / 2 / 1, and 11 solved | 3 failures in version 4, one kind of task; my count is coarse | more kinds of tasks |
| **18** | Attachment added twice (new) | not counted | the app's draft does not show that the thread carries it | - |
| 8 | Counting long lists | 0 / 0 / 3 | too rare | - |
| 6b | Step limit for other reasons | 6 / 0 / 0 | no common cause | - |
| **19** | GLM gets stuck inside one answer (new, WS20) | rare | the same call, or page 0, 1, 2 and so on, 100 to 1,800 times in one answer until it is cut; 50 of 3,536 stored GLM runs, 33 of these with a wrong memory; dear (one run 14% of the 60 tasks' bill). The harness could shorten such an answer before it enters the history, so the model does not copy itself | worth a look if it returns; nothing built |

### 0b2. Closed
| No. | Problem | Why closed |
|---|---|---|
| 10 | Own reading of the request | **closed by the human on 2026-12-26 (INT-T-235) as the model's part.** Of version 5's 52 failures 7 are true misreadings (all gpt-oss, 6 already in the first plan); 18 have two readings or grading the request does not explain; 7 are incomplete data (now 9b); the rest other problems (`ws20/PROBLEM-10-2026-12-26.md`). Self-checks did not pay (WS12, WS16) |
| 11 | Tool in view, not used | consequence of 10 and of the date guess. In version 4 the tool was in the list or its name in view, and the agent followed another plan |
| 12 | Tasks no run ever solved | hard or strict tasks, no common cause |
| 13 | "Done" although wrong | consequence of the others |
| 14 | No saving on first tasks | was mostly my comparison error |
| 15 | Server hiccup | cannot occur in AppWorld; code test passed |

### 0c. How a state changes (fixed before the test)
- **Same days, same tasks:** version 3 runs again beside version 4. Tasks picked because they failed get better by chance alone, so version 4 is never compared with the old failures.
- **Tasks:** the old practice tasks have no failed run with problem 3, 4 or 5. The short test therefore needs tasks from part 1 too, and some tasks that version 3 solved, to see harm.
- **After the short test:** "eased" = the behaviour is rarer than in version 3 beside it, on the models that have it; "no change"; "worse". Its tasks were used to find the causes, so it can show that a repair fails or does harm, not that it holds in general.
- **"Solved" only after untouched held-out tasks** (parts 2 and 3, which need a new yes of the human), and only if the tasks are solved more often, not just the behaviour gone.
- Too few cases to tell is written as "too few", not as "solved".

### 0d. New problems (filled by the short test and later by the held-out)
How they are found: every task that version 3 solves and version 4 fails is read, and every task whose bill rises most. A new problem gets the next number (16 on) with cause and evidence, like the others.
| Watch for | Comes from | Seen? |
|---|---|---|
| The stop is taken as "done" and the action never happens (2 of 36 steps, both when playing music, which is now excluded) | 12 | no, 0 of 21 stops |
| Extra steps by the stop push long runs over the limit | 12 | no: runs at the limit 8 against 14 |
| The longer start text costs more than it saves, most on short tasks | 1, 8 | **yes on DeepSeek and GLM** |
| The joined list grows with every task | 2 | not tested (3 tasks per kind); the extra prediction itself is the cost |
| The model calls listed names with wrong arguments, because it sees names but not the full definition | 1, 11 | **yes, small:** DeepSeek 10 calls in 6 runs; refused, the run goes on |
| The tool named after a wrong id is the wrong one | 9 | no, 7 of 7 calls succeeded later |
| **16. GLM repeats reads more often** (refused repeats in 10 runs against 1) | a fault in our refusing stop, and loop 7 | yes, cause found |
| 17 text overwritten unread, 18 attachment added twice | reading of all failed runs | yes, see 0b |
| **A list carries out a wrong plan in one step** (13 songs removed after only the first page of two lists had been read) | 13 | once, gpt-oss, trial of version 5; in WS20 at most 1 task of 180 (GLM, file texts copied inexactly) |
| GLM writes calls as plain text | open | once in the trial, 0 of 60 in the test |

## 1. How this is done
- **Material:** all 194 failed runs of version 3 (practice 65, held-out part 1 129) of 837; solved runs are the control. Other versions where stated. Scripts: `tools/rq/ws17_*.py`; data: `ws17/live-*.json` (not committed).
- **A behaviour counts as a cause only if** runs with it fail more often than runs without it in the SAME task, in both halves of the tasks, and there is a mechanism. A share alone is not evidence: 58% of the failed runs left a list unfinished, and 58% of the solved ones too.
- **No rule for one model.** A cause is stated as something the harness, the tools or the server do, so that a repair serves any model with that weakness.
- **Limits:** the halves were cut before counting, but the check half was read soon after the discovery half, so they are not strictly separate. One run per task and version. All tasks are now practice; parts 2 and 3 are closed.

## 2. The problems and their causes
"Cause found" and "closed" speak of the cause only; what happens with the problem is in section 0.
Counts: failed runs of version 3 (DeepSeek 26, GLM 42, gpt-oss 126). A run can have several.
| No. | Problem | DS / GLM / gpt | Root cause | State |
|---|---|---|---|---|
| 1 | A needed tool was never shown | 3 / 7 / 75 | nothing says that the list is a selection; most were never searched for | **cause found**, WS16 |
| 2 | Memory copies incomplete lists | part of 1 | a failed session is remembered like a good one | **cause found**, WS16 |
| 3 | Made-up ids | 0 / 1 / 23 runs (13 failed) | two situations: the listing tool was not in view and a same-named list of ANOTHER app had been read (10 of 24), or it was in view and gpt-oss no longer connected it with the need (9). The refusal then says only that the id is wrong: in 21 replayed steps no model went to the right tool | **cause found** for the first situation and for why it goes on; the second is a weakness of the model in some long runs, not in general (section 3b) |
| 4 | Ordered without looking at the cart | 0 / 6 / 12, and 4 carts seen or guessed but not emptied | `place_order` acts on a cart that no result mentions; adding a product answers only "added". Same model, same task: solved in 7% and 0% of tasks with it, 75% and 60% without. Replay of 16 orders: 0 look first; with the cart content written into the earlier "added" answer 3; with the content shown at the moment of ordering 10 | **cause found and narrowed**: the state must be shown when the action is called, not before |
| 5 | Left a file behind | 13 / 4 / 0 | "download" sounds like reading but changes the user's files, and the answer is the only sign. In 8 runs this is the ONLY fault. Same model, same task: 4% and 9% against 36% and 82% | **cause found**; partly strictness of the benchmark |
| 6 | Step limit with one call per step | 0 / 0 / 16 | gpt-oss sends at most one call per step on the university's server AND on 9 other servers (30 requests, each needing three calls). Its reasoning says "we'll do three calls"; `<\|call\|>` ends the message in the model's published settings | **cause found**: the model as published, not the university's server |
| 7 | Loops | 0 / 7 / 0 | **the same cause as number 1:** the wanted tool is not in the list, and GLM only sends names from its list, on the university's server and on 7 others, its maker's included. The thought names the right action, a listed call goes out. With the tools of the apps added to the list 11 of 14 stored steps go on with the right tool, without them 0 of 14. One general sentence ("a tool that is not in your list is run with tools__call") lets 7 of 14 reach the right tool | **cause found** |
| 8 | Counting in the head | 3 failed runs seen | up to 40 rows 48 of 48 right on all three models. **Longer lists do fail (second test, 72 requests):** with 90 to 200 entries DeepSeek 20 of 20 right, gpt-oss 16 of 20, GLM 11 of 20; GLM's other 9 used up 12,000 output tokens without an answer. In the real runs this explains 3 failed runs, all gpt-oss | **cause found**, real but rare here |
| 9 | An answer looks complete, or newest first, and is not | few + about 14 from 10 | AppWorld's text search returns ALL rows, the best text match first, also rows that do not match, and sorts only inside each page by date. A page then looks like "newest first". Same three tasks ("the last request"): 4 of 16 solved with text search only, 19 of 19 when the list was also read without it. Also: Gather ignores an unknown field; page size changed between pages skips rows (5 of 2,909 runs) | **cause found** |
| 10 | Condition of the request read wrongly | 41 read one by one | about 14 are not misreading: a partial or ranked list was taken as complete or as the newest (moved to 9). 4 are leftover carts (4). About 20 are the model's own reading: "played so far", acting on all before checking who is a roommate, an album counted as one song, "most recommended" = first entry | **closed**: split; the rest belongs to the model |
| 11 | Needed tool in view, not used | 3 / 10 / 33 | 28 of 46 also lacked another tool that was never shown (1), 2 were loops, 6 stopped or gave up before; of the 10 that said done, 4 or more are carts and made-up ids (3, 4) | **closed as a consequence** |
| 12 | Tasks no run ever solved | 9 / 10 / 10 | 10 tasks of 6 kinds, no common cause in our setting: the alarm needs the weekday of a one-time alarm (0 of 19 solved without it, 5 of 8 with it; the third task failed on a leftover file), starred threads outside the inbox left over, the wish list expected to change, a trip project longer than 50 steps, and a shared price (`92fe421_3`) whose split by three is only visible in what a roommate already paid: DeepSeek found it in all versions and version 3 failed on a downloaded file, GLM and gpt-oss divided by four | **closed**: hard or strict tasks; two of them are number 5 |
| 13 | "Done" although wrong | 20 / 36 / 104 | a consequence of 1 to 10, not a cause of its own; end checks failed (WS12, WS16) | **closed as a consequence** |
| 14 | No saving on the first task of a kind | bill | mostly a fault of my comparison: version 3 ran on other days than the stored runs, and the server's cache behaved differently (section 3a). On runs of the same days first tasks do save: 38%, 67%, 35% against the default, 26%, 35%, 29% against v0 | **closed** for GLM and gpt-oss; DeepSeek's first held-out tasks stay without a shown saving |
| 15 | Server hiccup | none seen | cannot occur in AppWorld | **closed**: code test only |

The 41 runs without any counted behaviour were read one by one, most of them without a second reader; the split in number 10 is the lead's judgement.

### Which failed runs do the recommended repairs touch? [F, `ws17_cover.py`]
"Touch" means the run shows a cause that one of them removes, not that the task would be solved.
| Failed runs of version 3 | DeepSeek | GLM | gpt-oss | all |
|---|---|---|---|---|
| touched, no other counted cause | 2 | 10 | 62 | 74 |
| touched, another cause as well | 1 | 4 | 18 | 23 |
| only the cart (repair 12, ready since 2026-12-26) | 0 | 4 | 2 | 6 |
| leftover file (no repair works, see REPAIRS 2c) | 12 | 2 | 0 | 14 |
| step limit | 4 | 0 | 8 | 12 |
| none of the counted causes: own reading, partial lists, tool in view unused | 7 | 22 | 36 | 65 |

With repair 12 the recommended repairs touch 103 of 194 failed runs (gpt-oss 82, GLM 18, DeepSeek 3); an upper bound. On DeepSeek the largest cause is the leftover file, and no repair for it holds.

### 2a. Problem 10: what is known and the next question (2026-12-26, INT-T-233)
- **Tried, no gain:** a self-check before the first change (WS12), a check of facts at the end (WS16).
- **Not every wrong change is a misreading.** The failed trial run of version 5 (`229360a_3`, gpt-oss) stated the rule of the task correctly and then used one page as the whole list. That is problem 9, and a check of the wording would not have caught it.
- **Question for the failures of WS20, answered by reading, no new requests:** where does the wrong reading begin?
  - (a) The first plan is already wrong: a reminder of the request shows the model the same words again; little hope [I].
  - (b) The plan is right and a condition is lost later: a reminder right before the first change could help. **Not tested by us**; SABER's reminder part is the closest evidence.
  - (c) The data was incomplete: problem 9; the harness can see it without asking the model.
  - (d) The request allows two readings: only a user could settle it, and our tasks have none.
- Only if (b) or (c) is frequent, and rarer in solved runs of the same tasks, is a repair worth a test.
- **Answered the same day:** (a) 6, (b) 1, (c) 7, (d) 18 of 52, the rest other problems. A reminder is not worth a test; for (c) a plain repair is proposed.

## 3. What they have in common [I]
| General cause | Problems | Consequence for any repair |
|---|---|---|
| **A. Nobody tells the agent what it does not see** | 1, 2, 3, 9, most of 10 | tools and harness must say when something is missing or ignored |
| **B. The call does not show what it acts on or changes** | 4, 5 | state and side effects must be visible at the moment of the change; shown earlier they are mostly overlooked |
| **C. No means to do many things at once** | 6 | the harness needs a helper for many equal changes; a helper for counting would serve 3 failed runs |
| **D. The model as it is served has limits** | 6, 7 | one call per step (gpt-oss), only listed names (GLM): the same on every server tried, so a policy must work with them; the comparison between models is not one between servers in these two points |
| **E. The model's own reading of the request** | rest of 10, part of 3 | the part a policy may not be able to repair |

### 3a. Correction: the server's cache differed between December and now [F]
Share of already sent text billed as new, default agent, same practice tasks: DeepSeek 3.2% in December and 0.1% now, gpt-oss 2.2% and 6.5%, GLM 5.1% and 4.7%. The held-out comparison of version 3 (now) with stored runs (December) contains this difference. Billed again with an even cache (text already sent counts as cached from the third request on, for every version):

| Version 3's bill, held-out part 1 | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| against the default, as reported | -30% [-38, -20] | -37% [-49, -24] | -11% [-22, +3] |
| against the default, even cache | **-18% [-29, -5]** | -27% [-41, -11] | **-29% [-37, -20]** |
| against the default, even cache and nothing carried over (WD-232) | -15% [-26, -2] | -24% [-38, -9] | -24% [-33, -15] |
| against v0, as reported | -31% [-38, -21] | -29% [-38, -18] | -19% [-30, -5] |
| against v0, even cache | -20% [-29, -7] | -26% [-36, -14] | -35% [-43, -26] |
| first tasks of a kind against the default, even cache | +8% [-15, +40] | -22% [-41, +1] | -21% [-34, -7] |

On GLM the even cache is too kind to the default agent: it loses the same share in both periods, so the reported figure is the better one there. The practice comparison is not touched (all versions on the same days; both ways of billing agree within 3 points). **Second correction (WD-232):** texts sent in older runs stay in the server's cache, so a version that ran before on the same tasks starts cheaper. With the first request of every task counted as all new, version 3 still saves against the default, 3 to 5 points less; the intervals stay below 0. This is now part of `compare_check.py`. **Consequence for the final comparison: all versions side by side on the same days, and both bills reported.** Scripts `ws17_lost.py`, `ws17_faircache.py`, `ws17_sameday.py`; numbers `ws17/faircache.json`, `ws17/sameday.json`.

### 3b. Predictions written before each small test [F]
| Test (requests) | Prediction | Result |
|---|---|---|
| Does the server drop tools, or does gpt-oss overlook them late? (8) | either-or, no direction given | overlooked: all named in a fresh question, 1 of 4 clearly right in the long history |
| It loses them late in the run, 4 failed runs (24) | right early, wrong late; others right | as predicted: 4 of 4 early, 1 of 4 late; DeepSeek and GLM 8 of 8 |
| The same on 14 runs drawn by hash (84) | gpt-oss worse late | **wrong: 14 of 14 late.** Not a general weakness; the 4 runs had been picked because they failed. This question also quoted the tool's description |
| A same-named tool of another app hides it (20) | right when that exchange is taken out | **wrong:** 1 of 7 with and without; quoting the description: 3 of 7 |
| The refusal of a wrong id names the right tool (42) | below half as it is, 8 of 10 with the name | as it is 0 of 21; with the name 6 call it and 7 search for it: 13 of 21, **less than predicted**; 19 of the 21 steps are gpt-oss |
| Adding up 5 to 40 rows (48) | gpt-oss worse at 40 | **wrong:** 48 of 48 right |
| Cart content in the "added" answer (32) | 0 to 3 of 10 still order | **wrong:** 13 of 16 do not look first |
| Cart content at the moment of ordering (16) | 10 of 16 change the cart first | 10 of 16 (GLM 6 of 7, gpt-oss 4 of 9). A first run with made-up numbers in the order gave 9 of 16 and was thrown away |

**Third round, on other servers and other models (AUTH-098, OpenRouter 0.09 US dollars)**
| Test (requests) | Prediction | Result |
|---|---|---|
| gpt-oss, several calls, 9 other servers (30) | at most 1 of 9 sends three | none |
| GLM, wanted tool not listed, 7 other servers (8) | at least 5 of 7 send the wanted name | **wrong:** all send the same listed name as here |
| GLM's loops on 4 other servers (35) | fewer than a third go on | **wrong:** 17 of 28 go on, here 6 of 7 |
| GLM's loops with all tools of the apps listed (28) | most leave the loop | 11 of 14, against 0 of 14 |
| GLM's loops with one general sentence (14) | at least 7 leave | 7 of 14 reach the right tool |
| Naming the right tool after a wrong id, other models (76) | at least as good as without | GLM from 10 to 16 of 19, DeepSeek from 17 to 19 of 19 (gpt-oss from 0 to 12 of 19) |
| Cart shown at the moment of ordering, DeepSeek (32) | at least 12 of 16 | DeepSeek 15 of 16 |

So both repairs help all three models, the weaker ones more. The states for the other models come from gpt-oss runs.

A replay shows only the next step, not whether the task is solved. Nearly all states are orders on Amazon. In the second round two of seven stated predictions held in full, in the third five of seven.

## 4. Refuted on the way
| Idea | Result |
|---|---|
| Agents stop at the first page and miss the rest | same share in solved and failed runs (58%); per tool: 0.78 against 0.67 solved in one half, 0.55 against 0.74 in the other |
| A text search is taken for a complete list | solved with it 60 and 61%, without it 72 and 55%: no steady direction |
| gpt-oss does not want to send several calls | it says it will, and one arrives |
| The agent guesses ids although it had read the right list | my first count mixed two apps; right in 4 of 24 |
| gpt-oss forgets its tools in long runs | 14 of 14 right on runs drawn by hash |
| A same-named tool of another app hides the right one | no change when it is taken out |
| Adding up in the head is what mostly goes wrong with lists | right up to 40 rows; longer lists do fail, but in 3 failed runs only |
| Version 3 saves nothing on first tasks | it does on runs of the same days |

## Prior art
Read in full unless marked; (s) = partly as a summary, (r) = search result only.
- **4, 5:** side effects are known: 15.2% of runs of 11 models write something not allowed; asking first cuts that by 52 to 71% and costs 13 to 17 points of success; a list of planned changes costs 2 to 7 points (2610.34167). Checks before an action: 2609.11957 (code, no agent test), JevAct 2610.38620 (s) (+16 points on one benchmark, mixed on another), 2612.05236 (s) (reading the state again helps large models and harms small ones). **None shows the agent the state an action will act on.** AppWorld's tests miss some side effects (2610.09142 (s)); nothing found on leftover carts or downloads.
- **Repair 12, three closest read in full:** 2610.36570 (consequence and undo decide the check; simulation only), 2610.34167 (list of planned changes on real models, costs 2 to 7 points of success), 2609.11957 (fixed checks, no agent test); also 2611.02527 (definition of "cannot be undone"; DeepSeek sets a confirm flag itself on the first call in 135 of 160 runs, which fits our download result). None shows the stored items that the arguments do not name. Reading the state again helps some models and harms others (2612.05236, partly read).
- **6:** OpenAI's harmony guide (stop sign), change of the published settings on 13 August 2025, users' reports of one call only; no word from the makers. Many calls from one program: 2608.06370 (r) as good or better in 11 of 14 models, 2609.11999 (r) fewer tokens.
- **8:** adding up over many items stays hard even when each item is right, 2603.22608 (r).
- **9:** the same page fault is reported for another AppWorld-type agent (cuga-agent issue 750) (r); no study with numbers found.
- **1, 2, 3, 7:** WS16 and the ws17 proposal.
- **10:** SABER (2512.07850, read in full 2026-12-26). [F] Success falls with each changing call too many or too few (odds x0.04 to x0.45), hardly with reading calls (x0.81 to x0.99). Before each change an auxiliary model adds a short reminder of the rules, and a simulated user confirms. Parts alone, Qwen3-Thinking: reminder 58.0 to 68.0 (airline) and 66.9 to 80.8 (retail); confirmation 68.7 and 80.5; both 78.7 and 77.7. **What does not carry over [I]:** the confirming user knows what is wanted, a self-check does not; that may be why it gains where WS12 did not. The reminder repeats long company rules; our tasks have a short request. Old text is summarised and swapped, which would lose the cached input. **Weak points [O]:** no costs, no intervals; parts tested on one model; GPT-5 (retail, original: 77.1 to 76.5) and Claude (retail, corrected: 82.3 to 81.0) lose slightly although the text calls the gains consistent. The grade depends on the end state, so that changing calls predict failure is partly by construction [I].
- **10:** BlackSwan (2611.02950), a refuting check on AppWorld: 83.9 to 91.1 on GLM at 8.3 times the cost; our slim form (WS12) did not keep the gain.
- **9:** agents answer anyway in 33.9% of cases when a search returns plausible but useless rows, against 1.2% after an error and 1.8% after an empty answer (8 models, 2612.26750); it tests no notice in the result. Agents never asked for the next page in one tool provider's logs (2608.26130, no notice tested). A total count in the answer cut false "complete" from 19 to 3% for one small model and raised it from 8 to 28% for another (pagination benchmark APIB, 12 cases per cell). **None of the three covers ranked pages that look sorted by date.** The first two were read about three quarters in full, the rest as a summary.
- **14:** a cost study asks for new, cached and output tokens to be reported apart (2611.22238) (r); scores of agents change with the server's cache (NeurIPS 2026, poster 166927) (r).

- **All papers with quotations and what is ours: `literature/LIBRARY.md`.**

### Repair 12, worked out (2026-12-26, AUTH-099) [F, scripts `ws17_{effectnote,cartlook,unnamed,fire,statefirst,statefirst2,undo}.py`]
| Prediction | Result | Held? |
|---|---|---|
| Told about the leftover, at most 5 of 13 needless downloads stay | 6 of 11 (2 GLM requests refused by the server) | no |
| Needed downloads go on, at least 13 of 15 | 12 of 12 (3 refused) | yes, on fewer |
| At most 25 changing tools per model get a reading tool | 35 to 47; 32 the same in all three | no |
| All three pair `place_order` with `show_cart` | yes | yes |
| Wrong orders: at least 11 of 16 look at or change the cart first | 16 of 16 | yes |
| Correct calls: at least 9 of 10 repeated at once | 14 of 36; after up to 3 more steps 28 of 36, 2 lost, both when playing music | no |
| "Cannot be undone": yes for `place_order`, no for `play_music` | yes, all three | yes, but the question was added after the harm was seen |

What it shows: a stop helps when it tells the model something it does not know (old items in the cart) and not when it repeats what the model could know (a download saves a file). In all versions, runs that ordered without looking at the cart were solved 6 times and failed 58 times; this is a comparison of runs, not proof of the cause.

## 5. State of the list
See the status board, section 0. Section 2 keeps the counts of version 3 as they were found.
