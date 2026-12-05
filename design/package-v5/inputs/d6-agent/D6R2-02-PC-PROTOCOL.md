# D6R2-02: protocol of pilot P-C (round 2, R2-C and part of R2-A) on ATRBench; written 2026-12-02 BEFORE the first request (AUTH-069 amendment 4)

Estimation only; ATRBench is synthetic; DeepSeek-V4.1-Flash on the university API only (no other model; never pooled with P-A or P-B). Labels [F] [I] [U].

## Question
Round 1's P-B found that ten model-written notes put into the prompt as text did not beat our rule-based seed block M (M−F +0.102, +0.050 to +0.158; +0.066 without truncated sessions). The second audit said this was **not an equal-information test**: the notes could not offer a tool, and only 24% of them named one. **P-C asks:** (R2-C) if the writer is *told to name the tools* and the named non-core tools are **converted into offered (callable) seeds** by the same frequency rule M uses, does that match M, and is the gain the callable tool or the text? (R2-A part) is a ≤60-word summary as good as the **raw earlier session text** it summarises, and how many tokens does it save?

## Units, data, order
- The **244 non-core-gold test sessions** of P-A and P-B (same sessions, same instruction text, same core of 5, same 74-tool catalogue, same prompt, scoring, deterministic TF-IDF search stand-in, K = 3, at most 2 queries, a second request if the answer has a SEARCH entry, the Amendment 1 sentence of P-A; temperature 0, seed 100; read-phase cap 4,000 tokens; 20 s between requests; stop on HTTP 400/401/402/403 or two failed calls in a row; the loop does not retry a 403). The 40 core-gold sessions are not run (not reported before either).
- **Order:** the 244 sessions in a fixed pseudo-random order (sha256 of the session id), all arms of a session together, so that if the cap ends the run early the complete cases are a random subset of sessions and not the last personas (the second audit asked for complete cases to be stated; P-B's persona order made missing cells non-random).
- Nearest earlier sessions: the 10 nearest learning sessions by TF-IDF over all 568 learning sessions (own and others), exactly as P-B (`units2.json`, `near`). 475 distinct learning sessions are needed by the 244 test sessions.

## Phase W (write; one request per needed learning session, at most 475, resumable, up to two tries)
One message: "You keep a memory for an assistant that acts for one user through tools. Below is one finished session. Write a memory note of this session, at most 60 words, **that names the tools the assistant called and says what each was used for**, so that it helps the assistant with this user's future requests. Answer with the note only.\nSession request: {request}\nDetails: {task_params, cut at 600 characters}\nTools the assistant called, in order: {the tool names of the session's gold trajectory}." The writer sees exactly what P-B's writer saw (request, parameters, executed tool names); the only change is the instruction to name the tools. `max_tokens` 8,000. A note empty after two tries is left out and counted.

## Arms (each a different prompt; everything else as P-A/P-B)
- **N** core only (rerun the same day).
- **M** the 3 seeds of the rule record as in P-A (non-core tools most frequent among the tools of the 10 nearest learning sessions; ties by name), offered as callable tools next to the core. Rerun.
- **X** the P-A placebo seeds (other personas' same-domain history, equal count). Rerun (the seed-side placebo).
- **C** (**notes converted into seeds**): the same frequency rule as M, applied to the tool names that **appear in the text of the 10 nearest notes** (a non-core catalogue tool name matched as a whole word; one count per note), top 3, offered as callable tools; **no note text in the prompt**. If a session gets no seed, its C prompt equals N's and the N result is copied (no request).
- **T** (**the same notes as text**): the 10 nearest notes in the block "Notes from earlier sessions (they may or may not be relevant to this request):" before the request; core tools only; no seeds (this is P-B's arm F with tool-naming notes).
- **R** (**raw earlier sessions as text**): the 10 nearest learning sessions as the writer saw them (request; details cut at 600 characters; tool names), block "Earlier sessions (they may or may not be relevant to this request):"; core only; no seeds. R against T at equal count measures what the summary loses or saves.

## Requests
Notes 475 (plus retries) + first requests 244 × 6 arms (copies for empty seed sets) + second requests (about 90% of first requests). **Expected about 3,300 successful requests, about 4,300 to 4,900 attempts because about a third of calls fail on HTTP 429 and count. Hard cap 5,000** (the charter's limit per pilot; a raise needs the human). If cells are missing at the cap, the analysis reports the complete sessions only (a random subset by the order above), says how many, and the run is not extended.
**Smoke run (before the real run):** the first 3 sessions of the order, counts only (finish reasons, note lengths, the share of notes naming a tool, seeds extracted), never a hit rate.

## Measures (all paired per session; persona-clustered bootstrap, 20 clusters, 2,000 resamples, seed 1; "different" only if the interval excludes 0)
1. Final hit (the gold tool among the final named tools); contrasts C−N, C−M, C−X, C−T, T−N, R−N, R−T, M−N, M−X, M−T, R−M; rescue and harm counts.
2. Search rate; tokens per session; prompt tokens; bill-shaped cost at r = 0.05 (and 0.1, 0.025).
3. **Write cost counted for the sessions that use the notes:** per note (1.25 × prompt + 5 × completion) and, in steady state, one note per session (about 1 × the per-note cost) and also spread over the 244 test sessions as in P-B (stated as an upper bound).
4. Seed quality: share of the 244 sessions whose C seeds (M seeds) hold the gold tool; share of notes naming at least one executed tool; share of tool names in notes that were not executed (invented).
5. **Truncation (every pilot):** sessions with any answer cut at the cap, by arm; every contrast also without sessions truncated in either arm of the pair.

## Predictions (before any request)
- **C1** C raises the hit over N: **C−N +0.15 to +0.30** (notes that name the executed tools carry the same information as the rule record; M−N was +0.238 to +0.254).
- **C2** **C is not resolved from M**: C−M between −0.07 and +0.03. **Falsifier of "a model-written note converted to seeds is as good as the rule record":** M−C ≥ +0.05 with an interval excluding 0. **Falsifier of "the rule record is at least as good":** C−M ≥ +0.05 with an interval excluding 0.
- **C3** **Callable beats text:** C−T ≥ +0.05 with an interval excluding 0 (T−N +0.05 to +0.20). Falsifier: C−T below +0.02 or its interval includes 0 (then the gain was never in making the tool callable).
- **C4 cost:** C costs more than M once the write cost is counted (steady state, one note per session: at least +1,000 bill-shaped units per session; P-B's untold writer cost 1,287 per note); falsifier: C including the write cost is cheaper than M.
- **C5 placebo:** C−X ≥ +0.05 with an interval excluding 0 (converted seeds beat other users' same-domain seeds), as M−X was +0.123.
- **C6 summary against raw (R2-A part):** R−T between −0.05 and +0.10 (the raw text holds at least what the note holds); R's prompt tokens exceed T's by 100 to 800 per session (a note is at most 60 words; a raw ATRBench session is about 150 tokens, so the saving here is small and **says nothing about real long sessions**). Falsifier of "a 60-word summary keeps the useful information of the raw session": R−T ≥ +0.05 with an interval excluding 0.
- **What I will not conclude:** anything for real users or the whole session bill; anything about Mem0, Letta, Zep, PRefine; the raw-against-summary saving at real session sizes (calculation only, in the round-2 report).

## Stop rules and next steps
Ends when every cell is done, or at 5,000 requests, or on a stop condition. **If C−M is not resolved and C costs more: report "a model-written note converted to seeds equals the rule record at the cost of a model write" and the note write is not worth it for tool offering.** If M−C ≥ +0.05 resolved: report that the note writer loses information the rule record keeps, with the share of invented or missing names. If C−M ≥ +0.05 resolved: report that notes beat the rule record on hit and change the candidate in D6B-01 from "rule record" to "note, converted to seeds" **as a question for the human**, with the write cost beside it. If C−T is not resolved: the gain of notes is the text, not the callable tool, and P-B's reading changes.

## Limits stated in advance
Synthetic personas; one model that is also the writer; writer input is the gold trajectory's tool names (a live agent would have the executed tools too); TF-IDF retrieval; one replicate; no updating, merging or expiry of notes (plain append); the raw sessions of ATRBench are tiny, so the token saving of a summary is not what a 20,000-token resume would show; scoring is naming, not completion.
