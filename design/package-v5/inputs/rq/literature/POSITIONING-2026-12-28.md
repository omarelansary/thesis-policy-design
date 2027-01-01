# What is new in our work? Search and positioning
> **The order and wording of our contributions are now in `design/package-v5/24-contributions-and-paper-directions.md`** (1 January 2027, version 6 as main policy). What others did, below, stays valid.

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

---
# Results (28 December 2026; the consultant's papers were added the same day, see below)

**What was read.** 63 arXiv queries, 1,063 papers found, titles screened, abstracts of the closest read. 60 papers given to ten readers (`../ws22/notes/R1.md` to `R10.md`) to read whole. Reported exceptions: in 2609.20804, 2609.30725 and 2607.15593 long appendix or figure pages were skimmed; the notes R1 (seven papers) do not say how far they were read. About 1,000 quotations were compared with the papers' texts by program; those it flagged from papers were checked one by one and are exact. Web pages (`R8.md`) were quoted by the reader and not compared again. The lead read the passages marked † in the papers directly. "Not found" means not found in these places.

## The answer
**The idea is known; the measured answer is not.** Choosing tools before the task, keeping the list fixed, remembering tool sets and grouping calls all exist. We found no paper that tests, on untouched multi-step tasks and several open models, whether choosing the tools first beats searching for them, in cost **and** in solved tasks.

## Our contributions, in the order chosen by the human (28 December, INT-T-241): the full policy is the headline
| | What we can say | Closest work | What is left for us | Strength |
|---|---|---|---|---|
| 1 | **A complete policy, fixed before the test, is cheaper and solves more than search on demand on all three open models.** 276 tasks: bill −29%, −44%, −37%; solved 246, 247, 177 against 231, 113, 90 | ODFuse 2612.28010 †: a fixed prompt for code-writing agents, on the full test set ours is taken from: cost −17% and −16%, solved +6 and +24 points on two open models. Specialize by Subtraction 2612.08852: a fixed subset 10% cheaper than tool search, 16 coding tasks, not more solved | the comparison with search on demand, rules fixed before, all three models | good as evidence; not a new kind of result |
| 2 | **Choosing the tools first is not a general saving: by itself it lowers the bill clearly on one model of three. What it mainly does is let models that search badly solve more.** 417 tasks: bill −1% [−6, +4], −15% [−23, −5], +1% [−7, +11]; solved +7 [−9, 23], +180 [152, 208], +31 [5, 57] (DeepSeek, GLM, gpt-oss) | ClosurePlan 2612.24421 †: on 57 development tasks of our benchmark an early tool set lifts a weak model from 2.4% to 25.5% and makes no clear difference for a strong one (36.8 and 40.4%); no bill. Router study 2611.19123: early choice helps weaker models, not confirmed after correction; synthetic tasks, no cache price | the same question with bill and solved tasks together, on 417 tasks and a real search baseline | good; the pattern "helps weak models" is known, our bill result is not. Our analysis was made after the final results were seen, so it is exploratory |
| 3 | **Where the saving comes from: fewer steps, not fewer tool descriptions.** Our policy declares more tools than the search agent (27, 26 and 25 on average against 17; all 276 tasks) and still costs less; steps per task fall from 25 to 18, 34 to 12, 30 to 16 | TurnCost 2610.15093 (turns drive cost, coding); 2607.12161 (fewer tokens is not lower cost) | shown for tool access, by taking the policy apart | medium; the single repair that saves most is not known on untouched tasks |
| 4 | **Which repair helps which model, and what did not help** (personal history, router, self-checks, fresh prediction beside remembered tools) | 2612.06911, 2609.20804, 2609.30725, 2612.25069: effects of changes around the model depend on the model | the same for tool search, with costs; the negative results | medium, supporting |
| 5 | **A shared server cache can fake a saving:** the early list looked 5% and 10% cheaper; counted without the server's help it was 1% cheaper and 1% dearer | 2611.22238 already shows this: +8% measured, +36% corrected; 2612.15434 lists six pitfalls of measuring cost | one more measured case, for tool lists | small: a method note, not a contribution |

