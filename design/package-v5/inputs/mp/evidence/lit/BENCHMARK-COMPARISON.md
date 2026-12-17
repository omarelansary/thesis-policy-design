# Benchmark comparison for the memory phase: VehicleMemBench vs MCP-Persona (vs AppWorld), 2026-12-16

Evidence auditor's note. Sources: AUDIT-1 (re-fetched arXiv pages, claims 14 and 15), BENCH-CHECK (28 further fetches of the GitHub repos, raw code files, the Hugging Face dataset page and arXiv HTML; collected by a fact-checker agent through a summarising fetch tool, so quotes are as returned and are not independently re-fetched), L3. Labels: [F] stated by a fetched page or code file; [I] interpretation; [U] unknown / not found on the pages fetched. Nothing here is adopted by the repo.
URLs: VMB = https://github.com/isyuhaochen/VehicleMemBench (paper https://arxiv.org/html/2603.23840; data https://huggingface.co/datasets/callalilya/VehicleMemBench). MP = https://github.com/wwh0411/MCP-Persona (paper https://arxiv.org/html/2606.02470).

## 1. What we need from a second environment (from M1-M5, the probe and the human's scope)
(a) a returning user whose earlier TOOL USE recurs; (b) a catalogue large enough that offering tools matters; (c) deterministic, automatic scoring; (d) token logging with cached tokens; (e) runnable on an OpenAI-compatible endpoint we can use; (f) an evaluation population not already contaminated; (g) usable licence.

## 2. Side by side
| Criterion | AppWorld (current) | VehicleMemBench | MCP-Persona |
|---|---|---|---|
| (a) returning user with tool-use recurrence | No: same user's other tasks predict needs at 0.25 vs 0.27 random; only template siblings recur (0.97) [F, workspace] | Partly. 50 scenarios; 10 queries share one long history of a 3-person group [F]. The history is group-chat dialogue of preferences with "no formal tool-call markup": earlier tool calls are NOT given as history [F, raw history file]. Whether the 10 queries of one scenario reuse the same tools is not stated [U] but can be read offline from the public gold calls | No. Single-shot instructions; no multi-session, memory or recurrence statement found [F]. A few user ids recur across tasks in the part of the data read, total unverified [U] |
| (b) catalogue size | 469 APIs (15 core + 458 others) | 111 tools in 23 device modules, hidden behind a `list_module_tools` meta-tool that the agent calls to see a module's tools [F, paper App. E.5 and code] | About 140 tools shown to the model at once (paper App. A.2); README says 139 tools / 18 servers; the paper also says 24 servers (12 personalized) and elsewhere 12; not reconciled [F]. Paper's own ablation: "Selected Tools" (ground-truth servers only) beats "All Tools" [F] |
| (c) scoring | Deterministic, automatic | Deterministic, automatic: final simulator state vs reference state, no LLM judge; temperature 0 [F] | GPT-4o judge scores each checkpoint 0/0.5/1; non-deterministic, costs money; executor checks state changes partly [F] |
| (d) token logging | We log prompt, completion, cached (own harness) | Per-task prompt and completion tokens logged; cached tokens not found; memory-building calls not tracked [F] | Not logged in the eval scripts; the paper states $0.09 per task for GPT-5 [F] |
| (e) runnable on our endpoints | Yes (own harness) | Yes: env vars LLM_API_BASE, LLM_API_KEY, LLM_MODEL; OpenAI-compatible client; one script `scripts/model_test.sh` [F] | Not as fetched: no agent runner in the repo; eval scripts need a hard-coded external config and module path not in the repo; rollouts would have to be built [F] |
| (f) contamination | train/dev used heavily; test_normal used once; test_challenge in use by phase B | High: single split, gold calls (`new_answer`) and `gold_memory` public in the repo and on HF [F] | High: ground-truth checkpoints and tool chains public in the task file [F] |
| (g) licence | AppWorld's own | Code: README says Apache-2.0 but there is no LICENSE file and GitHub's licence field is null; data: HF has no dataset card and no licence [F] | Code: README badge says MIT but no LICENSE file in the tree, GitHub licence null; data licence not stated [F] |
| Maintenance | active (ours) | 6 commits, last push 2026-03-26, 13 stars, 0 issues [F] | 21 commits, last push 2026-06-02, 11 stars, 2 open issues [F] |
| Size | 147 train+dev tasks (49 scenarios); 417 test_challenge | 500 queries, 50 scenarios [F] | 173 tasks [F] |

