# D6C-03: results of the note-memory pilot P-B (protocol `D6C-02`, committed before any request; DeepSeek-V4.1-Flash only; written 2026-12-02)

**Labels:** [F] computed from our files (`d6c-notepilot-ds-output.txt`, produced by one run of `tools/d6c_notepilot_analyze.py` on 2026-12-02; no rerun); [I] interpretation; [U] unknown. Estimation only: intervals are persona-clustered bootstrap (20 clusters, 2,000 resamples, seed 1); "not resolved" when the interval contains 0. Synthetic ATRBench sessions, one model, one replicate, TF-IDF retrieval, naming not task completion. Nothing here is a policy choice, a whole-bill claim, or about Mem0, Letta or Zep themselves.

## 1. What was run [F]
- 284 test sessions (244 non-core gold, reported here), five arms: N core only; M our 3-name seed block (P-A); F the 10 nearest model-written notes; G the 3 nearest notes; Z 10 notes of other personas (placebo).
- Notes: 567 written (one per learning session needed), 0 empty after at most two tries.
- **All cells complete:** 284 sessions in each of 5 arms. 5,046 requests logged of the 5,250 cap (Amendments 1 and 2: cap 4,800 to 5,000 to 5,250, both before any result was looked at; reason: about a third of requests fail on HTTP 429 and count).
- **Operational defect, disclosed (LOG 2026-12-01):** the first read pass started before all notes existed; 462 F, G, Z rows built with incomplete note blocks were set aside (file `results-FGZ-incomplete-notes-NOT-USED.jsonl`, not analysed) and re-run after every note existed. 303 N and M rows from that pass were kept (their prompts do not use notes). The N and M cells therefore ran on a different day from part of F, G, Z; the driver, prompt and temperature are the same, but the model server may differ between days [U].

## 2. Results [F] (non-core sessions, n = 244)
| Arm | Final hit | Search rate | Tokens per session | Prompt tokens | Bill-shaped cost (r = 0.05) |
|---|---|---|---|---|---|
| N core only | 0.475 (0.441 to 0.510) | 0.955 | 2,980 | 891 | 11,152 |
| M seeds (3 names) | 0.713 (0.655 to 0.774) | 0.861 | 2,546 | 982 | 8,591 |
| F 10 nearest notes | 0.611 (0.557 to 0.667) | 0.980 | 4,219 | 1,980 | 12,630 |
| G 3 nearest notes | 0.500 (0.461 to 0.539) | 0.951 | 3,380 | 1,233 | 11,675 |
| Z 10 placebo notes | 0.594 (0.538 to 0.653) | 0.996 | 4,244 | 2,024 | 12,557 |

Paired differences in final hit (rescue / harm counts of the first arm against the second):
| Contrast | Hit difference | Rescue / harm | Cost difference (r = 0.05) |
|---|---|---|---|
| M − N | +0.238 (+0.175 to +0.305) | 67 / 9 | −2,561 (−3,547 to −1,643) |
| F − N | +0.135 (+0.085 to +0.186) | 45 / 12 | +1,478 (+598 to +2,458) |
| G − N | +0.025 (−0.004 to +0.057), not resolved | 17 / 11 | +522 (−398 to +1,429), not resolved |
| Z − N | +0.119 (+0.069 to +0.171) | 40 / 11 | +1,405 (+424 to +2,383) |
| **F − Z** | **+0.016 (−0.042 to +0.074), not resolved** | 35 / 31 | +72 (−850 to +948), not resolved |
| G − Z | −0.094 (−0.148 to −0.040) | 9 / 32 | −883 (−1,913 to +291), not resolved |
| **M − F** | **+0.102 (+0.050 to +0.158)** | 45 / 20 | **−4,039 (−5,289 to −2,869)** |
| M − G | +0.213 (+0.157 to +0.272) | 63 / 11 | −3,084 (−4,246 to −1,890) |
| M − Z | +0.119 (+0.052 to +0.183) | 51 / 22 | −3,967 (−5,165 to −2,813) |
| F − G | +0.111 (+0.062 to +0.166) | 40 / 13 | +955 (−83 to +2,023), not resolved |

**Cost of writing the notes [F]:** 567 notes, 102,375 prompt tokens and 120,347 completion tokens, bill-shaped cost 729,704 (1.25 × prompt + 5 × completion), **1,287 per note**; spread over the 284 test sessions **2,569 per session**. This covers all notes any arm used, so it is an upper bound for F alone. The rule record costs 0 model tokens by construction [I]. The 2,569 is not in the cost column above; adding it to F (12,630) gives about 15,200 against M at 8,591.

**What the notes contain [F]:** 136 of 567 notes (24%) name at least one executed tool. The 10 nearest notes name the gold tool in 73 of 244 non-core sessions (G: 40; placebo Z: 9); M's seeds hold the gold in 133 of 244.

