# Reader B: why early choice keeps tasks solved but does not lower the bill
Runs: `runs-ws32`, 108 practice tasks, "v5 + programs" (ON, arm m6_tool) against "early choice off" (OFF, m6_noexp). Scripts: `ws35/B_*.py`. Labels: [F] counted, [I] my reading, [U] unknown. Test tasks: only averages of `table.json`.

## Answer in three sentences
1. The bill does not fall because early choice charges a fixed price on every new kind of task (prediction 9 to 11 units on the first task of a kind, plus about 1 to 2 units for the longer start text on every task), and what it saves (4 to 6 requests, 2.6 to 4.1 searches per run) is worth only 4 to 9 units per task on DeepSeek and gpt-oss; on GLM the large OFF bill is one runaway task (2,811 units), without it the two arms differ by 0.4.
2. It keeps more tasks solved for three different reasons by model: GLM stalls after a search in 8 OFF runs (it repeats a visible tool instead of calling the found one, 0 such stalls in the other five cells), gpt-oss often never finds the needed tool because its searches are bare (10 of 22 wins), and for both a data-cut-short class (9) comes from details that only the full description shows; DeepSeek has none of these and needs nothing.
3. Where the predicted list is incomplete, the effect reverses: 9 of the 13 tasks won only by OFF have a needed tool missing from the list that the agent did not repair (gpt-oss 7, DeepSeek 2), and gpt-oss does not search more when the list is incomplete.
Comparable runs: ON and OFF ran side by side, same hours, 30 Dec 16:59 to 19:17 UTC. I did not run `compare_check.py` (no run of existing tools was in my brief) [U].

## 1. Bill per run, thousand units (ON minus OFF; GLM without 6ea6792_2, n=107)
| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| bill ON / OFF | 42.5 / 44.7 (-2.2) | 30.8 / 31.2 (-0.4) | 30.7 / 27.9 (+2.8) |
| prediction request (adds) | +4.3 | +3.5 | +5.4 |
| start text once, longer (adds) | +1.9 | +1.5 | +1.1 |
| start text repeated | +0.1 | -1.3 | -0.3 |
| new text on the way (saves) | -2.1 | +0.2 | -1.0 |
| that text repeated (saves) | -3.4 | -1.6 | -1.9 |
| output (saves) | -3.1 | -2.7 | -1.3 |
| requests / searches ON | 11.7 / 0.65 | 7.2 / 0.10 | 11.4 / 0.22 |
| requests / searches OFF | 15.5 / 4.76 | 13.2 / 2.66 | 15.0 / 3.34 |
- First tasks (36, prediction paid): ON-OFF DeepSeek -3.1 (prediction +11.1), GLM +3.9 (+9.0), gpt-oss +4.6 (+9.1). Later tasks (72, list reused): -1.8 (+1.0), -2.6 (+0.8), +0.4 (+3.5) [F].
- Paid predictions ON: DeepSeek 42/108 (36 first, 6 later), GLM 42 (36+6), gpt-oss 63 (36+27); the mean paid is 11.2 / 9.0 / 9.3. gpt-oss later tasks without a stored list: 18 of 72, reason [U]; the other 9 paid with a hit.
- GLM runaway: 6ea6792_2 OFF (scgl-g2-m6_noexp-p1-c17) wrote 22,051 date calls, 209k output tokens, ended refused_400, bill 2,811; it alone raises the OFF mean from 31.2 to 56.9 [F]. Other GLM OFF failures: 8 step-cap runs at 49 requests, mean about 45.
- Solved by both (n 106 / 91 / 58): ON 41.8 / 31.6 / 25.6 against OFF 43.5 / 28.9 / 20.7. Where the work is easy for both, OFF is cheaper on GLM and gpt-oss [F].
- Many tasks or two? DeepSeek ON is cheaper in 62/108, median -1.6; the five largest ON savings sum to -450 while the net is -239, so a few expensive OFF tasks (692c77d_1 216, 3ab5b8b_1 170, 530b157_2 156) carry it. gpt-oss ON is cheaper in only 39/108, median +5.3.
- [I] Break-even: DeepSeek ON saves about 2.3 units per saved request; fixed cost is about 6 per run, so it needs about 2.7 saved requests. Only DeepSeek reaches it, and its OFF arm is already at 108/108.

