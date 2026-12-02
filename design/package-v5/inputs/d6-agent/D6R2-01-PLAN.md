# D6R2-01: round-2 plan (written 2026-12-02 after step 1; AUTH-069 amendment 4; charter `D6-ROUND2-CHARTER.md`)

Estimation only; labels [F] [P] [I] [U] [A]. Nothing here is a policy choice; thresholds, core size, expiry period and the final policy are the human's. DeepSeek-V4.1-Flash on the university API only. No money, install, clone, pull, push or merge. Raw logs stay in git-ignored folders.

## 1. The question and the bar
For a returning user, which memory component lowers the **average bill** of a session at nearly the same accuracy against (a) no memory (N), (b) round 1's **S** (text-keyed, all users pooled, no switch; pilot arm M) as the retrieval bar, and (c) the user's own history alone; and which is plain retrieval under another name.

**How I will label a component "memory of the person" or "retrieval" [I].** A component is **memory of the person** only if its gain over the *equal-size placebo built from other users' histories* (same count, same domain or task, same format) is resolved (interval excludes 0), in a source where users differ. If the placebo recovers the gain, or the same store works when the user is not part of the key, it is **retrieval** (by task text or by tool). Components whose store is intrinsically one user's own earlier turn (a resume summary, a saved answer of the user's own call) are tested against a *foreign* store of the same shape (another user's summary or answer): if a foreign one works equally well, the component carries no information about the person.

## 2. What each source can and cannot test
| Component (charter section 4) | ATRBench (284 test sessions; 20 synthetic personas; learning and test sessions with request, parameters, gold tool calls with arguments; test sessions carry a personal rule) | A transparent simulator with drift ("ShopWorld", built here, synthetic, frozen generator, leakage tests) |
|---|---|---|
| R2-A resume summary | **Partly**: whether a short summary keeps the information of the raw earlier session (accuracy) and its token size; the raw sessions are small (about 150 tokens), so the saving at real session sizes is **arithmetic from DPR-0006, not measured** | Yes: earlier session with a large raw tool response (a result list of about 12 records), resume next day; raw transcript against Q&A pair against 3-to-4-line summary against nothing; accuracy and tokens measured |
| R2-B saved tool question and answer | No (no tool responses are recorded; nothing changes) | **Yes**: repeated calls avoided, wrong-answer risk when the answer drifts, update and expiry rules (V5-R14) |
| R2-C notes into seeds | **Yes** (the equal-information rematch the second audit asked for) | no |
| R2-D progressive preference file | **Partly**: the test sessions have personal rules that the learning sessions show by behaviour; no change over time, so write rules and staleness cannot matter | **Yes**: preferences change between sessions; append, overwrite, expire; against a placebo of other users' files |
The real-user source stays missing (SWE-chat declined). The simulator is **synthetic**: its recurrence and drift are my assumptions, so results show what a component does under stated rates, not how often real users drift.

## 3. Pilots, order and sizes (the university API serves about 65 to 120 successful requests per hour with about a third failing on HTTP 429 that count against the cap; one run at a time)
| Pilot | Components | Source | Arms | Expected requests (attempts) |
|---|---|---|---|---|
| **P-C** (`D6R2-02-PC-PROTOCOL.md`) | R2-C; part of R2-A (raw against summary) | ATRBench, the 244 non-core-gold test sessions | N, M, X, Ct (notes converted into seeds), Ft (the same notes as text), Rw (raw earlier sessions as text) | about 4,000 of at most 5,000 |
| **P-D** (`D6R2-03-PD-PROTOCOL.md`, written after P-C is launched) | R2-A (resume), R2-B (Q&A), R2-D (preference file, write rules, drift) | ShopWorld simulator | per scenario in the protocol | about 3,000 |
Total about 7,000 more requests: the whole task would stand near 17,500 of 40,000. Each pilot: protocol and predictions committed before its first request; smoke on the first 3 units with counts only; truncation sensitivity in every pilot (answers cut at the cap, scored as a miss, reported by arm and with contrasts excluding them); placebo arms of equal size; per model; paired differences with persona-clustered intervals; rescue and harm counts.

## 4. Measures common to all pilots
Bill-shaped cost per session at the DPR-0006 weights (fresh input 1, cache write 1.25, cache read r = 0.1 / 0.05 / 0.025, output x5), **including the write cost of any model-written memory** (counted per note, and spread over sessions at one note per session, not over the test set only: the second audit's point); resume cost (tokens re-read); repeated calls avoided; accuracy proxy; harm rate; per model; truncation sensitivity.

## 5. What I will not do
No claim about real users, about the whole session bill (that needs the human's money: ASK A-2), about Mem0, Letta, Zep or PRefine themselves; no pooling of models or sources; no change to a protocol after its first request except as a numbered amendment before any result is looked at.

## 6. Open asks (none blocking)
A-2 (money and provider for a bill test) stays open; round 2 ends with a section on what that bill test should contain (charter section 8, item 4).
