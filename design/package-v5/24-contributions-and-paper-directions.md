---
type: "design-draft"
status: "PROPOSAL of the lead, 1 January 2027 (INT-T-276, AUTH-136). Main policy: version 6, chosen by the human (WD-277). The contributions, the paper and its date are for the human and the supervisors to decide. No text of a chapter or a paper."
---
# Contributions and directions for an ACL paper, with version 6 as the main policy
Replaces the order of contributions in `inputs/rq/literature/POSITIONING-2026-12-28.md` and the paper plan A/B/C of 18 December (`mem:design/package-v5/inputs/mp/evidence/PUBLISHING-PLAN-2026-12-18.md`). What others did stays in the positioning record. Numbers are in the order DeepSeek / GLM / gpt-oss, with 95% intervals in brackets; the record named beside them wins if they differ.

## In short
1. **One long paper, one story:** the full policy is the headline, and "choosing tools early keeps tasks solved, it does not by itself lower the bill" explains it.
2. **Two of the three old directions change.** The short paper on stopping runaway tasks is dropped. "What loading costs once caching is billed" is no longer a contribution: others have shown it.
3. **With version 6 the claim becomes larger on cost and weaker on proof.** The untouched test belongs to version 5. Both must stand side by side in the paper.
4. **The ACL 2027 deadline is 4 January** (23:59 UTC-12, that is 5 January 12:59 in Germany). The lead advises against it, unless a supervisor is a qualified reviewer and vouches for the paper now.

## What version 6 changes in the claims
| Point | Version 5 | Version 6, now the main policy |
|---|---|---|
| Proof | **276 untouched tasks, rules fixed before** (`ws21`) | 168 test tasks that were used before; planned after their totals were known (`ws34`) |
| Bill against search on demand | -29, -44, -37% | -54 [-60, -48], -67 [-75, -58], -50 [-57, -42]% |
| Solved against search on demand | more on all three: 246, 247, 177 against 231, 113, 90 of 276 | **more on two; on DeepSeek no clear difference**: 156, 150, 116 against 154, 62, 87 of 168 |
| Only first tasks of a kind, nothing reused (56 tasks) | | bill -48 [-56, -40], -76 [-86, -63], -50 [-58, -39]% |
| Against a stronger search | -27, -33 (not clear), -37% | -54, -64, -47% |
| Against the released Executor | -3 (not clear), +22 (not clear), -29% | -38, -34, -40% |
| Against ODFuse, the strongest published rival | not run | +14 (not clear), -56, -18%; solved -1, **-9 (clear)**, +24 |

**So "solves more on all three models" may be said of version 5 only.** For version 6: "clearly cheaper on all three, and never clearly fewer solved than search on demand, the stronger search or Executor".
**Recognising a similar task:** in the test runs the benchmark's task number told the policy which earlier task was similar. The version we now keep compares words. It was run on practice tasks only: bill +1.3, +0.5, +1.9%, 2 of 414 fewer solved (`ws36`). The paper puts first tasks beside the average, every time.

## Contributions, revised
| | Statement | Evidence | Nearest work | Strength |
|---|---|---|---|---|
| **1** | **A complete way of giving an agent its tools** (predict or reuse them before the start, show them as short lines, allow direct calls or programs, keep search as backup) **costs clearly less than searching on demand on three open models, without clearly fewer solved tasks.** It also beats a stronger search and a released product | table above | ODFuse 2612.28010; Executor; 2611.19123 | strong on this benchmark; the parts are known, the tested whole is ours |
| **2** | **Choosing tools early buys solved tasks, not a lower bill.** It saves the models that search badly; the money is saved by fewer steps and a shorter start | three sets of tasks: 417 held-out, alone: bill -1, -15, +1%, solved +7 (not clear), +180, +31. 168 test, taken out of version 5: 26 fewer solved on GLM, 13 on gpt-oss, bill no clear difference. Practice, with programs: 291 against 268 of 324 solved, no lower bill | ClosurePlan 2612.24421 (weak models gain; no bill); TheMCPCompany 2510.19286 (tools given by hand: cheaper and more solved) | **the clearest finding, and the one others can use;** one exception: a lower bill on GLM in the first set. The first analysis was made after the results were seen |
| **3** | **The best way to act depends on the model.** Writing only code is as good as ours on DeepSeek and solves 48 fewer of 168 on gpt-oss; ODFuse solves most on GLM at more than twice the bill, because it thinks about four times as much | 168 test tasks, eight agents; causes read on practice tasks (`ws35`) | 2612.25069, 2609.20804: effects depend on the model | good as a comparison; three models do not make a rule |
| 4, small | **One line per tool, full text on request,** tested over whole tasks: the step from our policy with programs to version 6 lowers the bill by 15 to 19% | 30 and 108 practice tasks and 168 test tasks, same sign everywhere | TSCG 2605.04107 (single calls); mcp-compressor (a product) | not found elsewhere with bill and solved tasks; the change contains more than the short lines, and on gpt-oss a hidden detail cost a few tasks |

