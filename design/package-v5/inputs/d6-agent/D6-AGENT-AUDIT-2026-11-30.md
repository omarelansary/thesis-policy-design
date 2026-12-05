# Independent audit of the D6 final report (2026-11-30)

Status: audit record. Saved by the lead from the hand-back of an independent fresh-context sub-agent (it could not write the file itself: the guard gave its agent type no write ownership; it did not route around this). Text is the sub-agent's findings, lightly formatted; the lead has not yet re-checked each number (see "Lead's note").
Object audited: `design/package-v5/inputs/d6-agent/D6-FINAL-REPORT.md` on branch `v5-d6`, commit 17e0eba (also the branch head at audit time). The report was committed as "draft pending last audit".
Labels: [F] fact in a file or source, [O] observation by the auditor, [I] interpretation, [U] unknown.

## Verdict by claim group
- Offline numbers (ATRBench store, write rules, AppWorld, UserToolBench, Momento): ACCEPT. All committed outputs reproduce byte for byte [O].
- DeepSeek pilot contrasts: ACCEPT. Independent code matches to 3 decimals [O].
- GLM partial contrasts: ACCEPT WITH CORRECTIONS (see overclaim 3).
- "Key by task, not by user": ACCEPT WITH CORRECTIONS.
- Write rule, cold start, small m: ACCEPT WITH CORRECTIONS.
- Bill case: design and cost arithmetic ACCEPT; the expected ratio 0.92 to 0.96 REJECT as stated.
- Vendor and paper claims: ACCEPT WITH CORRECTIONS.
- AUTH-069 compliance: ACCEPT.

## Compliance [O]
- The diff 7f3217e..17e0eba touches 38 files, all under `inputs/d6-agent/` or `tools/d6a_*`. Nothing in `ops/`, `requirements/`, `config/`, `.claude/` or `CLAUDE.md`. No push or merge visible.
- Requests: DeepSeek 3,698 + 75 smoke, GLM 1,348, total 5,121 of 40,000. Each pilot is under 5,000. Models never pooled.
- The run wrapper loads only the ScaDS key and URL. "$0 spent" is consistent with this but not provable.
- Local data about 17 MB. SWE-chat metadata only.
- No `test_normal` or `test_challenge` string appears in code or notes. The AppWorld script reads only train and dev.
- Order: protocol commit 12:20:37Z, smoke request 12:20:45Z, amendment commit 12:36:24Z, first real request 12:36:30Z. The `units.json` hash matches the commit message (b6f1d846). Margins of 6 to 8 seconds suggest commit and launch chained in one command. LOG and STATUS give different start times (12:30 vs 12:36). LOG has Momento 0.551; the actual value is 0.557.
- HYPOTHESES.md (13:13) precedes the offline script and results (13:14 to 13:17). The later status table was only appended.
- The three sub-agent audits the agent cites exist only as LOG text. D6A-06, D6B-01 and the report were never audited.
- Raw logs sit only in the git-ignored worktree folder (hashes: DeepSeek results a748869e..., GLM results c1adc68d...).

## Checked numbers (claimed vs recomputed)
- ATRBench test m=3: own domain 0.488; own minus in-domain chance +0.244 (+0.201 to +0.291); cold3 minus own −0.020; expiry −0.115; decay 3 prequential −0.040. All match.
- AppWorld sibling h 0.901, cold 0.317. UserToolBench 0.176 vs 0.381. Momento 0.529 vs 0.557. All match.
- DeepSeek hit N/O/M/X/L = 0.451/0.602/0.705/0.582/0.529. M−N +0.254 (70/8), replicate 2 +0.291 (77/6). O−N +0.152 (46/9). X−N +0.131. L−N +0.078. O−X +0.020 (−0.035 to +0.079). M−X +0.123 (49/19). Search M−N −0.127 and −0.090. Cost M−N −2,569 and −2,601, input part +54. All match.
- GLM: M−N +0.246 vs report +0.258; O−N +0.158 vs +0.160; O−X +0.088 vs +0.084; M−X +0.175 vs +0.183. The auditor used the 114 sessions complete in all arms; the agent scores 3 sessions with a missing step 2 as misses. Cost M−N −3,360 vs −3,213 (about 5% apart).
- Bill arithmetic: tier 1 $24.0, tier 2 $82.5 (reported $82), stage 1 $2.66 to $4.0 (no reserve). Tool-block shares 0.215 to 0.29 and 0.026 to 0.081 match.
- DOES NOT REPRODUCE: "A1's own spread 3 to 16%": A1 is 3.3% (MiniMax) and 7% (GLM); 16.1% is PS. Expected S/A1 0.92 to 0.96: not derived by any script; 2/3 × 0.91 + 1/3 × (0.97 to 1.03) gives 0.93 to 0.95; using the 0.84/0.83 outside-pilot figures gives 0.88 to 0.90.

