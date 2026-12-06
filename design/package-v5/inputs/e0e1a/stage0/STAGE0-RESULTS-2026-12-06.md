# Stage 0 results (AUTH-073; run by the human, interpreted by the lead, 2026-12-06)

Ledgers: `ledger-{dsflash,gptoss,minimax,glm}.jsonl` (usage counts, times, codes; no response text, no key). **Attempts used: 24 of 36** (9 + 9 + 3 + 3). No HTTP 429 occurred.

| Model | Result | Evidence |
|---|---|---|
| DeepSeek-V4.1-Flash | **works**, 9/9 | cached and created counts reported; probe 10 s after the first send read 99.8 to 99.9% of the prompt from cache; cached counts are multiples of 64 |
| gpt-oss-120b | **works**, 9/9 | same; cached counts multiples of 16; the first request already shows 80 cached tokens at every size (a constant shared prefix before the nonce, about 1% of 6.9k tokens; below the 0.05 leak threshold but it will be reported in the negative control) |
| MiniMax-M3 | **not available to this key**: HTTP 403 "requested model ... is not available for this API key, or the model name is invalid" | 3 attempts, all 403 |
| GLM-5.3 | **blocked**: HTTP 403 "litellm.PermissionDeniedError: Model is blocked" | 3 attempts, all 403 |
So the observation "only DeepSeek works" is half right: **gpt-oss-120b works too**; the other two are refused by the proxy for this key (an access or naming matter, not a rate limit). Whether the model id or the key's permissions are at fault is unknown [U].

## Sizing (observed tokens against the nominal 5k/20k/70k; plans use chars/4 with the same text for every model)
| Model | s5k | s20k | s70k | chars per token | recommended per-size scale |
|---|---|---|---|---|---|
| DeepSeek-V4.1-Flash | 8,201 | 27,818 | 89,342 | 2.9 to 3.0 | s5k=0.61, s20k=0.72, s70k=0.78 |
| gpt-oss-120b | 6,870 | 23,257 | 73,863 | 3.5 to 3.7 | s5k=0.73, s20k=0.86, s70k=0.95 |
The scale differs by size because the tool block and the system text do not scale with the turns; per-size scaling (`--scale s5k=..,s20k=..,s70k=..`) is used. Both tokenizers produce more tokens than chars/4 for this synthetic text.

## What this changes [I]
- Two of the four planned models give usable cache counts at 8k to 90k tokens at the stage-0 gap of 10 s; DeepSeek on this route cached from the second request (no third-request effect seen at this gap; E0 gap/variant cells are what matter).
- The authorisation for the plan of an inaccessible model does not make progress; the plans for MiniMax-M3 and GLM-5.3 are **not** re-run: AUTH-073's ceiling leaves 12 attempts, a new run of both plans needs 18, and the human must decide first.
- Code change after the run: the harness now stops after **one** attempt on HTTP 401/403/404 (it spent 3 on each refused model); offline test added (ALL OK).
