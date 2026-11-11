# How memory-informed tool access can be evaluated properly (lead, 2026-11-11; INT-T-062; offline, counts only)
Scope: the human's instruction that memory-informed tool access stays in scope (the supervisor: "memory should help tool calls", REQ-O21-01) and that P1's inconclusive result cannot establish that the intended mechanism is ineffective. This note says what P1 did and did not test, how much memory-informed offering could matter at all, what natural data exist, and what a valid evaluation needs.

## 1. What P1 tested, and what it did not
- **Tested:** `pop6`, a role memory: the six non-core APIs most often needed by *other* users' sessions, built from gold, benchmark-wide, including later sessions (it "looks ahead"). 33 sessions of 16 users, one model, appended-to-array discovery. Result: about one search saved per session, no bill effect that can be relied on (`RESULTS-P1.md`).
- **Not tested:** (a) **historical per-user memory** (the user's own earlier sessions only); (b) memory built from **what the agent actually did** (P1's memory came from gold); (c) seeds placed as text after a fixed prefix (P1 declared them in the tools array); (d) any recurrence regime other than AppWorld's accidental cross-scenario one. P1's null therefore does not bear on the intended mechanism (the supervisor's "memory of questions and answers of tool calls", REQ-O21-03).

## 2. How much could it matter at all? An upper bound from real traces [O]
P1's no-memory runs (GLM-5.3, GMICloud; 79 completed sessions, 939 requests, $5.317 billed). Requests whose only tool calls are searches: **215 = 22.9% of requests = $0.793 = 14.9% of the bill** (median session 11.1%, 90th percentile 28.9%); 27 more requests mix a search with other calls ($0.111). **Perfect memory-informed offering (the right tools declared before they are needed, at no seed cost and with unchanged behaviour) could therefore remove at most about 15% of the bill in this regime.** Realistic memory removes a fraction of that, minus the cost of carrying seeds.

## 3. What natural recurrence exists in AppWorld (train and dev, 147 tasks, 49 scenarios; the order of a user's sessions is by task id)
| History used | Returning sessions | Recall of needed non-core APIs | Precision of the seed set | Reading |
|---|---|---|---|---|
| The same user's **earlier scenarios** (cross-scenario) | 64 (34 users) | **0.20** (49 of 242 needed APIs); 36 of 64 sessions have no overlap | 0.14 | Natural per-user recurrence is thin; and 132 of 147 tasks share one timestamp, so "earlier" is only a declared order, not time |
| The same user's **earlier sibling tasks in the same scenario** | 98 (49 scenarios, 37 users) | **0.96** (362 of 374); recall 1.0 in 87 of 98 | 0.94 | Near-total recurrence by AppWorld's template design (siblings are variants of one story); no time gap between them |
The two regimes are the two ends of the recurrence axis; **the middle is absent in the data**. Nothing here is constructed; the sibling structure is AppWorld's own.

## 4. What this implies [I]
- **Cross-scenario regime:** the most memory can capture is about 0.20 x 15% = 3% of a session's bill before seed costs. That is below what any AppWorld study of 34 users can detect (the bill-ratio intervals of the precision simulation are +-13% to 25%), so a live experiment there would be uninformative whatever the mechanism. This is a reason from the data, not an assumption that the mechanism fails.
- **Sibling regime:** the ceiling is almost reachable (recall 0.96), so the upper bound of about 15% (and 11% for the median session) could appear. Detecting an effect of 10 to 15% needs paired intervals at least that tight: about 98 sessions in 49 scenarios and two runs, comparable to the +-13 to 15% half-width of the main study's bill ratio at that size, so the result would be an estimate with a wide interval, not a decisive test. It would still be **the only large-catalogue evidence available for per-user memory, built without synthesis**.
- **What cannot be evaluated on AppWorld:** gaps longer or shorter than the cache lifetime (siblings run back to back), the middle of the recurrence axis, and memory over days or users returning after weeks.

## 5. What a valid evaluation needs (requirements)
1. History = the **same user's own earlier sessions only**, in a declared order, never other users' sessions and never later ones.
2. Memory built from **what the agent actually did** (a rule-based record of the tools it called, no model call), not from gold.
3. Seeds offered as **text after the shared prefix** and called through `call_tool` (fixed surface: no array change), so the prefix and the cache are the same in both arms.
4. Arms on the same sessions: A1 without memory; A1 with per-user memory; optionally A1 with oracle seeds (the upper bound) and A1 with `pop6` (role memory, for the contrast P1 lacked).
5. Units = users or scenarios; results stated conditional on recurrence ("at recurrence about 0.96 / 0.20"); the cost of writing memory (zero for the rule-based record) and reading it counted in the bill; seeds-called-not-needed reported (naming bias).
6. Session 1 of every scenario is identical in both arms; the memory arm's later sessions run **sequentially** after the agent's own earlier sessions.

## 6. Existing alternatives (register and scouts; not re-searched)
ATRBench: native recurrence (31 of 39 sampled test sessions need a tool the persona used before; 3 of 20 personas checked), 74 tools (near the break-even, not far above it), deterministic scorer, cache accounting, Apache-2.0, but a closed simulator and router to replace and test sessions without time fields; VitaBench 2.0 has no gold tool calls; Momento is one task per user; MemoryArena, Mem2ActBench, DolphinBench, MERIT have 5 to 30 tools or no tool recurrence. **No existing benchmark combines recurrence with a catalogue far above the break-even except AppWorld's sibling structure.** The precise reason a clean evaluation is impossible elsewhere: tool recurrence across sessions together with more than about 100 declared definitions, deterministic scoring and local reproducibility is found in no stored benchmark. A justified **minor adaptation** on AppWorld: declare the within-scenario order and build memory from the agent's own runs. Chaining other users' tasks or choosing recurrence values would be the synthesis the human excluded; it is not proposed.

## 7. Cost and dependencies
- Needs the memory record and seed injection added to the harness (small), and sequential per-scenario runs.
- Estimate [S]: 98 returning sessions x one extra arm x two runs on the primary model (GLM-5.3 deferral-type cost $0.12 to 0.15 per task): about $24 to 29 plus contingency, MiniMax about $5 to 7; the baseline arm is the main study's A1 on the same tasks. An oracle-seed arm doubles it.
- Not authorized yet (AUTH-038 covers the pilot only). It follows the pilot and the main-study decision; the recommendation and cost go to the human at the next decision boundary.
