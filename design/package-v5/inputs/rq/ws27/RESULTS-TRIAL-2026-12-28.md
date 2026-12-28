# Strong search agent: fault check on 9 practice tasks x 3 models
Plan: `PROTOCOL-PRACTICE-2026-12-28.md`. All 27 runs finished. Purpose: faults only; 9 tasks say nothing about how good it is.

- **The search:** 96 of 96 queries were answered with the joined order, none fell back to keywords only. Answers: ten short lines; an exact name gives the full definition.
- **Solved:** DeepSeek 8 of 9, GLM 6 of 9, gpt-oss 3 of 9.
- **No fault of the new search found.** Four sessions reached the 50-step limit. Two are GLM repeating one login (49 and 45 times), the known behaviour of GLM with normal search. Two are gpt-oss on task kinds that it rarely solves with normal search either (stored practice runs).

## Trouble on the way: rate limiting on GLM
- The university server answered GLM with HTTP 429 between 19:10 and 20:40 UTC: 11 times in this check, 6 times in the big test (WS25). DeepSeek and gpt-oss: none.
- GLM was already slow before this check reached it (19:00: middle answer time 27 s instead of about 1 s). But the 429s began and ended with this check. [I] Both probably played a part; the check added a fourth GLM program.
- Effect on the big test: some GLM sessions were broken off and restarted from the beginning, as its rules say. They are not counted twice. Lost time, no lost run.
- **Consequence:** nothing more is run on GLM beside the big test. The policy with smarter search runs on DeepSeek now; gpt-oss after it, if the server stays calm; GLM when the big test's GLM runs have ended. This changes only the order, not the plan.

One run of the big test (normal search, GLM) ended because the conversation had grown past what the server accepts (HTTP 400). By the rule in force it counts as not solved. It is not related to the rate limiting.

## Comparable runs
NOT COMPARABLE and not compared: 9 tasks, one run each, other time than the stored runs. The verdict COMPARABLE is needed only for the comparison of the 90 runs that follow.
