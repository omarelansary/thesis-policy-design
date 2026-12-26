# The corrected stop, and many equal changes in few steps
Lead, 2026-12-26 (INT-T-227, AUTH-103). Code, stored runs and literature; no request to a model. Scripts: `tools/rq/policy_modules_next.py`, `ws19_replaystop.py`, `ws19_equal.py`.

## 1. The refusing stop is corrected [F]
A reading call is no longer refused when a changing call stands before it in the same step. The rest is as before: a second login is still refused, and if the change failed, the next step refuses again.
- Code tests ok, those of versions 2 to 4 as well; the fault is shown in the frozen code and absent in the new one.
- Replayed on the 1,209 stored runs of versions 3 and 4: 428 refusals before, 420 after. **The 8 that went are exactly the 8 wrong ones; no new refusal.** Version 3's 389 refusals stay as they are.
- It lies in a file of its own for a next version. Versions 3 and 4 are not touched.

## 2. How much is there to gain? [F, savings derived]
Runs of version 3 (279 per model) with 5 or more successful calls of one changing tool:
| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| runs | 98 | 100 | 95 |
| changes in them | 1,798 | 2,062 | 1,543 |
| steps that one call per group would save, at most | 77 | 44 | **1,433** |
| failed at the step limit | 2 | 1 | **13** |

- DeepSeek and GLM already send many calls in one step. The gap is gpt-oss's: about half of the 2,703 steps of these runs.
- On gpt-oss this is up to 23% of the bill for text sent again and output (new text not counted). An upper bound: all items must be known before the first change.
- In 268 of 344 groups only one argument differs between the calls. So the form "same arguments, list of what differs" fits, as in Gather.

## 3. Two ways, not one
| | A: ask the server for calls (`tool_choice: "required"`) | B: a helper tool for equal changes |
|---|---|---|
| What it does | the server lets the model return a list of calls instead of stopping after the first | one call names the tool, the fixed arguments and the list of items |
| Evidence | gpt-oss-120b on another vLLM system: 1 call in 20 of 20 requests with `auto`, 2 in 20 of 20 with `required` (Dynamo pull request 19343, closed, not merged) | common in products (Composio 50, Hermes 10, several MCP servers 50 to 100); **no study with numbers found** |
| New text for the model | none | about 150 tokens in every request |
| Helps with | every step with several independent calls | equal changes only |
| Risk | ignored or answered in plain text by some server versions (vLLM issues 44216, 33966); effect on the reasoning unknown; a model that must answer in words cannot, so it fits agents that end with a call, as here | one mistake repeated many times |

**Correction to problem 6:** I wrote that gpt-oss sends one call per step "on every server". All those requests used `auto`. With `required` it was never tried by us.

**Order [I]:** test A first; it is small and removes the cause itself. Build B only if A fails or harms.

## 4. If B is needed: its rules, with sources
1. Shape as Gather: tool, fixed arguments, `for_each`. Not free programs: those lost 20 to 27 points on three older models through broken scripts (2608.06370).
2. The first item runs alone; if it is refused, nothing else runs, since the same mistake would repeat [ours].
3. Later failures do not stop the rest. The answer gives the count and every failed item with its reason (per-item results as in the MCP servers for Miro, Onplana and Capsule).
4. At most 50 items (Composio and three MCP servers).
5. Not for actions that cannot be undone (repair 12's list).

## 5. Predictions, before any test
| | Prediction |
|---|---|
| A, gpt-oss, stored steps where several equal changes were due | if the server honours it, 2 or more calls in at least 7 of 10; whether it honours it is open, about even |
| A, DeepSeek and GLM | no fewer calls than with `auto` |
| Solved tasks, gpt-oss, 279 tasks, A or B | 0 to +13 runs, best guess +5 (about +2 points); 8 of the 13 runs had no other cause when last counted (WS17) |
| Bill, gpt-oss | 5 to 15% lower |
| DeepSeek, GLM | no change |

**Against it:** the model sends several calls that depend on each other, or fewer right calls than one at a time.

## Prior art
Read: Anthropic's batch tool (https://platform.claude.com/cookbook/tool-use-parallel-tools; the same idea for a model that sends too few parallel calls; results joined without labels, errors not treated, no numbers); Composio multi-execute (https://docs.composio.dev/toolkits/meta-tools/multi_execute_tool); Hermes pull request 36218; Dynamo pull request 19343 (https://github.com/ai-dynamo/dynamo/pull/19343, two thirds in full); vLLM's page on tool calling (https://docs.vllm.ai/en/latest/features/tool_calling.html: `required` gives "one or more tool calls", nothing about gpt-oss); 2608.02645 (partial success, one small model); 2607.23722 (a missing batch call: 38 favourites one by one, 139.5K tokens when sent at once against 225.5K in portions of 10, two models, one task); 2601.22037 (AppWorld, bundles logins only). Mostly read, rest as a summary: 2608.06370 (programs as good or better on 11 of 14 models; no real changes, no open models), 2609.11999 (programs save tokens, calls inside them fail more often: 65 against 93% succeed).
Search results only: the MCP servers named above, vLLM issues 44216 and 33966. **Not found:** a study of a batch tool for changes, or of `required` on whole agent tasks.
