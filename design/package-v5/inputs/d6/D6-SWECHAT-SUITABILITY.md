# SWE-chat: preliminary suitability assessment (AUTH-070, INT-T-104, INT-T-105)

Written by the lead, 2026-12-05. **Exploratory profile of the Parquet tables at revision `202b071f18e03c79df5a7287565ce2ebc5ee7756`; not preregistered; no session text appears here.** Labels: [F] counted in the files, [P] stated in the card or the paper, [I] interpretation, [U] unknown. Scripts: `design/package-v5/tools/d6_swechat/`. Manifest: `D6-SWECHAT-ACQUISITION-MANIFEST.md`.
Privacy rule kept: only counts, lengths, generic tool names (shown only when used by at least 5 users) and aggregates were printed; MCP tool and server names were never printed; the derived table `conv_slim.parquet` holds ids, types, names, lengths and flags only and stays in the ignored folder.

## 1. Verdict in four lines
1. **Usable as a real-recurrence source, not as an experiment bed.** It records what real developers' agents actually called and loaded, over time, per user and repository, with token usage. It cannot replay a session under a different policy, so accuracy and counterfactual bills cannot be measured on it.
2. **The thing we most need is missing: the available tool catalogue is not recorded** (except in 64 Kimi Code sessions of one user and 211 Codex sessions). Observed actions can be studied; the action space cannot.
3. **Real data disagree with the synthetic round 1 and 2 on one point.** On real tool loads, a user's own earlier history beats an equal-size placebo of other users' history by a wide margin (section 5). But user and repository are confounded, so this is memory of the user or of the project; it cannot be told apart.
4. **It adds real measurements the synthetic worlds could not:** compaction (resume) summaries, memory-file practice, idle gaps and cache shares (section 6).

## 2. What is in the Parquet files [F]
Row counts equal the card (sessions 17,968; conversations 11,607,572 rows, 229,909 user prompts; context events 80,958; skill definitions 3,523; invocations 12,243; subagent tasks 546; repositories 707). Collection January to September 2026 (monthly sessions 140 to 4,644). Agents (sessions / users): Claude Code 12,417 / 503; Codex 2,362 / 61; OpenCode 1,525 / 60; Pi 368 / 17; Cursor 318 / 16; Copilot CLI 254 / 17; Gemini CLI 116 / 21; others small. Session kinds: normal 16,388; imported 1,138; agent review 433; investigation 9. Prompts: 95% English by the card's detector. **5,591 sessions (31%) have no resolved user id** (mostly Claude Code 3,285, Codex 1,101, imported sessions); 591 users have an id: 462 with 2 or more sessions, 317 with 5 or more, 219 with 10 or more, 58 with 50 or more; median 6 sessions per user; median span of a user's sessions 12 days (quartiles 1 and 47.5, longest 242). One repository holds 2,776 sessions (15%), the five largest 4,689 (26%).

## 3. What the Parquet loses or changes, and discrepancies [F unless marked]
- **Available actions are not recorded.** Searched: markers of deferred-tool lists (about 600 tool-result rows in 198 sessions mention them; no list of the tools offered is kept), schema-like text (a few hundred rows), context events (event types: harness injection 53,894, slash command 15,442, skill definition load 5,818, plugin skill invocation 5,364, review prompt 433, instruction file 7). The only per-session tool lists: 64 rows of type `llm.tools_snapshot`, all in Kimi Code sessions of one user, and 521 Codex `tool_search_output` rows (211 sessions, median 9,077 characters). **Claude Code's ToolSearch results are empty** (median length 0 characters; 11,473 of 11,476 calls have a result row, but with no text): what was loaded is known only from the query and from later calls.
- **ToolSearch is mostly an exact-name load.** 10,514 of 11,144 queries use the `select:` form, so the model already knew the names (from a deferred list in the system prompt, which the dataset does not store).
- **The card's "tool results truncated to 10 KB" does not hold as a cap here:** 84,282 of 1,951,938 result rows are longer than 10,000 characters and the longest has 650,845; only 12 are exactly 10,000. Tool inputs reach 2.2 million characters. [O] Either the truncation applies to some agents only or it is counted otherwise.
- **398,116 tool-result rows (20%) carry no tool name**; they link to their call only through the call id.
- **Many turn types** besides tool calls (progress 2.06 M, attachments, queue operations, Codex and Pi events); tool names differ by agent (`Bash`, `bash`, `exec_command`, `exec` all occur). 1,566 distinct tool names in all.
- **Duplicate tool uses** are marked (7,978 rows). Sessions kept once by the card's rule (highest output tokens).
- **Repository-level confound:** user ids and repository ids overlap strongly (section 5).
- **Version history:** v1 (2026-04-29, 5,851 sessions), v2 (2026-10-02, 17,968). The pinned head differs from the v2 release commit `df393df` only in the card (file sizes and times equal; hashes not compared). The dataset is living; later releases will add sessions.
- Not examined: raw transcripts (not downloaded); `commits.parquet`; the paper's sections 3.2 to 4.4 verbatim.

