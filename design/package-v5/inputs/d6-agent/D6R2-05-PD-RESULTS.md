# D6R2-05: results of pilot P-D (round 2: preference file with drift, resume, saved question and answer) on ShopWorld, a SYNTHETIC simulator, against predictions D1 to D14

Estimation only. **ShopWorld is a transparent synthetic simulator built here; its recurrence, drift rates and users are my assumptions, not facts about real users.** DeepSeek-V4.1-Flash on the university API only; never pooled with other pilots. Protocol and predictions were committed before the first request (`D6R2-03-PD-PROTOCOL.md`, commit 4b2ba0c). One analysis run (`tools/d6r2_pd_analyze.py`, output `d6r2-pd-output.txt`; user-clustered bootstrap, 20 clusters, 2,000 resamples, seed 1). Labels [F] measured here, [I] my reading, [U] unknown.

## What was run [F]
All cells are in: C 120 decisions × 6 arms, A 120 resumes × 5 arms, B 120 lookups × 3 arms, 120 summaries; 2,441 result rows; **2,737 requests of the 5,000 cap** (failed HTTP 429 calls included; the run was blocked by 429 for hours twice and resumed with longer waits, nothing repeated or changed, LOG.md). One result row of 2,441 (family C, arm POP, decision u06_d0) was cut at the cap (finish "length") and is also the one unparsable row; truncation does not move any contrast. All 120 summaries were written (none empty, mean 44 words); a summary costs 2,023 bill-shaped units to write (887 prompt and 183 completion tokens on average; steady state: one write per resume).

## Family C: progressive preference file (R2-D), 20 users, 6 decisions each, half the users drift [F]
| arm | hit | drifting users | stable users | prompt tokens | cost r=0.05 |
|---|---|---|---|---|---|
| N no file | 0.133 (0.075 to 0.200) | 0.100 | 0.167 | 286 | 1,740 |
| APP append all | **0.908** (0.842 to 0.967) | 0.883 | 0.933 | 607 | 2,000 |
| OVR overwrite | 0.767 (0.592 to 0.925) | 0.850 | 0.683 | 336 | 1,079 |
| EXP append, drop entries older than 4 sessions | 0.867 (0.742 to 0.958) | 0.817 | 0.917 | 451 | 1,718 |
| FOR another user's APP file (placebo) | 0.125 (0.042 to 0.217) | 0.217 | 0.033 | 607 | 3,283 |
| POP crowd line (most common choices) | 0.275 (0.133 to 0.425) | 0.433 | 0.117 | 310 | 3,593 |

Paired: APP−N **+0.775** (+0.708 to +0.850); APP−FOR **+0.783** (+0.642 to +0.908); APP−POP **+0.633** (+0.442 to +0.817); POP−N +0.142 (−0.025 to +0.317, not resolved); FOR−N −0.008 (−0.117 to +0.108); OVR−N +0.633 (+0.467 to +0.792); EXP−N +0.733 (+0.608 to +0.842); APP−EXP +0.042 (−0.025 to +0.133); APP−OVR +0.142 (0.000 to +0.300); EXP−OVR +0.100 (−0.025 to +0.242). Drifting users: EXP−APP −0.067 (−0.217 to +0.050); stable users: EXP−APP −0.017, OVR−APP −0.250 (−0.517 to −0.017).
Cost per decision (r = 0.05, the file written by a rule, so no write request): APP−N +260 (−128 to +672, not resolved); OVR−N **−661** (−990 to −309); EXP−N −22 (−363 to +326); the foreign and crowd files cost **more** than no file (FOR−N +1,544, POP−N +1,853) because a file that contradicts the user makes the model think longer. APP−OVR cost +921 (+543 to +1,308).

## Family A: resume (R2-A, R2-B) after 1, 3 or 8 days; 120 resumes; 0.325 of them have drifted [F]
| arm | hit | tool checks | stale orders | needless asks | prompt tokens | cost r=0.05 | cost with summary write |
|---|---|---|---|---|---|---|---|
| N no memory | 0.325 | 0 | 0 | 0.675 | 181 | 652 | 652 |
| RAW earlier transcript | 1.000 | 1.000 | 0 | 0 | 2,052 | 2,399 | 2,399 |
| QA saved question and answer (rule-written) | 1.000 | 1.000 | 0 | 0 | 649 | 1,376 | 1,376 |
| SUM 3-to-4-line model summary | 1.000 | 1.000 | 0 | 0 | 564 | 1,422 | **3,444** |
| QAT QA plus "check if older than 2 days" | 0.967 (0.933 to 0.992) | 0.675 | 0.033 | 0 | 581 | 1,578 | 1,578 |

