# D6 round 2: memory as the supervisor defined it (charter amendment)

Authority: AUTH-069 amendment 4 (INT-T-102). Written by the lead, 2026-12-02, for the independent D6 agent. Everything in `D6-DELEGATION-CHARTER.md` still applies (autonomy, hard limits, labels, ASKS.md, audits, final report style) except where this file changes it.
Estimation only. Labels [F] [P] [I] [U] [A] as before.

## 1. Why a second round
Round 1 (final report, two audits: `D6-AGENT-AUDIT-2026-11-30.md`, `D6-AGENT-AUDIT-2-2026-12-02.md`) tested one thing: which 3 to 5 tools to offer at the first turn. Its best design (S) looks up the nearest earlier sessions of everyone by task text. That is **retrieval**, not memory of a person, and it is the bar round 2 must beat or explain. The supervisor's definition of memory (A.F.M. Mohimenul Joaa, meeting of 2026-10-21; read `requirements/intake/2026-10-21-supervisor-meeting-2026-10-21-notes-and-transcript.md`, search for "memory") is wider, and round 1 left most of it untested.

## 2. What the supervisor said memory is (quotations from that transcript; read them yourself)
1. **About the person:** "that's memory about the person like what you have discussed earlier"; knowledge is separate. Scope: "only memory and tool calls. Forget about knowledge ... And memory should help tool calls."
2. **Saved tool question and answer, not raw responses:** "you already know the response. What was the question and what was the answer ... if you can somehow save those information in memory then they're much easy to consume." Saving every raw tool response is the costly way; write to a file and search it instead.
3. **Resuming should not re-pay the context:** stop at turn 10, come back tomorrow, the old 20,000 tokens are paid again; keep a short summary ("three to four line paragraph") and "I can choose part of the memory which is relevant ... and when he asked me more I will give more."
4. **Simple mechanism:** a plain text or markdown file, part of it injected into the prompt when the same conversation restarts; "we have to first validate our idea ... this memory and this tool call my dynamic part works and we can save token"; do not over-engineer.
5. From the 2026-11-20 meeting (the human's words in the transcript, not available in your worktree): memory seeds across sessions for the same user (a software engineer gets GitHub tools first); the open difficulty is annotated multi-session user data.
6. The human also described a markdown preference file that learns a user's preferences progressively.

## 3. The narrow question of round 2
For a returning user, which of these memory components lowers the **average bill** of a session (resume cost, repeated tool calls, tool offering) at nearly the same accuracy, against (a) no memory, (b) round 1's S as the retrieval bar, and (c) the user's own history alone; and which of them is plain retrieval under another name?

## 4. Components to test (each with its own hypothesis, falsifier, prediction before the run)
- **R2-A resume summary:** a short note (3 to 4 lines) of the earlier session replaces the earlier session text on resume. Measure the cost of resuming (tokens re-read, with cache rules of DPR-0006), and whether accuracy holds. Include Joaa's size, not PRefine/Mem0's 9k.
- **R2-B saved tool question-and-answer:** store the call's question and a compact answer; on a repeated or related need, offer it instead of calling again or re-reading the raw response. Measure repeated calls avoided, tokens, wrong-answer risk (answers go stale: test an update or expiry rule, V5-R14).
- **R2-C notes into seeds (the 'second note arm'):** notes that name tools are converted into offered tools (same information as S's seeds), against S and against text-only notes; the equal-information rematch the second audit asked for.
- **R2-D progressive preference file:** a per-user markdown file that grows over sessions; test write rules (append, overwrite, expire) on a source where the user's tools or preferences change, so that staleness and updating can matter.
Use only the parts that a source can test; state which components a source cannot test and why.

## 5. Data
Prefer a source where users repeat tasks and where tool answers or preferences change. Candidates are open: re-use ATRBench and AppWorld train/dev (labelled as before), find more, or **construct a transparent user simulator with drift** (tools, preferences and answers that change between sessions), documented, its generator frozen and tested for leakage (a label the test session gives for free; templated text). A simulator is allowed only if labelled synthetic and the per-user advantage is tested against a placebo of other users' histories at equal size. Real-user data stays preferred; SWE-chat is not accepted (the human declined). Never open AppWorld test splits.

## 6. Measures (not tool naming alone)
Bill-shaped cost per session from the DPR-0006 components (input, cached input, output, tool-result tokens) at the stated prices, resume cost, repeated calls avoided, accuracy proxy, harm rate; per model; paired differences with intervals; placebo arms of equal size; truncation sensitivity (answer cap) in every pilot; counts of rescue and harm.

## 7. Limits (unchanged except where stated)
- University API only: **DeepSeek-V4.1-Flash** (GLM-5.3 and MiniMax are no longer served; gpt-oss and gemma not allowed without the human's word). Totals: **40,000 in all, about 10,243 already used, at most 5,000 per pilot** (round 1's P-B went to 5,250 by the human's word; any further raise needs the human). Protocol and predictions committed before the first request of each pilot.
- No money, provider decision, clone, install, pull, gated data, terms acceptance, test-split fields, push, merge; no edits to ops/, requirements/, config/, .claude/, CLAUDE.md.
- First apply the round-1 corrections listed in `D6-ROUND2-START-PROMPT.md`, in the same branch `v5-d6`, before any round-2 request.
- Time: 7 days from the restart, or stop earlier when every component is tested or shown untestable.

## 8. Final report
`D6-ROUND2-REPORT.md` in `inputs/d6-agent/`: (1) per component, what it saves or costs and against which comparator, with intervals and what would falsify it; (2) which components are memory of the person and which are retrieval; (3) the limits that each source puts on the claim (what was frozen); (4) what the next bill test (OpenRouter, the human's money) should contain and why it is worth it; (5) the list of unknowns. Tell the human and the lead in one short message where it is.