## After adding the consultant's papers (28 December, notes in `../ws22/notes/R11.md`)
**The main claim stands.** None of the consultant's papers compares choosing tools early with search on demand over whole multi-step tasks with bill and solved tasks. Seven of the 14 were already read; six were new; the last is the benchmark itself.
| Paper | Why it is close | Why it does not replace our result |
|---|---|---|
| TabAgent 2602.16429 | same benchmark; a cheap classifier picks the tools | replaces the picking step only; cost per decision, not per task; live on 24 tasks; no search on demand |
| General Agent Evaluation 2602.22953 | same benchmark; solved tasks per benchmark, dollars only as an average over all its benchmarks; two open models | picks again before every step; compared with all tools, not with search |
| Tool-Prune 2612.12523 | picking plus search costs half of search alone on 443 tools ($0.042 to $0.022) | tasks of one tool choice; closed model; no interval for cost |
| CAM-DF 2607.27083 | a list fixed before the task | decides how many of 7 tools to show; no bill; no search |
| Skill Blocks 2608.14943 | turning points in the price of repeated text | instruction texts, not tools; so our price sweep is not new |

## What we must not claim
| Idea | Already in |
|---|---|
| choosing tools before the task | our benchmark's own predictor; GeckOpt 2404.15804 (2024); PTR 2411.09613 (2025); RAG-MCP 2505.03275 |
| a list chosen once and kept fixed for the cache, with a way to fetch the rest | gateway study 2609.22114 †; once per session: 2612.11850 † |
| remembering the tool set of similar earlier requests | PTR 2411.09613; MCP Gateway 2607.15593 † (stores pairs of intent and tool set). Neither tests whether an agent then solves more or costs less |
| several calls in one step; one call for many changes | 2612.28010, 2607.23722, 2612.15536; code-writing agents do it without help |
| hints in the search tool; a limit on searching | 2611.19123; 2612.24421 (hints in the prompt) |
| billing cached tokens apart | many; nearly our formula in 2612.13801 |
| finding the price of repeated text at which the cheaper method changes | 2608.14943 |

## What a reviewer will attack
1. **Code-writing agents.** They group calls by themselves. In our own earlier runs on 57 development tasks the code-writing agent cost about half of search on demand on GLM (0.52 [0.36, 0.75]) and was not clearly different on MiniMax and DeepSeek. On 168 test tasks with DeepSeek (November, two rounds) it solved 153 and 157 against 143 and 145, bill 1.12 [0.78, 1.56] of search. It was never compared with the final policy. This is the largest gap; the text must say that the claim holds for agents that work through tool calls, not for agents that write code.
2. **One benchmark, one run per task.** The DeepSeek gain in solved tasks (+15 [+3, +28]) is near the noise other studies report (2610.04433); GLM and gpt-oss are far above it.
3. **Which part works.** Untouched tasks show the whole policy only.
4. **The search agent is weak on GLM** (many runs end at the step limit). The saving stays without the stuck tasks (`../ws21/RESULTS-2026-12-28.md`), and this must be shown.

5. **Very different scores on the same benchmark.** 2602.22953 reports 3 to 13% solved for two open models; our search agent solves 33 to 84%. Other model versions, tools shown and tasks; the cause was not tested. The text must say this before a reviewer asks.
6. **"Is your search agent like the real ones?"** Same kind as the vendors' tool search (core tools always there, few results per search, results inside the conversation), but not their product and not compared with it.

## The main claim (order chosen by the human; wording proposed)
"Real tool catalogues can grow to thousands of tools. We present a tool-access policy that gives an agent the tools it will probably need before it starts, keeps search as a backup, and removes repeated steps. On 276 untouched tasks of a benchmark with about 470 tools, it cut the average bill by 29 to 44% and solved more tasks than search on demand, on all three open models tested."

