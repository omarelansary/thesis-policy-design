# Independent reproduction of D6's FreeInference study S1 (R3-P1 / R3-R1) from the raw data (independent researcher; filed by the lead, 2026-12-05)

Provenance: fresh-context researcher under AUTH-071 amendment 1 (relaunched after a restart). It implemented the analysis from the protocol and the dataset card, wrote its numbers down before opening R3-R1, then compared. It did not read D6's scripts. Labels in the original: [F] measured, [I] interpretation, [U] unknown. The lead has not re-run these numbers. Conventions: bill = c*r + (P - c)*w + 5*O with c = min(provider cached, P); definition cost = min(c, D)*r + (D - min(c, D))*w with D the dataset's o200k definition tokens; (r, w) = (0.1, 1.25); bootstrap over accounts, 2,000 resamples, seed 1. Data: 14,036 sessions including 2,034 nested, 1,222,199 requests, 267 accounts.

## The decisive finding: the treatment of a null cached count
58,886 requests (4.8%) have a null provider cached count. **R3-R1 treats null as 0 (c = min(cached, P)); the protocol did not state it and R3-R1 does not flag it.** Every difference between the reproduction and R3-R1 traces to this one choice. Null counts are not random: 3.2% of requests after gaps under 30 s, 11% after 30 to 300 s, 28% after 300 to 3,600 s, 37% after over 3,600 s; 21% of definition-mutation requests; three providers never report a count. (The cache-replay researcher found the same: for one provider the null share rises from 3% to 76% with the gap, so dropping nulls censors exactly the idle-gap misses; whether the nulls are missing reports or misses is unknown for some providers.)

## Reproduction (null treated as 0, as in R3-R1): matches
Pooled definitions share 5.40% (R3-R1 5.4%); by length 12.2 / 9.8 / 4.7% (12.4 / 9.9 / 4.7); 88% of the bill in the 34% of sessions with 61+ requests (88.0%, 34.3%); account median 7.2% (7.5%); session median 7.6% and 13.1% of sessions above 25% (7.6%, 13%); cached share of prompt 94.2% (94.2%); harnesses claude-code 13.3, kilo 11.5, cline 2.2, evaluation harness 0.4 (13.4, 11.6, 2.2, 0.4); unused ceiling 3.67 to 3.76% with ratio 0.68 to 0.70 (3.7%, 0.69); median unused fraction 0.733 (0.73); 4,495 tool-definition mutations (0.37%) and all other mutation-cause counts identical; definition tokens median 7,753, p90 21,951 (7,700; 21,951); idle-gap cached shares identical (0.942 / 0.830 / 0.514 / 0.115).

## Under the alternatives
- **Null excluded:** pooled 4.83% (3.70 to 6.20); by length 10.6 / 8.7 / 4.3%; ceiling 3.3%; cached share of prompt 97.7%; **idle-gap cached shares 0.973 / 0.935 / 0.715 / 0.184**, so R3-R1's "0.514 after 5 to 60 minutes" is roughly 0.2 too low if nulls were really hits and it "rests on unreported rather than observed zeros" (replay imputation agrees with exclusion: 0.895 for null rows against 0.944). With imputation from the researcher's own replay (10 weeks): 5.98% against 5.92% (excluded) and 7.10% (null as 0).
- The published pooled share and ceiling are 10 to 12% above the excluded or imputed values; both sit inside the published intervals. Predictions S1-1 to S1-5 and S1-7 hold under either treatment; S1-6 holds (0.973 against 0.715) but the stated 0.51 is an artefact bound; S1-2 (gradient 7.7 points "not met") becomes 6.2 points under exclusion: verdict unchanged.

## Weighting, period, harness (null excluded; the pooled interval assumes accounts as the sampling unit)
| unit | share |
|---|---|
| pooled (cost-weighted) | 4.8% |
| request mean | 7.2% |
| account equal weight | 8.1% (7.3 to 9.0) |
| session mean | 10.3% |
| account mean of session mean | 11.0% |
By session length: 1 to 15 requests 10.6% (1.9% of the bill), 16 to 60 8.7% (9.9%), 61+ 4.3% (88.2%). Continuous: 26.7% at one request (40 sessions), 11.7% at 2 to 3, 10.4% at 8 to 15, 8.3% at 32 to 63, 5.6% at 128 to 255, 3.7% at 512 to 1,023, 0.6 to 2.5% above 1,024; by position in the session 15.2% at step 0, 10.0% at step 1, 7.0% at steps 20 to 49, 2.3% at step 300 or later (so much of the "length gradient" is growing context, not session type). Per harness (accounts): claude-code 12.0% (27), kilo 10.2% (31), hermes 6.9% (91), oh-my-pi 5.0% (26), opencode 2.9% (100), pi 2.6% (44), cline 2.0% (12), evaluation harness 0.6% (7). First 8 weeks 6.15%; dropping the top 10 accounts (39% of the bill) +25%.
Basis of the definition count: the provider's own count is 3.1% larger overall but 0.89 to 1.12 by model (rescaling gives 5.06% against 4.83%); definitions are fully cached in 98.5% of requests (57% at a session's first request); the researcher's block-id replay reproduces the provider count poorly (the previous-request prefix within 64 tokens of the provider count in only 2% of requests), replay-based share 4.2 to 4.8% against 4.83%.