## 3. Predictions of D6C-02, one by one
| | Predicted | Result [F] | Verdict |
|---|---|---|---|
| P1 | F − N +0.05 to +0.25 | +0.135 (+0.085 to +0.186) | **Held** (G − N not resolved, +0.025) |
| P2 | M not below F; falsifier F − M ≥ +0.05 with an interval excluding 0 | M − F +0.102 (+0.050 to +0.158) | **Held; falsifier not met.** M is above F, and cheaper |
| P3 | F ≥ +500 prompt tokens over N; write cost ≥ 1,000 per note; F dearer than M | prompt +1,089; 1,287 per note; F dearer than M by 4,039 before write cost | **Held** |
| P4 | F − Z ≥ +0.05; Z − N within ±0.05 | F − Z +0.016 (−0.042 to +0.074); Z − N **+0.119 (+0.069 to +0.171)** | **Failed on both parts** |
| P5 | G between N and F on hit; below F on prompt tokens | hit 0.500 between 0.475 and 0.611; prompt 1,233 < 1,980 | **Held** (G − N itself not resolved) |

## 4. What it means [I], and what it does not
1. **On this source the seed block beats ten model-written notes on the share of sessions that name the needed tool (+0.10), and costs much less** (about 4,000 bill-shaped units per session before counting the 2,569 of writing). The stated next step for "F − M not resolved or F costs more" applies: **no gain from notes over seeds at higher cost.** The candidate in D6B-01 stays "names only"; I do not propose "names plus a short note".
2. **P4 failed, and it changes how F − N is read.** Notes of *other* personas lifted the hit by +0.119, almost the same as the nearest notes (+0.135), and the two are not different from each other (+0.016, not resolved), although the placebo notes name the gold tool in only 9 sessions against 73. So **most of the notes' gain over N is not explained by relevant content.** What does explain it is [U]. Candidates I did not test: any extra text changes how the model phrases its search query (search rate 0.996 in Z against 0.955 in N, and the stand-in search ranks by text overlap), or the notes show the vocabulary of tool names. In P-A the placebo X (tool names from other personas in the same domain) stood about +0.13 above N (M − N +0.254 minus M − X +0.123, my subtraction, not a computed contrast), so "a placebo block lifts the hit" is now seen twice, which weakens any claim that seed or note content is the whole mechanism; M − Z is still +0.119 (+0.052 to +0.183) and M − X was +0.123 in P-A, so seeds beat a placebo of their own size by about the same margin.
3. **M − N against P-A:** +0.238 (+0.175 to +0.305) against +0.254 in P-A (a separate run on another day); the two agree within their intervals.
4. **Not concluded:** anything for real users or the whole session bill; any model other than DeepSeek-V4.1-Flash; Mem0, Letta, Zep or Claude Code themselves (this is a note arm built here: one model-written ≤60-word note per session, TF-IDF retrieval, no updating, merging or expiry); that better note prompts, embeddings or a note-writer told to name tools could not close the gap (the writer was not told to name tools, and only 24% of notes did, which is a real handicap for F that I chose in the protocol so as not to steer it). A fair reading: **F as built here is a plain fact-memory arm, not the best possible one.**
5. **For D6C-01 (market report):** the missing head-to-head now exists in this narrow form. Update section 5 item 1 accordingly (done in the same commit).

## 4a. Truncation and the equal-information caveat (added 2026-12-02 after the second audit; `d6r2-truncation-output.txt`)
Sessions (non-core) in which any answer ended at the 4,000-token cap and scored as a miss: N 27, M 19, F 35, G 33, Z 21 of 244. Excluding sessions truncated in either arm of the pair: **M−F +0.066 (+0.010 to +0.122)** (n 198), F−N +0.185 (+0.137 to +0.235), F−Z +0.046 (−0.011 to +0.107), M−N +0.236 (+0.180 to +0.301), M−Z +0.121 (+0.064 to +0.172). The ranking holds; M−F is about a third smaller.
**Not an equal-information test.** In F the tool list is the core only, and the scorer counts only core, seeded and search-returned tools, so a note that names a non-core tool can score only if the model then writes a search; notes can steer a query, while M offers the tool directly. "Notes lose to seeds" holds for text notes under this scorer. The 2,569 per session spreads 567 notes over 284 test sessions; in steady state it is one note per session (about 1,287), so it is an upper bound; the conclusion holds with no write cost at all (M−F cost −4,039). The Z (text only) and X (callable tools, P-A) placebos are different mechanisms. The rematch with notes converted into offered tools is round 2, R2-C.

## 5. Limits specific to this pilot
Same-model writer and reader; writer input is the gold trajectory's tool names; one replicate for F, G, Z (M and N also have P-A); 244 sessions in 20 personas; the read phase's answer cap was 4,000 tokens (8,000 is the note writer's cap; an earlier draft said 8,000 here, wrong), truncation table in section 4a; the N and M rows come partly from a different day than F, G, Z (section 1); no second-agent audit yet of this note or of the analysis (an audit by a sub-agent with its own code is the next step if the human wants it; results of audits are data).

## 6. Files
Output: `d6c-notepilot-ds-output.txt` (this directory). Code: `tools/d6c_notepilot_prep.py`, `d6c_notepilot.py`, `d6c_notepilot_analyze.py`, `d6c_run.sh`, `d6c_loop.sh`. Data (git-ignored): `inputs/pilot/local/d6a/notepilot/ds/` (`notes.jsonl`, `results.jsonl`, `requests.log`, set-aside file).
