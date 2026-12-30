# The three closest studies, side by side (for the literature review)
30 December 2026, INT-T-267, AUTH-127. Material for the review chapter, not a draft of it. Notes: `../ws22/notes/R3.md`, `R6.md` (first two, read whole); `../../react-resend/fulltext-pass3/reports/C_tool_exposure_appworld.md`, section 6 (third, read in the full-text round of 9 November; the results table was compared with version 2 of the paper today). BibTeX: `refs.bib`.

| | Beyond Plain MCP, Rai, 2611.19123 | HyperAgent, Zhai et al., 2608.02650 | TheMCPCompany, Esfandiarpoor et al., 2510.19286 | This thesis (v5 + programs) |
|---|---|---|---|---|
| Question | does a small model that picks tools help an agent that writes scripts? | does a graph of tool inputs and outputs help planning? | how well do agents work with very many tools? | does choosing or reusing tools before the task lower the bill without losing solved tasks? |
| Tools chosen by prediction before the task | yes, small model | yes, graph; adjusted during the task | **no, given by hand** | yes, or reused from a similar task |
| Compared with an agent that searches | yes, one that writes scripts | **no** | yes | yes: normal search, stronger search, Executor; and code-only |
| Direct calls and programs, the agent's choice | no; programs, direct calls as fallback | no; programs only | no; direct calls | yes |
| Cost | tokens | tokens | dollars; repeated text not mentioned | bill with repeated text apart; also at 91 real offers |
| Benchmark, tools | own invented world, 42 (up to 2,000 in ten tasks) | AppWorld, 168 and 417 tasks | 175 tasks from TheAgentCompany, 18,000 | AppWorld, 276 and 168 tasks, 469 |
| Models | three open | GPT-4o, GPT-4-Turbo, Llama 3 | six closed | three open |
| Rules fixed before, untouched tasks, intervals | yes, yes, yes | not stated, test set, no | no, not applicable, no | yes, yes, yes |
| Finding | early choice in front of scripts: **not confirmed**; scripts against direct calls: large token savings | solved 48.8 to 63.1% (GPT-4o), 140 to 46 thousand tokens | right tools at the start: solved +2 to +16 points, bill 2 to 35% lower than search | bill 43, 61, 40% lower than search; solved +5 (unclear), +91, +28 |

## What each one means for us
1. **Beyond Plain MCP** is the nearest in design and in care. Its central result was not confirmed, and ours agrees: against a code-only agent the bill is close. It limits any claim that early choice helps agents that write code.
2. **HyperAgent** shows on our benchmark that early choice and programs work together. So the combination is not ours. It has no bill, no intervals, and no comparison with search.
3. **TheMCPCompany** shows how much a perfect choice could bring against search. It is the upper limit; we test a real, predicted choice. Its gain is largest for the smallest model (+16 points), like our gain for models that search badly.

## The gap that remains
A complete policy (choose or reuse before the task, direct calls and programs, search as backup, guards), fixed before the test, compared with search and strong rivals by a bill that counts repeated text apart and by solved tasks, with hundreds of tools and several open models. **Not found** in 67 papers read and the searches up to 30 December; that is not proof that it does not exist.

**Do not write:** "nobody compared giving tools at the start with searching, in cost and success". TheMCPCompany did, with tools chosen by hand.
