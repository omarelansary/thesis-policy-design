# Note D: why version 6 is cheaper than Executor and mostly cheaper than code-only; why both rivals solve little on gpt-oss
Reader D, 31 Dec 2026, AUTH-134. Read only practice runs `runs-ws24` (code-only), `runs-ws28` (Executor), `runs-ws31` (version 6), the same 30 tasks, 270 runs, one run per task and model. Test numbers only from `table.json`. Scripts: `ws35/D_*.py` (reads runs-ws24/28/31 only).
Method note: I split each run's bill over its requests (new text 1, repeated 0.08, output 4; each request carries the cost of the text it adds to the later requests). This reproduces the stored bill within 0.5% on average, so "cost of discovery steps" = what the bill would lose if those requests were deleted [F, my model]. Step kinds come from rules on the code and tool names [I].

## Answer in three sentences
1. Executor is dearer than version 6 in 73 of 81 paired tasks (27 tasks, three models), not in two tasks; three things add up: it must find tools one request at a time (search, then describe, ~2.5 extra requests, 1.0k text each), it puts whole API replies in the context (work-step replies 1.4 to 2.9 times longer in text), and it writes about twice the output; none of this is made up by memory, because it has none.
2. Code-only is cheaper on DeepSeek practice only because of one task: 76f2c72_1 (14.0 of the 16.1 gap); on the other 27 tasks the two are within 1.8 units. On gpt-oss, code-only writes 3.3k visible tokens per task (v6: 0.2k, thinking is equal) and gives an answer where none was asked in 13 of 24 action tasks (v6 and Executor: 0 of 24), which alone costs it 6 solved tasks.
3. For the gpt-oss test gap (67 and 68 against 116) practice cannot say much: Executor 19 and v6 19 of 30; the practice failures are mixed (shared hard tasks, wrong tool never found, wrong parsing), and I found no cause that is big enough [U].

## 1. Executor bill (practice, 27 tasks without kind 76f2c72, units = thousand; Executor minus v6)
| part | ds | gl | gp |
|---|---|---|---|
| bill (Executor / v6) | 48.0 / 30.3 | 38.3 / 23.6 | 36.7 / 23.7 |
| prediction (v6 only) | -2.5 | -1.8 | -2.6 |
| start text once + repeated | +3.5 | +2.5 | +5.2 |
| new text on the way + repeated | +10.6 | +8.6 | +7.0 |
| output | +6.2 | +5.5 | +3.4 |
| requests per task | 12.9 / 8.9 | 10.3 / 8.3 | 17.6 / 10.4 |
[F] (script D_decomp via parts; 30-task and 168-test tables show the same signs: test ds +0.8, +3.6, +9.3, +10.5, +8.9, prediction -3.0.)
By kind of request (steps per task, cost per task; Executor / v6), same tasks:
| kind | ds | gl | gp |
|---|---|---|---|
| discover (search tools, describe tools) | 2.5 st, 14.1 / 0.7 st, 1.6 | 1.9 st, 9.0 / 0.2 st, 1.1 | 6.9 st, 16.3 / 0.5 st, 2.4 |
| preamble (profile, passwords, login, date only) | 2.5 st, 4.3 / 2.1 st, 9.0* | 2.3 st, 5.6 / 2.0 st, 7.1* | 3.4 st, 4.5 / 3.5 st, 7.7* |
| work (data calls, programs, actions) | 6.2 st, 25.1 / 5.1 st, 16.1 | 4.6 st, 20.8 / 4.9 st, 11.6 | 5.2 st, 12.0 / 4.7 st, 8.4 |
| retry (request right after an error reply) | 0.7 st, 3.3 / 0 | 0.6 st, 1.7 / 0.2, 0.5 | 1.2 st, 3.1 / 0.7 st, 1.0 |
*v6's first request is a preamble and carries the whole start text, Executor's first request is a search; add discover+preamble: ds 18.4 vs 10.6, gl 14.6 vs 8.2, gp 20.8 vs 10.1.
What the extra requests are [F]: (a) discovery: a search with 5 to 20 hits, then `describe.tool` for each tool whose arguments it needs (2.6 describe calls per task on ds), one per request; Executor sees only app names at the start, no tool list. Example `runs-ws28/scds-g1-a1_execsearch-p1-c1`, task 23cf851_3: search step 1 (9.6 units), then steps 4 to 8 call `venmo_show_transactions` with guessed arguments, `describe` only at step 9; v6 on the same task (`runs-ws31/scds-g1-m7_step-p1-c1`) takes 4 requests, 13.4 against 50.9, because the tool line and arguments were given before the start. (b) a data step often returns the raw reply: mean reply chars of a work step Executor / v6: ds 3628 / 2610, gl 4029 / 1414, gp 1251 / 901 (each reply is wrapped as `{ok, data:{content, structuredContent:{response}}}` and printed with indentation); v6 programs print only a summary. (c) errors: Executor "page_limit <= 20" validation errors 18 (ds), 8 (gl), 13 (gp); on gp also 16 JavaScript syntax errors (`await` inside a `.map` callback) in 8 tasks and 18 calls to tools that do not exist (`executor__search`, `executor__describe`). Retry steps are only 3.3, 1.7, 3.1 units of the gap: errors are not the main cause, discovery and bulky replies are. (d) repeated reads are rare: passwords read once per task (1.0 to 1.07).
Output: Executor writes 3410 / 3230 / 2486 tokens per task against v6 1856 / 1857 / 1621 (27 tasks); on all 30 tasks the written part (without thinking) is 2565 / 1944 / 377 against 1276 / 984 / 221: JavaScript with loops and error handling instead of one short call.
Counter-check: more discovery steps give a bigger gap (correlation 0.33 over 81 pairs; gap 5.8 with one discover step, about 22 with 8) but the gap is also there with one step [F]. Over all 30 tasks Executor is cheaper than v6 on 2 (ds), 5 (gl), 4 (gp) tasks only; the exceptions are mostly the PDF kind (see 4). Executor first vs later tasks on the test: ds 74.5 vs 80.9 (no gain from earlier tasks).

