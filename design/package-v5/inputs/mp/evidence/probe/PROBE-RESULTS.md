# Cache probe results (memory phase, 2026-12-16)

Measured by the evidence auditor (the lead session) with the human's chat authorisation ("i authorize you to probe", 2026-12-16). Scripts and raw logs: `mp/probe/` (cache_probe.py, cache_probe2.py, cache_probe3.py, probe-run1/2/3.jsonl). The API key was read from the local env file by the script and never printed.

## Setup [F, what was run]
- Route: OpenRouter, model `deepseek/deepseek-v4.1-flash-1214`, provider pinned to "Inferact vLLM" (no fallbacks). This is NOT the university route (ScaDS) that phase B uses and NOT DeepSeek's own API; it is one third-party vLLM-style stack.
- 88 requests sent, 12 rejected with HTTP 429 (provider rate limit), total reported cost about $0.0180. Each request: about 7,000 prompt tokens, max_tokens=1, temperature 0. Nothing was sent to the university route; phase B was not touched.
- Synthetic content shaped like an A1 request: 17 tools (15 core, tools__search, tools__call), a system message of about 3,000 tokens, a short task, 3 seed tools per "user". A fresh random nonce at the start of the system message separates arms and replicates.
- Steps: s1 = first request of user u1 (task t1); s1b = identical repeat; s2 = same user, new task t2 (seeds unchanged); s3 = a different user u2, new task t3 (different persona and seeds).
- Persona location: `sys` = persona on a line near the start of the SYSTEM message (as in AppWorld, instructions.txt:4); `usr` = persona at the start of the first USER message.
- Arms: A1 = tools array fixed, no seeds. TXT = seed block appended AFTER the task text in the first user message. TXTPRE = seed block placed BEFORE the task text. ARR = seed tools appended at the END of the tools array. ARRMID = seed tools inserted in the MIDDLE of the tools array (index 8 of 17).

## Results: cached tokens / prompt tokens (share), n = valid readings (replicates and re-runs agree wherever both exist)
| persona | arm | s1 first | s1b repeat | s2 same user, new task | s3 other user, new task |
|---|---|---|---|---|---|
| sys | A1 | 0/6659 (0%) n=2 | 6656/6659 (100%) n=2 | 6528/6660 (98%) n=2 | 896/6658 (13%) n=2 |
| sys | TXT | 0/7422 (0%) n=3 | 0/7296/7422 (98%) n=4 | 6528/7423 (88%) n=4 | 896/7394 (12%) n=2 |
| sys | TXTPRE | 0/7408 (0%) n=1 | 0/7296/7408 (98%) n=2 | 7296/7409 (98%) n=2 | 896/7409 (12%) n=1 |
| sys | ARR | 0/7402 (0%) n=2 | 7296/7402 (99%) n=2 | 7296/7403 (99%) n=2 | 896/7379 (12%) n=2 |
| sys | ARRMID | 0/7387 (0%) n=2 | 7296/7387 (99%) n=2 | 7296/7388 (99%) n=1 | 896/7388 (12%) n=2 |
| usr | A1 | 0/6659 (0%) n=2 | 6656/6659 (100%) n=2 | 6528/6660 (98%) n=2 | 6528/6658 (98%) n=1 |
| usr | TXT | 0/7422 (0%) n=2 | 7296/7422 (98%) n=1 | 6528/7423 (88%) n=2 | 6528/7399 (88%) n=2 |
| usr | TXTPRE | 0/7408 (0%) n=1 | 0/7408 (0%) n=1 | 7296/7409 (98%) n=2 | 6528/7409 (88%) n=2 |
| usr | ARR | 0/7402 (0%) n=2 | 7296/7402 (99%) n=2 | 7296/7403 (99%) n=1 | 6528/7379 (88%) n=2 |
| usr | ARRMID | 0/7387 (0%) n=1 | 0/7296/7387 (99%) n=2 | 7296/7388 (99%) n=2 | 4480/7388 (61%) n=2 |

Note: where a first request (s1) failed with 429 the following s1b became the first request and is 0 cached; those cells show two values. Cached counts are multiples of 128 tokens (cache block size on this stack).
## Reading [I] (interpretation by the auditor; not a repo finding)
1. **Identical repeats hit the cache almost fully** (6,656 of 6,659 and 7,296 of 7,402 tokens), so the stack caches prefixes and the probe can see it.
2. **Persona in the system message (the AppWorld layout) leaves almost nothing shared across users:** another user's request reused only 896 of about 6,660-7,400 tokens (12-13%), which is just the system text before the persona line. In this render order the tools array comes after the system message, so a persona early in the system message makes the tools unshareable across users. Moving the persona into the user message made the shared system+tools prefix reusable across users (6,528 tokens, 88-98%). In real AppWorld the persona is at line 4 of the system text, and every task has its own supervisor persona, so the cross-session shared prefix there is smaller still. Consequence [I]: cache warmth at the start of a session is close to nil whatever the memory design is; cache effects live inside a session (across turns), not between a user's sessions.
3. **A seed block placed AFTER the task text is never cache-read in a later task** (same user, new task: 6,528 cached = the shared prefix before the task text, 88%; the roughly 770 block tokens are billed fresh every session). **The same block placed BEFORE the task text is cached for the same user's next task** (7,296, 98%; 'TXTPRE'). On this stack the block's position relative to the changing task text decides it.
4. **Seeds as tools at the END of the array did not break the shared prefix** (ARR: 7,296 cached for the same user, 6,528 shared across users when the persona is not in the system message). **Seeds inserted in the MIDDLE of the array lose the part after the insertion point** (ARRMID, cross-user: 4,480 of 7,388, 61%, against 6,528 for end insertion). So "seeds in the tools array break the cache" is true or false depending on where in the array they fall and on the render order; this does not contradict the workspace's Stage A result on the university route (a different stack, where array changes lost 20-35% on DeepSeek and everything on gpt-oss), but it shows the G39 premise ('array = cache loss, text = cache safe') is not a universal rule and the existing harness's sorted `core + seeds` list sits in the harmful middle-of-array case if seed names sort among core names.
5. **For M3's design** [I]: put the seed block before the task text if it is text; an end-of-array arm is a legitimate comparison arm; the warm/cold-gap model for cross-session reuse should be dropped or replaced by a within-session accounting for AppWorld, because session starts are near-cold in this layout.

## Limits (all must travel with any use of these numbers)
- One third-party provider (Inferact vLLM via OpenRouter) and one model version (deepseek-v4.1-flash-1214). NOT the university route used by phase B and not DeepSeek's own API. Results transfer to another stack only as a hypothesis.
- Synthetic content and single-turn requests with a one-token answer: no assistant/tool-result turns, no real AppWorld request bodies, no thinking. Rendering of tools into the prompt is inferred from where the cached prefix ended, not read from the provider.
- Cache blocks are 128 tokens; 'cached' counts are multiples of 128.
- 12 of 88 requests were rejected with HTTP 429 (provider rate limit); every cell reported has at least one valid reading and replicates agree exactly wherever both exist (n shown). A few cells have a single reading.
- Within one account; a unique nonce prefixed each arm so arms do not share cache. Cross-account effects through OpenRouter's shared credentials (CacheProbe, 2605.30613) were not tested.
