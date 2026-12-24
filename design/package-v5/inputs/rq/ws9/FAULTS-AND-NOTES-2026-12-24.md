# Faults and observations during the small use test (WS9), kept as they are found; no module is changed until the test ends

| # | Where | What happened | Effect on this test | Fix before the next step |
|---|---|---|---|---|
| 1 | loader | the benchmark's grader prints source lines when a check fails; the loader's code is longer than the file on disk, so it crashed on failed tasks and on the tasks after them in the same folder | none on the runs (grading comes after them); without repair only successes would have been counted. Graded offline with `ws9_analyze.py grade`: GLM 14 cells recovered, 34 of 34 stored grades reproduced, 4 of 4 known old failures failed again | give the patched code its own file name |
| 2 | Gather | the error text keeps only the last 300 characters and loses the name of the wrong argument | gpt-oss, task 57c3486_3: three failed tries with a login argument the tool does not take, then Gather was given up | keep the beginning; drop a login argument that the tool does not have; show the same error once |
| 3 | Gather | results over 20,000 characters are cut in the middle of a record | GLM, 6c2c621_3: five notes had to be read again | cut at a record boundary and say which items are missing |

**Observations**
- DeepSeek miscopies the long login token: 13 calls refused in v0 and 15 with Gather alone, all on tasks 4fab96f_2 and 76f2c72_2 so far; none in the versions with login names.
- gpt-oss asked Gather to run a changing tool (like many songs), which it refuses. A version of Gather for repeated changes would address gpt-oss's habit of one change per turn; candidate for later.
- GLM failed afc0fce_2 in both versions with login names and passed in both without. The logs show no fault of the names: it did not look up who counts as a friend in the phone contacts. The two failed runs are nearly identical, so this is one event; to be watched in the bill test.