## 4. Tools, MCP and orchestration (observed actions) [F]
2,028,951 tool-use rows in 16,107 sessions; median 50 calls and 5 distinct tools per tool-using session (90th percentile 266 and 11). Shell commands dominate (the paper: more than 45% of calls); reads and edits next (Bash 618,240, Read 232,613, Edit 227,001 among the generic names). **MCP calls: 27,109 rows in 1,767 sessions (11% of tool-using sessions) by 187 users, 1,133 distinct MCP tool names; 719 of 915 MCP tools (in known-user sessions) are used by one user only**, 44 by 5 to 19 users, one by 20 or more. ToolSearch appears in 4,282 sessions; in the 1,767 MCP sessions, 1,183 use ToolSearch and in 1,124 of them it comes before the first MCP call (deferred loading). Subagents: 546 task records; 29,829 `Agent` and 6,229 `Task` calls; orchestration rows flagged for subagent spawn and control about 66,000. Skills: 12,243 invocations. Todo-kind orchestration rows: about 78,700.
Observed against available: **observed calls and loads are all there is.** A "needed tool" can only be defined as a tool the model loaded or called, which depends on the model's own behaviour and on the unseen catalogue.

## 5. Recurrence: does earlier use predict later use? (exploratory) [F]
Unit: a Claude Code session with a known user; the target: the tool names the session loaded by `ToolSearch select:` (2,722 sessions, 297 users, 821 distinct names; median 3 names per session; 31% of name instances are MCP tools). Later sessions of users with at least 2 such sessions are scored; coverage = share of the session's names offered, 3 names offered.
| Offer | All names (2,425 later sessions, 220 users) | MCP names only (650 sessions, 90 users) |
|---|---|---|
| the user's own 3 most frequent earlier names | 0.433 | 0.461 |
| the repository's 3 most frequent (any user in it) | 0.412 | 0.434 |
| the 3 most frequent over everyone earlier | 0.263 | 0.123 |
| placebo: another user's own top 3 (20 draws) | 0.139 | 0.008 |
Own name seen at some earlier session by the same user: 0.81 (all) and 0.76 (MCP); seen by anyone earlier: 0.96 and 0.85. For MCP tool use in general (all Claude Code, 4,033 session-tool instances): seen earlier by the same user 0.63, in the same repository 0.61, by anyone 0.78; user-but-not-repository 3%, repository-but-not-user 1%; in the 12 repositories with at least 2 users, repository history (0.47) covers more than user history (0.38). Only 26 users have MCP sessions in 2 or more repositories.
Reading [I]: real recurrence is strong and **local**: a user's or project's own history predicts, an equal-size placebo from other people does not, and a global frequency list is weak for the custom MCP tools. Person and repository largely coincide; inside repositories with several users the person's own history still beats colleagues' by +0.14 (+0.04 to +0.25; 40 users, later check), so a person effect exists but on small numbers. **Superseded in part by `D6-SWECHAT-FEASIBILITY-ASSESSMENT.md`: the coverage figures here are conditional on sessions that load a tool, and under a frozen time split own history does not beat a global list for built-in deferred tools.** This contradicts round 1's "task text beats user history" for synthetic data and agrees with the supervisor's "memory of the person" only in the weak sense that the person works in one project. Caveats: exploratory (no intervals, no clustering by user, no preregistration, sessions of one user are close in time: 56% of consecutive sessions start within an hour); targets are loads, not needs; deferred built-in tools (69% of names) are shared by everyone and easy.

