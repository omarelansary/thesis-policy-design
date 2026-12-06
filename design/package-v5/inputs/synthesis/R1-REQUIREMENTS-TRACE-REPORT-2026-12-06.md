# Researcher report R1: requirements trace, supervisors' objectives against the current direction (2026-12-06)

**Provenance.** Final report of a fresh-context subagent (general-purpose) launched by the lead under AUTH-071 amendment 3 (INT-T-114), launch 1 of at most 6. Briefed with questions, not conclusions; read-only; no network; it read the meeting records in `requirements/intake/` (2 Oct excerpts, 14 Oct, 21 Oct, 20 Nov), `requirements/REGISTER.md`, `THESIS_QUESTION.md`, the human's decision files, and the current design documents. The text below is its report **verbatim** (model output; the harness indent is removed); it is evidence of what the researcher reported, **not a verified fact**. The lead's checks of its quotations are in `../../../../ops/DESIGN-DECISIONS.md` (WD-135) and `SYNTHESIS-2026-12-06.md`. **Known defects of the report as filed:** the identifiers "INT-T-0xx" (Nov 11 pilot-authorisation line) and "WD-1025 area" are the researcher's placeholders, not real ids; "REQ-J22-01", "GA-FRAMING", "GA-DECISION", "GA-LEVERS", "CL-70", "F2", "SCOPE.md" and "MEETING-2026-11-20.md" come from the untracked proposal folder `design/canon-proposal/` (the lead's proposal, not evidence) or from the register and are to be verified by the lead before use. Line numbers are file lines (register body-line pointers are file line minus 19).

---

REQUIREMENTS TRACE: what the supervisors required against the current direction (read-only; nothing here is a decision)

Pointers: O2, O14, O21, N20 are the intake files for the 2 Oct (excerpts), 14 Oct, 21 Oct and 20 Nov meetings. "L" is the file line as I read it (register body-line pointers are file line minus 19). Labels: [Q] quote, [F] fact in a named file, [I] my interpretation, [U] unknown. All records are machine transcripts and notes.

## 0. The advisor's four paraphrases
- **Oct 2: "global token savings across trajectories, including overhead and recovery". Mostly supported.**
  - [Q] "you have to look it from the global lens, not from a local one" (O2 L484-488). It comes with an example of 100 turns, 80% saved, and one turn going from 2,000 to 4,000 tokens.
  - [Q] Overhead: "if you use many many more token to filter out the tools then there is no value" (O2 L70-72).
  - [Q] Recovery: "give some way for the LM to query the tools that is in the passive registry" (O2 L472).
  - "Trajectories" is not his word; he says "number of turns".
  - Two points the paraphrase misses. The objective is "saving token and maintaining accuracy", and the tokens are input tokens (O2 L234-248). Partial information tiers are an example he credits to someone else (O2 L248-268).
- **Oct 14: "systematically determine what works and what does not". Supported, but incomplete.**
  - [Q] "What that works and what that doesn't work. That's it. So that is actually the novelty" (O14 L250). Also "this have to be systematic" (O14 L396).
  - The paraphrase misses his statement that evaluating only existing methods is "a survey… for a master's thesis, a survey paper doesn't work" (O14 L208-221). He wants an own method compared against baselines under the same scorer, and he names the staged graph as "your novelty" (O14 L423).
  - It also misses the research-question wording: "reduce the count of tools while keeping the accuracy as high as possible… We don't need to change it" (O14 L178). And his statement that "even if the result is negative it's a thesis" (O14 L382).
  - The dimensions he lists include "interaction length and result handling" (O14 L263-265).
- **Oct 21: memory and tool calls, with external tool-result storage, selective recovery and resumption. Supported.**
  - Scope: "you can do only memory and tool calls… memory should help tool calls" (O21 L242-244). It is conditional: "if… context management will be part of my thesis then you need to do everything… if you say I don't want to do everything then you can choose" (O21 L212-214).
  - Tool-result storage: "save those in a file… you can also search" (O21 L275-281).
  - Resumption and selective recovery: summarise ten turns into "three or four lines"; "choose part of the memory which is relevant… when he asked me more I will give more" (O21 L388-403).
  - He frames these as "all in theory" and "hard to build" (O21 L240, L290). He says to validate with a plain text file and "don't engineer it at all" until there is a very big, repeated experiment (O21 L443-472).
  - Two points the paraphrase misses. He says nothing about accuracy anywhere in the Oct 21 transcript [O: searched]. The only recovery statement is about policy failures (3 of 100 turns, O21 L317-343). He also asserts that explicit caching is "negligible price" (O21 L226-228), which the stored price pages do not support (REGISTER H.2).
