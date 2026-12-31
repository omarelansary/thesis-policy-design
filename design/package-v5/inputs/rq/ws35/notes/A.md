# Reader A: why ODFuse and version 6 differ (AUTH-134, INT-T-274)
Runs read: runs-ws33 (108 tasks), runs-ws31 (30 tasks), runs-ws24 agent ca (code-only). Scripts: `ws35/A_*.py`. [F] counted, [O] observed, [I] my reading, [U] unknown. "ODF" = ODFuse, "V" = version 6, "k" = thousand bill units.

## Answer in three sentences
1. DeepSeek: ODF is cheaper because it needs 6.1 requests where V needs 10.5 (each extra V request costs about 2.4k) and because V pays one prediction call (6.9k) on first tasks; this is broad (63 of 108 tasks, median -1.75k), not two tasks.
2. GLM: the 6,100 thinking tokens are in every task and every step (ODF is above code-only on 30 of 30 tasks, median 4.3 times), about a third of the thinking text is about the instruction's own rules, and the same prompt does NOT raise thinking on DeepSeek or gpt-oss, so it is an interaction of this prompt with GLM, not of the step rule in general.
3. GLM +9 solved: the practice runs show no advantage (net +1 of 138 tasks, wins 4 against 3); gpt-oss: ODF solves 22 fewer because its code makes unchecked guesses in one big step (wrong field wrapper, system clock, "first match", dropped qualifier, no answer given), which DeepSeek and GLM running the same prompt do not do.

## Part 1. DeepSeek, 108 tasks: bill ODF 33.2 against V 36.2
Mean difference by part (k per task, V minus ODF) [F]: prediction +2.73 (ODF 0), start text repeated +1.86, new text repeated +1.38, output +0.40; ODF pays more for new text -2.54 (prints API docs, rule 5) and start text once -0.8. Net 3.0.
| Cause | Count | Evidence |
|---|---|---|
| V has more requests: V 10.5, ODF 6.1; ODF fewer in 99 of 108 | 99 tasks | when ODF has as many or more requests (9 tasks) ODF is dearer by median +12.0k; when fewer (99) cheaper by median -3.2k. Same on ws31: 5 tasks +7.8k, 25 tasks -1.5k. Slope 2.4k per request, r = 0.62 (101 tasks with |diff| < 40k) |
| V spends two requests on profile / passwords / login / date before any work (pattern "LL" in at least 92 of 108 V runs); ODF merges them with the first fetch (step 3) | 92+ | events.jsonl of runs-ws33 m7_step. V per task: 4.7 program steps, 3.6 single-call steps, 2.2 multi-call steps |
| V prediction call on first tasks | first tasks 6.87k, later 0.58k and 0.73k | first tasks: ODF -8.0k, second -2.3k, third +1.3k. V first task minus its prediction = 33.5k, ODF first task = 32.3k, so the whole first-task gap is the prediction [F] |
| Tails go both ways, net -45k | 7 tasks with abs diff >= 40k | ODF wins 692c77d_1 (-179k), 3ab5b8b_3 (-137k), 2a163ab_2 (-86k): V ran 24,086 and 21,690 thinking tokens in 28 and 21 requests. V wins 2a163ab_1/_3, 383cbac_2/_3 (+61 to +130k): ODF printed whole lists once (new text 63 to 108k against 7 to 12k). Runs with new text > 40k: ODF 5 (17% of its bill), V 1; thinking > 10k: V 2 (9%), ODF 0 |
Without these 7 tasks: -2.8k per task over 101 tasks, so the effect does not rest on outliers [F].
Against: ODF's saving is smaller than its extra cost where its steps are not fewer; on the test tasks the gap is also 42.7 v 48.6 with first tasks 41.4 v 51.4 and later 43.3 v 47.2, same shape as here [F, table.json]. Would show it wrong: V with fewer requests than ODF and still dearer (not seen: 9 exceptions all go the other way).
[I] V's extra requests come from its JSON call interface: a dependent call (login after passwords) costs one request unless the model writes a program; ODF's code pipes values inside one block. Not tested by ablation.

