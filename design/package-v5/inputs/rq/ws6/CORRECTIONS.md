# WS6 corrections to the shared data (lead, 2026-12-19)

1. **`place_order` in taskpasses.jsonl** (and the frozen E7 flag) counts only direct calls by name. It misses calls routed through `tools__call`.
   - Use attempts by any route instead: rows in `<folder>/events.jsonl` with type=="call" and "place_order" in `name` or `inner`.
   - The lead verified the counts below; the flag value is in brackets.

   | Model | a1 | pol | pol_nocon | pol_noexp | pol_forcectl |
   |---|---|---|---|---|---|
   | DeepSeek | 115/416 [0] | 117/412 [92] | 124/415 [96] | 20/60 [0] | |
   | gpt-oss | 119/417 [20] | 128/417 [128] | | | 20/60 [20] |
   | GLM | 49/417 [0] | 131/417 [113] | | | 20/60 [20] |

   - On DeepSeek and gpt-oss the arm asymmetry is a measurement artefact.
   - On GLM it is real.

2. **A1's definition in BRIEF.md is wrong.** A1 does not declare all tools of the task's apps.
   - It declares a fixed set of 17 tools on every request: logins, supervisor tools, `tools__search` and `tools__call`. It reaches every other tool by search on demand, as in ws4/PROTOCOL-DRAFT.md, arm table.
   - The exposure arms declare 22 to 32 tools: A1's base set plus the predicted seeds.
   - Verified from `calls.jsonl` `n_tools` (A1: 17 in every ok request on all three models).