Paired: RAW−N and QA−N +0.675 (+0.600 to +0.742); QA−RAW 0.000 (exactly: no session differs), cost **−1,023** (−1,062 to −986); SUM−QA 0.000, cost with its write **+2,069** (+2,031 to +2,105); SUM−RAW with write +1,045 (+1,014 to +1,076); QAT−QA hit **−0.033** (−0.067 to −0.008), calls −0.325, cost **+202** (+124 to +295). By gap, QAT−QA: gap 1 **−0.100** (−0.200 to −0.025), gaps 3 and 8 0.000. Hit by gap for N: 0.12, 0.25, 0.60 (it always asks; the rate of drift rises with the gap).
Completion tokens (step 1): QA 76, QAT 139: the age rule makes the model reason longer, which offsets the skipped check.

## Family B: repeated price lookup after 1, 3 or 8 days; 120 lookups; 0.333 of the saved answers are stale [F]
| arm | hit | tool calls | stale answers | prompt tokens | cost r=0.05 |
|---|---|---|---|---|---|
| N no saved answer | 1.000 | 1.000 | 0 | 279 | 592 |
| QA saved Q and A with age | 1.000 | 1.000 | 0 | 350 | 872 |
| QAT QA plus the 2-day rule | 0.942 (0.908 to 0.975) | 0.667 | 0.058 | 332 | 697 |

Paired: QA−N hit 0, cost **+281** (+265 to +296); QAT−N hit **−0.058** (−0.092 to −0.025), calls −0.333, cost **+106** (+99 to +112); QAT−QA cost −175 (−192 to −157). QAT by gap: gap 1 hit 0.82 with no call (always trusts, so it is wrong on the 7 of 40 whose answer had drifted); gaps 3 and 8 hit 1.00 with a call each.

## Predictions against results
| | prediction | result | verdict |
|---|---|---|---|
| D1 | N between 0.10 and 0.30 | 0.133 | held |
| D2 | APP−N ≥ +0.40 | +0.775 | held |
| D3 | FOR−N ±0.08; POP−N 0 to +0.20; APP−FOR ≥ +0.40; APP−POP ≥ +0.30 | −0.008; +0.142 (not resolved); +0.783; +0.633 | held on all four; the falsifier (APP−POP not resolved) did not fire |
| D4 | EXP−APP ≥ +0.10 on drifting users; within ±0.08 on stable | −0.067 (−0.217 to +0.050); −0.017 | **falsified on drifting users** (the interval includes 0 and the point is negative); held on stable |
| D5 | stable OVR−APP ≤ −0.10 | −0.250 (−0.517 to −0.017) | held |
| D6 | APP adds 250 to 600 prompt tokens; APP−N cost not resolved | +321; +260 (−128 to +672) | held |
| D7 | N between 0.25 and 0.45 | 0.325 (it always asks) | held |
| D8 | RAW−N ≥ +0.20, QA−N ≥ +0.20; QA−RAW within ±0.08 | +0.675, +0.675; 0.000 | held |
| D9 | SUM−QA between −0.25 and 0 | 0.000 (no session differs) | at the edge of the range; the substance (the summary drops the item or the condition) **did not happen**; falsifier (SUM−QA ≥ +0.08) did not fire |
| D10 | RAW +900 prompt tokens over QA; QA cheaper than RAW by ≥700; a summary ≥800 to write; SUM with write ≥700 above QA | +1,403; −1,023; 2,023; +2,069 | held on all four |
| D11 | QA hit at gap 8 ≥0.15 below gap 1; QAT−QA ≥ +0.10 at gaps 3 and 8, ±0.05 at gap 1 | 1.00 at both gaps; 0.000 and 0.000; **−0.100 at gap 1** | **falsified** (the model already checks; the rule changed nothing at gaps 3 and 8 and did harm at gap 1) |
| D12 | QAT checks ≥0.8 at gaps 3, 8; QA checks ≤0.6 at gap 8 | 1.00 and 1.00; **QA checks 1.00** | first held, second **falsified** |
| D13 | N calls ≥0.95 and is right ≥0.95 | 1.000 and 1.000 | held |
| D14 | QA hit 0.70 to 0.95; calls avoided 30 to 90%; QAT calls at gap 1 ≤0.4, gaps 3, 8 ≥0.9; QAT hit within 0.08 of N | QA **1.000**, avoids **0%**; QAT 0.00 at gap 1, 1.00 and 1.00; −0.058 | QA part **falsified** (QA never trusts its answer); QAT part held; falsifier ("QAT more than 0.10 below N" or "avoids fewer than 10% of calls") did not fire |