- **Nov 20: "which optimisation mechanisms work under different settings, and how a policy can be selected beforehand". Mostly supported; the second half is chiefly the second supervisor's question.**
  - Joaa: "input variables… long chain of tool call in this data set so we will have this policy" (N20 L283-289). "Each number will not work for all the cases" (N20 L334).
  - His list of levers: explicit cache on or off, context window 1M or 100k, all tools in the prompt, procedural memory (N20 L321).
  - "Beforehand" is mainly Subhendu Khatuya's question (section 3). The Gemini line "determined beforehand to preserve explicit caches" is a machine summary (N20 L33).

## 1. Requirement matrix

| Requirement (source) | Where the current work represents it | Status |
|---|---|---|
| Global savings including overhead and recovery (O2 L70-72, L472, L484-488; O21 L317-343) | The bill is a total over all requests, including searches. The headline is A, total over total turns, with B beside it (REQ-U22-08, human). The stop rule for a missing tool is V5-R17. I did not check whether the predictor call is inside the PS bill. | Represented. Predictor-cost accounting [U]. |
| What works and what does not (O14 L250, L265) | The main study, the DeepSeek study, D4, D5 and Group B give comparison tables. | Represented as estimation on AppWorld. Many contrasts are "not resolved" (STATE; `19` section 0). |
| Own method plus baselines, one scorer, staged graph as novelty (O14 L208-212, L327, L423) | The same scorer is used across arms. The staged policy as a whole is "untested" (CL-70, canon-proposal). A0's arm S is a one-shot subset, "not the thesis policy" (`19` sections 0 and 8). | Deliberately narrowed: the human calls staged an example (REQ-J22-01, INT-T-006 L23). Whether the supervisor accepts that is unrecorded. Partly implicitly narrowed. |
| Tool-result storage in files, searched on demand (O21 L275-281) | Not tested as stated. P4 tested clearing old results, which drops them without a recovery path (RESULTS-P4). The lead recorded the claim as "illustrations" (REQ-U21-12). R2-B is a saved question-and-answer pilot in a synthetic world (D6-ROUND2-REPORT section 0, item 5). | Deliberately narrowed twice by the human: REQ-U21-12 (INT-T-005) and H9, which parks P4 (Nov 10, stage0-decisions). Implicitly, AppWorld's short results (median 109 characters, `18` line 68) make the regime unreachable. |
| Selective recovery from memory (O21 L403) | The V5 design has an index with full entries on request (V5-R05). D6 R2 tested only synthetic worlds (ATRBench, ShopWorld) on DeepSeek. | Partly represented; evidence synthetic and one model. |
| Resumption with a short summary (O21 L388-403) | R2-A: a rule-written question-and-answer record keeps the hit rate and is 1,023 cheaper per resume; a model summary costs more at the sizes tested. Raw sessions were about 150 tokens. | Partly represented; pilot scale; the real resume size is untested. |
| Memory serves tool calls (O21 L242-244) | P1 role memory saves about one search per session with no bill effect. Memory seeds on siblings did not move the bill. The lead's recommendation was "memory dropped as a bill lever" (EXTENSION-RESULTS). The human replied "Keep memory-informed tool access in scope" (INT-T-0xx 2026-11-11 pilot-authorization L38). | Implicitly narrowed: the main study ran A1, PS and CA with no memory arm. The human then said "run the main study with A1, PS and CA" (Nov 13). D6 rounds 1-3 concentrated on seeding. The lead's own admission: the charter "did not carry the supervisor's definition (the lead's miss)" (WD-1025 area, the Dec 2 memory re-read). D6's own response calls the narrowing to seeding "a shrinkage if it is reported as a verdict on the staged policy" (D6-SWECHAT-CHALLENGE-RESPONSE L8). |
| Which mechanism under which setting (O14 L263-265; N20 L283-289) | D-01 break-even by catalogue size; price sweep; Option B dose-response (lower priority); D6 regimes (definition size D, session length L) from observational logs. | Partly represented, mainly as a decomposition. The canon-proposal calls this framing F2. |
| Select the policy beforehand (N20 L298, L363, L411-415, L434-441) | V5-R03 sets the regime per deployment from D-01 and a measured searches-per-session. D6 identifies regimes after the fact. The lead's round-4 brief (Dec 6) asks about it but has not been passed to D6. | Not represented as a study. A one-variable instance exists in V5-R03. |
| Accuracy preservation (O2 L243-248; O14 L178; N20 L251, L399) | Accuracy is reported by estimation only, with no margin chosen (REQ-U21-07, INT-T-022). Power analyses: margins tighter than 0.05 are out of reach on AppWorld (`19` section 0). | Represented as reporting; "nearly the same" is unresolved. The supervisors never gave a margin: the Nov 20 margin question was asked orally and not answered (N20 L399-400). |
| Averages over turns and sessions (O2 L474-488; O21 L317-343) | Defined in the bill (A and B). AppWorld tasks are single-turn, so A and B are equal there (`18`). | Represented in the definition. Evidence on multi-turn and multi-session is thin (`SCOPE.md` evidence map: A2 "barely", A3 "partly", many users "not measured"). |
| Any agent, not coding only (O21 L364-373) | The equation is model-agnostic. The experiments are one benchmark (AppWorld), one to three open-weight models, API agents. Coding agents appear only through SWE-chat, FreeInference and Copilot observational logs. | Implicitly narrowed by benchmark availability. The human's rule not to synthesise tasks (INT 2026-11-10 stage0-decisions) is a deliberate decision, with the gap reported rather than filled. |
| Fallback when filtering is wrong (O2 L472) | A1 has `search_tools`; P3 measured uninstructed search. | Represented. |
| Executor as a baseline (O2 L323-332: "This is your baseline") | Closed for now (WD-069, INT-T-025). The human reported the supervisor as saying it "could be a baseline" (REQ-J22-04, second-hand). | Deliberately narrowed by the human, on a second-hand report. |
| Count of tools versus the bill (O14 L178) | The bill is the objective and tool count is a reported variable (REQ-J22-02; REQ-U21-07). | Deliberately narrowed by the human "on the supervisor's behalf". No supervisor confirmation is recorded (REGISTER line 175; REQ-U1107-07). |