## 2. Tasks won by one arm (ON only 14 GLM, 22 gpt-oss; OFF only 1 GLM, 10 gpt-oss; DeepSeek OFF only 2)
Sign tests: GLM 14:1 (11 kinds against 1, p about 0.006); gpt-oss 22:10 (p 0.05), by kind 15:8 (p 0.2, not significant: three tasks of a kind share a scenario) [F]. Confirmed on test averages (v5, early choice on / off, of 168): solved DeepSeek 160/158, GLM 147/121, gpt-oss 114/101; bill 76.7/83.2, 56.1/85.6, 34.2/32.4.
| cause of the loss (OFF unless stated), one main cause per run | GLM | gpt-oss | tasks |
|---|---|---|---|
| A. found or unlisted tool never called: repeats date/login or plain text until step cap | 8 | 0 | 0d8a4ee_1, 0d8a4ee_2, 4fab96f_1, df61dc5_3, 6ea6792_2 (date x46 to x22,051); 396c5a2_1 (login x48); 07b42fd_1 (calls as text x44); df61dc5_1 (date x8, then JSON text x34) |
| B. needed tool never surfaced or wrong tool used (bare or invented queries) | 0 | 10 | 229360a_1, 27e1026_2, 3c13f5a_1, 4ec8de5_1, 50e1ac9_2, 6104387_3, 692c77d_1, 692c77d_3, ce359b5_1, ce359b5_2 |
| C. data cut short: page default 5, limit 20, or option only in full description | 3 | 6 | GLM d4e9306_2, 2a163ab_3, 4fab96f_2; gpt-oss 229360a_2, 27e1026_3, 57c3486_3, 771d8fc_3, 530b157_3, df61dc5_3 |
| D. same tools, wrong plan or unclear | 3 | 6 | GLM 37a8675_1, 6104387_2, c901732_3; gpt-oss 229360a_3, 34d9492_1/_2/_3, 383cbac_3, 6ea6792_2 |
| ON loses, OFF wins: list lacked a needed tool, not repaired | 0 | 7 | 383cbac_1, 4fab96f_1, 4fab96f_3, 6c2c621_2, df61dc5_1, df61dc5_2, fac291d_2 (DeepSeek also 3ab5b8b_1, _3) |
| ON loses, other | 1 | 3 | GLM 692c77d_1; gpt-oss 287e338_3, 2a163ab_2 (5 program errors), 68ee2c9_2 |
A+B+C+D = 36 ON-only wins; the last two rows = 13 OFF-only wins. Not read to the end: gpt-oss 34d9492_1/_3, 383cbac_3, 6ea6792_2 (class D by exclusion). "Needed" = tools used by at least 80% of the solved runs of that task, all six cells together [I]. Guessing a name that does not exist is rare: NameError on a tool name in 3 ON runs, 0 OFF.
Also [F]: nothing "not related to tools" except class D (9 runs); running out of steps happens only inside class A (7 step-cap + 1 refused).

## Clearest examples
- A: `runs-ws32/scgl-g1-m6_noexp-p1-c6`, task 0d8a4ee_1. Request 4 searches "phone contacts list" and "venmo search users": all four tools are returned. Requests 5 to 49 call phone__get_current_date_and_time (92 calls); at request 5 the text says "I'll now get the relationships and search for parents and siblings". ON (`scgl-g1-m6_tool-p1-c6`): same four tools declared, 8 requests, solved. Same intent/action mismatch in df61dc5_3 ("I apologize for the repeated calls. Let me proceed...", then date again).
- B: `scgp-g2-m6_noexp-p1-c5`, 27e1026_2: queries "spotify", "spotify__get", "liked songs", each returns 10 arbitrary tools; show_song_library is returned once but album/playlist libraries never; the answer comes from liked songs only. ON declared all three library tools and solved. Same in 6104387_3 (c3) and ce359b5_1 (11 searches, invented names such as spotify__list).
- C: `scgl-g1-m6_noexp-p1-c5`, d4e9306_2, request 3: the loop stops at "len(res) < 50" with no page_limit; the default page is 5, so 5 liked songs instead of 18 and 12 artists followed instead of 20. ON passed page_limit=20 from the declared description. Same: 2a163ab_3 (c2) found 5 coworkers instead of 8; 4fab96f_2 (c17) reminded 9 requests instead of 16.
- Reverse: `scds-g1-m6_tool-p1-c8`, 3ab5b8b_1: ON list = six Spotify tools; 5 searches, all Spotify; never opened notes, tasks or mail, failed. OFF made 12 searches over five apps and solved.

