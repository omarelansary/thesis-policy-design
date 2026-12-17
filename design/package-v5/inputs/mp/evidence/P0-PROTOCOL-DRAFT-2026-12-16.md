# P0 protocol draft: real-route cache check (proposal; nothing here is authorised or run)
Evidence auditor, 2026-12-16. Needs the human's written go and a recorded AUTH (AUTH-078 excludes model requests and spend without the human's approval; recording in `ops/AUTHORIZATIONS.md` is the lead's job, not mine).

## Question
On the route phase B uses (university API, DeepSeek-V4.1-Flash), does the same cache pattern appear as in the OpenRouter probe (`probe/PROBE-RESULTS.md`)? Four readings: (1) identical repeat is cached; (2) a different user shares the prefix when the persona is outside the system message and not when it is inside; (3) a seed block before the task text is cached for the same user's next task and one after it is not; (4) tools added at the end of the array keep the prefix, tools inserted in the middle lose the part after the insertion.

## Design (reuses the tested script `probe/cache_probe3.py`; only the endpoint and key change)
- Requests: max_tokens = 1, temperature 0, about 7,000 prompt tokens, synthetic content (no AppWorld, no personal data). Arms A1, TXT, TXTPRE, ARR, ARRMID; persona in the system message vs the user message; steps s1, s1b, s2, s3; 2 replicates.
- Size: 88 requests in total (as in the probe), sent one at a time, at least 8 s apart. About 620,000 prompt tokens in all.
- Free route: no money, but it shares load with phase B.
- Output: a table of cached tokens over prompt tokens per arm and step, in the same form as the probe, plus the raw log.

## Stop rules (written before running)
- Stop at the second HTTP 429 or timeout in a row; do not retry in a loop.
- Do not run while phase B's watchdog is restarting; run only in a quiet window or after phase B has finished (the human or the other lead says which).
- Do not read any phase B output; send nothing else to this route.

## What the result can and cannot say
- It can say whether the cache layout rules from the probe hold on this route. Whether the route reports cached tokens at all is itself a finding; if it does not, the answer is "not measurable on this route" and P is blocked on a different route.
- It cannot say anything about accuracy, real AppWorld requests, multi-turn sessions or other models.

## What the human must supply
1. Go for P0, and the timing (now at low rate, or after phase B finishes).
2. Confirmation that the university route may take about 88 one-token requests.