## Claim check (vendors and papers)
- Matched: Mem0 single-call extraction that only adds (blog date conflict April vs November 2026) and "under 7,000 tokens per retrieval"; Copilot Memory 90 days (7 to 180 for repository facts only), upvote resets, retrieval does not; Claude Code 200 lines or 25 KB; AutoTool graph of tool sequences (across tasks, with cold-start limits).
- MemToolAgent 4.3x: matched but derived from Table 5 (307,822 vs 72,345); one model, 50 NESTFUL queries. The memory entry does store the tool-call sequence.
- PRefine 8,856 tokens per session: matched in the text, but it is a preference-hypothesis rewrite loop with a verifier, not "session summaries". The "about 9k per write [P]" label is wrong for Mem0's 9.4k, which is derived.
- "No vendor page records tool calls": not checkable beyond the Mem0 page; the report words it correctly as "not found".
- Gemini, Codex, A-Mem and others: not re-read.

## Overclaims and required corrections, by severity
1. **High.** The expected ratio 0.92 to 0.96 is a judgement from one anchor, group B (c) 0.91 on sibling tasks. It ignores the price dependence the anchor shows (GLM sibling ratio 1.00 at r = 0.025 to 0.82 at r = 1.0; MiniMax 0.86 to 0.99); the provider, and so r, is undecided. The spread is misquoted (above). The report itself says the effect may be unresolvable at 57 tasks. Fix: label as a judgement with its r-range, or drop.
2. **High.** S is defined two ways. Report section 1.3: own-first with a 3-session switch (user-keyed, needs the given domain label). D6B-01: text-keyed over all users, no switch. H1 "holds" cites 0.488, the user-and-domain store. Pooled domain is 0.377 (−0.111 vs own, resolved). Text-keyed is 0.545, not resolved from own-domain (+0.057, −0.012 to +0.120). The direct M−O contrast was never reported and supports the claim: DeepSeek +0.102 (+0.054 to +0.155), GLM +0.088 (+0.009 to +0.172). Own beats the equal-size placebo +0.125 (resolved) offline on test sessions, and O−X is +0.084 (0.000 to +0.165) on GLM, so "user adds nothing" is too strong. AppWorld and UserToolBench cannot test a user axis (empty stores, no habit-bearing users by construction); the summary drops these caveats. S is V5-R13 + R15 + M2 plus text retrieval and small m: a small tweak, not a new design. Fix: define S once; fix the H1 rows; add M−O.
3. **Medium-high.** GLM truncation. Excluding sessions where either arm hit the 4,000-token cap: M−N +0.246 to +0.176; O−X +0.088 to +0.034 (the borderline disappears). Truncated sessions by arm on GLM: N 19, O 12, M 7, X 18, L 14 of 114. The report says "6%" (requests) for GLM and "10%" (sessions) for DeepSeek: different units. On DeepSeek exclusion changes M−N only +0.254 to +0.238 ("unchanged" is fair). GLM is 10 complete personas plus 1 partial (6 of 17 sessions), in alphabetical order; nothing pooled or extrapolated. Fix: add the sensitivity; one unit; say "10 complete personas and one partial".
4. **Medium.** Selective reporting. H5 predicted h of 0.30 to 0.45; offline test h is 0.163 (0.148 to 0.178), below the prediction; the report quotes only the pilot's share-of-seeds-named (M 0.39), a different quantity. Prequential cold3 minus pooled is −0.029 (−0.044 to −0.015), resolved, and is omitted. H7 and H8 are missing from the report table; H8 is "holds at the edge" in D6A-02 but "not tested" in HYPOTHESES. Charter section 8.4 wants a falsifier column and intervals per hypothesis; the report has neither for H1 to H6. The cold-start c = 3 was pre-registered, so not chosen after seeing results.
5. **Medium.** The pilot saving is entirely output (thinking) tokens (DeepSeek input +54, GLM +11 to +14). M is about 30% cheaper than N in the toy bill, against 4 to 9% expected on AppWorld. Amendment 1's instruction was added after the smoke run, so results are for an instructed model. X is equal in history count, not seed count (mean seeds: O 2.61, X 2.58, M 2.91). Gold is among the seeds in 33% (X), 49% (O), 54% (M) of sessions; X controls same-domain history of other users, not "any 3 tools".
6. **Low.** $82 is really $82.5. The cost assumes the arms cost as much as A1 on GMICloud and that train tasks cost as much as dev tasks. Relabel PRefine and Mem0's 9.4k.

## Unverifiable [U]
No money spent (consistency only); authenticity of the raw logs (only internal consistency and reproduction); the three agent audits; unread pages (Gemini, Codex, A-Mem, S15 to S18, S20); whether real users repeat task types; the V5 whole-session bill; the other 9 GLM personas; templating leakage into text-keyed M (paraphrases of one template across personas not tested).

## Decisions for the human (auditor's list)
1. Whether to fund the staged bill test (stop-or-go step $3 to $5, MiniMax only; needs a provider, ASK A-2, whose cached-price ratio moves the answer).
2. Provider, and whether to re-measure A1 there.
3. Whether to accept "task key over user key" as a thesis statement. Suggested wording: "on these synthetic or curated sources the task text carries most of the information; a user advantage is small and not resolved in the pilot".
4. Whether to finish GLM when access returns and add replicate 2 for O and X.
5. Whether to run a naming pilot with a model that does not think at length, or with a larger output cap.
6. Whether to copy the raw logs somewhere durable and audit D6A-06 and D6B-01.

## Lead's note
The lead has not re-run the auditor's code. The auditor wrote its own independent code for the pilot contrasts and bill arithmetic and reported the numbers above; the corrections list is the part to send back to the D6 agent (its branch is its own; the lead may not edit it).
