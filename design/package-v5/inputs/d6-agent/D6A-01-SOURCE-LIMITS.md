# D6A-01: limits of the candidate sources tested so far (Phase C/D, 2026-11-29)

Code: `design/package-v5/tools/d6a_source_limits.py` (self-test passes; one run per data set, no reruns). Data: public Hugging Face files, ungated, downloaded 2026-11-29 into the git-ignored `inputs/pilot/local/d6a/`. No model request. Labels as in `README.md`. Estimation only. **All sources here are synthetic or simulated.**

## Table
| Source | Released how | Users, tasks | Catalogue per decision | Gold tools per task | Tool calls in the user's history? | Verdict for D6 |
|---|---|---|---|---|---|---|
| **ATRBench** (held already; review `D6-MEMORY-REVIEW`) | open | 20 personas, 852 sessions, 74 tools in 6 domains of 9 to 17 | 74 (domain filter 9 to 17) | 1 scored label | yes (learning sessions) | **only source with persona, order, catalogue, gold; synthetic; recurrence partly built in** |
| **UserToolBench** (XuexiongYin/UserToolBench; CC-BY-NC-4.0; paper 2608.10042 "EMNLP 2026 under review" per its card) | ungated | 10 personas x 30 scenario rows = 300 rows [F] | **3 to 10 tools per row (median 5)**; 170 distinct names over all rows [F] | non-chat tool names per row: median 4, max 8, 7 rows with none [F] | answer_list holds reference calls per turn | **Not a fit.** Each row brings its own small toolset: choosing among 5 tools is not an offering decision. |
| **Momento** (adrilmanurung/momento; CC-BY-4.0; 2606.00832) | ungated; images.zip not downloaded | 161 tasks, 89 users, **median 1 task per user (max 4)** [F]; 472 past sessions, median 3 per task [F] | 26 tools [P]; 21 appear as gold [F] | 1 to 13, mean 4.6 [F] | **No: past sessions hold only user/assistant text and a summary; `extracted_facts` holds facts such as restaurant names (456 of 472 sessions non-empty) but no tool calls, and messages carry only user and assistant roles [F, audit]** | **Not a fit for a tool record**; usable only as a small text-to-tools test (task-conditioned) |
| Fable-5 Claude Code traces (AlinCiocan; CC-BY-4.0) | ungated | 18 sessions, 9,497 events (card) | generic coding tools | not gold-labelled | yes | too small, one source of users unknown; **not used** |
| MCP Tool Traces v2 (stindardlogic; Apache-2.0) | ungated | 2,000 traces, 8 servers, **synthetic by its tag, no users** | 8 servers | per trace | n/a | not a user history; **not used** |
| **SWE-chat** (SALT-NLP; odc-by) | **gated: auto (terms acceptance)** | real developers, large | generic | none | yes | **needs the human to accept terms: ASKS A-1**; not opened |
| agentic-vibecoding-traces (saidutta69) | **gated: manual** | claims years of sessions | generic | none | yes | gated: **not used** |
| MCP-Atlas (ScaleAI) | HF API redirected (not checked) | 1,000 tasks, 36 servers, 220 tools [snippet] | 220 | tool sequence per task | no users | curated tasks, no users: not a history source |
| HumanMCP 2602.23367 | not checked | queries from personas over 2,800 tools [snippet] | 2,800 | per query | no sessions [snippet] | candidate for **tool-retrieval-size** only; to read in Phase C |

## Tests of limits (what I computed) [F]
Recurrence = share of a task's gold tools that were gold tools in the same user's **earlier** tasks, against an **equal number of earlier tasks of other users** (mean of 20 draws; placebo), against chance.
| Source | tasks scored | own history | placebo (others) | chance (offer as many tools as the own history holds, random in the task's catalogue) |
|---|---|---|---|---|
| UserToolBench | 283 | 0.176 | **0.381** | 0.99 (meaningless: rows have 3 to 10 tools and the own history holds ~46 names) |
| Momento | 72 (users with 2 or more tasks) | 0.529 | 0.557 | 0.28 |
- **UserToolBench: the own history is worse than the placebo (0.18 against 0.38).** [I] [S] A row's tools seem set by its scenario rather than by the persona (all 300 row ids are unique across personas, so "shared scenarios" is a guess; the size of the history does not explain it: the placebo history is smaller, 42 against 46 names, yet covers twice as much; row order is not chronological but sorting by date gives the same, 0.180 against 0.384); [U] why other personas' tasks cover more is not explained; **there is no personal tool habit to remember here**, only scenario structure. Combined with 3 to 10 tools per row, it cannot test offering.
- **Momento: own 0.53, placebo 0.56 (no personal edge, on 72 scored tasks of 161); only 72 tasks have an earlier task of the same user; no intervals; 18 of 37 multi-task users have tied dates, so "earlier" is undefined for about half of them (tied and untied users give the same result, 0.555 vs 0.537 and 0.493 vs 0.485).** The recurrence measure is the union of all earlier gold tools (mean 46 names for UserToolBench, 5.9 for Momento), **not a top-m offer, so it is not comparable with the ATRBench and AppWorld numbers.** [I] It is a restaurant domain with 21 gold tools, so a tool set is determined by the kind of request (order, reserve, membership); this is the same finding as AppWorld (the task template predicts tools, the user does not).

## What this says [I]
1. **Across ATRBench (partly), AppWorld (D6 check) and Momento, the same pattern appears: the kind of task predicts the tools; the user's earlier tool list adds little beyond it, unless the generator built personal rules in (ATRBench test sessions).** Three synthetic sources agree (Momento on 72 tasks without intervals), which is not three independent facts: all are LLM-generated from templates.
2. **No open source I can read has real users, ordered sessions, tool calls in the history and a large catalogue.** SWE-chat is the only real-user candidate and needs the human's acceptance of its terms (ASKS A-1); its tool set is small (generic coding tools), so even with it, the seed question is weak (see `D6-BENCHMARK-SEARCH-2`).
3. **Consequence for the plan:** the testable thing is **the task-conditioned store** (key = task kind or text, value = tools used), with the user as an optional second key; per-user lists are expected to fail. This is the lead's guess in the charter; it is now supported by three sources and not yet tested for write/update rules, cost or h\*.

## Limits
Momento's catalogue (26) is from its paper; 21 is the gold union only. UserToolBench's tool names may repeat across scenarios with different schemas (not checked). Task order inside Momento is by `current_date`, which may not be the generation order. Recurrence is on tool **names**, not arguments. Momento users with one task are not scored. Not audited.