**No longer a contribution:** the server's cache distorts cost (2611.22238 was first; one sentence in the method). Personal habits, routers and self-checks are reported as "tried, no gain shown", in the appendix.
**Still not to be said:** the cheapest agent; choosing early is new; it works with thousands of tools; it carries over to another benchmark.

## The paper: directions
| | Direction | For it | Against it | Advice |
|---|---|---|---|---|
| **A** | **Long paper, contributions 1 and 2, with 3 as analysis.** Question: should an agent be given its tools before it starts, or search for them? | result and explanation need each other; eight agents, three models, rules fixed before | one benchmark; version 6 has no untouched test | **yes** |
| **B** | **Short paper, contribution 2 alone** | one point that fits four pages; it does not depend on which version is the main one; rests partly on 417 held-out tasks | weaker story; the main result would have to appear elsewhere, and splitting one study into thin papers is a reason for rejection at ACL | only instead of A, never beside it |
| **C** | **Later: recognising returning requests by their words** | closest to language research; nobody we found measured it with bill and solved tasks | our test is easy (the requests differ only in names, dates, amounts) and covers practice tasks only; it would need reworded requests | not now |
| old B | stopping runaway tasks | | its effect was not shown on held-out tasks (0.973 [0.918, 1.037]) | **dropped** |

## Fit for ACL (official pages read on 1 January)
- **The track for agents is gone.** Such papers are welcome only if they "make a concrete contribution to the computational processing of natural language". So the paper must be about language: predicting tools from the text of a request, how much of a tool's description to show, how models word their searches (gpt-oss often searches with a bare word and never finds the tool).
- **Track:** Efficient Methods for NLP. Second choice: Resources and Evaluation. A paper in a clearly wrong track is rejected without review.
- **In our favour:** reviewers are told that "not novel" needs a reference, that beating the best system is not necessary, that negative results are welcome, and that a missing closed model counts only if the claim depends on it.
- **Against us:** the choice of one benchmark and three models has to be justified; one run per task has to be stated; reviewers need not read the appendix, so first tasks, the used test set and ODFuse's better results belong in the eight pages.
- **Formal:** a Limitations section; the responsible-NLP checklist; **use of AI assistants must be declared, and here that covers code, runs and analysis, not only wording;** every reference checked by a person (an invented one means rejection). Public slides and preprints are allowed, but then the option "no non-anonymous preprint" must not be ticked.

## The date
| Needed for 4 January | State |
|---|---|
| a qualified reviewer (author or not) who vouches for the paper and registers by 6 January; otherwise a lottery, and papers not drawn are rejected | not known |
| profile with ORCID for every author | not known |
| the supervisors' agreement on claim, authors and paper | open |
| a paper | not written: no drafts until the human says so |
| an outside check of the analysis | not done |

Qualified means, for doctoral students and industry researchers with at least a Master's, three papers at the main language conferences or listed venues; for postdocs and professors two. **Advice: the next round, not this one,** unless a supervisor confirms now. The cost of waiting is real: ACL 2027 takes papers from the January round or earlier only, and no later round has been announced yet. The gain: time for the outside check, and for a second benchmark if the human ever wants one; that would help the paper more than anything else.

## Hardest questions
1. *"Your best version was tested on tasks you had already used."* Yes, and we say so. Version 5 saves 29 to 44% on untouched tasks. With programs it was tested on the 168 tasks while they were still untouched: -43, -61, -40%. Only the last step, to version 6, came later, and it has the same sign on three sets of tasks.
2. *"The policy was told which task is similar."* In the test, yes. On first tasks, where nothing is reused, it is 48 to 76% cheaper than search on demand.
3. *"ODFuse does better."* On GLM it solves 9 more at more than twice the bill; on first tasks on DeepSeek it is cheaper than ours. On gpt-oss it solves 24 fewer.
4. *"Every part is known."* Yes. The tested whole and contribution 2 are ours.
5. *"One benchmark."* Yes. Nothing is claimed beyond it. No good answer exists without a second one.

## Sources
Read by a reading agent on 1 January; the reviewer guidelines only partly word for word: [ACL 2027 call](https://2027.aclweb.org/calls/main/), [ARR call](https://aclrollingreview.org/cfp), [dates](https://aclrollingreview.org/dates), [reviewer guidelines](https://aclrollingreview.org/reviewerguidelines), [new reviewing rules](https://aclrollingreview.org/sustainable-reviewing-2026), [who is qualified](https://aclrollingreview.org/qualifications), [checklist](https://aclrollingreview.org/responsibleNLPresearch). No new search for papers was made; the last one is of 31 December.