No row is "contradicted" outright. The nearest is the Oct 21 instruction to validate simply first and run a very big, repeated experiment (O21 L443-472). The project built a lot of engineering and observational machinery (V5-R12 to R16, D6, SWE-chat). [I] Whether that conflicts depends on how "engineer" is read.

## 2. Where the standing question is narrower than the meetings
The standing question is the bill at nearly the same accuracy for a staged tool-exposure policy.
1. **Staged policy as the object versus "which one works at which time".** The human recorded staged as an example (REQ-J22-01). That was a deliberate decision. The supervisor's own wording ("that is your novelty", O14 L423) was not retracted in any record I can see.
2. **Memory and tool calls versus tool offering.** Narrowing was implicit (the lead's recommendation to drop memory as a bill lever, then D6 concentrating on seeding). It was partly corrected by the human on Nov 11 and Dec 5, and by D6 round 2.
3. **Tool-result storage, recovery and resumption.** Deliberate for P4 (H9) and for the "illustration" reading (REQ-U21-12). Implicit through AppWorld's short results. These three mechanisms have almost no executable evidence.
4. **Policy selection beforehand.** Unrecorded as a scope decision. Nothing in the decisions log narrows it away. It simply has no workstream.
5. **Any agent.** Implicit.
6. **Levers beyond tool exposure** (explicit cache on or off, context budget, procedural memory, N20 L321). The canon-proposal marks them "in or out of scope undecided" (`SCOPE.md` section 5; GA-LEVERS).
7. **Accuracy.** The supervisors want it kept "as high as possible" or "maintained". The project reports estimates only. That was a human decision.

## 3. Where the project is broader or different from anything a supervisor said
- Per-component cache billing (fresh, write, read, output). Joaa raised caching in general (O21 L216-228) and accepted the equation on Nov 20 (N20 L201-225).
- Break-even analysis, null cached counts, mutation cost, FreeInference and SWE-chat corpora, estimation-only margins and power. None of these appears in any meeting. They came from the human's and the lead's decisions.
- The stop rule for a missing tool (V5-R17).
- Per-user seed precision economics (D-02).
- Subhendu's challenge that "generally conversation is long" compared with tool definitions (N20 L166-172) was answered weakly (canon-proposal `MEETING-2026-11-20.md` section 2.1, itself the lead's reading).