## 3. What each one could and could not answer
**VehicleMemBench** [I]
- Fit with the memory question M-A (seeds from earlier tool use): weak as released, because the history carries stated preferences, not tool use. A tool-use store would have to be built from the agent's own earlier runs on the same scenario's queries (open loop, as in M3).
- It is, however, the only candidate with a real "same users, repeated queries" structure and deterministic scoring that runs on our endpoints. Whether its queries recur in the tools they need is checkable offline and for free from the public gold calls (not done; see section 5).
- Strong fit for the memory-versus-cost question of the supervisors (M-B): its modes (no history, gold memory, LLM summary, key-value memory tools, and eight external memory systems) are exactly "how much does carrying or offloading history cost versus accuracy"; the paper reports memory tokens and call counts (about 1,000-1,500 API calls for a no-memory run, over 5,000 with memory systems) [F]. Cached-token accounting would have to be added; that is a harness change in a copy, not in frozen files.
- Its tool discovery already works through a meta-tool the agent drives, which resembles A1's on-demand search; there is no "all 111 tools in the array" arm unless we add one [I].
- Limits: 111 tools (about a quarter of AppWorld's catalogue), so the definition-cost lever is smaller; contamination (public gold); no dev/test split; unclear licence.

**MCP-Persona** [I]
- Fit with M-A: none (no returning-user structure). Fit with the tool-offering question: its own ablation already shows that narrowing the visible tools helps, which is the A1/H direction, but it is measured with a GPT-4o judge and cost per task only.
- Blocking issues: no runner in the repo, hard-coded paths, an LLM judge, a tool count the paper itself states inconsistently. It would take a build before any measurement.

## 4. Verdict [I]
Neither is a drop-in replacement for AppWorld for the memory question. AppWorld stays the primary environment because it has our harness, deterministic scoring, token and cache logging, and the largest catalogue. MCP-Persona adds nothing for memory and costs a build. VehicleMemBench is the only one worth a second look, as a candidate second environment for (i) a real repeated-user structure and (ii) the memory-versus-cost question, but not for seeds-from-tool-use as released.

## 5. Cheap, no-model next step if the human wants to look further
Read the 50 public `qa_N.json` files offline (public data; no model request) and compute, per scenario, how much of a query's required tool calls (`new_answer`) also appears in the other nine queries of the same scenario, compared with queries from other scenarios. That gives a real within-user tool-recurrence number to set beside AppWorld's 0.25 vs 0.27 and SWE-chat's 0.43, at no cost. Caveats: it uses gold answers for development analysis only (the data is already public, so this adds no new contamination, but it removes the benchmark as a clean confirmatory population for us); the benchmark's queries may be deliberately diverse. Not done yet; it needs the human's go-ahead because it downloads a public dataset into the scratchpad.

## 6. Decisions for the human
1. Is a second environment in scope? (The human said new benchmarks "should be considered"; the human is also wary of opening multiple variables.) Auditor's recommendation: not in the main plan; only the free offline recurrence check of section 5.
2. If a second environment is wanted later, only VehicleMemBench is runnable without a build; its licence status (Apache-2.0 claim without a LICENSE file; no data licence) should be clarified with the authors or checked before any publication of derived numbers.
3. M-B (offloading and memory systems versus cost) could use VehicleMemBench's modes; whether M-B stays in scope is a separate decision.