## 2. Executor on gpt-oss, practice 19 solved, v6 19 solved
Only one solves (5 each way; 14 both, 6 neither) [F]:
- Executor only: 22cc237_1, 302c169_3, 60d0b5b_3, 76f2c72_3, ccb4494_2. v6 failures: 302c169_3 picked the wrong alarm (thought 1917 tokens); 60d0b5b_3 sent the amount of the first listed request, no filter by person; 76f2c72_3 total 40 against 310 (bill parsing); ccb4494_2 liked the whole queue (it copied the API reply into its program, 906 thinking tokens); 22cc237_1 shared logic. All model reasoning, none from the agent's form.
- v6 only: 23cf851_1, ccb4494_1, e3d6c94_1, e3d6c94_2, e3d6c94_3. Executor: 23cf851_1 answer 9 against 11, one call without paging (default page of 5); e3d6c94_1/_2/_3 never found `spotify_show_recommendations` (searched "spotify playlist", used `search_songs`, 4 songs instead of 2) in 3 of 3 tasks, while Executor on ds and gl found it in 6 of 6 (code-only, v6 also); ccb4494_1 liked the whole queue.
- Neither: 22cc237_2/_3, 60d0b5b_1, afc0fce_1/_2, ccb4494_3 (shared, task hard for gpt-oss, code-only also fails them).
Step limit: no gpt-oss run of the three hit it (all 90 "completed"); only ds has step-cap runs (Executor 1, v6 2).
Own mistakes do not decide success: Executor gp with a code error or wrong tool name solved 14 of 23, without 5 of 7 [F].
What practice can explain: only a small, mixed set of failures (tool never found 3, no paging 1, shared hard 6). What it cannot: the test gap (67 of 168 = 40% against v6 116 = 69%). On practice Executor gets 63% = v6. With 30 tasks and one run each this is possible by chance but unlikely if the test rate were the true rate (about 0.8%) [I, my binomial]. The 108 tasks of ws32/ws33 show v6 70% on practice, 69% on test: practice and test difficulty are equal for v6; Executor was not run on the 108. First against later tasks makes no difference on the test (Executor 22/56 and 45/112; v6 39/56 and 77/112), so prediction or reuse does not explain it. Normal and strong search agents get 87 and 88: Executor is below plain search on gpt-oss. [U] cause of 67; candidates I can name from practice but not weigh: tool never found (needs real search quality), syntax and shape errors in JavaScript that accumulate, 22 requests on the test against 18 on practice (more room for failures).