## Ceiling on a perfect exposure policy (null excluded; saving over the whole bill; 80% of session-tool pairs never called; 19.8% of slots are the placeholder `other`)
| variant | unused / definition cost | saving / bill |
|---|---|---|
| equal weight, other counted used | 0.56 | 2.7% |
| equal weight, other excluded | 0.67 | 3.3% |
| equal weight, mid | 0.69 | 3.3% |
| equal weight, all other unused | 0.72 | 3.5% |
| size-weighted (fitted sizes, 10.2% held-out error against 34.8% for equal slots) | 0.74 | 3.6% |
| position-aware | 0.74 | 3.6% |
| drop a tool after its last call | 0.73 to 0.79 | 3.5 to 3.8% |
| keep only tools called at that step | 0.965 | 4.7% |
[I] The ceiling is 2.7 to 4.7% of the bill, or 0.56 to 0.97 of the definition cost depending on the oracle, with no loading cost.

## Mutations (tool-definition changes)
4,554 requests (0.37%): 80% change the name list; 36% revert to a set seen earlier in the same session, 71% to one seen earlier for the same account; types remove-only 40%, add-only 33%, same names with changed definitions 21%, add and remove 6%. Cause labels check out (for system-prompt mutations the definition prefix is unchanged in 100%). Cost as a share of the bill: 1.04% (loss floored at 0, both non-null), 1.15% (excess over the append baseline), 0.61% (gaps under 30 s only), system-prompt mutations 2.6%; null rows are 21% of the mutated requests (counting null as total loss gives 1.18 to 1.28%); own replay ideal cost 2.3%. Frequency by harness: copilot 2.2% of its requests, codex 0.9%, hermes 0.35%, pi 0.075%; top 5 accounts hold 41.5% of events. [I] about 3.1 average request bills per event; an oracle saving of 3.3% breaks even at about one change per 95 requests (about one per 50 with the gap-controlled cost); the observed rate is one per 270. Size per event is structural (definitions come first in the dataset's rendering, so a change loses nearly the whole history); how much the provider cache recovers is gateway-specific. [U] whether a design that keeps the prefix stable or batches changes with compaction avoids this: no such sessions exist; the real provider template order was not observed.

## Recurrence (20 random account splits; tail tools after removing the top-k head; sessions with a tail call and an earlier session)
| head | own earlier-session top 3 | global top 3 (other half) | same-harness top 3 (other half) |
|---|---|---|---|
| 5 | 0.80 | 0.33 | 0.66 |
| 10 | 0.76 | 0.27 | 0.60 |
| 20 | 0.75 | 0.18 | 0.52 |
[I] about two thirds of the personal-over-global gap is the harness; the personal margin over the same-harness list is +0.14 to +0.23, partly the account's own installed tools.

## Sensitivity ranking of the pooled share (null excluded 4.83%)
1. Weighting unit (account +68%, request +50%, session +114%); 2. period and harness mix (first 8 weeks +27%); 3. null treatment (+12%; outside the interval for idle-gap and cached-share results); 4. oracle definition for the ceiling (static 3.3% against step 4.7%, other handling ±12%); 5. cache basis (own replay -14%, session-only -19%); 6. r (-11% at 0.05, +15% at 0.5); 7. output weight 0 (+11%) or 8 (-5%), tokenizer scaling +5%, definition size ±10%; 8. nested sessions -1%; w and the evaluation harness about 0%.

## Ambiguities a second implementer resolves differently
Null provider cached count (0, excluded or imputed: the one that matters); nested sessions (README excludes them, processed tables include them); `other` slots; "unused" (whole session, from this request on, this step); sizes not recorded; mean of ratios against ratio of sums, and the unit; provider count against replay against o200k as the basis (definitions-first in the prefix is the dataset's rendering, not an observed template); mutation loss definition; the automated evaluation harness; Q4 head and tail definition, split and gap bins.
Not done: replay for all 16 weeks (10 weeks; mutation replay all 16); heterogeneity of cache loss and null patterns beyond the above; no tokenizer run; 20% of remove-only mutations whose first difference falls outside the definition region unexplained; no bootstrap intervals for the mutation or recurrence results. The researcher found and fixed a bug in inherited scratch code (a database function returning the non-null argument had turned null cached into a 100% hit).

## Lead's adjudication (provisional)
- **Reproduced:** every headline number of R3-R1 reproduces from the raw data with an independent implementation; the study stands as an estimation result. This is the strongest check the round has had.
- **Corrected by this reproduction:** the cache-lifetime result (0.514 after 5 to 60 minutes) and the pooled cached share (94.2%) depend on an unstated treatment of null cached counts; they are bounds, not point values (0.51 to 0.72; 94.2 to 97.7%). My earlier comparison of "0.87 / 0.51 / 0.21 after 5 to 60 minutes" across SWE-chat, FreeInference and Copilot must carry that caveat for FreeInference (and Copilot's treatment of zero cached tokens is not established either). D6 should state the treatment in its protocol and report both.
- **Weighting and oracle definition matter more than any accounting parameter** for the headline: any thesis sentence must name the unit (the human's objective is an average over turns and sessions, which points to session or turn weighting: 10 to 11% here, not 5%).
