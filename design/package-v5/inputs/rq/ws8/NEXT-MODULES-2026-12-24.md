# Candidate modules after v1: response gate, skills, and how to measure each one (2026-12-24)

Status: analysis and proposal by the lead (INT-T-183). No model request was made and nothing is built. Measured parts: `offline/module-room.txt` (`tools/rq/ws8_module_room.py`). Papers were read on arXiv (HTML; parts of the long ones as extracted summaries); vendor pages are vendors' own claims.

## 1. How much could each idea remove? (ceilings on v0's bill, 92 tasks per model, behaviour held fixed; they overlap and must not be added)
| Module | DeepSeek | gpt-oss | GLM | Kind of estimate |
|---|---|---|---|---|
| Login token replaced by a short name | 13% | 9% | 17% | calculated from fitted token counts |
| Tool results in compact form, nothing lost | 4% | 3% | 3% | assumes removed characters are 0.45 as costly as average ones |
| Tool results cut to values the agent uses in a later call | 19% | 9% | 10% | upper limit: values used only for thinking or the answer count as removable |
| Consecutive turns with one and the same tool merged into one | 11% | 28% | 5% | upper limit; gpt-oss's thinking per turn is assumed |
| *All tool results, for scale* | 24% | 19% | 17% | estimated from the growth of the input |

Spread of the bill between tasks: the number of turns explains 71, 87 and 28% of it (DeepSeek, gpt-oss, GLM), the average size of one result 13, 0 and 1%, the total result text 81, 72 and 67%. So many medium results over many turns are the cost, not a few huge ones. A gate that only trims very large results would miss most of it.

## 2. What others do with tool results
| Who decides what is relevant | Examples | Evidence |
|---|---|---|
| Fixed rule, later (old results trimmed) | OpenClaw session pruning | our own test of clearing old results: bill x2.06 on short tasks |
| Fixed rule, at once (very large results go to a file) | LangChain Deep Agents, above about 20,000 tokens; Cursor | our results are far smaller than that |
| A small extra model, before the main model reads | SWE-Pruner 2601.16746 (cost -27% and -36%, caching not mentioned) | |
| Compression between agent and model | three tools compared in 2607.12161 | real cached billing in Claude Code: -2.7%, +6.8%, +48.4%; cutting text can cause extra turns |
| The agent says what it needs, before it reads | SparseRead 2608.22237 (tokens -61% median, quality kept in 29 of 30 settings, no cached bill) | closest to a dynamic gate |
| The agent writes a small program; only its output returns | OpenClaw code mode, Cloudflare Code Mode, Anthropic code execution, HyperTool 2606.13663 | large vendor claims; HyperTool needed a trained model; OpenClaw enables it only for models known to handle it |

TurnCost (2610.15093) agrees with our data: turns explain 84% of the variance in log cost, result size 4%.

## 3. What others do with successful tasks
- **Hermes** saves a text skill after complex tasks. Its documentation states no check of success before saving and no cost figure. We tested a similar idea: remembered tools and steps as text, 0.844 [0.732, 0.977] on DeepSeek, not shown on gpt-oss (0.992) and GLM (0.944), and harmful when the wrong one is recalled.
- **Programs instead of text** report larger savings on true repeats: SkillCraft 2603.00718 (tokens up to -80%), SpeedRunner 2608.11338, PACE 2610.02932 (compiles after 3 traces when the expected use pays it back; 11 of 20 attempts passed the check).
- **Already done on our benchmark:** 2611.36322 compiles repeated AppWorld tasks into workflows with DeepSeek V4.1 Flash, 98 times cheaper per run, 30 of 30 solved, three task families, tasks matched to programs by hand. It does not measure recognising the task and describes no fallback when the program fails. So "turn a repeated task into a program" is not a new claim for this thesis; when to trust one is less explored there.
- **A blocker for any skill:** in real use nobody grades the task. Storing only successes needs a success signal; the benchmark's grader must not be used for it.

## 4. Proposal: one dynamic module instead of several fixed rules
**Gather**: one extra tool, declared from the start in every task so the cached prefix never changes. The agent says *which tool, for which items or pages, and which fields it wants back*. The harness runs the calls, fills in the login by name, stops when pages are empty, and returns only those fields, with a note of what was left out and how to get it.
- It meets four measured problems at once: token copies, result text, one call per turn, and page loops. The agent decides per call what is relevant; no size threshold is tuned.
- Known relatives: code mode, HyperTool, field masks in MCP servers. No paper with this exact form was found in the searches made; no novelty is claimed.
- **Main risks:** the agent may not use it (HyperTool needed training); it may ask for too few fields and call again; it adds a definition to every task. It starts with calls that only read; no batches of actions that change data.

| Module | Decides | Dynamic? | Fails safely by |
|---|---|---|---|
| A. Login names | harness, always | no choice needed | an unknown name returns an error |
| B. Gather | the agent, per call | yes | normal calls stay available |
| C. Runaway stop | harness, from what the last request brought | yes: reacts to no new information, not to a count alone | one message and a lower output limit |
| D. Programs for repeats (later) | expected repeats against the cost of building | yes | falling back to v1 |

## 5. How to see the effect of each module
1. **Replay first, no run:** A and the compact form can be priced on recorded runs; a module with little room is dropped here.
2. **Switches and counters:** every module can be turned off, and logs each time it acts and what it changed.
3. **Ladder and leave-one-out:** v1, v1+A, v1+A+B, v1+A+B+C, and the full set without each one. The difference between the two shows whether modules help or disturb each other.
4. **Small use test before any bill test:** does the agent use Gather at all, on about 10 tasks per model? If not, stop.
5. **Two measures side by side:** total bill (what is paid) and typical task, plus solved tasks and turns. Repeat runs of one version give the noise. About 125 to 170 paired tasks are needed for a 10% effect on the typical task.
6. The default agent gets A and B too, so that their gain is not credited to the tool policy.