## 3. Code-only on gpt-oss: 9 of 30 against 19
Failures 21 (counted, all in one class each) [F]:
| class | n | tasks |
|---|---|---|
| A answer given where none asked, every other check right | 6 | b119b1f_2, b119b1f_3, afc0fce_1, e3d6c94_3, 60d0b5b_2, 60d0b5b_3 |
| B same, and another check also wrong | 3 | 22cc237_3, ccb4494_2, e3d6c94_2 |
| C answer asked (bill kind), wrong | 3 | 76f2c72_1/_2/_3 (ignored the PDFs, e.g. 8092 against 368) |
| D state wrong, no answer problem | 9 | 7d7fbf6_1/_3 (compressed the `vacations` folder itself, deleted data), afc0fce_3 (called complete_task after only reading docs, 4 requests), 22cc237_1/_2, afc0fce_2, ccb4494_1/_3, 60d0b5b_1 |
Answers where none is asked: 13 of 24 action tasks (values like 1, "done", a transaction id); the other 4 given answers are in D without that failed check. v6 and Executor: 0 of 24 (their complete_task has no answer unless set). ds and gl code-only: 0 of 24 each. Prompt text on the answer is the same in all three. Without class A it would be 15 of 30 (A 6 are certain); 6 of the 21 are also failed by both rivals, 15 are solved by v6 or Executor [F].
Output 3x: 4803 tokens per task against 1675 (v6), thinking 1478 against 1454 [F]. All of the excess is written text: 32.6 code blocks per task (3.1 per request) where v6 sends one short call; 7.6k characters of code and 2.4k characters of prose per task; 16% of code lines are comments; 6.2 blocks per task are exact copies of a block just written (9% of code characters), e.g. the same `print(show_api_doc)` twice; scripts are rewritten whole with banners (23cf851_1, `runs-ws24/scgp-g1-ca-p1-c1`, steps 4 and 5). ds code-only also writes 3455 against 1856 tokens on the 27 tasks.

## 4. Code-only on DeepSeek: 32.4 against v6 48.5 on practice
| tasks | v6 | code-only | Executor |
|---|---|---|---|
| all 30 | 48.5 | 32.4 | 59.4 |
| without kind 76f2c72 (27) | 30.3 | 28.5 | 48.0 |
| only 76f2c72 (3) | 212.7 | 67.8 | 162.1 |
| without only 76f2c72_1 (29) | 34.8 | 32.6 | - |
[F] 76f2c72_1 alone: v6 446.9, code-only 27.4. Code-only is cheaper than v6 in 19 of 30 tasks, median -3.9, but mostly by small amounts. On the 27 tasks code-only writes +6.4 in output and saves 8.2 in input (start text 3.2k against 5.9k, shorter replies, no prediction).
Why 76f2c72 (bill totals, PDF reads "binary:..."): code-only ds tried the PDF three times, then summed the four .txt bills (368) and finished in 14 requests, solved. v6 ds and Executor ds went on searching: decompress, copy and delete files, search mail, notes, texts (v6 steps 6 to 49 in `runs-ws31/scds-g1-m7_step-p1-c1`), hit the 50-step limit, made changes to the system ("assert no model changes" failed), unsolved, 446.9 and 170.3. One v6 step ran into the length limit with 16384 thinking tokens (85 units, 19% of that bill). Executor ds 76f2c72_1 even computed 368 at step 42 but failed on leftover changes. gp and gl do not wander (gp v6 solved 2 of 3 cheaply); [I] the wandering needs the catalogue of tools plus a model that does not give up: code-only knows only `api_docs`.
Test: no clear difference (58.2 against 48.6, +9.6): code-only output is 35.8 against 13.4 (+22.4), input -12.8; per task it writes 8955 tokens (practice 4485). Why test needs twice the writing is [U] (test kinds are not readable here); on test the code-only cost is mostly output, on practice mostly input.

## 5. Design, model, benchmark
- Design (expected elsewhere) [I from counts]: Executor: no tool list at the start, so discover and describe are separate requests, more with more tools; raw replies in the context; no reuse across tasks (cost does not fall on later tasks). Code-only: all work written out as full scripts, 3 blocks per request, no summary of tool arguments (3.4 to 4.1 docs requests per task, 11 to 12.5 units on all three models); finishes with the answer slot in free text. Version 6: one short line per tool and parallel calls remove these costs; its own cost is the prediction (2.5 units) and programs.
- Model: gpt-oss JavaScript syntax errors and invented tool names (Executor), invented answer values (code-only; same model gives none through a tool call: model times form), copying whole API replies into programs (v6 gp), ds wandering and destructive moves on unreadable files (any agent with many tools), gl 76f2c72_2 fails for all three.
- Benchmark: page_limit <= 20 validation errors, answer check "answers match" punishes extra answers (in another app a harmless extra answer might pass), the unreadable PDF kind, login by phone number (6 to 12 wrong logins per model for Executor), `assert no model changes`.
Falsifiers: if Executor with a given tool list per task still needed 2 extra discovery requests, cause (a) is wrong; if code-only on gpt-oss with the answer slot forced empty still stayed under 15 of 30, class A is not the main cause; if Executor on the other 108 tasks were at 70% on gpt-oss, the test gap would be a test effect, not practice-visible.
Not done / limits: one run per task; step kinds by rules; test causes not examined by design; Executor and code-only not run on the 108 tasks.
