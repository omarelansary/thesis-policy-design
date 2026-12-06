# Researcher report R6: challenge of the research roadmap, revision 1 (2026-12-06)

**Provenance.** Final report of a fresh-context subagent (general-purpose) launched by the lead under AUTH-071 amendment 4 (INT-T-115), using the one launch left under amendment 3 (sixth of six). It was told to read INT-T-115 first, to challenge `design/package-v5/20-research-roadmap.md` revision 1 (commit ac2687d) against its sources, to look for steering, hidden choices, wrong dependencies and omissions, and to spot-check at least 15 numbers or quotations. Read-only; no network; no API. Its scratch files were not copied. The text below is its report **verbatim** (model output; the harness indent is removed); it is evidence of what the challenger reported, **not a verified fact**. Before applying it the lead spot-checked these findings against the sources and found them correct: the "graph" passage and REQ-O14F-04 to 06 and N-28 (finding 1), the FreeInference large-catalogue correction (4), the SWE-chat challenge response that supersedes the assessment (5), decision D-G of INT-T-109 (6), the human's "donot close it" note on HYP-0018 (7), and the anchor-A definition in D6's design memo (11). The lead's response (what was applied to revision 2 and what was not) is in `20-research-roadmap.md` section 10 and `ops/DESIGN-DECISIONS.md` WD-137. "RM" is the roadmap revision 1; "P5" is `design/package-v5`.

---

INDEPENDENT CHALLENGE OF `design/package-v5/20-research-roadmap.md` (revision 1). I made no edits and sent no API requests. Labels: [verified] means I read the cited source line. [not verified] means I could not find it at the source. [judgement] is my own reading.

All paths below are under /home/omar/Documents/thesis-policy-design unless they start with a bare name. These abbreviations are used throughout:
- RM = the roadmap (20-research-roadmap.md).
- P5 = design/package-v5.
- O14 = requirements/intake/2026-10-21-supervisor-meeting-2026-10-14-notes-and-transcript.md.
- O21 = the same folder's 2026-10-21-supervisor-meeting-2026-10-21-notes-and-transcript.md.
- N20 = the same folder's 2026-11-20-supervisor-meeting-2026-11-20-notes-and-transcript.md.
- REG = requirements/REGISTER.md.

====================================================================
## 1. Ranked findings

### 1A. Changes a conclusion

**1. The roadmap reads "the graph / your novelty" as F2b (swap or shrink mid-session). The record does not say that.** RM 1.2 B (L29), 1.1 (L23), 6 (L185).
- O14 L399-423: "tree type of graph... stage one, stage two... At each step you have to ask yourself one question... you start with 10,000 [tools]... filter them... at stage five... add the tool again. That's the graph... that is your novelty... the question that one need[s] to ask to filter out the tools."
- Also O14 L396-404, "this have to be systematic... narrowing down from 100 to 10". REG REQ-O14F-04, 05, 06 (REG L87-89) record it as a staged question graph: filter by invoker, multi-step narrowing (1,000, 800, 500, 200, 10), one question per stage, tools may be re-added.
- He said "don't implement anything" (O14 L427). He did not describe mid-session removal from the tools array.
- P5/04-design.md L58 says REQ-O14F-06 "is met in reduced form" by V5-R and that multi-step narrowing "is not in the default". HYP-0002 (hypotheses/HYP-0002.md) is the null for exactly that cascade.
- So there are three objects, not two: F2a append-only, F2b swap or shrink, and F2c the supervisor's multi-stage narrowing with re-add.
  - F2c is not in the ledger, not in the gates, and not in H2. HYP-0002 is never mentioned.
  - V5-R (F2a, plus S1 and S2 as stage questions) is arguably the reduced form of the supervisor's graph. If so, the "strongest argument against P-A" (RM L185) is weaker than stated, and F2b is not "the object the supervisor called 'your novelty'".
- REG L105 (N-28) records that nobody knows whether the graph remains the form of the policy under the narrowed 21 October scope. The roadmap does not use N-28.
- Change: write "F2b is the lead's reading of 'the graph'; the record text describes a staged question cascade". Add F2c to H2 and to the ledger.

