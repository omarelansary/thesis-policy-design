# Draft: questions for the supervisor (prepared by the lead, 2026-11-10; NOT sent; only the student contacts the supervisor)
The defaults below are drafts of commitments for the student to approve or change before anything is sent; the lead commits to nothing on the student's behalf.
Context in three sentences. The experiments so far show that a smaller tool list lowers an agent's bill, with a measurable saving that depends on the cache-read price (on one model's token counts, 1.2 to 3.5
times as that price varies), and that models search for tools they were not given. Before spending on an end-to-end study we want to be sure it answers the question you care about.
Each question says what your answer changes and what we will do if we do not hear from you.

1. **What does "already solved" mean?** (KV-cache retention inside the serving system, programmatic tool calling, or plain prompt caching.) Our reading: it holds for latency, not for the bill a
   customer pays. Is reducing the *number of model calls* part of this thesis? *If yes:* we add a comparison with a code-writing agent (small pilot first). *If no answer:* we scope the claim to the bill on
   cache-priced routes and state call reduction as a limit.
2. **Is the thesis about the bill or about the count of tools?** Your 14 October wording was "reduce the count of tools while keeping the accuracy as high as possible"; we have been reading the goal as
   the bill with accuracy "nearly the same" (your example of 100 to 10 tools saving 90% of tokens). *If the count:* we report tools offered per turn as the headline and the bill beside it. *If no answer:* we
   headline the bill and report the count beside it, labelled as our reading.
3. **Is memory mandatory?** You said memory should help tool calls. Our memory experiment (seeding tools a user needed before) saved about one search per session but showed no measurable saving in the bill, and no
   benchmark we found has returning users with genuine tool recurrence and a large tool catalogue. *If mandatory:* we need your view on question 5. *If no answer:* memory stays an exploratory item with a stated
   negative-result reading, and we say the scope became "tool calls only".
4. **Is a code-writing agent (AppWorld's own, with no tool list at all) a rival we must compare against?** *If yes:* a pilot on 5 to 10 tasks. *If no answer:* a stated limit.
5. **May we use constructed evaluation material where no existing benchmark fits?** Two things have no existing benchmark: a task whose needed tool does not exist (to test stopping the search), and returning users
   whose later tasks need earlier tools, over a large catalogue. We will not synthesise tasks unless you agree. *If no answer:* we report both as gaps and run neither.
6. **(Conditional) Does a one-stage design satisfy your "staged graph"?** Our evidence so far supports one stage (offer a small core, search for the rest); the later stages are untested. *If no answer:* we present it as
   a degenerate one-stage graph and say the staged parts are untested.
7. **(Conditional) Must the thesis claim hold beyond a catalogue like AppWorld's?** The benchmark we can run offline today (AppWorld) has short tool results, simulated apps and one kind of tool description; a claim about real tool servers (long, confusable descriptions) would need a second benchmark. *If it must cover real servers:* we add one with a stated reason. *If no answer:* we scope the claim to catalogues with AppWorld's profile and say so.
What we are NOT asking: which models, which route, how many runs, or which benchmark: those are ours to justify and recommend (no benchmark is decided yet; AppWorld is the current recommendation, with its limits in `18-e2e-readiness.md`). Questions 1 and 4 overlap: both ask whether reducing model calls is in scope.
