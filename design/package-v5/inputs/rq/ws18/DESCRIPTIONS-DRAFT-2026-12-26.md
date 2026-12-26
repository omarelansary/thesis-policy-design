# Own descriptions for search and call, and what they should bring
Lead, 2026-12-26 (INT-T-224, AUTH-101). **Draft; nothing built, no model asked.** The prediction is written before any test. Script: `tools/rq/ws18_predictdesc.py`.

## 1. The texts
**`tools__search`** (now 33 tokens, draft about 97)
```
Find tools that are not in your list. Your list is only a selection: the apps you have access to have many more tools.
Search before you decide that something is not possible, before you work around a missing tool, and again when the task needs something new.
Describe one thing you need in a few keywords. The best matches come back with their full definitions; run them with tools__call.
```
**`tools__call`** (now 28 tokens, draft about 72)
```
Run one tool by its exact name. Use it for every tool that is not in your own list, such as those found with tools__search. Never invent a tool name: if you do not have it, search first.
  name       exact tool name, as returned by tools__search
  arguments  one object with the arguments from that tool's definition
```
**Left out after a check of AppWorld's instructions:** a line per app (about 200 tokens) and "never guess ids". The instructions already list all apps with the same descriptions, and already say "Never invent or guess values". gpt-oss had both and still did not search and still guessed. So the category overview of Speakeasy is not what is missing here; the missing fact is that the list is a selection. The instructions even suggest the opposite: "You will be given a task instruction and a list of functions". In a system whose instructions do not name the apps, the overview belongs in the description.

**Clock:** `phone__get_current_date_and_time` with its own text, always loaded (rule: the tools needed most often stay loaded). AppWorld's instructions name this function and demand its use, but it was missing from the list of 31 gpt-oss runs (never used in 24 of them); the description of the phone app does not mention date and time.

| Sentence | Where it comes from |
|---|---|
| the list is only a selection | our cause (WS16 section 7); no source uses this wording |
| search before deciding that something is not possible | Hermes, pull request 36218 |
| before working around a missing tool | our runs; Hermes documentation names the same behaviour |
| again when the task needs something new | Composio |
| one thing per search | Composio |
| never invent a tool name | Composio |

No sentence names a model, a task or an app.

**Needs a stop beside it:** the text pushes towards more searching; the rule for that is in `SEARCH-STOP-2026-12-26.md` section 4.

## 2. Basis of the prediction [F]
Version 3's stored runs, tasks whose needed tools are known, start list incomplete:
| | Runs | Missing tools reached | Runs that reached all |
|---|---|---|---|
| gpt-oss searched at least once | 45 | 69 of 106 | 27 |
| gpt-oss never searched | 58 | 1 of 97 | 1 |
| GLM never searched | 5 | 0 of 7 | 0 |
| DeepSeek never searched | 2 | 0 of 2 | 0 |

- A hint that search finds more made 17 of 31 runs search (WS16).
- In 24 of gpt-oss's 75 runs with an unreached tool another stored run of the same task reached everything; these were solved in 58%. For the other 51 nothing is known, they are probably harder.
- Against high hopes: with the names in view (version 4) more tools were reached, but not more tasks of that group solved (3 against 5 of 15).

## 3. Prediction, against version 3, 279 tasks [derived]
| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| incomplete lists where the agent searches | stays (31 of 33) | 28 to about 31 of 33 | from 45 to 62 to 83 of 103 |
| solved | no change | 0 to +1 point | **0 to +5 points, best guess +2** |
| bill: longer text and clock | +0.4% | +0.6% | +0.6% |
| bill in all, with more searches and fewer refused direct calls | 0 to +3% | +1 to +4% | +1 to +4% |

**Correction:** I had written "about 60 tokens, far below 1%". The draft with the clock costs 0.4 to 0.6%. The names list cost 3.5 to 5.4%.

**What would speak against it:** gpt-oss searches in fewer than 30% of the stored steps where it gave up; or DeepSeek or GLM search at steps where they had the right tool.

## Prior art
`CORE-TOOLS-LITERATURE-2026-12-26.md`, `REACH-REVISION-2026-12-26.md`.