## 6. Other measurements the real data allow [F]
- **Resumes with summaries:** 2,958 continuation turns ("This session is being continued...") in 1,416 sessions (212 users; 8% of sessions); median length 14,366 characters (about 3,600 tokens), 90th percentile 19,692. These are the harness's compaction summaries, far longer than "three to four lines", and real.
- **Memory-file practice:** in 11,998 tool-using Claude Code sessions, 2,417 (20%) touch a memory or instruction file (CLAUDE.md, AGENTS.md, MEMORY.md and similar), 651 within the first 10 tool calls; 1,969 write to one; 289 users read and 265 write (counts only; paths never read). Rows mentioning instruction files: 165,651 in 11,870 sessions. So user-maintained markdown memory, as the supervisor suggested, exists at scale; it is per project.
- **Agent-written session summaries are rare:** summary fields in 732 of 17,968 sessions (4%); `context_md` non-empty in 6,877 (median about 730 characters).
- **Token usage and cache:** every Claude Code session has token counts; 97.2% of input-side tokens are cache reads (233.6 billion of 240.3 billion); median session 2.7 million input-side tokens, 14,600 output tokens, 36 API calls. Descriptive bill shapes are possible; a changed tool list would break that cache.
- **Idle time:** consecutive sessions of a user: 56% start within an hour, 29% within 1 to 24 hours, 15% later; within sessions 9,450 gaps longer than an hour in 3,803 sessions (0.1% of gaps; 0.6% exceed 5 minutes).
- **Success and persona labels** are LLM-written (agreement with the authors' gold 0.66 to 0.89 kappa; the authors caution against taking them at face value); not used.

## 7. Suitability against our questions
| Question | Supported? | Why |
|---|---|---|
| Do real users repeat non-core tools across sessions; own history against placebo | **Yes (descriptive, offline)** | section 5; needs a proper protocol (clustered intervals, hold-out users or months) |
| User or repository as the memory key | **Only partly** | confounded; 26 multi-repository users for MCP; could test with repositories having several users |
| Accuracy at nearly the same level under seeding | **No** | no replay, no environment; success labels are LLM guesses; sessions end where the user committed |
| Bill under a changed offering | **No (counterfactual); descriptive only** | token counts exist, but a different tool list changes the whole session |
| Tool selection from a large catalogue | **No** | catalogue unrecorded; MCP load is rare (11% of sessions) and loads are exact-name |
| Resume summaries: size, frequency | **Yes (descriptive)** | section 6 |
| Memory files as the plain-text memory | **Yes (descriptive)** | section 6 |
| Staleness of saved tool answers | **No** | tool results are truncated or unnamed in 20% of rows, no repeat-need labels |
| Generalisation | **Limited** | early adopters of one tool, public repositories, one repository 15%, Claude Code 69%, 31% without a user id |

## 8. Recommendation for the round-3 charter (for the human to decide)
1. Use SWE-chat as the **real-recurrence and resume source**: offline policy comparison (own user, own repository, pooled, equal-size placebo, frequency, recency) on tool loads and MCP calls, with persona-clustered intervals, a preregistered split by user or by time, and the repository confound tested head-on (repositories with several users; users with several repositories).
2. Replace the unrecoverable parts by what exists: the compaction summary as the real "resume" object (size, how often, what a policy would change), the memory file as the real "plain text memory", logged token counts for a descriptive bill shape. State that accuracy cannot be measured here.
3. Do **not** use it for a model pilot of accuracy or for counterfactual bills; pair it with the synthetic or AppWorld sources for those and say which claim each source carries.
4. Keep the privacy rules: raw sessions local, aggregate outputs only, no session text to sub-agents; the deletion contact and licence terms stay with the dataset's authors.
5. Treat today's section 5 numbers as hypotheses to confirm on a held-out split, not as findings.
