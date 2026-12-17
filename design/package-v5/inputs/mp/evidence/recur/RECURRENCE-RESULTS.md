# Offline recurrence check, VehicleMemBench and MCP-Persona (2026-12-16)
Authorised by the human in chat ("for both do"). No model requests. Public gold files downloaded into `mp/recur/vmb/` and `mp/recur/mp/` (raw.githubusercontent.com, main branch, 2026-12-16); scripts `mp/recur/code/vmb_recur.py`, `mp_recur.py`. Gold answers were read, so these two datasets are no longer clean confirmatory sets for us. Labels: [N] computed here; [I] interpretation.

## Question
For a task, what share of the tools it needs appeared in the same user's other tasks? Compared with the same number of random tasks from other users, and with a popularity list built from the other users.

## VehicleMemBench [N] (50 scenarios x 10 queries; tools = function names in the gold `new_answer` calls; 76 distinct tools, 16 modules, 1.13 tools per query)
| Reference set for a query | Share of its tools covered |
|---|---|
| The other 9 queries of the same scenario (tool level) | 0.286 |
| 9 random queries from other scenarios | 0.225 |
| Popularity list from other scenarios, same size as the sibling set | 0.335 |
| Same scenario at module level (16 modules) | 0.577 |
| Random other-scenario queries at module level | 0.586 |
| Popularity list at module level | 0.698 |
- Only 29% of queries share even one tool with a sibling query [N].
- Using only the earlier 1, 3, 5, 9 queries in file order (file order may not be chronological): own 0.145 / 0.136 / 0.156 / 0.260 against random 0.030 / 0.079 / 0.114 / 0.181 [N].
- Reading [I]: a small gain over random at tool level (+0.06), none at module level, and the popularity list beats the user's own siblings. Same pattern as AppWorld, where own history does not beat a popularity list.

## MCP-Persona [N] (173 tasks; tools = `chains`)
- 139 distinct tools in the chains: this equals the README's "139 unique tools". The paper's 140 / 24-server figures are therefore most likely the list shown to the model. [I]
- No user history exists. The `sampled_contexts` ids are records in the simulated app (contacts, calendars), 136 distinct, 61 of them in two or more tasks (max 8). Whether they stand for the "user" is not stated. [U]
- Tool overlap (Jaccard) between task pairs sharing a record: 0.057 (300 pairs); not sharing: 0.023 (14,578 pairs). Pairs sharing a server: 0.042; not sharing: 0.000.
- 9 random other tasks cover 0.336 of a task's tools; a top-20 popularity list covers 0.244 (not size-matched to the VehicleMemBench rows).
- Reading [I]: recurrence is driven by the app/server, not by the person. No returning-user design exists.

## Caveats
- Gold calls list only state-changing calls. Read or lookup calls an agent would also use are not included, so real recurrence may differ. VehicleMemBench's agent also calls the module-lookup meta-tool, which matters for its cost.
- VehicleMemBench queries are built to test preference conflicts and may be deliberately diverse. File order may not be chronological.
- Popularity lists were built leaving the query's scenario out; sets are size-matched only for VehicleMemBench.
- Descriptive only; no tests of significance; effects not converted into bills.