**The second claim explains it:** "Choosing the right tools early is not enough by itself. It helps models that search badly to solve more tasks, but most of the saving comes when the policy also removes repeated steps." The evidence for "most" comes from practice tasks; the text must say so.

**"Thousands"** describes real catalogues, with a source (for example 2607.15593: up to 3,616 tools; 2610.23707: about 8,200). It is never the size we tested.

## How this answers the research question
The question asks for the best way to reduce the number of tools while keeping accuracy high. Our answer: among the ways we tested, keep a small core, add the few tools the task is likely to need before it starts, and leave the rest behind search. The number of declared tools is then small against the full catalogue (about 25 of 470). Among lists this small, the bill follows the number of steps more than the number of tools [I]; whether declaring the whole catalogue costs more depends on the price of repeated text (on 168 test tasks with DeepSeek search cost 0.86 [0.66, 1.08] of it).

## Still open
- Of the consultant's papers, all six new ones were then read whole (`../ws22/notes/R12.md` to `R14.md`; what was skimmed is stated there); nothing in them changes the verdict.
- Not readable from here: "Route, Don't Overload" (NeurIPS 2026 workshop; open models, tool spaces, caching; abstract only), which may touch contribution 2; one article on code mode against tool calling.
- Named by readers, not read: 2604.22750, 2510.25726, 2605.00136, 2608.08654.

## Check of 30 December: do two papers already do our work? (INT-T-266, AUTH-126)
**Searched:** five web searches (early choice with programs; programs with tool search; reuse of tool sets; mixed direct calls and code; AppWorld with early choice, search and code). The two known papers were opened again. Three more were downloaded and read **in the relevant passages only, not whole**: 2510.19286, 2606.22388, 2607.11126.
| Paper | What it did | Same as ours? |
|---|---|---|
| 2611.19123 | four set-ups, three open models, sealed test: a small model chooses the tools before an agent that writes scripts, against the same agent that searches; 42 tools of its own, plus up to 1,958 distractors in ten tasks | **The nearest in design.** Its central question, early choice before code against code with search, was not confirmed. No prices for cached text, no public benchmark, no reuse, no free choice between direct calls and programs. **Its result agrees with ours:** against code-only, our bill shows no clear difference on two of three models |
| HyperAgent 2608.02650 | AppWorld, tools chosen through a graph of inputs and outputs, agent writes Python; GPT-4o 48.8 to 63.1%, GPT-4-Turbo 26.8 to 45.3%, Llama-3-70B 20.8 to 30.1% of 168 tasks | No: tokens but no bill, no intervals, no comparison with search on demand. Our slide had called its models closed; Llama 3 is open (corrected) |
| TheMCPCompany 2510.19286 | the right tools **given by hand** against a tool finder, 175 tasks, 18,000 tools, six closed models, dollars per task: more solved on all six, bill 2 to 35% lower | No: the tools are not predicted; it is the upper limit of an early choice. **It must be cited.** So "nobody compared tools given at the start with search, in cost and solved tasks" is wrong; "nobody we found did it with predicted tools and a complete policy" stands |
| PlanBench-XL 2606.22388, ToolAtlas 2607.11126 | a benchmark for searching among unreliable tools; a memory of tool use kept by the server | No |

**Answer.** The ingredients, and also early choice together with programs, are known. Not found: the complete policy (reuse or predict, direct calls and programs, search as backup, guards), fixed before the test, compared with search on demand and strong rivals by bill and solved tasks on a public benchmark with hundreds of tools and several open models. If such a paper appears, the word "new" goes; the comparison and the explanation stay.

**Correction, same day:** TheMCPCompany was not new to our notes. It was read in full on 9 November (`../../react-resend/fulltext-pass3/reports/C_tool_exposure_appworld.md`, section 6), with the same 2 to 35%; it had been left out of this comparison. The three papers side by side: `CLOSEST-THREE-2026-12-30.md`.

## Check of 31 December
Version 6 and its rivals: `CHECK-2026-12-31.md`. One close new paper on our benchmark, 2612.08291; the verdict above stands.
