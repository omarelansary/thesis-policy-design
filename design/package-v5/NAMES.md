# Names: ours and the reader's
**Use this page whenever something goes to other people.** Left: the word we use among ourselves and in files. Middle: the only word that may stand in slides, chapters and the paper. Codes from the left and the right column never appear there. Kept by the lead; last change 1 January 2027.

## 1. The agents we compare
| We say | Readers see | What it is, in one sentence | Who made it | In files |
|---|---|---|---|---|
| normal search, default agent | **search on demand** | sees 17 core tools and looks up every other tool when it needs one | AppWorld's agent with our search tool | `a1`, A1 |
| strong search | **stronger search** | the same agent, but its search also compares meaning, not only words, and returns ten tools | ours, from a public embedding model | `a1_strong` |
| v0, version 0 | **first version** | a small request before the task predicts the tools; search stays as a backup | ours | `pol_nocon`, C1 "exposure alone" |
| v5, version 5, "policy" in tables | **our policy** | the first version, plus reuse of the tools of a similar earlier task, ways to do repeated work in one step, and guards against mistakes | ours | `m5_rabk` |
| **v5 + programs**, "version 1" in the output of the analysis programs | **our policy with programs** (best candidate until 31 December) | our policy, and the agent may write a short program when a job needs many calls | ours | `m6_tool` |
| v5 without early choice, "repairs alone" | **our policy without early choice** | to see what choosing early adds | ours | `m5_noexp` |
| v6, version 6 | **our latest policy** (version 6, "lean start") | our policy with programs, but tools are first shown as one short line each. **The main policy of the thesis since 1 January 2027, chosen by the human** (138 practice tasks, then the 168 used test tasks); the variant with the step rule. The one without it stopped | ours, with borrowed parts | `m7_step` (with step rule), `m7_lean` |
| ODFuse | **ODFuse** | a published prompt for an agent that works by code and does as much as possible in one step | its authors (arXiv 2612.28010) | `ca_odf` |
| code-only | **code-only agent** | does everything by writing code and reads tool descriptions only when it needs them | the makers of AppWorld | `ca` |
| "version 2" of 28 December | **code-only agent with early choice** | the code-only agent, told beforehand which tools it will probably need | theirs, with our early choice | `ca_early` |
| Executor | **Executor** | a released product: one tool that runs programs, with its own search | Useful Software, open source | `a1_execsearch` |
| ODFuse | **ODFuse** | a published instruction text for code-only agents: do in one step all that needs no unseen result. **Run by us on 138 practice and 168 test tasks** | the authors of paper 2612.28010, public code in an anonymous repository | `ca_odf` |
| all tools | **all tools at once** | sees all 469 tool descriptions from the start | AppWorld | `k0`, K0 |

**Careful:** "version 1" and "version 2" mean two different things in our files. In `POLICY-VERSIONS` they are early versions of the policy; in the files of 28 December and later (`ws24`, `ws25`, `ws27`, `ws28`) they are v5 + programs and code-only with early choice. The analysis programs print these two names; read them with this table beside you. Versions 1 to 4 of the policy were steps between the first version and our policy; **version 3 (`m3_rabk`) is "the version just before it"**, and it also ran in the first test. Readers need only "earlier versions".

## 2. The tests
| We say | Readers see | What it is | In files |
|---|---|---|---|
| practice, train and dev | **practice tasks** | tasks used to find and repair problems; a direction, no proof | WS8 to WS20, WS24, `ws28/main` |
| final test | **first test: 276 untouched tasks** | our policy (without programs) against search on demand, rules fixed before | WS21, held-out parts 2 and 3 |
| second test, "the 168" | **second test: 168 other untouched tasks** | six agents side by side; stronger search and Executor were added on the next two days | WS25, WS27, WS28, `test_normal` |
| held-out of December | **417 unseen tasks** | the first version against search on demand; 276 of them became the first test | `HELDOUT-RESULTS` |

## 3. Measures and words
| We say | Readers see | Meaning |
|---|---|---|
| bill, "server-free" | **bill** | text sent for the first time counts 1, text repeated within the same task 0.08, written text 4; nothing is carried over between tasks |
| thousand units | **thousand price units** | the size of a bill by the rule above; not dollars |
| bill per solved task | the same | all bills divided by the number of solved tasks |
| [a, b] | **95% interval** | the range the data allow, from drawing whole kinds of task again |
| "shown", "clear" | **clear** | the whole interval is on one side of zero |
| "not shown" | **no clear difference** | the interval includes zero; never "equal" |
| kind, scenario | **kind of task** | tasks that differ only in details such as names and amounts |
| first / later tasks | the same | the first task of a kind; the later ones may reuse its tools |
| Recall, Predict | **reuse, predict** | the two ways our policy chooses tools before the start |

## 4. Record codes: never in anything for readers
| Code | Means | Where |
|---|---|---|
| WS21, WS25, ... | work step; a folder with protocol, runs and results | `inputs/rq/ws21/` ... |
| WD-264 | decision of the work log | `ops/DESIGN-DECISIONS.md` |
| AUTH-123 | what the human allowed | `ops/AUTHORIZATIONS.md` |
| INT-T-262 | what the human said, word for word | `requirements/intake/` |
| F1 to F4 | the four research questions: 1 what a tool description costs, 2 where changes may go, 3 choosing tools before the start, 4 remembering | `ops/RESEARCH-MAP.md` |
| C1 to C5 | the candidate contributions behind them | the same |