**2. The roadmap omits the supervisors' latest statement (20 November), which disfavours F2b and arguably elevates F3.**
- N20 L411-438 (Joaa): "it should be a task before the query comes... when a query lands... you cannot change anything because you have already initialized the LLM with the tools and the prompt and now if you change anything then the whole explicit cache will be lost." Then "Predict from the data set" (N20 L450).
- Subhendu, N20 L363: "for each of the task or for each of the query you need some sort of policy beforehand, and accordingly you will decide which layer you will optimize."
- Read literally, the supervisors' current object is a pre-deployment policy or layer choice from a dataset, not a mid-session swap.
- The roadmap cites the 14 October "your novelty" quote (later transcript content) for F2b and does not weigh this 20 November passage (the synthesis cites it at L43). F3-lite then appears only as "upstream comparator" rather than as the supervisors' possible own-method.
- Change: cite N20 L363/L411-L438 in 1.1 (F2 and F3 rows) and section 6. State that the supervisors' last word is "before the query".

**3. F2a ("append-only staging largely assembled from measured parts") is overstated.** RM L23, L29, L181, L196.
- P5/04-design.md L128 (correction of 2026-11-10): "appends keep the cache" holds for an appended turn and for definitions placed in messages, "which no run has tested on real tasks". A tool appended to the tools array does not keep the cache on GLM-5.3 (65% of the prompt rewritten). "What 'append' means is still open (V5-R17 item b)".
- The studies' A1 is not V5-R's append. P5/inputs/main/MAIN-STUDY-PROTOCOL.md L6: A1 = "15 core + tools__search + tools__call, BM25 top 3 returned as text". That is HYP-0009's "stable meta-tool" alternative. PS and H declare the predicted tools up front. A0's S holds the array constant (doc 19).
- So the central V5-R operation, appending discovered definitions after the prefix, has not been run end to end. P2, P3, P5 and A0 do not test it.
- HYP-0009 (the add-only versus rewrite versus withdraw-by-reference versus meta-tool arms) is the record's F2a/F2b hypothesis. It is not dispositioned (see 7).
- Change: relabel F2a "components measured separately; append mechanism untested on real tasks; route-dependent".

