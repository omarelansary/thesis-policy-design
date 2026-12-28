# What is new in our work? Search and positioning
Lead, 2026-12-28 (AUTH-113). **Plan written before the search.** Results are added below it.

## What we test against the literature
Each statement is written so that a single paper can refute it.
| | Statement | Refuted by |
|---|---|---|
| A | A policy fixed before the test, acting mostly at the start of a task, lowers the bill **and** solves more tasks than search on demand, on multi-step tasks checked by a program, on untouched tasks, with intervals, on several open-weight models | a paper with the same comparison and the same kind of evidence |
| B | Declaring the predicted tools at the start does not by itself lower the bill once the server's cache is taken out; its use depends on how well the model copes with searching | a paper that already separates these two |
| C | A server's cache, shared between compared runs, can make a policy look cheaper than it is; the comparison must be billed from token counts | a paper that shows and corrects this for agent comparisons |
| D | The parts: tools remembered from an earlier task of the same kind; several reads in one step; one call for many equal changes; a stop that refuses useless searches; hints in the search tool | papers that have each part, or the same combination |
| E | The failure analysis: which failures of tool-using agents cost the most, and which repairs help which model | a paper with the same analysis by cost and model |
| F | Negative results: a user's own history, a router, self-checks and a fresh prediction add nothing we could show | papers that show the opposite, or the same |

## How
1. **Find.** arXiv queries per family, web search for vendor posts and conference papers, and the reference lists of the closest papers. Titles and abstracts are screened once.
2. **Read whole.** The closest papers are downloaded and read from start to end, appendices included. Per paper: setting, comparison, cost measure, cache handling, evidence, what it does not do, exact quotations.
3. **Check.** Every quotation is compared with the downloaded text by a program. A paper not read whole is marked so and carries no claim of ours.
4. **Attack.** For each statement: the strongest paper against it, then a verdict: known, partly known, or not found (with the places searched).
5. **Combine** with the consultant's papers.
