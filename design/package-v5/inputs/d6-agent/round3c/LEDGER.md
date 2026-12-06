# LEDGER round 3c (every statistic looked at; status: exploratory, confirmatory, descriptive, reproduction)
Nothing in this round is confirmatory: every account in FreeInference had been seen before it (see "leakage" below), and no prediction was fixed before any run. All rows are re-analyses or estimation records.

## My data looks, round 3c (2026-12-05)
| data | what | output | prediction before? | status |
|---|---|---|---|---|
| FreeInference processed tables (duckdb) | recount of tool-definition events and per-harness rates, 16 weeks and first 10 weeks | LOG only (inline; numbers in the report 1.4) | no | descriptive recount |
| AppWorld vectors (lead's CSV) | tokens-per-task table rebuilt (first block equals the round-3b file); arm over A1 ratios; SD of two estimands | `c1-aw-tokens-output.txt` | no | descriptive arithmetic |
| FreeInference, all weeks | B1 under four null policies (units, ceiling, idle-gap cached shares) | `c5-b1-null-policies-output.txt` | no | reproduction of round 3b under the lead's rule |
| FreeInference, all weeks | mutation cost by type, gap, harness, three conventions | `c4-mutations-output.txt` | no | reproduction and extension |
| FreeInference, all weeks | B4 large-D bins, concentration, elasticity, r/w/tokenizer sensitivity, context-pressure descriptives | `c5-regime-output.txt` | no | reproduction and extension |
| FreeInference, all accounts | B3 pooled A+B, heterogeneity z, strata by type and gap, contrasts against the placebo, dose-response | `c3-b3-pooled-output.txt` | no | **exploratory** (halves A and B were already seen) |
| FreeInference, all accounts | where the within-account variation of ln D sits | `c3-b3-information-output.txt` | no | descriptive |

## The independent reports' data looks (itemised from their provenance lines; they are theirs, not mine; the lead holds their scratch)
| report | data looked at | code or numbers re-run? |
|---|---|---|
| methodology review | committed D6 notes only; no raw corpus | n/a |
| architectures review | public vendor pages read 2026-12-05 (some truncated: caching page last 55k of 155k characters unread; release notes about 100k of 159k) | no requests run |
| cache replay | FreeInference, 16 weeks (block ids; replay on 10 weeks; mutation replay on all 16), documented logic in duckdb, checked on 2,500 requests | scratch, not committed; "lead has not re-run" |
| large catalogue | raw FreeInference tables, own code, did not read D6's notes; derived duckdb | scratch, not committed |
| objectives review | FreeInference (1,222,199 requests, 14,036 sessions, 267 accounts) and Copilot one day (2026-06-06: 10,674 sessions, 354,297 calls); abstracts of papers | scratch, not committed |
| reproduction | FreeInference raw data, 14,036 sessions, bootstrap 2,000, seed 1; read R3-R1 only after writing its numbers | scratch, not committed |
| round-3b science review | D6's committed round-3b files; FreeInference aggregates in duckdb | scratch not saved (guard) |
| null-cache semantics | 16 processed weekly request files (1,222,199 requests), raw trace files, dataset card, about six documentation pages, Copilot 2 days (metadata only) | scratch, not committed |
| power-cost review | existing paired AppWorld data; own inline Monte Carlo | not saved (guard); "cannot be re-run from files" |
| formulation-margins review | text sources, snippet level | n/a |
| integrity audit (5) | re-ran 5 of 6 of my round-3b scripts byte-identical | the B7 power script was not re-run |
Consequence: every FreeInference account and week, Copilot day 2026-06-06, and the AppWorld dev cells were examined by at least one other party before this round; I treat all results as estimation records.

## Leakage and order (what was seen before what), disclosed
- B4 ran over all accounts (round 3b, 20:00:59) **before** the B3 protocol commit (20:02:04). It included session length against definition tokens for the accounts of half B, so half B was not unseen in the broad sense. Three of the independent reports (the reproduction, the large-catalogue report and the science review) had analysed the same quantities (low-D sessions shorter within account x harness; tool-error slope against D). The round-3b "confirmatory" label was weaker than stated; B3-4 and B3-5 failing on half B is what noise predicts when the predictions were set on half A.
- The round-3c pooled B3 therefore carries no confirmatory weight.
- Round-3b half B ran once after the protocol commit (the audit could not verify "one run"; neither can I beyond the commit order).
