# D6R2-04: results of pilot P-C (round 2: model-written notes that name tools, converted into seeds, against the rule record), against predictions C1 to C6

Estimation only. ATRBench is synthetic; DeepSeek-V4.1-Flash on the university API only; never pooled with P-A or P-B. Protocol and predictions were committed before the first request (`D6R2-02-PC-PROTOCOL.md`, commit 5737461). One analysis run: `tools/d6r2_pc_analyze.py`, output `d6r2-pc-output.txt` (persona-clustered bootstrap, 20 clusters, 2,000 resamples, seed 1). Labels [F] measured here, [I] my reading, [U] unknown.

## What was run [F]
All cells are in: 244 non-core-gold test sessions × 6 arms (N, M, X, C, T, R), 475 notes written (none empty), 2,801 result rows, **3,577 requests of the 5,000 cap** (the failed HTTP 429 calls included). No 403, no cap reached, no session left out. From 09:47 UTC on 2026-12-03 for several hours every request failed with HTTP 429 (logged in LOG.md); the run then went on with 30-minute waits between attempts and finished at 03:57 UTC on 2026-12-04; nothing was repeated or changed.

## Result table [F]
| arm | what the prompt holds | final hit | search rate | tokens/session | prompt tokens | cost r=0.05 | truncated sessions |
|---|---|---|---|---|---|---|---|
| N | core tools only | 0.467 (0.425 to 0.510) | 0.947 | 2,874 | 887 | 10,642 | 27 |
| M | rule record: 3 callable seeds | 0.717 (0.652 to 0.782) | 0.836 | 2,431 | 969 | 8,079 | 18 |
| X | placebo seeds (other personas, same domain) | 0.566 (0.491 to 0.633) | 0.902 | 2,724 | 1,002 | 9,393 | 20 |
| C | **notes converted into 3 callable seeds** | 0.713 (0.664 to 0.765) | 0.873 | 2,529 | 990 | 8,469 | 19 |
| T | the same 10 notes as text | 0.709 (0.649 to 0.769) | 0.996 | 4,056 | 2,029 | 11,606 | 20 |
| R | the 10 raw earlier sessions as text | 0.652 (0.593 to 0.706) | 0.988 | 5,014 | 2,815 | 12,980 | 28 |

Paired differences in hit (all sessions | without sessions truncated in either arm):
- C−N +0.246 (+0.194 to +0.301) | +0.244 (+0.203 to +0.286); rescue 67, harm 7.
- **C−M −0.004 (−0.043 to +0.035) | +0.009 (−0.015 to +0.035); rescue 13, harm 14.**
- C−X +0.148 (+0.083 to +0.220) | +0.142 (+0.078 to +0.212).
- **C−T +0.004 (−0.042 to +0.047) | −0.005 (−0.041 to +0.033).**
- T−N +0.242 (+0.186 to +0.299); R−N +0.184 (+0.136 to +0.237); M−N +0.250 (+0.190 to +0.311); M−X +0.152 (+0.077 to +0.226); M−T +0.008 (−0.033 to +0.052).
- R−T −0.057 (−0.103 to −0.016) | −0.034 (−0.067 to +0.000); R−M −0.066 (−0.115 to −0.015) | −0.015 (−0.050 to +0.027).

Cost (bill-shaped, r = 0.05, per session, without the write): C−N −2,173 (−3,151 to −1,258); C−M +390 (−259 to +1,080); T−N +963 (+69 to +1,786); R−N +2,338 (+944 to +3,720); M−N −2,563 (−3,590 to −1,515); T−M +3,526 (+2,597 to +4,340); R−M +4,901 (+4,007 to +5,833).
**Write cost counted** (steady state, one note per session; a note costs 1,393 bill-shaped units: 197 prompt and 229 completion tokens on average): C with its write − M **+1,783 (+1,134 to +2,474)**; T with its write − M **+4,920 (+3,994 to +5,735)**.
Seed quality [F]: gold tool among the 3 seeds in 137 of 244 sessions for C, 133 for M, 80 for X; 1 session got no C seed; mean 2.91 C seeds. All 475 notes name at least one executed tool; 0 name a catalogue tool that was not executed.

