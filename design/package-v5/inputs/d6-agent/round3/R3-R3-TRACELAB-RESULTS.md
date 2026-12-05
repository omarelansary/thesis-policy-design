# R3-R3: results of study S3 (SyFI TraceLab v0.0.2: recurrence of tool use and two accounting checks), confirmation half, against predictions S3-1 to S3-5

Estimation only. Protocol and predictions: `R3-P3-TRACELAB-PROTOCOL.md` (commit 26df0a3, before the odd-user half was opened). Outputs: `s3-tl-exploration-even-output.txt` (exploratory, 23 users), `s3-tl-confirmation-odd-output.txt` (confirmatory, 29 users, 5,235 sessions, 388,600 rounds; Claude 3,315 sessions, Codex 1,920). One confirmation run. Labels [F] [I] [U]. Tool names are not printed anywhere.

## Results [F] (confirmation half; user-cluster bootstrap, 2,000 resamples, seed 1)
- 78% of sessions use no non-core tool; **the release contains no MCP names** (share 0.00 in both halves): "non-core" = a dozen built-ins outside a fixed core list.
- Names of a session already seen in the same user's earlier sessions: 0.919 (0.855 to 0.944); in the same user's earlier sessions of the same project: 0.873 (0.798 to 0.913); in the user's earlier sessions but not in that project's: 0.077 (0.043 to 0.133); in other users' earlier sessions: 0.831 (0.743 to 0.966); never seen by anyone before: 0.030.
- Top-3 seeds, coverage of the session's non-core names / precision: other users' history 0.314 / 0.222; own-user history 0.677 / 0.504; own-project history 0.731 / 0.591.
- Paired coverage: **own-user minus other-users' +0.368 (0.163 to 0.562)**; **own-project minus own-user +0.041 (0.003 to 0.075)**.
- Continuity of the cache: prefix_t / input_(t−1) within [0.98, 1.02] in 0.943 of 177,610 consecutive Claude rounds.
- Share of Claude rounds that lost more than half of the previous prompt from cache, by idle gap: under 30 s 0.008; 30 to 300 s 0.019; **300 to 3,600 s 0.703**; over 3,600 s 0.982.

## Predictions against results
| | prediction | result | verdict |
|---|---|---|---|
| S3-1 | own-user minus others' coverage ≥ +0.10, interval above 0 | +0.368 (0.163 to 0.562) | held |
| S3-2 | project minus user within ±0.05, interval including 0; falsifier ≥ +0.05 with the interval above 0 | +0.041 (0.003 to 0.075) | **the interval excludes 0, so the prediction failed; the falsifier (≥ +0.05) did not fire**: the project adds a small but resolved gain over the person |
| S3-3 | ≥ 85% of names seen in the user's earlier sessions | 0.919 | held (largely a small-vocabulary effect) |
| S3-4 | cache lost ≤ 0.05 under 300 s; 0.10 to 0.40 at 300 to 3,600 s; ≥ 0.90 over 3,600 s; falsifier ≥ 0.50 at 300 to 3,600 s | 0.008 and 0.019; **0.703**; 0.982 | **falsified at 300 to 3,600 s** (exploration half: 0.230) |
| S3-5 | continuity ≥ 90% within ±2% | 0.943 | held |

## Reading [I]
1. **Person against everyone (S3-1).** In an independent source with user ids, a user's own top-3 covers about 0.68 of that user's later non-core names against 0.31 for everyone else's top-3, a gap of 0.37 that holds across both user halves (0.29 and 0.37). The vocabulary here is small (a dozen built-ins, no MCP), so this is a statement about a user's habits among generic built-ins. It does **not** transfer to the long tail of MCP names, which is where the lead's SWE-chat finding (own history does not beat a global list for built-in deferred tools, only for MCP names) and any real exposure policy live [U]. Together the two sources say: personal history matters where the vocabulary is user-specific (MCP; here, built-ins that differ by habit and harness) and little where a global list already covers it.
2. **Project against person (S3-2).** Project-level history adds +0.04 (0.003 to 0.075) over person-level in the confirmation half and +0.014 (−0.009 to 0.061) in the exploration half; I did not pool the two halves. The data do not support "recurrence is mostly project-level" (H-D) nor "person-level only": the person carries most of the gain over everyone, the project a little more on top. The Codex sessions have no project ids, so the comparison is Claude only.
3. **Cache lifetime is not one number (S3-4).** The share of rounds that lose their cache after a 5-to-60-minute gap is 0.23 in one half of the users and 0.70 in the other, while below 5 minutes it is 1 to 3% and above 1 hour 98%. So some users effectively have a 1-hour lifetime and others a 5-minute one (the mix of subscription and API use, or of settings, is not recorded) [I; the cause is [U]]. The regime map should treat the lifetime as a **per-user quantity between 5 and 60 minutes**, not a constant; Copilot (S2) and FreeInference (S1) are checked for it in their own results.
4. **The accounting assumption "the next request reads the whole previous prompt" holds** in 94% of rounds within 2%, which supports a prefix-append model for these harnesses; the remaining 6% (compactions, edits, expiries) are the part G3 asks to size separately.

## Limits
52 users from one research group's tooling (selection); no MCP names, so no statement about the long tail; Codex rows lack project ids and cache fields; gaps are between recorded events and may include tool time; the seed rule is one rule (top 3 by session count); the vocabulary effect makes the recurrence share (S3-3) uninformative by itself.
