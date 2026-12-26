# Our three helper tools in other systems, and what may be missing
Lead, 2026-12-26 (INT-T-223, AUTH-101). Literature search and stored runs; nothing built, no request to a model. Script: `tools/rq/ws18_missingcore.py`.

## 1. The same tools under other names [F]
| Ours | Speakeasy | Toolcog | Composio | Hermes | MCP guide |
|---|---|---|---|---|---|
| `tools__search` | search_tools | find_api | SEARCH_TOOLS | tool_search | search_tools |
| (definition: part of our search) | describe_tools | learn_api | GET_TOOL_SCHEMAS | tool_describe | get_tool_details |
| `tools__call` | execute_tool | call_api | MULTI_EXECUTE_TOOL, up to 50 calls | tool_call, up to 10 calls | call_tool |
| `tools__gather` | not found | not found | only through code (workbench) | not found | only through code |

- **Search and call are standard; not ours.** The nearest idea to Gather is programmatic tool calling: the model writes a program that loops and filters (Anthropic; 2608.06370). **Not found in these places:** one fixed tool without code that reads all pages or many items and returns only chosen fields. This is "not found", not "new"; the idea of filtering before the model is known.

## 2. What the others say in the description of the search tool [F]
- **Speakeasy** had our problem: models "sometimes wouldn't even attempt to search for tools because they had no visibility into what was available". Its next version put "an overview of available tool categories in the description". No numbers for this change alone.
- **Composio:** when to search is written out: "first, at the start of any task that touches an external app or service", and again at a new use case; if "an expected tool is missing", search again another way. Tool names: "never invent".
- **Hermes** (open pull request): "Before concluding a capability is unavailable, always call" the search.
- **Anthropic:** name the categories in the system prompt; keep the 3 to 5 most used tools loaded.
- **How much may be expected:** general rewriting by guidelines changed little (2602.20426, GPT-4.1 only: 48.0 to 49.4% of requests; parts of the appendix as summary). A missing fact is another matter than better style, but no source measures it.

## 3. Is a core tool missing?
| Candidate | Others have it | Our evidence | Verdict [I] |
|---|---|---|---|
| **The clock** (date and time) | Composio returns the current time with every search | most needed tool in practice (35 of 138 tasks, 12 kinds) and the one gpt-oss misses most: practice 9 of 33 missing tools, part 1 15 of 100. In 5 of the 24 failed runs without it, it was the only one missing | **yes, most likely:** about 50 tokens; gain at most about 5 of 279 gpt-oss runs |
| One call for many equal changes | Composio 50, Hermes 10 | 16 failed gpt-oss runs at the step limit, about 8 without another cause (repair 13) | second candidate; repeats a mistake many times |
| Definition of a tool on request | all five | our search already returns it | no |
| Planning tool | coding agents (2609.20804) | SWE-Bench: the weakest model gains 11.6 points and pays more, the three larger ones lose 0.4 to 2.6; coding only | no evidence for us |
| Reading stored results again | Composio, coding agents | models hardly use it (2609.20804: 36 of 64 settings never) | no |

**General rule, not a rule for the clock:** the tools needed most often across kinds of tasks in the history stay loaded always. On practice this picks the clock first, and part 1, which was not used for the choice, confirms it. The second would be `phone__search_contacts` (27 tasks, 10 kinds; missed 7 and 5 times; about 200 tokens).

## Prior art
Read: Speakeasy, both posts (https://www.speakeasy.com/blog/how-we-reduced-token-usage-by-100x-dynamic-toolsets-v2, https://www.speakeasy.com/blog/100x-token-reduction-dynamic-toolsets; vendor, one model, sample size not given); Toolcog changelog (https://toolcog.com/changelog/2025-09-meta-tools); Composio meta tools (https://docs.composio.dev/toolkits/meta-tools/search_tools and neighbours); 2609.20804 without appendices; 2602.20426 without appendices; 2609.01736 (no search, batch or field tool in it). Partly: Anthropic, programmatic tool calling (https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling). Search result only: MCP-Zero 2506.01056. The rest: `REACH-REVISION-2026-12-26.md`.