## Predictions against results
| | prediction | result | verdict |
|---|---|---|---|
| C1 | C−N +0.15 to +0.30 | +0.246 | held |
| C2 | C−M within −0.07 to +0.03, not resolved | −0.004 (−0.043 to +0.035) | held; neither falsifier fired |
| C3 | C−T ≥ +0.05, interval excluding 0 (callable beats text) | +0.004 (−0.042 to +0.047) | **falsified**; T−N was +0.242, above the predicted +0.05 to +0.20 |
| C4 | C with write costs ≥ +1,000 more than M | +1,783 (+1,134 to +2,474) | held |
| C5 | C−X ≥ +0.05, interval excluding 0 | +0.148 (+0.083 to +0.220) | held |
| C6 | R−T −0.05 to +0.10; R has +100 to +800 prompt tokens over T; falsifier R−T ≥ +0.05 resolved | R−T −0.057 (−0.103 to −0.016); prompt +786 | hit slightly below the predicted range (−0.057 against −0.05; −0.034 and not resolved without truncated sessions); the tokens held; the falsifier did not fire |

## Reading [I]
1. **Equal information, equal result.** Once the writer is told to name the tools, a model-written note converted into seeds (C) matches the rule record (M) in hit, with an interval of about ±0.04; the two arms differ on 27 of 244 sessions, 13 rescued and 14 harmed by C. This removes the second audit's objection to P-B: the earlier M−F gap of +0.10 was mostly that the notes did not name tools. Per the protocol's stop rule, the report is: **a model-written note converted to seeds equals the rule record in hit, at the cost of a model write (+1,783 per session in steady state, interval +1,134 to +2,474), so the note write is not worth it for tool offering.**
2. **The gain is the information (which tools were used for similar requests), not the callable offer.** C−T is not resolved and T−N is as large as C−N (+0.242 against +0.246). P-B's reading ("notes as text are worth less than seeds") does not survive: with tool-naming notes the text works as well as the seeds on hit; what the callable seeds buy is cost. T searches in 99.6% of sessions (the model reads the name and searches for it), M in 83.6%; T costs +3,526 more than M per session without its write, +4,920 with it. So **the offer saves money, not accuracy; the text carries the same accuracy and pays for 1,100 to 1,200 more prompt tokens plus extra searches.** [I; one model, one simulator]
3. **What is memory of the person and what is retrieval.** The seed gain is resolved above a placebo of other personas' same-domain seeds (C−X +0.148, M−X +0.152) but the nearest sessions are drawn from all 568 learning sessions, own and others', by text similarity; this pilot did not split own from others' sessions. So the gain belongs to *retrieval by the text of the request*; whether it needs the person's own history is round 1's question (P-A: O−X not resolved) and stays [U] here.
4. **Raw text is not better than a summary here.** R−T is below 0 (−0.057, −0.034 and not resolved without truncated sessions; R had the most truncated sessions, 28, so the raw prompts also provoke longer thinking). R costs +1,374 more than T per session (interval +375 to +2,255) and +4,901 more than M. For a session this small (a raw ATRBench session is about 150 tokens) the saving of a summary is 786 prompt tokens and says nothing about real long sessions (see the resume calculation `d6r2-resume-calc-output.txt`).
5. **Truncation.** 18 to 28 of 244 sessions are cut at the 4,000-token cap in each arm (N 27, R 28, M 18); the contrasts of main interest hold without them (C−M +0.009, C−T −0.005, C−N +0.244).

## Limits [F/U]
Synthetic personas; one model that is also the note writer; the writer is given the gold trajectory's executed tool names (a live agent would have the executed tools, so this is fair to a live system but not to a system that had to infer them); TF-IDF retrieval; one replicate; plain append (no update, merge or expiry); scoring is naming the gold tool, not completing the task; the cost uses the bill shape at r = 0.05 (other ratios not recomputed here; not recomputed for r = 0.1 or 0.025); all of this is for the 244 non-core-gold sessions, not the 40 core-gold ones. Not concluded: anything about real users, Mem0, Letta, Zep, PRefine, or the whole-session bill.