## Part 2. GLM bill 60.4 against 25.4 (108 tasks)
Bill difference 35.0k: output +21.9k (thinking 6,148 against 1,256 tokens, x4 = 19.6k), new text +12.2k and repeated +1.8k (docs printed, long replies), prediction -2.2k [F]. ODF is dearer in 107 of 108 tasks.
- All tasks, not a few: ODF minimum 1,084, p10 2,077, median 5,800, p90 10,014 thinking tokens per task; only 8 of 108 tasks are below code-only's mean of 1,782. 11 runs above 10k carry 19% of the bill [F].
- All steps: median 694 thinking tokens per request against 65 (V) and 58 (code-only); step 1: 883 against 122 (code-only); highest at steps 3 and 4 (1,901 and 1,499), the first steps that write real code [F].
- What it thinks about [F, crude keyword split of reasoning text, 2.8M characters]: 36% in paragraphs about the prompt's rules (rule 5 verify spec, rule 9 Phase 1 checks "execution-decision / argument / environment ready", "fuse", "cited doc fields"); code-only 0%, V 1%. The rest has the same shares as code-only (alternatives and doubts 29% in both, code drafting 16 to 17%) but 3.7 times more text per task (25.7k against 6.8k characters).
- Instruction as cause: same model, same code interface, same 30 tasks: code-only 1,782 thinking tokens, ODF 7,203; ODF higher on 30 of 30. V with the shortened step rule on GLM: 1,530 (30 tasks), V without step rule about 1,900. On DeepSeek code-only 1,321 against ODF 1,352 and on gpt-oss 1,478 against 1,470: no effect. So not the step rule; the full ODFuse prompt (spec check in three steps, two-phase planning) with this model. [I] strong, not an ablation: [U] which rule or whether the few-shot example matters.
Example 0d8a4ee_1 (runs-ws33/scgl-g1-ca_odf-p1-c6, steps 3 and 4: 6,659 and 8,090 characters): checks "do not have a venmo account" cannot be read from the contact schema, lists three options, re-derives the pagination rule, decides to sweep all contacts.
Against: GLM gets 29 of 30 and 104 of 108 solved with it, so the thinking buys no visible accuracy on practice tasks (see Part 3).

## Part 3. GLM +9 of 168 on test, 104 against 104 on practice (+1 of 30)
[F] Practice, 138 tasks (both sets): ODF-only solved 4 (3ab5b8b_3, 692c77d_1; 76f2c72_2, 76f2c72_3), V-only solved 3 (4ec8de5_1, 37a8675_2; afc0fce_2). By task kind (ws33): V better in 2 kinds, ODF better in 2, equal 32. If the test rate (+5.4 points) held, about +7 would be expected on 138 tasks; seen +1. So the practice runs give no sign of the test advantage, and I cannot explain it. Three candidate mechanisms exist, each seen in practice but not decisive:
| Mechanism | Counted | Direction |
|---|---|---|
| ODF writes about alternative readings of the task in its first two requests (words such as ambiguous, alternative, interpretation) | ODF 50 of 108 tasks, V 4 of 108 | both V-only failures 692c77d_1 ("songs in my playlists which I have liked": V used liked playlists; ODF wrote "Wait, alternative parse ... liked playlists?" and chose songs liked) and 3ab5b8b_3 ("album library that I have liked": V took albums, ODF listed both readings) are this |
| Answer format: V answered "$314" and "$310" (76f2c72_2, _3, ws31) and failed; ODF gave bare 314, 310 and passed (rule 7: bare value). Only 2 runs in both sets have a "$" answer | 2 | favours ODF; the whole +1 on ws31 comes from this |
| ODF failures are different: 37a8675_2 side effects (tried several cards, top-ups of the balance), 4ec8de5_1 double counted songs in both libraries (41 against 39), afc0fce_2 not read | 3 | favours V |
[I] The extra thinking may catch misreadings and format slips; practice data cannot tell whether it does at the test rate. [U] The test runs are closed to me.

