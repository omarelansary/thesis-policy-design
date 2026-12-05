# R3-P3: protocol of study S3, recurrence of tool use and accounting checks on SyFI TraceLab v0.0.2 (written 2026-12-05 BEFORE the odd-user half was opened)

Estimation only. Source: `uw-syfi/TraceLab` release v0.0.2, `syfi_coding_trace.jsonl.gz` (dataset CC BY 4.0; 665,453 LLM rounds of Claude Code and Codex, 52 pseudonymous users, to 2026-07-24; no prompts, tool inputs or outputs; Claude rows carry project ids, Codex rows do not; sha256 11ce51ec0a25e3d1d95b025bca2f7d1647e47571eb7cc968acd5fc64d4b4fb65). Labels [F] [P] [I] [U]. No money, no API request. Tool names are never printed (only classes and counts).

## Question (mandate items 2 and 3)
(a) Is recurrence of a session's non-core tool names person-level, project-level or shared by everyone, and does an own-history seed list (top 3) cover a later session better than the other users' list? This repeats, on an independent source with user and project ids, the question the lead explored on SWE-chat (own history beats a global list only for MCP names; recurrence mostly project-level). (b) Two free accounting checks (G3's list): prefix continuity (does the next round's cache read cover the previous prompt?) and cache loss as a function of the idle gap (the effective cache lifetime of Claude Code in real use).

## Data split
Users are split by the parity of the sha256 of the pseudonymous user id: **even half (23 users, 2,823 sessions, 276,853 rounds) = exploration**, fully looked at (`s3-tl-exploration-even-output.txt`, **exploratory**); **odd half (the other 29 users) = confirmation**, opened once by `tools/d6r3_tl_analyze.py TRACE odd` after this protocol is committed. Frozen code sha256 30a9e71ad60ed1cd9a4010d765ad1978336501aab28f464eb160827fa4fa080b. Bootstrap over users (2,000 resamples, seed 1). Sessions are ordered per user by first timestamp; histories are conditioned on the provider (Claude and Codex have different vocabularies), seeds are the top 3 non-core names by number of earlier sessions that used them. "Core" = a fixed list of generic built-ins in the script; **the release contains no MCP names (share of MCP names is 0.00 in the exploration), so "non-core" here is a dozen other built-ins, not a long tail**: the study cannot say anything about the MCP long tail [U].

## Predictions (set after the even half; the odd half is unseen)
- **S3-1 (person against everyone):** own-user seeds cover the session's non-core names better than other users' seeds by at least +0.10 (paired per session, interval above 0). **Falsifier:** point below +0.05 or interval including 0. (Exploration +0.292, 0.102 to 0.569.)
- **S3-2 (project against person):** own-project seeds minus own-user seeds within ±0.05, interval including 0. **Falsifier:** at least +0.05 with the interval above 0 (then the project carries something the person does not). (Exploration +0.014.)
- **S3-3 (vocabulary):** at least 85% of a session's non-core names appeared in the same user's earlier sessions; falsifier below 75%. (Exploration 0.936; this is largely an effect of a small vocabulary.)
- **S3-4 (cache lifetime):** share of Claude rounds that lost more than half of the previous prompt from cache: at most 0.05 for gaps under 300 s, between 0.10 and 0.40 for 300 to 3,600 s, at least 0.90 for over 3,600 s. **Falsifier:** at least 0.50 in 300 to 3,600 s (a 5-minute lifetime) or below 0.05 (a 1-hour lifetime). (Exploration 0.008 and 0.031, 0.230, 0.985.)
- **S3-5 (continuity):** at least 90% of consecutive Claude rounds have prefix_t / input_(t-1) within [0.98, 1.02]. **Falsifier:** below 80%. (Exploration 0.954; `prefix_tokens` equals `claude_cache_read_input_tokens` in the release, checked on 200,000 rows, so this is a check of cache read against the previous prompt, not an independent field.)

## What I will not conclude
Anything about MCP or long-tail tool names, about accuracy, about a bill (this study has no definition sizes), or about people outside 52 volunteers of one research group's tooling (selection).

## Limits stated in advance
52 users from one project; Codex rows lack project ids and cache fields; gaps are measured between recorded events and may include tool time; the seed rule (top 3 by session count) is one rule among many; user-level recurrence of a dozen built-in names is mostly a vocabulary effect.
