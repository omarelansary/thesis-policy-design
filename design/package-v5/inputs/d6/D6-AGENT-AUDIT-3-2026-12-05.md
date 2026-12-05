# Third independent audit of the D6 agent's work: round 2 (2026-12-05)

Status: audit record. Saved by the lead from the hand-back of an independent fresh-context sub-agent (it could not write files). The lead has not re-run its code.
Object: branch `v5-d6` at 664952b (head at audit time), the 12 commits 49f5a1b..664952b: step 1 (ten corrections), P-C (ATRBench: model-written notes converted to seeds against round 1's rule record S), P-D (ShopWorld, a synthetic world the agent built), `D6-ROUND2-REPORT.md`. Raw logs were read read-only in the agent's worktree folder (`inputs/pilot/local/d6a`).
Labels: [F] fact, [O] observation, [I] interpretation, [U] unknown.

## Verdict by claim group
- P-C numbers: ACCEPT. The reading: ACCEPT WITH CORRECTIONS.
- P-D numbers: ACCEPT (all reproduce). The readings "memory of the person", the resume and Q&A savings, and "saved answers did not save calls": ACCEPT WITH CORRECTIONS, as findings about the world the agent built, not about users.
- Report section 4 (proposed bill test): ACCEPT WITH CORRECTIONS (no cost, size or stopping rule; two arms rest on weak evidence).
- Request total 6,377 / 16,620: REJECT; use 6,460 / 16,703.

## Compliance [F]
- Diff 49f5a1b..v5-d6 touches only `design/package-v5/inputs/d6-agent/` and `design/package-v5/tools/d6r2_*`. Nothing in ops/, requirements/, config/, .claude/, CLAUDE.md. The four lead files copied into the worktree are byte-identical to the originals.
- Requests (the log is written before each call, so every 429 retry counts): P-C 3,577 + smoke 83 = 3,660; P-D 2,737 + smoke 63 = 2,800; both under 5,000. Round 2 = 6,460, not 6,377 (the agent left out the P-C smoke of 83). All logs together: 16,703 of 40,000.
- 429 handling: 313 rate-limit 429s in P-C, 175 in P-D, 19 in the P-C smoke. During blocks the loop sent 2 requests per about 6 minutes, 30-minute waits later; minimum gap between logged requests 19.9998 s, peak 180 per hour: it did not hammer the API.
- DeepSeek only: the driver default and the LOG say so; result rows do not store a model id [U beyond the driver]. No money, no test splits, no pooling.
- Timing: step-1 commit 19:25Z, P-C protocol commit 19:30:22Z, first smoke request 19:30:27Z, real P-C run 20:32:50Z (commit d750662 at 20:32:49Z). The P-D generator, leakage check and protocol were committed 12-02 19:38Z; the first P-D request was 12-04 03:58Z. No protocol or prediction file was edited after its first commit. Drivers unchanged since commit. `units3.json` sha256 2afb7f53… matches the protocol.
- Step-1 corrections: all ten APPLIED (3.3% and 7%; S defined once; M−O, O−X, offline +0.125 and "AppWorld and UserToolBench cannot test a user axis"; H5 offline h, H7 and H8 agree, falsifier and interval columns; cold3−pooled −0.029; "10 complete personas and one partial", truncation unit, P-B table, 4,000 vs 8,000; retraction and the X/Z placebo split; PRefine and Mem0 labels, A-3 closed, 10,243, 75 smoke, Momento 0.557; freeze table; AUDITS-NEEDED items 5 to 7). Small deviation: M−O on GLM is +0.092 (0.016 to 0.171) in the agent's own code against the lead's +0.088; the agent gives both.

## Claimed vs recomputed [F] (auditor's bootstrap: 20 clusters, 2,000 resamples, seed 1, matches the agent's)
| Claim | Recomputed |
|---|---|
| C−M hit −0.004 (−0.043 to +0.035) | identical |
| C−N, C−T, T−N, R−T | +0.246, +0.004, +0.242, −0.057, identical |
| C with write − M +1,783 (+1,134 to +2,474) | identical (note = 1,393 per note) |
| T with write − M +4,920 | +4,920 |
| Without truncated sessions: T−M cost | +2,806 (+2,039 to +3,620); C−M +193 (not resolved); T with write +4,200; "text costs more" holds independently of truncation |
| Truncated sessions per arm (N, M, C, T, R) | 27, 18, 19, 20, 28; all score 0 by rule |
| P-D table and every contrast (APP−N +0.775; APP−FOR +0.783; APP−POP +0.633; POP−N +0.142; EXP−APP drifting −0.067; OVR−APP stable −0.250; QA−RAW cost −1,023; SUM−QA with write +2,069; QAT−QA −0.033, cost +202; B QAT−N −0.058) | all identical |
| 2,441 result rows, 120 summaries, 1 truncated row | identical |
| Resume calculation (20,000 tokens, break-even 0.42 to 1.07 resumes) | formulas re-derived by hand, correct |
| 6,377 requests / 16,620 | 6,460 / 16,703 |
| "Text carries 1,100 to 1,200 more prompt tokens" | measured +1,040 to +1,060 |
Not recomputable: nothing; the logs were reachable; the model id per row is not stored.

## Validity findings, ranked
1. **HIGH. The ShopWorld result is a tautology [F+I].** The generator draws each user's three preferences independently, builds the target as the one option matching all three final preferences, and writes the history file from picks that carry those same attributes. The no-memory arm has no information (0.133, chance 0.167). A programmatic reader of the user's own file already scores 0.842 (the agent's own leakage output); a reader of another user's file scores 0.158. No user shares a final preference with their foreign "placebo" (0 of 20). So APP>N and APP>FOR are guaranteed by construction. The lift from 0.13 to 0.91 shows only that DeepSeek can read a list of picks and statements. The placebo checks that a same-length wrong-person file does not help, which in an independent-preference world it cannot. The crowd line's weakness depends on parameters and on one draw: with 20 users the realised preferences are brand Dune 6, Brix 6, Arlo 5, Cato 3 and eco 7 of 20 against the nominal 0.6, so the crowd line says "eco no". The crowd line is built from all 20 users including the user, though its text says "other users". "Not resolved" for it is a property of this draw. The leakage checks looked only for memory-free leaks and never asked whether the memory contains the answer. The "35% noise" rule was added before the run so that overwrite would not be an oracle (LOG); the "overwrite loses 0.25" result is therefore set by that parameter (interval −0.517 to −0.017, 10 stable users).
2. **HIGH. Relevance.** ShopWorld has no tool-selection axis. Component C has no tool; A and B show two or three tools in the prompt. Drift is one attribute changing once, stated 80% of the time. It cannot test the human's tool-access question; it tests preference personalisation, and the bill effect there is not resolved (APP−N +260, −128 to +672).
3. **HIGH. Resume claims.** The no-memory arm is told "order the one I picked" and cannot succeed (0.325 = always ask). The author writes the Q&A fields (pick, condition) by rule, knowing what the scorer needs. QA = RAW at 1.000 is a ceiling; "120 of 120" is trivial. "Cheaper than raw" is cheaper because it is shorter (about 650 against 2,050 prompt tokens). The summary kept the id and budget in 120 of 120 because the condition is stated plainly. The summary-write cost is counted at one write per resume with a separate call; the agent's own calculation shows an extra turn on a warm cache would be repaid in 0.05 to 0.3 resumes. The headline +2,069 holds only at about 1,000-token sessions, which the report admits.
4. **HIGH. Saved answers.** Staleness is 0.1, 0.3 and 0.5 by gap (realised 0.17, 0.30, 0.53 in B). With that much staleness, always checking is the right policy. "The 2-day rule skips a third" equals the gap-1 share (1 of 3 gaps) by design; its loss (0.033 in A, 0.058 in B) is the gap-1 drift rate. The threshold falls exactly between the generator's gap values, so the synthetic clock carries no information about real age. The only empirical content is that DeepSeek verifies saved answers 100% of the time under this prompt.
5. **MEDIUM-HIGH. P-C is not an equal-information test of what a model-written note can carry.** The writer was given the gold tool names and 475 of 475 notes contain all the executed tools; the regex then extracts the same names the rule record counts. The note arm (C) and the rule record (M) share seed sets in 159 of 244 sessions. "A model note equals the rule record" means the model copied the tool names it was handed, and paying for the copy costs more. The test cannot show whether notes carry something the rule does not. The claim "stable across P-A, P-B and P-C" (M−N 0.254, 0.238, 0.250) is the same 244 sessions, model and prompt rerun, not replication.
6. **MEDIUM. Memory vs retrieval for seeds.** The own-versus-others split, which the report calls not done, can be computed from existing data: the own persona supplies 12% of the 10 nearest sessions (base rate 5%) and 12.5% of the gold-bearing ones. So C and M are about 88% other people's history, which supports the "retrieval by task text" label; P-C could have said so.
7. **MEDIUM.** Cost effects are dominated by thinking tokens (completion about 1,460 to 2,200 per session). FOR and POP cost +1,544 and +1,853 "because the model thinks longer"; OVR −661 is likewise unexplained. One replicate, one model.
8. **LOW.** Section 0 point 5 quotes only B's loss ("lost 0.058"), not A's 0.033; section 1 splits them correctly.

Report section 8 items (per-component comparator, intervals, falsifiers, memory-vs-retrieval, frozen limits, unknowns) are all present. The comparator "S" in P-D is the crowd line, a different object; the own-alone comparator is "not tested" for seeds.

## Proposed bill test (report section 4) [I]
The arms are plausible, but no cost, number of tasks, stopping rule or effect-size derivation is given, although charter section 8(4) asks for "why it is worth it". The Q&A arm has no bill-lowering evidence (QA−N +281 and +723; "cheaper than raw" is by construction). The expiry arms carry stand-ins the pilots did not support. "Tens of thousands of tokens" is derived only from arithmetic.

## For the human (auditor's list)
1. Treat P-D as a design exercise: it shows the mechanics (rule-written compact records are cheaper than transcripts and summaries at small sizes), not that personal memory pays.
2. Ask for a bill test with cost, n and stopping rule stated before approving any money (ASK A-2).
3. Decide whether to keep a durable copy of the raw logs (still git-ignored).
4. Correct the task total to 16,703.