## Part 4. gpt-oss: ODF 54 against V 76 of 108
Only V solves 31 tasks, only ODF 9, both 45, none 23. By task kind (36 kinds): V better in 17, ODF in 5, equal 14; in 6 kinds ODF solves 0 of 3 and V at least 2 (2a163ab, 3c13f5a, 4ec8de5, 4fab96f, 6171bbc, c901732). Tasks within a kind are not independent. 27 tasks need an answer (ODF 17 solved, V 23); 81 are actions (ODF 37, V 53), so most of the gap is actions.
Main cause of each of the 31 only-V tasks (one per run; 17 read step by step, 14 labelled from errors, assertions, code comments and automatic tags: 0d8a4ee_2, 6171bbc_1/_2/_3, b7a9ee9_1, ce359b5_2, df61dc5_1/_3, cf6abd2_1, 4fab96f_3, 2a163ab_2, c901732_1, 4ec8de5_2, 50e1ac9_2):
| Cause | n | Task ids |
|---|---|---|
| Unchecked guess about data in one block (first of several matches, "all friends are roommates", date format, query meaning) | 10 | c901732_2 (three playlists with the same title, took first: song 30 of the wrong playlist), e85d92a_1 ("Assume the first result is the correct artist" with sort_by follower count), e85d92a_2, 2a163ab_1 (assumed phone date is "2023-05-18"; real "Thursday, May 18, 2023", nothing matched, nothing done), 2a163ab_2, 3c13f5a_1/_2/_3, cf6abd2_1, df61dc5_1 |
| Misread the response schema: code indexes ["success"] or tests "success" in page (the doc lists response_schemas.success) | 5 | 07b42fd_2, 0d8a4ee_2, 4fab96f_1 (empty result accepted as "nothing to remind"), 6171bbc_1/_2 |
| Argument error (422 validation, "Unexpected parameter access_token") then moved on | 5 | b7a9ee9_1, ce359b5_2, df61dc5_3, c901732_1, c901732_3 |
| System clock instead of the environment date (2026 vs 2023) | 3 | 4ec8de5_1 (years {2026, 2025}, answer wrong), 68ee2c9_1, 4fab96f_3 |
| Final answer not given: correct list printed, then complete_task() with no answer | 3 | 50e1ac9_1, 50e1ac9_2, 4ec8de5_2 |
| Task qualifier dropped or misattached | 3 | 3ab5b8b_3 (downloaded all liked songs, not those of the album library), 692c77d_1 (all liked songs, not those in playlists), 383cbac_2 (summed wrong set: 515 against 396) |
| Partial failure in a big step, then re-run on changed state | 1 | 229360a_2 |
| Declared impossible ("cannot_complete: play count not available") although V read play_count with show_song | 1 | 6171bbc_3 |
Across all 54 ODF failures (causes overlap): schema wrapper 14 runs (11 fail, 3 solve); explicit assumption comment 29 runs (21 fail, 8 solve); argument/validation error 13 runs (8 fail); system clock 10 runs (6 fail); a step failed and the next step completed the task anyway 23 runs (16 fail) [F]. In DeepSeek and GLM runs of the same prompt: wrapper 0 and 0, assumption comments 0 and 0, validation errors 0 and 0, clock 4 and 2 (all solved bar one) [F].
Why gpt-oss and not the others [O]: in the step with the first write, gpt-oss also fetches in the same step in 64 of 76 runs and prints in that step in 14 of 76; DeepSeek 12 of 78 and 61 of 78; GLM 22 of 78 and 73 of 78. gpt-oss applies rule 9 (bundle everything, print only what flows nowhere) literally and does not look at intermediate results; V's steps show results (V 11.0 requests, ODF 6.2). [I] this is why guesses are not corrected.
The 9 only-ODF tasks, V side (I read 5): 287e338_2 and 530b157_3 V read only the first page (recommendations; text messages, took $37 from the newest message) and guessed; df61dc5_2 V cut the window at 12:00; 68ee2c9_3 V's program calls were malformed over several requests and it did nothing; ce359b5_3 V removed 3 of 26 songs. Not read: 68ee2c9_2, 6c2c621_1/_2, b0a8eae_2. So V also guesses (first page only); ODF's pagination rule 6 fixes that.
Against: ws31 (30 other tasks) gpt-oss ODF 18, V 19, with the same behaviours at lower rates (wrapper 4 runs, clock 8, assumption comments 4); so the size of the gap depends on the task mix; 108 tasks come from 36 kinds and 17 kinds drive the gap. One run per task: ties on the same kind (3 of 3) are not chance. Would show the guess story wrong: gp ODF runs without any of the tags solving less than those with them (not so: no-assumption-comment runs 46 of 79 solved, with comment 8 of 29).

## Unknown
- Which part of the ODFuse prompt makes GLM think 4 times more (no ablation on GLM); whether that thinking prevents errors at the test rate.
- Why V needs 4.4 more requests than ODF on DeepSeek: I see the "LL" prefix (2) and many single-call steps; I did not test a V without the JSON call interface.
- Whether gpt-oss's blind bundling is caused by rule 9 or by the model's habits with long prompts; DeepSeek and GLM are the control, not an ablation.
- 4 of 9 only-ODF tasks on gpt-oss and 8 of the 23 shared failures were not read.
- The test-task advantage of ODF on GLM (+9) has no practice explanation.

## For a new kind of task or another benchmark
- A policy that reads full docs before every first call (ODF) pays a fixed price in new text and, on GLM, in thinking; it saves requests. Step count and thinking length depend on the model-prompt pair, so a cost claim needs the model in the label.
- ODF's accuracy depends on the model obeying "observe, then act": it fails on gpt-oss where the model bundles blind. A task kind whose parameters can be guessed (dates, names with several matches, schema wrappers) exposes this; kinds with fixed steps do not (ws31).
- V's accuracy is more stable across models (76, 104, 105 of 108) but it needs more requests, and its first tasks carry the prediction cost.
- Check before moving to another benchmark: the final-answer format ("$" or bare), the environment clock, and response wrappers in the docs: each cost 2 to 14 runs here for reasons unrelated to tool choice.