**4. W-01 (and the "reopens if" clause) repeats a claim that two audits corrected.** RM L101: "no corpus has a catalogue of 26,000 tokens or more".
- D6 audit 4 (P5/inputs/d6/D6-AGENT-AUDIT-4-2026-12-05.md, item 8, [verified]) and P5/inputs/d6/D6-REVIEW-LARGE-CATALOGUE-2026-12-05.md L52 say the sentence is "wrong for FreeInference". FreeInference has 48 accounts, 1,017 sessions, 5.6% of requests at D of 26k or more, up to 120k (L10).
- The corrected sentence is in D6-ROUND3-REPORT L9 (the lead's bracketed correction).
- The synthesis itself (SYNTHESIS L38) uses "about 19% at D of 26k or more". RM L101 contradicts the roadmap's own source.
- The trigger "a corpus with D at or above 26k appears" is already met by existing data. The remaining limits are that 229 of 240 tool sets belong to one account, and that no deferral harness is identified.
- Consequence: the large-D regime is partly observable in logs. W-19's ceiling memo should use the observed 19% at D of 26k or more (session mean 21.7-35.7% under price variants, same review L46).
- Change: correct W-01's limit and trigger text.

**5. W-12 and W-30 cite a superseded assessment and mis-state SWE-chat's current standing.** RM L112, L142, L24; header L3 lists the feasibility assessment.
- The lead's later response (P5/inputs/d6/D6-SWECHAT-CHALLENGE-RESPONSE.md, same day, "partly supersedes" the assessment) says the following.
  - L7 item 1: "My blanket rejection of B and D was too broad and is withdrawn. B survives as a conditional design... D survives as a staged option."
  - L7 item 2: "seed precision below break-even in every length class is withdrawn"; the honest finding is "small, near zero, sign depends on the size of a tool definition".
  - L23: "adaptive and history-conditioned seeding is not falsified by what has been run".
  - L40 item 6: report naive, adaptive and the broader staged exposure separately.
  - L36 item 8: extend the accounting to adaptive rules "before concluding anything? Probably yes."
- The assessment (D6-SWECHAT-FEASIBILITY-ASSESSMENT.md L11 and 3.4) also withdraws "own history beats global history" under a frozen time split (own minus global -0.06, -0.14 to +0.03). RM L24 quotes "own-history recurrence real (+0.15 to +0.30)" without that qualifier.
- RM W-12 "C- (direction B rejected; direction A answered)" is therefore not supported. At best it is C0 for seeds, and F4a "bounded near zero" is overconfident.
- The figure "net -0.4% to +0.1%" was not found in any committed SWE-chat document by grep [not verified]. D6-ROUND3-REPORT E11 (L29) marks it "[F*], lead's audit notes, not accessible to me". The challenge response gives different ranges: naive +0.02% to -0.60%, habit-gated +0.04% to -0.14%, with no intervals.
- Also, the human said "D-F: the reconstruction pilot remains unauthorized for now. This does not mean that executable reconstruction should be abandoned" (INT-T-109, requirements/intake/2026-12-05-user-d6-ownership-delegation-decisions.md). RM L142 sets W-30's SWE-chat semi-synthetic environment and the D-F pilot to X (eliminated), against that text.
- Change: reclassify W-12 as C0 for seeds. Set D-F to P (parked) with a trigger. Cite the response, not the assessment.

**6. The human's explicit instruction D-G is not reflected in P-A and the default.** INT-T-109: "I do not want to prematurely define the final contribution as a regime map and calculator... Let the research determine this."
- P-A's description is "regime-indexed decision method... validated regime map and calculator" (RM L181). H1's default is P-A (RM L200).
- Also D-E: "Keep benchmark selection open. Investigate TheMCPCompany, MCP-Atlas..." RM W-31 (L143) parks them.
- Also D-C: privacy-preserving local telemetry from the human's own sessions was approved. RM W-29 parks it, while noting it cannot be backfilled. Each week of delay loses data, so it needs a dated decision, not "P".
- Change: cite D-C/D-E/D-G in section 6 and in H1's default text.

**7. The hypothesis review (H8) skips the hypotheses that define F2 and F3, and contradicts a human instruction.** RM L207.
- RM reviews only HYP-0015 to HYP-0021. It states that HYP-0001 to HYP-0014 "are not reviewed here beyond their titles". Yet the roadmap's own structure rests on exactly those:
  - HYP-0001: F3-full (runtime predictor beats pre-session configuration; "reading (A)" = operator configuration = F3-lite).
  - HYP-0002: the multi-stage cascade (F2c).
  - HYP-0009: add-only versus rewrite versus withdraw (F2a vs F2b).
  - HYP-0013: the rule-derived core versus simple comparators (F3-lite as comparator).
  - HYP-0014: usage concentration, "precondition of any core rule".
- Because HYP-0013 and HYP-0014 are the preconditions of "F3-lite needs no mechanism result", that claim is not established.
- The user asked for the whole programme to be reviewed. 14 of 21 hypotheses have no disposition.
- HYP-0018: RM L106 (W-06) says "C0 (HYP-0018 stays proposed)". H8 (L207) proposes "HYP-0018 closed inconclusive". These contradict each other. hypotheses/HYP-0018.md L25 (heading) records the human's INT-T-044: "donot close it we moght need more eviddenve". H8 must cite that, not silently reverse it.
- HYP-0016 and HYP-0017 "parked": the HYP-0017 result block (hypotheses/HYP-0017.md, P1 result) says the falsifier is "not decided for role memory". REQ-J22-01 (REG L132) requires memory to be "tested properly". Parking is a choice against that, and the roadmap should say so.

**8. P-A's "cheapest path" framing is not neutral, and its own-method claim is weaker than stated.** RM L181-185.
- P-A's needs and failure cases are mild. P-B shows heavy cost and "bill not resolvable" (<15-20%) numbers. P-C shows "no test bed". The P-A column has no request count, no sizing, no obstacle.
- P-A's threshold rule is based on P5 (10-30 tools, GLM) versus the pilot extension (crossings at 73.5 for MiniMax and 62.6 for GLM; P5/inputs/pilot/EXTENSION-RESULTS.md L41, L70). That is a 2-7x disagreement on the key parameter, on different comparators. W-18 calls the reconciliation free and gives no method. If it needs data, the existing design is doc 19 Option B (catalogue dose-response, "about 7,200 requests", P5/19 L67). Option B is absent from the ledger, and it is about a third of the quota.
- The "own method" is a threshold rule from the billing equation. P5/04-design.md L53 says "Claude Code ships an equivalent threshold", and R2 s7 notes industry static-list break-evens of about 25-28 tools. The roadmap should state that this is existing practice. That is exactly the supervisor's "evaluating existing methods" test (O14 L221).
- It omits O14 L250 and L240-250 ("combining different approach... what works and what doesn't work... that is actually the novelty... You have to just sell it"). The synthesis cites L250 (SYNTHESIS L9). The roadmap uses only the two quotes that cut against P-A.
- P-A's contributions list (RM L181) has no accuracy-preservation claim. D6-ROUND3-REPORT L47 says accuracy preservation is "not supported". The human's objective (REQ-U21-07) is "bill with accuracy nearly the same".
- The roadmap discloses the "cheapest" risk once (L185) but keeps it as the H1 default and says "P-A is where the evidence is". In section 6, P-A is the only path that has no failure mode that kills it, because "a negative result is a thesis" is attached to it.

**9. "Largest ceiling" for F4b uses numbers that do not apply to tool-result handling.** RM L24, L30, 3.3.
- "History plus tool results are 69% of the Copilot bill and 82% of FreeInference prompt tokens" is faithful to D6-ROUND3-REPORT L10. But the components, per R3-R2 L6 and R3-R1 L7:
  - Copilot: History 47.6% plus tool results (FunctionCalls) 21.1% = 68.7%.
  - FreeInference: tool results 39.8% plus the assistant's own earlier turns 41.8% = 81.6%, as a share of prompt tokens, not of the bill.
- Tool-result handling touches the 21.1% (bill) or the 39.8% (tokens). The 47.6% and 41.8% are conversation history (a compaction or resumption lever), which is not in the ledger as an object. The 82% is a token share set against the definitions' 5.4% bill share. The like-for-like token share for definitions is 5.8% (R3-R1 L7).
- The classification (largest ceiling) survives (21% versus 5%). But the 69%/82% headline overstates what F4b can reach by 2-3x, and it is a ceiling, not a saving.
- Change: quote 21.1% and 39.8% for tool results alone. Add "history/compaction/resumption" as its own row (F4c). The synthesis's F4 included memory and resumption.

**10. W-19's "C- without a run" and G1's "closure without a run" conflict with D6's own limit and the human's methodological warning.** RM L123, L169, S1 (L37).
- D6-ROUND3-REPORT L16 (H-C): repricing "fails to settle sign inside the large-D corner". RM P-B (L182) says AppWorld resembles anchor A, which is the large-D corner.
- INT-T-109: "A mechanism that appears economically marginal under observed trajectories might influence search frequency, retries, reasoning, accuracy or task completion." The roadmap acknowledges the S1 weakness (L37) but then uses ceiling-first as the entry test and lets W-19 close F2b "C- without a run".
- Change: allow ceiling-based closure only for the typical regime (ceiling below the behavioural allowance). Require that W-19 state that anchor A cannot be closed by arithmetic.

**11. "AppWorld resembles anchor A" is unsupported and contradicted by a source.** RM L182, L213.
- D6's design memo (P5/inputs/d6-agent/round3/R3-D2-DESIGN-MEMO.md L27): "AppWorld supplies the typical regime... but not a 26,000-token catalogue". Anchor A is defined as D of at least 22,000 tokens and L of 15-30 (same file L21).
- Counter-arithmetic: P5/18-e2e-readiness.md L233 gives 152 tokens per definition, so 469 tools is about 71k tokens for K0. For the A1/PS/H arms the effective D is small (15 core plus a few).
- The roadmap flags it as [I] but then builds P-B's "most favourable regime" on it, and does not say which arm's D is meant. [judgement] The conflict is real and unresolved; it needs a measured D per arm before P-B's "negative result at the most favourable regime" can be claimed.

### 1B. Needs rewording

**12. W-07 (P1 role memory) is mislabelled C-.** HYP-0017 result block: bill estimate "-16%, -5% or +16%, every interval including zero... a bill effect is not shown... falsifier... not decided for role memory". That is C0 for role memory (C- only for per-user memory on gold).

**13. W-02 is not "closed".** RM L102 says "C+ with one residual (W-18)", with a reopen trigger "threshold conflict not resolved". The pilot extension intervals are "flagged unreliable throughout: 2 to 5 clusters" (EXTENSION-RESULTS L36). It belongs in 3.2, not 3.1.

**14. The F2b break-even is quoted as general.** RM L23: "about 240 to 290 remaining requests".
- The 290 is a parameter-specific [YI arithmetic] (L = 50k, withdrawn m*d = 2k, w = 1.25, r = 0.1; D6-REVIEW-ARCHITECTURES L18). The 240 is from replay (D6-REVIEW-CACHE-REPLAY L31).
- The same review says "tool_removal adds a message and the text remains", so withdraw-by-reference does not save the carry. HYP-0009 L24 says billing of withheld definitions is not stated.
- Provider/route dependence belongs in F2b's definition.

**15. The O21 citation for F4b's method is misattributed.** RM L183 "a plain-text-file mechanism first (O21 L443-472)".
- That passage (O21 L445-472) is about validating memory (save conversation in MD or text, inject part into the next prompt; REQ-O21-09, REG L82). Tool-result files are REQ-O21-05 (INT-T-002 L250-L275, REG L78).
- REQ-U21-12 (REG L124) names only "files-not-context and hello/hi remarks" as illustrations. RM L30 says it reads "storage, recovery and resumption" as illustrations. Recovery and resumption are not in REQ-U21-12.
- Also, conversation resumption (the supervisor's 20,000-token salesman example, O21 L380-400) is a memory object, not "tool-result handling".

**16. H4's default ("out of scope") is not neutral.** RM L203.
- P5/inputs/react-resend/ASSESSMENT.md L5: prefix re-send "was 66% of the bill" in the all-tools runs. R2 s1 calls requests per task "the most decision-relevant behavioural variable". REQ-O21-01 scope includes "tool calls".
- H4 asks the human to exclude the largest lever in the AppWorld bills without presenting this.

**17. "More observation of the cost side no longer changes any decision" (RM L9) is contradicted by AC-2.** RM L156 and SYNTHESIS L101 say L-predictability "decides whether a per-session rule can exist". Reword to "except L-predictability and recovery turns".

**18. G0 is overloaded and has no fallback.**
- It bundles human-only items (H3, H5, H6, H7), which can be decided now. It also bundles supervisor-dependent items (H1 via Q-J31/32, H2, H4). Q-J31 and Q-J32 have been open since 22 October, and Joaa has not rejected or accepted V5 (REG L169-170, REQ-U1107-07).
- Split into G0a (human only, now) and G0b (with supervisors, with a default after a date). The 12-19 date is the D6 window end, not a decision deadline.
- "H6 timeline: none" means no calendar exists at all. Quota is computable: 21,669 / 151 per hour = 144 h. Time to 18 February is about 10.5 weeks.

**19. AC-3 bundles four jobs and is not explicitly authorised.** RM L150-158.
- (i) W-16, (ii) the F3-lite rule document, (iii) the F2b ceiling memo (conditional on G0), (iv) a register check for long-result benchmarks (new reading work; INT-T-115 asks for a roadmap).
- "Three active items" is flattering: it is about 13 deliverables and decisions. No H item asks the human to authorise AC-3. H8 only accepts section 3 dispositions.
- Add an explicit H item.

**20. AC-2 drops D6 brief Q2.** P5/inputs/d6/D6-ROUND4-BRIEF-2026-12-06.md: Q2 asks how a rule defined from realised behaviour would perform on sessions not used to define it (account or week split). That is the observational out-of-sample test of F3-lite that P-A needs ("units not used to define it", RM L181). RM L155 and L206 bound the brief to Q1, Q3 and Q4. Keep Q2.

**21. Diagram versus text.** Mermaid L44-75: G2 -> F3f (F3-full) contradicts text L31/L156 (F3-full needs L predictable and at least two mechanisms whose ranking reverses). There is no edge G0 -> PW (H3 gates sizing, text L80) and no edge F3l -> F3f.

**22. "15 closed" is overstated.** W-02 (open residual), W-10 (reopens on W-24, itself pending), W-13 and W-14 (scope question goes to G0), W-12 (see 5), W-07 (see 12), W-05 (V5-R17's R02-consistent form is untested: 18-e2e-readiness.md L167 and L194; OPEN-TASKS section 1 items a-c are unmapped) are not clean closures.

**23. "Validated regime map" overclaims.** RM L181 (also W-01 L101). D6-ROUND3-REPORT L11 and E7 (L28): in-sample ("data already used for S1"), "validated as a share, not a bill", part cancellation, beyond 22,000 tokens it is arithmetic extrapolation. The quoted "33 to 52%" at a large catalogue is that extrapolation. "cache lifetime 0.525 pooled" (W-01) is the cached share after 5-60 min gaps (R3-C report L82, per-request mean), not a lifetime; D6 round 3d re-states it per provider.

**24. Option A and Option B of doc 19 (P5/19 L10, L34, L67) are not in the ledger.** Nor is OPEN-TASKS' "17 section 9 (postponed by the human)". Option B is the experiment that bears on W-18.

### 1C. Minor
- A0 numbers cited as [F, A0]: "21,669" and "151 per hour" come from R3 (R3 L88-89, doc 19 L18/L87), not from A0-RESULTS. They are derived, not in the A0 note.
- Section 3 header (RM L96) says "Owner" values (L, D6, H, S) but the ledger tables carry no Owner column for W-20..W-26 (only 3.2 does).
- W-15 "C+" for literature: the prior-art claim "not found" is from 6 snippet-level searches (SYNTHESIS L45; R2 s7). C0 for F3's novelty, or add a check before G3.
- W-29 and the human's local logging: D-C is already approved. The decision left is when, not whether.
- STATE.md section B "Memory scope = memory and tool calls": F4a is limited to seeds. The synthesis (SYNTHESIS L19) already named that as an implicit narrowing. The roadmap repeats it.
- G1's 'resolvable effect size' is undefined until H3 is answered; say so.

====================================================================
## 2. Proposed better structure (for A.1)

Keep S2 (two levers on one ledger) and "rule first". Change the following.
1. Make "object and accuracy standard" (G0a) the first step, human-only and immediate. Do not couple it to supervisor replies.
2. Treat F2 as three objects: F2a append-only; F2b swap or shrink (route-dependent); F2c the supervisor's multi-stage question graph (HYP-0002). V5-R is F2c's reduced form. Decide which of these the "graph" refers to before building anything (G0b).
3. Treat F3-lite as both comparator and, per N20, a candidate own-method. Its prerequisites are HYP-0013 and HYP-0014 and the threshold reconciliation (W-18), which may need Option B. Pair it with D6 Q1 and Q2 (free, observational out-of-sample).
4. Split F4 into F4a seeds (not "bounded near zero": C0), F4b tool-result handling (ceiling 21%/40%, not 69%/82%), and F4c history, compaction and resumption (not in the ledger).
5. Make model/route an explicit cross-cutting dependency of every mechanism result: H -0.158 on MiniMax versus +0.061 on DeepSeek; cached-price dependence of K0 comparisons; array-append cache behaviour on GLM-5.3. Accuracy preservation should be a gate on each mechanism before any end-to-end test, not only in G0's standard.
6. What this implies first: G0a, then W-16 and W-18 together with D6 Q1/Q2, with W-19 only after the supervisors' G0b answer.

(2) Checks on the other asked points:
- A.2: V5-R is append-only in text ("never change the tools array within a session", 04-design.md L27, L87; HYP-0009 L24) [verified]. The "shrink or swap" evidence applies to a different object [verified]. But see finding 3: even "append" is not tested as V5-R specifies.
- A.4: the cache interaction is acknowledged (RM L30, L38) but understated. P4 showed clearing multiplies calls and bills (x2.06, x2.66 where it fired; HYP-0021 result), so the results lever interacts with the cache more than "through shared accounting".
- D, "lead's reading" paragraph: its statement "P-A is where the evidence is" is stronger than the sources. See findings 4, 5, 8, 23. The two arguments it gives as independent of cost depend on W-19 (not yet done) and on F4b numbers that overstate.

====================================================================
## 3. Numbers and quotations checked
- 5.4% (4.1 to 7.1): verified, D6-ROUND3-REPORT L8, L22 (E1).
- 3.7% (2.6 to 5.1): verified, same L9, E2.
- 1.2% (0.8 to 1.7): verified, same E2.
- Mutation "1.0 to 1.3%": verified in SYNTHESIS L38; D6 report L9 gives 1.2%.
- 69% and 82%: figures verified at D6-ROUND3-REPORT L10. Meaning mis-scoped (finding 9). 82% is a prompt-token share (R3-R1 L7).
- +0.15 to +0.30: verified, D6-ROUND3-REPORT L13 (lead's correction).
- -0.4% to +0.1%: [not verified at the SWE-chat source]; only quoted in D6 reports as "[F*] lead's audit notes".
- 0.82 (0.69 to 1.01): verified, A0-RESULTS L26 (R4 re-roll) and L11 (0.818, 0.689-1.010).
- 0.93 if the refused first attempt counts: verified, A0-RESULTS L12 (0.929; 0.93 in L26).
- +0.061 (+0.009 to +0.123): verified, A0-RESULTS L34.
- 21,669 requests: verified, R3 L89 (40,000 - 16,703 - 1,628) and doc 19 L18. Not an A0-note figure.
- 151 per hour: verified, R3 L88 (1,628 in 10.8 h).
- 187 to 351 tasks against at most 147: verified, SYNTHESIS L64, L72.
- 63 and 74 tools: verified, EXTENSION-RESULTS L70 (62.6, GLM) and L41 (73.5, MiniMax).
- 10 to 30 tools (P5): verified, RESULTS-P5-A L43.
- O14 L212-221 ("survey paper doesn't work"): verified (L221 in the quoted block).
- O14 L423 ("your novelty"): verified; context in finding 1.
- O14 L382 (negative result is a thesis): verified.
- O21 L443-472: [mis-cited]; this is memory validation, REQ-O21-09 (finding 15).
- "21 hypotheses all proposed": verified (all 21 files `status: proposed`).
- Section 0 counts 15/4/7/6: verified against section 3 tables (W-01..15, W-16..19, W-20..26, W-27..32).
- "Audited six times" (D6 round 3): verified, six audit files under inputs/d6 (D6-AGENT-AUDIT 2026-11-30, -2, -3, -4, AUDIT-5, AUDIT-6).
- Stop rule "cut wasted requests 32 to 48%": verified, p3/RESULTS-P3-RUN6.md L44.
- RM L101 "no corpus has D at or above 26,000": FALSE (finding 4).
- "Bill not resolvable below about 15 to 20%": verified, doc 19 L8.
- Variance conflict 0.027 vs 0.061: verified, SYNTHESIS L60.
- Register facts: REQ-J22-01, REQ-U21-12, REQ-O14F-04/05/06, N-28: verified, REG L89, L105, L124, L132.

====================================================================
## 4. Verified true (where the roadmap is right)
- V5-R is append-only in design: 04-design.md L27, L87; HYP-0009.
- S0's "F4 is two things" and "F3 has a simple upstream form" are well supported: HYP-0015, HYP-0013 and 04-design.md S2 describe F3-lite as the comparator.
- The A0 reading is faithful ("no loss shown", "not maintained", exploratory, stand-in).
- The roadmap discloses the risk of choosing P-A for cost (L185) and does not hide the P-B/P-C obstacles.
- R3's variance conflict is real and correctly sent to W-16.
- The reopening rule (section 2, section 7) is applied honestly. The three reconsiderations are of the lead's own work.
- The power and quota figures (187 to 351, 21,669, 151/h) match their sources.
- Closing W-27 (33 missing KS-120 tasks) is justified: the provider left OpenRouter and no decision depends on it.
- Closing W-04 and W-14 is supported.
- D6's window (2026-12-19) and "optional, free" status are accurate.
- Keeping the lead's to-do list non-authoritative (W-32) is correct.

====================================================================
## 5. Could not check
- Whether A1's search results are appended to messages or to the tools array in the harness code (only the protocol text was read). I did not read tools/v5_pilot.py.
- The "-0.4% to +0.1%" SWE-chat accounting (lead's audit notes; not in the repo as far as grep found).
- Any D6 per-session tables (not committed; L-predictability, round 4 Q1).
- R3's script for the variance convention (not re-run).
- Primary sources of prior art (snippet level only in R2).
- Whether FreeInference "History" in Copilot includes earlier tool results (unclear from the segment names).
- The meaning of the 18 February date and the 22-week limit (unrecorded; the roadmap says the same).
- Whether the supervisors read "graph" as I do. I only show that the record text does not say "swap or shrink".