## 3. Why DeepSeek does not need early choice (OFF arm, 108 runs each)
| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| searches per run | 4.76 | 2.66 | 3.34 |
| queries of two words or fewer | 3% | 2% | 35% |
| name-like queries that match nothing (per 100 runs) | 2 | 0 | 23 |
| exact-name lookups for the full definition (per run) | 0.86 | 0.19 | 0.22 |
| runs that repeat a visible tool or write no call (>=5x) | 0 | 10 | 0 |
- DeepSeek names app and thing ("venmo like transaction", "spotify library songs albums playlists"), then fetches each key tool by exact name; GLM's query wording is as good as DeepSeek's, so its loss is not a search problem; gpt-oss queries are bare ("spotify", "library", "spotify__get") [F].
- DeepSeek ON and OFF both solve 106 to 108; page_limit 422 errors fall from 57 (OFF) to 7 (ON), GLM 55 to 0, gpt-oss 24 to 64 (it ignores the limit even when shown) [F].
- [I] DeepSeek's wider search covers the apps a task touches and it never stalls; early choice only saves it about 4 searches.

## 4. Wrong or incomplete prediction (ON arm, needed = at least 80% rule; 50% rule in brackets)
| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| list complete, first / later tasks | 94% / 96% | 94% / 85% | 72% / 64% |
| incomplete lists, of 108 | 5 [25] | 13 [39] | 36 [61] |
| solved when complete / incomplete | 103/103 / 3/5 | 94/95 / 11/13 | 63/72 / 17/36 |
| searches per run, complete / incomplete | 0.57 / 2.20 | 0.08 / 0.23 | 0.24 / 0.19 |
- With an incomplete list DeepSeek searches about four times more; gpt-oss does not search more and solves under half. gpt-oss, missing tool used anyway (by name in a program or after a search): 11 of 15 solved; none of the missing used: 6 of 17; some: 0 of 4 [F]. Calling an undeclared name inside a program usually works (tool-use by name never shown: DeepSeek 72, GLM 16, gpt-oss 33).
- Lists reused on later tasks lose recall on GLM (94% to 85%) [F]; the reason is [U].

## What speaks against it
- One run per task; wins on both sides (gpt-oss 22:10) include chance; kinds are not independent.
- Class labels C and D rest on my reading of 15 and 9 runs; "needed" comes from solved runs, so it favours solved ON runs that used a tool by name.
- ON gives two things at once (native callable tools and full descriptions); I cannot separate which one prevents A and C [U].
- The test averages come from v5 without programs, a different pair.

## What stays unknown
Why GLM repeats a visible tool after its own correct plan (format or training); whether a stall guard (stop after 3 identical calls and force tools__call) would remove class A; why 18 gpt-oss later tasks had no stored list; how much of the gpt-oss ON loss in the reverse rows is chance.

## Meaning for other tasks and benchmarks
- Policies that depend on search (OFF) fail by model-specific habits, not by one cause: stall (GLM), bare queries (gpt-oss), none (DeepSeek). A new model needs a stall check before trusting search.
- Early choice is insurance: it costs about 10 units on the first task of each new kind and about 1 to 2 units on later ones, and pays off only for a model that fails without it; for a strong model it is neutral or slightly harmful when the list narrows the search (3ab5b8b).
- A short list should be treated as a hint: the agent must be made to search when the task touches an app the list lacks.
- "Weak models search badly" agrees only for gpt-oss (35% bare queries, 23 invented names per 100 runs, 10 of 22 wins). Against: GLM's searches are as good as DeepSeek's and it fails after the search. The largest gain is on the middle model (GLM, +13), not the weakest (gpt-oss, +12, partly chance). So 2611.19123's direction fits, its reason fits one of three models.
