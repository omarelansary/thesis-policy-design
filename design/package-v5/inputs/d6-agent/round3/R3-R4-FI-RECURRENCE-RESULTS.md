# R3-R4: results of study S1b (FreeInference: is tool recurrence personal?), odd-account confirmation half, against predictions S1b-1 to S1b-4

Estimation only. Protocol and predictions: `R3-P4-FI-RECURRENCE-PROTOCOL.md` (commit 7993baf, before the odd half was analysed). Outputs: `s1b-fi-recurrence-exploration-even-output.txt` (exploratory, 137 accounts), `s1b-fi-recurrence-confirmation-odd-output.txt` (confirmatory, **130 accounts, 7,117 top-level sessions**, 3,983 with at least one tail tool). One confirmation run. Bootstrap over accounts, 2,000 resamples, seed 1. Labels [F] [I] [U].

## Results [F] (confirmation half; exploration half in brackets)
- Share of top-level sessions with at least one tail tool: 0.56 [0.45].
- Share of a session's tail names seen before in the **account's own** earlier sessions: 0.915 (0.878 to 0.938) [0.857]; in **other accounts'** earlier sessions: 0.784 (0.629 to 0.912) [0.861].
- Top-3 seeds, coverage: own **0.580** (0.503 to 0.667) [0.490]; others' 0.283 (0.212 to 0.363) [0.334]. Precision: own 0.407 (0.373 to 0.446) [0.363]; others' 0.199 (0.148 to 0.250) [0.223].
- **Paired coverage difference, own minus others': +0.298 (0.172 to 0.447)** [+0.154 (0.102 to 0.216)].

## Predictions against results
| | prediction | result | verdict |
|---|---|---|---|
| S1b-1 | own minus others ≥ +0.08, interval above 0 | +0.298 (0.172 to 0.447) | held (the effect is about twice the exploration estimate) |
| S1b-2 | own precision above others', intervals not overlapping | 0.407 (0.373 to 0.446) against 0.199 (0.148 to 0.250) | held |
| S1b-3 | own and others' "seen before" shares differ by under 0.05; falsifier: own exceeds others by ≥ 0.08 | 0.915 against 0.784: **0.131** | **falsified**: in this half an account's own history also covers the session's vocabulary better than others' history |
| S1b-4 | share of sessions with a tail tool between 0.35 and 0.55; falsifier outside 0.25 to 0.65 | 0.56 | prediction narrowly missed (falsifier did not fire) |

## Reading [I]
1. **In a source with 267 accounts and named tools, recurrence is personal:** an account's own top-3 covers 58% of its later sessions' tail tools against 28% for the other accounts' top-3, and the personal list also has about twice the precision (0.41 against 0.20). The effect has the same sign as TraceLab (+0.37 over 29 users, built-ins only) and as the lead's SWE-chat finding for MCP names; it is larger than the exploration half's +0.15 (the two halves differ: 137 and 130 accounts; the interval of the odd half is wide, 0.17 to 0.45), so I report both and do not pool.
2. **The prediction that the personal part is only the ranking failed** (S1b-3): own earlier sessions contain 91.5% of the session's tail names against 78.4% for others' earlier sessions in the odd half (the exploration half had 85.7% against 86.1%). Accounts differ in how personal their tool sets are; with 130 accounts the heterogeneity is large (wide interval for the others' share).
3. **This is not yet evidence that seeding lowers the bill.** S1 shows the ceiling: the definitions of never-called tools are about 3.7% of the pooled bill. A seed list that covers 58% against 28% of a session's tail tools matters only to the extent that tail tools cost something to find or load (a search request, a catalogue change, a failed call), a quantity these corpora do not record. The comparison of an own-history seeder with a global list is therefore a **hit-rate result with a small bill ceiling behind it** [I].
4. Combined with the corrected SWE-chat accounting of the lead (net −0.4% to +0.1% of the bill for any seeding rule, in a harness with deferred loading) the picture is consistent: **recurrence is real and personal, and its bill value is small in the regimes logged so far** (definitions at 5% of the bill, a ceiling of 3.7%). Where seeding could matter (short sessions with expensive searches, harnesses without deferral, open-weight client-side policies) is a regime question the logs only partly cover.

## Limits
Selection of accounts (free gateway, consenting developers); rare names masked as `other`; the core is fixed from the even half's 10 most-called names per harness (a convention; the odd half's tail is larger, 0.56 against 0.45, partly for that reason); seeds by session count are one rule; no project ids; sessions end at week boundaries; no outcomes.