## Reading [I]
1. **R2-D preference file is memory of the person, in this world.** The file of the user's own history lifts the hit from 0.13 to 0.91; another user's file does nothing (−0.008), the crowd line recovers a part that is not resolved (+0.142, interval −0.025 to +0.317) and APP beats both by more than 0.6. (The world is built so that users differ in preferences; this says what a file does when they do, not how often real users differ.)
2. **Write rule: the append file is the best at hit, overwrite is the cheapest, expiry did not pay.** APP 0.908 against OVR 0.767 (cheaper by 921 per decision, but −0.25 on stable users because 35% of picks carry one wrong attribute) against EXP 0.867. Expiry (4 sessions) did **not** help drifting users (−0.067, interval including 0): the model weighs the latest statements, so a drifted preference was handled by plain append at 0.883; round 1's finding that expiry costs accuracy offline stands, and D4's opposite prediction is falsified. [I] This is a world where the user states the new preference at the drift session (80%); a world without statements would differ.
3. **Resume (R2-A).** A rule-written Q and A (structured fields) keeps everything the raw transcript keeps (QA−RAW exactly 0) and is **1,023 cheaper per resume** (1,376 against 2,399); a model-written summary matches both on accuracy and costs **2,069 more than QA once its write is counted** (3,444), and 1,045 more than raw. So at these sizes the saving comes from writing the memory by a rule in a compact form, not from asking a model to summarise; the model write only pays when the raw transcript is far larger than the 1,000 tokens here (calculation `d6r2-resume-calc-output.txt`: a 20,000-token transcript repays a separately written summary after about one resume, 0.42 to 1.07; that is arithmetic, not measured) and when the summary keeps the item and the condition, which it did in 120 of 120 cases here.
4. **The test of stale memory did not separate the arms in A and B, for a reason I should have seen.** Every memory arm without the age rule (RAW, QA, SUM in A; QA in B) checks the tool in 100% of cases, because the request ("order the one I picked", with the condition "only if still within budget and in stock") or the saved age makes the model verify; so stale errors are 0 and **no memory form lowered the number of checks**. The age rule (QAT) is the only arm that skips checks (32.5% in A, 33.3% in B); it skips them only at gap 1, where it is wrong in 4 of 40 resumes and 7 of 40 lookups (the realised drift at gap 1), losing 0.033 (A) and 0.058 (B) accuracy overall (0.100 and 0.175 at gap 1). Its cost is not lower than QA's in A (+202, because it thinks longer) and in B it is cheaper than QA (−175) but more expensive than no memory (+106): **in ShopWorld a skipped call saves little because the tool result is tiny and the second request is cheap; the saving of skipping a check is real only where a call is slow, costly or has side effects, and that is not measured here.** [I]
5. **R2-B saved Q and A did not save calls and did not lower the bill** (QA−N +281 in B, +723 in A: it adds prompt tokens and the model checks anyway). A saving needs the 2-day rule, and that costs accuracy at gap 1 where the answer is wrong 17.5% of the time in this sample (the drift rate at gap 1 is 0.1 by construction; 7 of 40 is the realised count).

## Limits [F/U]
Synthetic users and drift; one model that is also the summary writer; a single decision per scenario (not an agent loop); the tool backend is the generator's table, and the get_item and get_price results are tiny; the rule parameters (4 sessions, 2 days) are my stand-ins; one replicate; ceiling effects (RAW, QA, SUM, N in B all at 1.000, so the family cannot rank them on accuracy); the foreign-answer placebo was not run for A and B by design (the item exists only in the user's own earlier call); the leakage checks cover what I thought of; the realised drift counts per gap (7 of 40 at gap 1 in B) differ from the nominal rates. Not concluded: anything for real users or their drift, that a rule parameter is right, anything about Mem0, Letta, Zep, PRefine, a general ranking of write rules.
