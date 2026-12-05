# SWE-chat acquisition manifest (AUTH-070, INT-T-104)

Written by the lead, 2026-12-05. Contains no session content: names, sizes, hashes, counts from the dataset card and the paper only. Status: **acquisition done for the Parquet tables; profiling of their content waits on a parquet reader (section 6).**

## 1. Dataset and pinned revision
- Dataset: `SALT-NLP/SWE-chat` on the Hugging Face Hub; licence ODC-By; gated "auto" (the human accepted the access conditions and logged in the Hugging Face CLI on this machine); not private, not disabled; created 2026-04-24, last modified 2026-10-03.
- **Pinned revision: `202b071f18e03c79df5a7287565ce2ebc5ee7756`** (head at download time, 2026-12-05). The card's version table: v1 2026-04-29 (5,851 sessions, `f66cca9`), v2 2026-10-02 (17,968 sessions, `df393df`). The pinned revision is the v2 data plus a card edit of 2026-10-03 [O: the table dates differ from the head by that edit; whether the data files changed between `df393df` and the head was not checked].
- Paper: arXiv 2604.20779 v2 (COLM 2026; read through its HTML version by a sub-agent that had no session content; sections 3.2 to 4.4 not read verbatim).
- The dataset is "living": new sessions are added by an automatic pipeline; the pinned revision freezes what was used.

