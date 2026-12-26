# How the agent finds tools outside its list: revision after the short test
Lead, 2026-12-26 (INT-T-221, AUTH-101). Stored runs and a literature search; no request to a model, nothing built. Scripts: `tools/rq/ws18_reach.py`, `ws18_when.py`.

## 1. Correction of my verdict on the names [F]
`RESULTS-2026-12-26.md` said "no clear change". That count mixed tools the agent could not see with tools it saw and did not use. Separated, gpt-oss, runs of 60 that never use a needed tool:
| Where the tool was | Version 3 | Version 4 |
|---|---|---|
| nowhere in view | 26 | 7 (all the clock of the phone app, whose names were not shown) |
| only its name in view | - | 14 |
| in the start list | 19 | 14 |

Needed tools missing from the start list that were still used: 20 of 75 in version 3, 23 of 47 in version 4 (22 of 39 whose name was in view). **The names do what they are for. They did not raise the solved tasks of this group (3 against 5 of 15).** DeepSeek and GLM: nearly nothing to repair.

## 2. Why does the agent not search? [F for the text, I for the cause]
- It can: `tools__search` is in every request, and so is the execute tool, `tools__call`.
- The description is two sentences: "Search the catalogue of further tools by keywords. Returns the full definitions of the best matches; call them through tools__call." **Nothing says that the list is only a selection, which apps the catalogue covers, or when to search.**
- gpt-oss then concludes that a function does not exist (WS16, section 7). When a message happened to say "tools__search finds more", 17 of 31 runs that had not searched did so within three steps; without it 1.2% of comparable windows.
- With the names in view gpt-oss searches even less (5 against 28 runs), so an app missing from the names stays unseen (the clock).

## 3. Showing the names only when needed: simulated on 279 stored runs of version 3 [F, derived]
| When | gpt-oss: missing tools shown, of 133 | GLM, of 17 | Cost (names only), DeepSeek / GLM / gpt-oss |
|---|---|---|---|
| at the start | 99 | 16 | 1.2 / 2.0 / 2.6% |
| at the login of an app | 101 | 16 | 1.3 / 1.9 / 2.3% |
| after the first refused call | 52 | 5 | 0.5 / 0.3 / 1.1% |
| after the first search | 12 | 8 | 0.6 / 0.4 / 0.2% |

**The idea fails where it is needed:** the agent that lacks a tool usually sends no signal. It neither searches nor gets an error; it works around the gap. Login costs the same as the start and only exists in tool sets with logins.

## 4. Names with or without arguments? [F, derived]
| 60 tasks | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| with arguments (as in version 4) | 3.5% | 5.4% | 4.1% |
| names only | 1.5% | 2.4% | 1.8% |
| different unlisted tools used per run | 3.0 | 0.7 | 0.7 |

Names only needs a look-up before a tool can be run (about 3,300, 2,800 and 1,300 of the bill per step). For DeepSeek the arguments therefore probably pay for themselves; for the others it is about even. Shortening the list is not a clear saving. The larger part of DeepSeek's extra bill was the fresh prediction, not the names.

## 5. Proposal [I; not tested, waits for the human]
Give the search tool a proper description, with published wording, and see first whether that alone is enough:
1. the list is a selection; before deciding that something is not possible, search (Hermes, pull request 36218: "Before concluding a capability is unavailable, always call tool_search");
2. the apps one can search in (Anthropic: "You can search for tools to interact with Slack, GitHub, and Jira"), taken from the registry, not written by hand. This would cover the clock.

About 60 tokens, far below 1% of the bill (corrected in `DESCRIPTIONS-DRAFT-2026-12-26.md`: the draft with the clock 0.4 to 0.6%; the instructions already list the apps, so point 2 is dropped). If it is as good as the names, it replaces them. Test: stored steps of gpt-oss at which it gave up, three ways (as it is, description, names), all three models; single steps, no whole tasks.
**It cannot help** where the tool is in view and not used (14 of the 26 runs in version 4 have such a tool), and it may cost DeepSeek and GLM needless searches.

## 6. The core tools (INT-T-222) [F; `tools/rq/ws18_core.py`, 180 runs of version 3]
18 tools stand in every request: 15 of AppWorld (9 logins, 6 of the supervisor) and 3 of ours. AppWorld's texts belong to the benchmark and are the same for the default agent; they are not changed.
| Ours | Calls | Refused | Description |
|---|---|---|---|
| `tools__search` | 288 | 0 | **gap:** no word that the list is a selection, which apps, when to search |
| `tools__call` | 722 | 149, nearly all by the app for wrong content (made-up card ids and card data) | short but complete; **small gap:** it does not say that a found tool must be run through it: 80 direct calls by name were refused (DeepSeek 39, gpt-oss 41). Version 4 simply runs them |
| `tools__gather` | 314 | 8, all a page size above 20 | complete, with examples |

One trap in AppWorld's own tools: `supervisor__show_payment_cards` and `supervisor__show_addresses` return cards and addresses **without the ids** that an order needs, and nothing says that the ids are in the app. gpt-oss then guesses ids (0, 1). The repair is the help after a refused id (repair 9), not a changed benchmark text.

## Prior art
- **Hermes** documentation and pull request 36218, read; https://hermesagent.com/docs/user-guide/features/tool-search , https://github.com/NousResearch/hermes-agent/pull/36218 . Same failure, same repair; pull request open, no measurement. Its listing: name and first sentence, no arguments, names only when over budget, one line per server when still too big. A comment reports 0 of 14 against 13 of 14 first-step uses of a history tool when it was hidden against visible; whole tasks 13 against 14 of 14.
- **Anthropic** https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool , read: name the tool categories in the system prompt; keep 3 to 5 tools loaded.
- **OpenAI** https://developers.openai.com/api/docs/guides/tools-tool-search , read: the model always sees name and description of each group.
- **MCP** https://modelcontextprotocol.io/docs/develop/clients/client-best-practices , read: a fixed `call_tool` keeps the tool list and the cache unchanged. This is our `tools__call`.
- **ToolDerive 2612.22756**, partly read, results as summary: a controller, not the model, decides when to search, at a missing input; 53 of 75 tasks against 13; no costs reported. **PlanBench-XL** (EMNLP 2026): abstract only.
- **Not found:** a measured effect of such a description on whether a model searches, per model and with the bill. The mechanism is known; that number could be ours.