## 4. "Select beforehand": the exact wording
- [Q] Subhendu, N20 L298: "But that you have to predict beforehand, right? How you will predict beforehand."
- [Q] Subhendu, N20 L363: "for each of the task or for each of the query you need some sort of policy beforehand, right? And accordingly you will decide which layer you will optimize." Joaa: "Yep. Yep. Yep."
- [Q] Subhendu, N20 L400: "you have to take the decision on the fly right at the time of inference… you can't do trial and error."
- [Q] Joaa, N20 L411: "it should be a task before the query comes. So for example, prompt optimization, you have the data set beforehand and you write the prompt before even the first query is asked."
- [Q] Joaa, N20 L434-441: "when a query lands… you cannot change anything because you have already initialized the LLM with the tools and the prompt… the whole explicit cache will be lost. So… I have to create a data set of the input and output beforehand because the settings the specific use case… is actually different."
- [Q] Subhendu, N20 L449-450: "you have to predict right"; Joaa: "Yes. Predict from the data set." Then "we don't have any such annotated data set"; Joaa: "if we search we can find some" (N20 L451-453).
- [Q] Joaa also frames it as "input variables" from dataset analysis, citing the routers analogy (N20 L283-289), and as "I don't know the policy and my setting is totally different" (N20 L321).

Possible meanings, none assumed:
- (a) A rule or decision table from workload variables to a configuration. V5-R03 is a one-variable case.
- (b) An offline calibration per deployment: tune on a small sample, then fix (the prompt-optimisation analogy).
- (c) A learned router or predictor, as in Subhendu's own routing work.
- (d) A default configuration plus a fallback.
- (e) Per-query selection at inference. Joaa both agreed to this (L364) and said it cannot change after initialisation because the cache would be lost (L434-438), so the record is inconsistent.

[I] The variables fall into three groups: those fixed before a session starts, those that appear during the run, and those that depend on the mechanism's own effect on behaviour. D6's round-4 brief already frames this split.

## 5. Questions only the human or the supervisors can answer
1. Does the thesis claim a fixed staged policy, a decomposition of when fewer tools pay, or a method that chooses a configuration per deployment (GA-FRAMING)? And does an evaluation of existing mechanisms plus a decomposition count as the "own method" Joaa asked for (O14 L208-221)?
2. When Joaa says "before the query", does he mean per deployment from a dataset, or per query (GA-DECISION)? What dataset would he accept?
3. Does Joaa accept the bill instead of the count of tools, and staged as an example (Q-J31, Q-J32)? Both are the student's answers on his behalf.
4. Are tool-result storage with search, selective recovery and resumption experimental requirements, or illustrations (REQ-U21-12 versus REQ-O21-05)? What size of tool results or contexts should the evidence use?
5. What accuracy margin or non-inferiority standard, if any? The Nov 20 question was unanswered.
6. Which agents and settings must be covered to claim "which mechanism under which setting"? Is AppWorld plus observational logs enough?
7. What did Joaa and Subhendu answer in the same-day follow-up on Nov 20, and what was Joaa's reaction to the policy draft on Oct 21 ("Do you like the policy?", O21 L154, with no recorded answer)?
8. Does Subhendu's single-model advice (N20 L396-398) override Joaa's "it should work for every kind of agent" (O21 L364)? Do the professors (Michael and Simon, O21 L512) hold different expectations?

## 6. What I could not check
- The June 26 to Oct 1 meetings, and the Oct 2 student reports, Gemini notes and the passages excluded by the human's intake rule. I saw six excerpts of Oct 2 supervisor speech only. O14 line 106 is withheld.
- About ten minutes of the Nov 20 meeting (00:01:22 to 00:11:42) and the Nov 20 follow-up. Nothing outside the stored records.
- The advisor's own reading of the seven meetings.
- Whether PS's bill includes the predictor call; the numerical results of the studies (not recomputed); the full D6 round 3 reports.
- Subhendu's formal role is the human's statement and the lead's inference, not a record.
- I read `design/canon-proposal/` (untracked, a proposal) only as context. Its readings are the lead's, not evidence.
- I did not open SWE-chat data, the origin repository or any forbidden location. One command with a ".." path was blocked by the guard; I reran it with an absolute path and did not route around it.
