# D6 (per-user memory over time): what the register already holds and what a web search adds (2026-11-26; AUTH-064, INT-T-093)

**Status:** a search by one agent (23 of 25 allowed web requests, nothing downloaded, no key, generic queries only; its report is model output), **checked by the lead**: (a) every repository quotation below was compared with `design/package-v5/17-benchmark-register.md` and is correct; (b) the two top web candidates' dataset cards were re-read by the lead (3 further web requests; copies not stored): see the column "checked by the lead". Everything else is the agent's reading of abstracts and search snippets: treated as **unverified**. Labels: **[F]** verified, **[A]** the agent's report, not re-checked, **[I]** inference, **[U]** unknown.
Context: D6 needs REAL multi-session histories per user (identity persists, time order, tool calls). AppWorld cannot serve (`D6-APPWORLD-CHECK-2026-11-24.md`: the same user's other tasks predict a task's tools no better than random tasks, one fixed date).

## What the repository already found [F, register lines quoted by the lead]
| Benchmark | Several sessions per same user | Time order | Tool calls | How the project judged it |
|---|---|---|---|---|
| ATRBench | 20 synthetic personas, 568 learning and 284 test sessions (L135) | order only, no time (L135) | 74 tools, custom YAML | chosen as the native check for P1: in 3 of 20 personas, 31 of 39 test sessions need a tool the same persona's learning sessions used (L216, L241) |
| VitaBench 2.0 | 56 users, 771 subtasks (L137) | sequences over days to months | about 12 per domain | no gold tool calls in the data: recurrence cannot be measured (L241) |
| Momento | 161 tasks, 1 to 5 role-played past sessions each (L136) | stored with timestamps; only the last task runs | 26 tools | precedent only |
| MPT, ETAPP, DolphinBench | persona histories | partial | 13, 35, unstated | rejected: no environment or small catalogue, licence (L138 to L140, L218) |
| AppWorld | about 116 users in one world | none (one fixed date) | 457 definitions | base for P3; no per-user signal (our check) |
**The register's own conclusion (L214, L293):** no benchmark found has more than about 100 tools together with later sessions that need tools used earlier; construction is unavoidable.

## New candidates from the web [A unless marked]
| Candidate | Same user, several sessions, time order | Tools | Size | Licence | Access | Fit for D6 |
|---|---|---|---|---|---|---|
| **SWE-chat** (HF `SALT-NLP/SWE-chat`) | `sessions.user_id` ("commit author resolved via GitHub API") **[F, lead]**; timestamps on sessions and entries **[F]**; whether the same user recurs and how often: **[U]** (the card does not say) | real coding-agent tools (Read, Write, Edit, Bash, Grep, Glob, WebFetch ...) **[F]**; a small generic set | 17,968 sessions, 707 repositories **[F]** | ODC-BY **[F]** | gated: the user must accept the terms on Hugging Face **[F]** | medium: real users and order, but the tool set is small and generic |
| **AgentLogs** (HF `risenlab/agentlogs`) | a nested `user` record; session `created_at`, `updated_at`, `completed_at` **[F]**; sessions per user and entry timestamps **[U]** | coding-agent tools; counts per the paper only **[A]** | 636k sessions, 857k users, 75.6M log rows, 2025-05-11 to 2026-09-29 **[F]** | CC BY 4.0 **[F]** | open on the card (no gate visible) **[F]** | medium to low: the largest, but a small generic tool set and public-repository data collected without opt-in **[A]** |
| ACT-2.5B | no user identity stated | tool definitions per session | 183 public of 26,999 | ODC-BY | preview only | low |
| RealClawBench, WildToolBench, VehicleMemBench, UserToolBench, MemoryArena, DyadMem | none has real users with time order and a large tool catalogue (UserToolBench: 10 personas from sanitized real traces, 170 tools, licence unstated: the only one worth reading in full) | | | | | low |
| LongMemEval, LoCoMo, MemoryAgentBench, PersonaMem | persona chat memory with dates, **no tools** | none | | MIT or unstated | open | low (method precedents only) |
| tau2-bench, BFCL, ToolSandbox | single episode | 12 to 34 tools | | | | low |

## What this means [I]
- **Nothing found has real users, a time order, a large tool catalogue and a clear licence together.** This agrees with the register (L214). **D6 cannot be run on a ready-made source without a compromise.**
- **The decision is the human's:** (a) **ATRBench** is the only source with a persistent persona, ordered sessions and tool calls, and a measured recurrence (31 of 39); it is synthetic and has no real time. Whether it is allowed depends on what "no manufactured tasks" means: tasks written by us (then allowed) or any synthetic data (then not). (b) **SWE-chat or AgentLogs** give real users and order, but the tools are a small fixed harness, so "which tool does this user need" is almost constant and D6 would have to be reframed (predict which calls, not which of hundreds of tools). (c) Do nothing: report D6 as not answerable with the available data, which is itself a finding (AppWorld has no per-user signal, no ready-made benchmark combines the needed properties).
- **A cheap next step, only on the human's word:** for SWE-chat or AgentLogs, count sessions per `user_id` and the spread of tool names (a read of the card's tables or a small sample; SWE-chat is gated, so the human must accept the terms on Hugging Face). That would show in an afternoon whether any real per-user signal exists.
- **Limits:** the agent read many 2026 papers from abstracts or snippets only ("not stated" means not stated on the page read); datasets change (a revision must be pinned before any use); ethics and licence of coding-agent logs collected from public repositories are a check for the human.