## 2. Files downloaded (local, Git-ignored)
Folder: `design/package-v5/inputs/pilot/local/swechat/` (6.2 GB on disk). sha256 computed locally after download.
| File | Bytes | sha256 |
|---|---|---|
| checkpoints.parquet | 25,471,283 | 5a0e8fd1d52d182921680b45d23d0b8202671db7b533362d184d76d52875240f |
| context_events.parquet | 5,134,608 | e837b163b9f88ef5182a4eedef5b60f649c29907f5ded4ed2ab39c36366c5461 |
| conversations.parquet | 6,424,352,043 | b6731767fb89f4e613cd7876ba76aebcf845fa1b75fcc198b97204238faf995d |
| conversations_subagents.parquet | 18,682,699 | 6ffb40818a3e4a7fb47306838d4addc4a3de8aa2fedb45a88f877ec10b683710 |
| repositories.parquet | 900,468 | b2983efca46267c05e77045ddf5f8efc281ccd188ef3b54b5b7314ebf3d2e4ad |
| session_logs.parquet | 43,720,308 | 7f465ba8c1d3db0dd594e3f639603de1ea50e7ede36332adba4509413ee33ad2 |
| sessions.parquet | 36,562,091 | 28e7d4c6015fcb895c2bb6c1cb1c3cf5861b4b9876dba439284617e15d2d38fe |
| skill_definitions.parquet | 16,632,141 | d8b31efe1b8ddcf3a805ad2fce5dfcdbf2ecca12040f158f61d356d4db05d6ab |
| skill_invocations.parquet | 1,257,672 | aa6acce3b69ec0cdba8590dddcecae3abac7f58753190f944daf4627220f891f |
| subagent_tasks.parquet | 213,250 | f01fbe601674e16cfe16e6e1d624c1b429021faa8da55bfe0c30eb999399ab0a |
| README.md (the card) | about 43 KB | 9b7868e91f3ffb1d3d49a37f80293e36b93b01c160e63efa8e1bdd7f0f5c926c |
Not downloaded: `commits.parquet` (5.1 GB; checkpoint-to-commit diffs and attribution; not needed to ask which tools are called) and the four raw transcript folders (`transcripts/` 17,819 files, `transcripts1/`, `transcripts_compact/` 3,760, `transcripts_subagent/` 83; the repository lists 21,675 files in all; about 47 GB by the human's figure, not verified). Total downloaded is within the 20 GB limit of AUTH-070.

## 3. Checks before the download
- Authentication: `hf auth whoami` succeeded (the token was never printed, copied or stored).
- Access: metadata and file listing readable at the pinned revision; the files downloaded without error.
- Disk: 130 GB free of 233 GB before; about 6.2 GB used.
- Git exclusion: `git check-ignore -v` confirms the folder is ignored through the line `design/package-v5/inputs/pilot/local/` in `.git/info/exclude`. **That file is local to this clone (not committed); a fresh clone would not ignore the folder.** Nothing in the folder is tracked (`git status` shows it clean).
- The human's figure of "about 7 GB of Parquet tables" is close to what was needed (the six tables that matter total 6.5 GB without `commits.parquet`); all Parquet tables together are about 11.6 GB.
- Tooling: the official skill was installed with `hf skills add -g` (`~/.agents/skills/hf-cli`, symlinked at `~/.claude/skills/hf-cli`), verified by listing the files; consulted for the download and SQL commands. **No parquet reader is installed** (no pyarrow, pandas, duckdb or polars in any interpreter on this machine; `hf datasets sql` needs DuckDB): see section 6.

## 4. What the card and the paper say about content (not yet checked against the files)
- Tables: conversations (11,607,572 rows, 229,909 user prompts; one row per turn, with `tool_name`, `tool_call_id`, `tool_input_json`, `file_path`, `command`, `category`, `orchestration_kind`; **tool-result text truncated to 10 KB**); sessions (17,968; tool_call_count, unique_tools_count, agent, model, token usage, LLM-annotated persona, success, intent per prompt, pushback); session_logs (a pointer to the raw transcript, plus auxiliary text); context_events (instruction files, slash commands, plugins, reviews, harness context: 80,958); skill_definitions, skill_invocations; subagent_tasks and conversations_subagents.
- Collection: public GitHub repositories whose developers installed the Entire.io CLI and pushed session logs; 589 users, 78% with more than one session; 707 repositories; the Entire.io repository itself is about 16% of the sessions; early adopters; abandoned sessions are missing; Claude Code about 69% of sessions.
- Tools: 1,996,558 tool calls in all; MCP calls ("mcp__*, user-installed MCP server tools") 27,327 (1.4%); ToolSearch 11,144; Skill 7,241; subagent delegation in 48% of Claude Code sessions. The paper does **not** state a session count for MCP use and does **not** say that the list of tools available to the agent in a session is recorded; only calls are described [U until the files are profiled].
- Privacy: PII redacted in prompts, assistant text, subagent prose and skills (Presidio and TruffleHog); the study was exempt from review at the authors' IRB; images not collected; deletion requests go to the authors; redistribution is allowed for the repositories included.

## 5. Handling rules in force (AUTH-070)
Raw sessions stay in the ignored folder; no session text, repository names, user ids or file paths appear in any record, commit, chat message, search or sub-agent prompt; only counts, tool names, lengths and aggregate statistics are reported; nothing is uploaded; no experiment and no API request.

## 6. Tooling installed (AUTH-070 amendment 1, INT-T-105)
Isolated virtual environment `design/package-v5/inputs/pilot/local/swechat/.venv` (created with `uv venv`; Python 3.14.4): **duckdb 2.0.1** only (`uv pip install duckdb`; no other package). Settings used: memory limit 5 GB, 4 threads, temporary files in `.duckdb_tmp/` inside the same folder (cap 15 GB). No system-wide change, no sudo. Derived content-free table `conv_slim.parquet` (170 MB: ids, types, names, lengths, flags) in the same folder. Scripts: `design/package-v5/tools/d6_swechat/` (README there). Hugging Face skill: `~/.agents/skills/hf-cli`, symlink `~/.claude/skills/hf-cli`.

## 7. Next
Suitability assessment and recommendation: `D6-SWECHAT-SUITABILITY.md`. No experiment, no API request and no round-3 charter yet (AUTH-070).

## 8. Public tool catalogue added (AUTH-070 amendment 2)
`automatelab/mcp-servers-tool-catalog` (Hugging Face, CC-BY-4.0 for its additions; 3.2 MB: `data/servers.parquet`, `data/tools.parquet`) downloaded with `hf download` into `design/package-v5/inputs/pilot/local/mcp-public/` (Git-ignored through the `local/` line in `.git/info/exclude`; not tracked). Used only to measure how much observed MCP use can be tied to public definitions (name and alias matching, counts only). Further scripts `p11` to `p19` in `design/package-v5/tools/d6_swechat/`.
