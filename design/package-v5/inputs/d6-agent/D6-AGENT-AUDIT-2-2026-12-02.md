# Second independent audit of the D6 agent's work (2026-12-02)

Status: audit record. Saved by the lead from the hand-back of an independent fresh-context sub-agent (it could not write files; the guard gave its agent type no write ownership). The lead has not re-run the auditor's code.
Object: branch `v5-d6` at 49f5a1b (head at audit time), the 12 commits after 17e0eba: market-vs-ours report (D6C-01), note-memory pilot P-B (protocol D6C-02, results D6C-03, code `tools/d6c_*`), new section 7 of `D6-FINAL-REPORT.md`, ASK A-3 closed and A-4, P-B cap amendments. First audit: `D6-AGENT-AUDIT-2026-11-30.md`.
Labels: [F] fact, [O] observation, [I] interpretation, [U] unknown.

## Verdict by claim group
- P-B numbers (D6C-03, section 7.1): ACCEPT (independent code reproduces them).
- "No gain from notes over seeds, at higher cost": ACCEPT WITH CORRECTIONS (truncation, equal-information caveat, write-cost framing).
- D6C-01 market claims: ACCEPT WITH CORRECTIONS (page readings were by sub-agents, not re-read by the D6 agent).
- Section 7.2 freeze table: ACCEPT WITH CORRECTIONS (incomplete).
- Sections 1, 2 and the bill case: first-audit corrections mostly NOT applied; REJECT the still-wrong items ("3 to 16%", two definitions of S).
- Compliance: file scope ACCEPT; the P-B cap authority is unverifiable from the repo.

## Compliance
- [F] `git diff 17e0eba v5-d6 --name-only`: 16 files, all under `inputs/d6-agent/` or `tools/d6[ac]_*`. Nothing in ops/, requirements/, config/, .claude/, CLAUDE.md. No push or merge visible.
- [F] Requests from the raw logs (read-only): P-A DeepSeek 3,698 (+75 smoke); P-A GLM 1,349; P-B 5,046 (+75 smoke; 5,121 if the smoke counts toward the pilot). Total 10,243 against the agent's "about 10,150". Far under 40,000.
- **Authority question [U].** AUTH-069 amendment 2 (INT-T-100) sets 5,000 per pilot. The repo's `ops/AUTHORIZATIONS.md` and `requirements/intake/` (newest 2026-11-29) hold nothing raising P-B to 5,250 and nothing choosing "DeepSeek only" (A-3). The only evidence is the agent's own text: D6C-02 Amendment 2 quotes "yes, raise it to 5250 and continue"; LOG and ASKS say A-3 was closed by the human. The human may have said this in the agent's session; it cannot be verified from the repo. P-B exceeded 5,000 (5,046; 5,121 with smoke); no other pilot did.
- [F] Order: request #5,000 was sent at 16:46Z on 12-02; Amendment 2 was committed at 14:59:54Z (4,859 requests sent by then), so the amendment precedes every request above 5,000. Amendment 1 (4,800 to 5,000) committed 08:08Z with 4,229 sent: also before the requests it covers. ASK A-4 commit (14:31Z) records 4,812 used.
- [F] Protocol: protocol and predictions committed in 3fabe59 at 14:50:23Z; first smoke request 14:50:31Z (8 s later, chained launch); first real request 15:30:47Z, 6 s after the smoke-result commit. D6C-02 is byte-identical from 3fabe59 to bfcf22c; only the two amendments change it. Predictions precede results; the P4 failure is reported honestly. The "DeepSeek only" commit (15:36Z) came after the real run started: harmless, P-B used DeepSeek only. Models never pooled; gpt-oss and gemma not used. No money spent (not provable).
- [O] STATUS still lists A-3 as open while ASKS says closed. The budget line omits the P-B smoke's 75 requests. Naming drift: code is `d6c_*`, AUTH says `d6a_*`.

## Recomputed vs claimed (own scorer, own bootstrap, seed 7; the 244 non-core sessions of P-B)
| Quantity | Claimed | Auditor |
|---|---|---|
| Hit N / M / F / G / Z | .475 / .713 / .611 / .500 / .594 | identical |
| M−N | +.238 (67/9) | +.238 (67/9), +.179 to +.307 |
| F−N | +.135 | +.135 |
| Z−N | +.119 | +.119 |
| F−Z | +.016 | +.016 |
| M−F | +.102 (45/20), cost −4,039 | +.102 (45/20), +.050 to +.159, cost −4,039 |
| Note writing | 567 notes, 102,375 prompt + 120,347 completion tokens, 1,287 per note | identical |
| Notes naming a tool | 136 | 136 |
| Coverage | 73 / 40 / 9 / 133 | reproduced, plus the 462 set-aside rows |
| P-A rep 1 (O, M, X, N) | M−N +.254, O−X +.020, M−X +.123 | all match |

