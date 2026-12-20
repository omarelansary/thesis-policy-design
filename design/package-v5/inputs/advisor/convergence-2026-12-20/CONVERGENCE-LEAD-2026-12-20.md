# Lead's convergence findings and proposed path (2026-12-20; repository commit ee1b926 on branch v5-roadmap)
Status: the lead's proposal for review. Offline, existing evidence only; no model request; nothing authorized; the memory experiment was not touched. Source files are named so every number can be checked.

## 1. Chatty (the external handover) against the canonical records
- About 30 of its figures traced to our reports (frozen ratios, success differences, predictor shares 6.2/7.2/4.9%, GLM loops 55.4%, multiplicity): no material discrepancy found.
- Three of its objections to the lead's wording were right and were corrected in `inputs/rq/results/HELDOUT-ANALYSIS-2026-12-19.md` (sections 16.2, 16.3, 16.5): the replay does not reproduce the sign on all tasks (DeepSeek 1.002 against 0.919, GLM 1.062 against 0.709); predictor against static on GLM is "indicated", not "supported" (no same-day predictor arm); closing the cheaper predictor on a ceiling contradicts roadmap section 0 point 2.
- Its literature list is leads, not checked evidence.

## 2. Does memory add to the policy? (analysis note sections 16.5 and 16.6; `tools/rq/ws7_replay.py ceiling`)
- Memory and the policy act on the same thing, searches. After the policy, searches are 12.8% [10.7, 15.0] of the DeepSeek bill, 4.9% of gpt-oss, 5.8% of GLM. Perfect free extra seeds would give 0.872, 0.951, 0.942 of the policy bill.
- Misses are population-level (phone date and time missed in 52% of its uses; contacts; payment cards). Adding the three commonest misses to every list: 1.002, 1.018, 1.013 of the policy bill (in sample): no gain.
- AppWorld has no per-user signal (same user's earlier tasks 0.25, random 0.27; `inputs/d6/D6-APPWORLD-CHECK-2026-11-24.md`). Real logs (exploratory): own minus global coverage, all loads -0.06 [-0.14, +0.03], custom MCP +0.23; own minus another user +0.14 (MCP +0.24); own minus colleagues in the same repository +0.144; modelled net bill -0.38% to +0.09% (handover section 4.1, D6 reports).
- Pilot P (memory worktree, `inputs/mp/`): baseline is the plain default, m = 3 seeds offered, habits stipulated; expected effect -3% to +2%; smallest resolvable 13.8 / 21.5 / 29.0%. It does not test memory combined with the predictor.
- Literature (stored, no new search; memory worktree `inputs/mp/evidence/lit/`): no paper found that offers a returning user's earlier tools up front and reports billed cost with caching ("not found" is not "absent"); next-tool suggestion graphs on 34-tool benchmarks seldom beat baselines at over twice the model calls, while text-insight memory helped at 1.03 to 1.11 times the calls (2610.21571; counts calls, not dollars; not per-user); vendor deferral already appends tools without breaking the cache.
- Verdict: not shown to complement the policy; ceiling on top of the policy 5 to 13%. A conditional case is untested: large idiosyncratic catalogues (custom MCP tools) with stable user habits.

## 3. Dispositions (proposal)
Keep predictive exposure as the core claim (DeepSeek 0.919, gpt-oss 0.904 unresolved, GLM 0.709; no accuracy loss observed; one benchmark, one route). Drop execution control from the claimed policy (not shown on held-out in this period and route: A1's capped tasks were 24% of its bill held out against 43% in development and 51% in November; not a falsification). Do not claim per-task or per-model selection of components. Hold the frozen predictor (cheaper predictor: no saving shown, unresolved). Static list: no gain on AppWorld's unseen apps (not a statement about small global sets in general). Memory seeds: do not combine now; pilot P stays a mechanism-level result. Companion list: do not build. Tool results, history, resumption: untested and the largest unaddressed bill term (tool results 21 to 40% of tokens in the logs against about 5% for definitions); inclusion depends on the scope decision.

## 4. Necessary and not necessary (all offline, none authorized)
Optional, descriptive only: (1) after pilot P ends, a union of memory seeds and predictor seeds, possible only for the 57 development tasks with stored stand-in predictor outputs; (2) state the DeepSeek headline as a range (policy over default 0.98, 0.92, 0.87 across thirds of the run; same configuration cost 1.40 times on another day); a same-day default-and-policy run would settle it, needed only if "8%" is the headline. Interesting, not necessary: more gpt-oss passes, Gemma predictor, static arm on design models, cheaper-predictor scale-up. G0a and G0b block none of this.

## 5. Weak points the reviewer should attack
1. The ceiling and replay hold behaviour fixed and are only partly validated.
2. The held-out tasks were reused for the follow-ups (exploratory).
3. Dropping control rests on one benchmark and a replay that loses 9 of 339 successes.
4. "Little room for memory" assumes AppWorld-like catalogues.

## Update after the consultant's review (2026-12-20)
Accepted: citation scope; the -0.06 label; two missing real-log results; period qualifier on execution control; static wording; union feasibility; units note (13.1% is search requests before the policy, 12.8% is requests plus result tokens after it); pilot oracle arm as a second method (1.021 / 0.950; 4% of bill; interim, unaudited). Rejected: 'not under E7' for DeepSeek. The corrected E7 (analysis note section 8.1) gives 0.897 [0.840, 0.959], resolved, and the frozen statement was withdrawn; it is a post hoc amendment and both versions stay on record. Not used: the consultant's 'predictor recall 0.929' (the held-out figure is 0.755 against the majority gold). Consequence for the human: dropping execution control removes the basis of publication paper B (the runaway guard) in the consultant's publishing plan.
