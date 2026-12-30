# Paper library: what others showed, and what we may still claim
Kept by the lead (INT-T-217). One entry per point of the thesis text. `refs.bib` holds the citation of every arXiv paper named in our records (generated from arXiv's own data), `arxiv.json` their abstracts.

**How to use it in the text.** Say what the paper found in our own words and cite it; copy a sentence only in quotation marks. Every quotation below is checked word for word against the stored abstract (`ops/tests/number_cases.py`). Before a number from inside a paper is used, read that section again: *Read* says how far we got (A abstract, P in part, F in full).

## 1. The agent is not told that its tool list or its answer is incomplete
| Paper | What it says | Read | We use it for |
|---|---|---|---|
| 2612.26750, silent failures | see the quotation; 8 model settings, one search tool | P | support: a plausible incomplete answer is worse than an error |
| 2608.26130, agents do not paginate | see the quotation; logs of one provider; tests only the order inside the first chunk, no larger page, no notice | F | support: "there is a next page" is not enough by itself |
| 2503.14227, 2406.12307, missing tools | models often do not notice that no fitting tool is there | search result | background; both to be read before they are cited |
| 2610.41905, completeness of tool search | one missing tool makes a request with several tools fail; tested on AppWorld queries | A | support: why a short list hurts |
| Anthropic, batch tool (cookbook) | one tool that wraps several calls, for models that send them one at a time; no numbers | F | our helper for equal changes is not a new idea |
| Dynamo, pull request 19343 (November 2026, not merged) | gpt-oss-120b returns one call with `auto` in 20 of 20 requests and two with `required` in 20 of 20 | mostly | a way around one call per step |
| 2607.23722, E-Bench | a missing batch call makes agents repeat one change 38 times; sending 10 at a time costs 1.6 times as much as all at once (one task, two models) | F | support for problem 6 |
| Speakeasy, dynamic toolsets (vendor posts, November 2025) | models did not try to search because they could not see what was available; repaired by naming the categories in the description of the search tool; no number for this change | F | support for our cause; the repair is theirs |
| Composio, meta tools (documentation) | says when to search; runs up to 50 calls at once; returns the time with every search | F | the same helper tools elsewhere |
| Hermes, `tools/deferral.py` (software, MIT licence) | lists hidden tools by name with a sentence that they exist | F | the solution we adopt; not ours |

> "When the gold evidence was removed but the tool still returned normal-looking paragraphs (C1), they answered in 33.9% of episodes" [2612.26750]
> "we observed no agent-initiated requests for a second chunk" [2608.26130]

**Already known:** hiding tools and searching for them; listing names; silent failures. **Ours, as far as we found:** the cause counted per failed run on one benchmark for three models; that GLM's loops start where the wanted tool is not in the list; ranked pages that look sorted by date.

## 2. Loops
| Paper | What it says | Read | We use it for |
|---|---|---|---|
| 2608.23651, feedback that backfires | a recorded failure makes the same call more likely; very small models only (up to 1.7B) | A | support: why a loop keeps going after a refusal |
| 2610.19376, DeLoop | loops in Qwen, Llama and Gemini agents; cured by training | A | background; we do not train |
| 2206.02369, breaking the loop | repeated sentences reinforce themselves | A | background |

> "we find the gain is negative for every instruction-tuned model we tested" [2608.23651]
> "Loops appear natively in Qwen, Llama, and Gemini agents" [2610.19376]

**Ours:** one cause of the start (wanted tool not listed), tested by adding it: 11 of 14 stored steps left the loop, 0 of 14 without. **Not ours:** that loops exist, or that they reinforce themselves.

## 3. Wrong ids and error messages
| Paper | What it says | Read | We use it for |
|---|---|---|---|
| 2609.35381, MCP error messages | agents do what the message says; for a wrong id strong models recover 97 to 98% whatever it says | F | support, and the main counter-evidence to our repair for strong models |
| 2509.01560, In-N-Out | which call supplies which argument, as a graph | F | the idea behind naming the supplying tool; not ours |

> "the agents did what the step said" [2609.35381]

**Ours, small:** the effect of naming the supplying tool on three open models at stored steps. It agrees with the paper: the stronger the model, the less it helps.

## 4. Actions with effects nobody asked for (cart, downloads)
| Paper | What it says | Read | We use it for |
|---|---|---|---|
| 2611.02527, approval of destructive tools | an estimated 90% of destructive tools have no confirmation by the server; a flag the model can set itself is set by the model; no preview and no task success tested | F, appendices as a summary | definition of "cannot be undone" for repair 12; ours: showing the unseen items, measured at the next step |
| 2610.34167, side effects | 15.2% of runs do something not allowed; a preview costs 2 to 7 points of success | F | support, and the price of our idea |
| 2610.09142, AppWorld's tests | AppWorld's tests also miss some side effects | P | limit of our own numbers |
| 2610.36570, CASEL | checks chosen by consequence and by whether an action can be undone; in a simulation harmful effects fall from 14.75% to 7.02%, success from 48.79% to 47.01%; no real model, effect of the checks assumed | F | the principle behind repair 12 is known; ours: unseen items shown to the same model, measured on real models at the next step |
| 2609.11957, look before you leap | cheap fixed checks before an action | F | the family our idea belongs to |
| 2512.07850, SABER | failures go with extra or missing changing calls, hardly with reading calls (3 models, tau-bench). Before each change: a short reminder of the rules, and the **user** confirms. On its corrected benchmark +19.7, +3.1, +8.2 points (airline) and +10.8, +1.6, -1.3 (retail) for Qwen3-Thinking, GPT-5, Claude Sonnet 4; three runs each, no intervals, **no costs** | F | support for guarding only the changing calls. The confirming user knows the wish; our tasks have no user. Limits: `PROBLEMS.md`, Prior art, 10 |
| 2610.38620, JevAct; 2612.05236, risk-aware | checks before an action help some models and harm others | P | counter-evidence |

> "deviations in non-mutating actions have little to no effect" [2512.07850]
> "an agent can complete the requested work while also taking an unauthorized side-effecting action" [2610.34167]
> "All confirmed false positives were unrequested changes" [2610.09142]

**Already known:** side effects, previews, checks before acting. **Ours:** when the state is shown matters (at the action 10 of 16, earlier 3 of 16); one step, few kinds of tasks.

## 5. False "done"
| Paper | What it says | Read | We use it for |
|---|---|---|---|
| 2606.09863, false success | common, also on AppWorld; model judges detect it badly | A | support: our end checks failed too (WS12, WS16) |

> "75.8% among AppWorld self-assessing coding-agent trajectories with explicit status claims" [2606.09863]

**Not ours:** the finding itself. Ours is the cause behind it in our runs.

## 6. The bill, the cache, and fair comparison
| Paper | What it says | Read | We use it for |
|---|---|---|---|
| 2611.22238, context has a price | three token kinds apart; parallel experiments share the cache | A | support for our bill, **and a limit of our own same-day runs** |
| 2607.12161, token reduction is not cost reduction | fewer tokens, higher bill | A | support: we report bills, not tokens |
| 2610.15093, TurnCost | number of turns explains most of the cost | A | support: why Gather and Recall save |
| 2609.04748, same request, different answer | the server's cache changes answers | A | limit: one run per task is not exactly repeatable |
| 2610.02932, PACE | form of our bill | F | the formula; not ours |

> "We also find that concurrent experiments can share cached prefixes and distort cost comparisons." [2611.22238]
> "token count alone does not determine end-to-end inference cost" [2607.12161]
> "turn count explains 84% of the variance in log trajectory cost" [2610.15093]

**Already known:** the cache distorts comparisons. **Ours, as an example with numbers:** the same stored comparison gives 27% or 15% (DeepSeek), 10% or 29% (gpt-oss) saved, depending on how the cache is treated (all 141 tasks, `compare_check.py`).

## 7. Many calls in one step
| Paper | What it says | Read | We use it for |
|---|---|---|---|
| 2608.06370, bitter lesson of tool calling | calls from a program as good or better in 11 of 14 models | A | background for a helper for many equal changes |
| Model page of gpt-oss-120b, discussion 151 (web) | users: several calls stopped working after `<\|call\|>` became an end sign; undoing it brings them back, with runaway calls | search result | explains one call per step; users' reports, not the makers |

> "Programmatic tool calling matches or exceeds native JSON tool calling in 11 of 14 models on BFCL v4" [2608.06370]

**Ours:** no more than one call in 30 requests on 10 servers.

## 8. Counting over many items
| Paper | What it says | Read | We use it for |
|---|---|---|---|
| 2603.22608, many instances | slight loss at about 20 to 100 items, collapse beyond | A | agrees with us: right up to 40 rows; with 90 to 200 entries DeepSeek 20, gpt-oss 16, GLM 11 of 20 right |

> "slight performance degradation for small numbers of instances (approximately 20-100), followed by a performance collapse on larger instance counts" [2603.22608]

## 9. The benchmark
> "457 APIs and populated with realistic digital activities simulating the lives of ~100 fictitious users" [2407.18901]

## 10. Where our contributions stand (whole papers, 28 December 2026)
The comparison with 60 papers is in `POSITIONING-2026-12-28.md`; the readers' notes, with checked quotations, are in `../ws22/notes/`. Closest, by question:
| Question | Papers | Notes |
|---|---|---|
| choosing tools early against searching, on our benchmark | 2612.24421 ClosurePlan | R2 |
| early choice in front of code mode, rules fixed before | 2611.19123 | R3 |
| fixed subset against native tool search | 2612.08852 | R1 |
| list chosen once and kept fixed for the cache | 2609.22114, 2612.11850 | R3, R4 |
| cheaper and more solved on our benchmark, code-writing agents | 2612.28010 ODFuse | R6 |
| remembering tool sets of earlier requests | 2411.09613, 2607.15593 | R10, R9 |
| shared server cache between compared runs | 2611.22238, 2612.15434 | R4, R3 |
| run-to-run noise | 2610.04433 | R9 |
| picking tools on our benchmark: cheap classifier; again before every step | 2602.16429 TabAgent, 2602.22953 | R11 |
| picking plus search against search, 443 tools, one choice per task | 2612.12523 Tool-Prune | R1, R11 |
| price at which the cheaper method changes | 2608.14943 Skill Blocks | R11 |

### Finished work that others ship (added 30 December 2026; public pages read, not a full search)
| Work | What it is | What was measured by its makers | Our use |
|---|---|---|---|
| ODFuse, 2612.28010, public code, repository anonymous | an instruction text for code-only agents: do in one step all that needs no unseen result; 26,800 characters, against 12,500 for the code-only agent of AppWorld | AppWorld, both test sets, four other models; costs assume that repeated text is already on the server | a rival we have not run; its rule may become a part of the planned next version |
| mcp-compressor (Atlassian), Apache 2.0 | short tool list, full text on demand, for direct calls | token counts only | shows that the idea is in use; nothing taken |
| TSCG, 2605.04107, MIT | shortens tool descriptions by fixed rules | single calls, not whole tasks; worse for some models | nothing taken |
| Executor 1.6.13 (UsefulSoftwareCo) | released product: tools searched and called through programs | no cost or accuracy figures found in its pages | run unchanged on 168 tasks, `../ws28/RESULTS-TEST-2026-12-30.md` |

**Programs together with an early choice of tools is not new:** 2611.19123 tested a router in front of code mode (42 tools, not confirmed; `../ws22/notes/R3.md`); HyperAgent, 2608.02650, predicts tools from a prepared graph for a code-writing agent on AppWorld (GPT-4o 48.8 to 63.1% on the 168 tasks, no bill, no intervals; `../ws22/notes/R6.md`). No search was made for this combination in particular.

Entries above that say A (abstract) for a paper with notes in `ws22/notes/` are older than this reading.

## Rule before we call anything new
Search by the problem, open the three closest works, write what is already known next to what is ours (principle 11). "Not found" means not found in the places searched. Entries marked A or "search result" must be read in full before the thesis leans on them.

**Added 30 December** (TheMCPCompany read in full on 9 November, the other two in part; the three closest side by side: `CLOSEST-THREE-2026-12-30.md`): TheMCPCompany, 2510.19286: the right tools given by hand against searching for them, 175 tasks, six closed models: more solved on all, 2 to 35% cheaper (computed from its Table 2). The upper limit of an early choice; to be cited. PlanBench-XL 2606.22388 and ToolAtlas 2607.11126: neighbours, not rivals. Details: end of `POSITIONING-2026-12-28.md`.