- Head-to-head within P-B: same 244 sessions, same model, same read-phase cap (4,000), same scorer. Caveat: the N and M rows (303 from the first pass) ran 11-30 to 12-01; F, G, Z ran 12-01 and 12-02. Arms O, X, L were not run in P-B, so F against them is side by side across runs; weak: at temperature 0 only 85 of 284 N and 113 of 284 M outputs were identical between P-A rep 1 and P-B, and N's hit differs by 0.024.
- New, not in the report: M−O in P-A rep 1 is +0.102 (+0.055 to +0.153), the contrast the first audit asked for; still unreported.
- Truncation (not tabulated). Sessions with any answer cut at the cap: N 27, M 19, F 35, G 33, Z 21 of 244. M−F excluding truncated sessions: +0.066 (+0.011 to +0.123), still resolved, about a third smaller. F−N rises to +0.185. D6C-03 says "truncation at 8,000 tokens": wrong; 8,000 is the writer's cap, the read phase was 4,000.
- Where the gain sits: F's gain over N is +0.15 where notes name the gold tool and +0.13 where they do not. M's gain is +0.32 where gold is among the seeds and +0.145 where not (111 sessions). [I] About 0.07 of M−N is non-specific, supporting the agent's P4 reading.
- Not recomputable: the GLM file; raw logs exist only in the git-ignored worktree (P-B results sha256 begins 0beb73a8).

## Logic of the delta
(a) Fair competitor? Only partly. The note writer sees the request, parameters and executed tool names but is not told to name tools; only 24% of notes name one (the agent states this). Not stated: F's tool list is the core only, and the scorer keeps only core, seed and search-returned tools, so a non-core tool named in a note can score only if the model writes a search. In F, notes can only steer a query, while M offers the tool directly. So "notes lose to seeds" holds for text notes under this scorer; it is not an equal-information test. Write cost is counted correctly (1,287 per note). The "2,569 per session" spreads 567 notes over 284 test sessions; in steady state it is one note per session (about 1,287), so 2,569 is an upper bound. The conclusion holds even with no write cost (M−F −4,039).
(b) D6C-01. Claims rest on 3 sub-agent page readings ("[P] not re-read by me"). The auditor re-fetched two: Redis figures exact (23k to 0.4k tokens, 42% to 85%, 3.4 s to 0.4 s, 800 tokens, 392 ms; own test, no model or query count); Anthropic CL-Bench numbers exact, "20,000 tokens" and "dreaming" present, "overwrote one another's work" matches. Mem0 90% and Letta rest on search snippets only (disclosed). Uber/Airbnb: "unsupported", correctly "not disproven". Not re-read: Mem0, Letta, A-Mem, Gemini, Codex.
(c) Freeze table: honest but incomplete. Omitted: the model and its thinking mode; the 4,000-token answer cap with truncation scored as a miss; the 568/284 learning/test split and the 20 templated personas; session and persona order; how the 3 seeds are picked (frequency among the 10 nearest sessions); single-gold-label scoring; one replicate for F, G, Z. It also states S in the bill-test row as "own history at 3 or more sessions", which contradicts D6B-01's text-keyed, all-users definition.
(d) First-audit corrections:
| Correction | Status |
|---|---|
| A1 spread 3 to 16% | Partly: section 5 fixed (3.3 / 6.7); section 1 still says "(3 to 16%)" |
| 0.92 to 0.96 as judgement | Applied as "roughly 0.90 to 1.00 [I]", derivation in D6B-01; r-range not in the report |
| S defined two ways | Not applied |
| H1 rows and M−O | Not applied |
| GLM truncation | Applied (+0.20, +0.05; units "sessions"); D6A-06 has the sensitivity; section 4 still mixes units |
| H5 offline h (0.163) | Not applied |
| cold3 vs pooled | Partly ("pure pooling wins prequentially"; −0.029 absent) |
| H7/H8 | Not applied |
| PRefine / Mem0 9k labels | Not applied |
| "10 complete personas and one partial" | Partly (D6A-06 says "11th persona has only 6 of 17 sessions"; the report says "11 of 20") |
[O] These fixes overlap the agent's own audit 4, so they may not come from a relay of the first audit.
(e) New overclaims:
1. Medium-high. Section 1 says the two "not worth" items resting on paper costs (about 9k per summary write, about 7k per fact retrieval) are "now also backed by one measured arm". The arm is a 60-word note (about +1,089 prompt tokens), not PRefine-style summaries or Mem0 retrieval. Retract.
2. Medium. M−F "+0.102" is quoted without the truncation sensitivity (+0.066) and without the note that F cannot name tools directly.
3. Medium. "Placebo lifts hit, seen twice" merges different mechanisms: X adds callable tools; Z adds only text. Z's non-specific gain is more plausibly query shaping.
4. Low. STATUS inconsistency (A-3), request total (10,243 vs about 10,150), the 8,000 vs 4,000 cap.

## Unverifiable [U]
The human's decisions on A-3 and A-4 (the agent's text only); that no result was looked at before the amendments (consistent with timing only); no money spent; the unread vendor pages; real-user recurrence; whole-bill effect.

## Decisions for the human (auditor's list)
1. Confirm, or record as an INT row, the 5,250 cap for P-B and the "DeepSeek only" decision.
2. Send the agent the unapplied corrections: M−O, a single definition of S, H1/H5/H7/H8, the "3 to 16%" line, the PRefine/Mem0 labels, the personas wording, and a P-B truncation table.
3. Decide whether a second note arm that converts notes into offered tools is worth running; without it, "notes vs seeds" is not an equal-information comparison.
4. Decide on a durable copy of the raw logs, and an audit of D6C-01.
