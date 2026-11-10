---
type: "intake-text"
id: "INT-T-060"
authorization: "AUTH-037 (Stage 0 of the end-to-end readiness work, zero paid experiments)"
supplied_by: "human (user), message of 2026-11-10 in the lead session, delivered as a pasted block (the whole message is the pasted text)"
supplied_utc: "2026-11-10 (time of day not recorded)"
form: "message (pasted text)"
stated_nature: "The human's decisions H1 to H10 on `design/package-v5/18-e2e-readiness.md`; authorization of Stage 0 only, with zero paid experiments; a new requirement on benchmark selection (assess existing benchmarks independently of AppWorld against the research questions, using the stored benchmark research first and expanding it where necessary; no synthesised tasks or benchmarks; report a gap rather than force an experiment); the lead owns the research process, implementation preparation, verification and delegation; nothing to be frozen (benchmark, models, protocol) before its dependencies are resolved; five things to establish before any request for paid experiments."
caveats: "A pasted block with no words of the human outside it; read as the human's decisions. 'Stage 0 only' is read as the stage defined in section 8 of the assessment (harness preparation, pre-registration, stale-text corrections, stored-data analyses) plus the benchmark assessment the message adds; 'zero paid experiments' is read by the lead, as a limit of its own, as no model request of any kind. 'Expanding [the benchmark research] where necessary' is read as permitting bounded web searches for benchmarks, with the limits the lead states in the AUTH-037 row. H10 gives the lead ownership of technical parameters, implementation choices and operational thresholds; the thesis question, the final policy and margins stay the human's (CLAUDE.md)."
body_sha256: "bf2001aab214c210e2b30948fc92dc1e7b47c31925c679546d777510ac9f2c18"
---
<<<BEGIN-VERBATIM
I have reviewed `18-e2e-readiness.md`. I accept it as the basis for proceeding, subject to the scientific requirements below.

**My decisions on H1–H10:**

- **H1:** Provisionally accept fixed-surface discovery (`search_tools` + `call_tool`) and the stop rule as a secondary arm. Distinguish evaluating these mechanisms from validating the complete V5 policy.
- **H2:** Keep genuinely historical per-user memory in scope as exploratory research. Do not treat `pop6` as evidence for personalized memory.
- **H3–H4:** GLM-5.3, MiniMax-M3, and GMICloud/OpenRouter are provisional choices, not fixed requirements. Justify their suitability alongside the benchmark and evaluation design.
- **H5:** Keep the thesis-contribution and supervisor-scope questions open. Establish what the proposed evaluation contributes beyond existing deferral systems, and identify what genuinely requires supervisor clarification.
- **H6:** Accept estimation with uncertainty intervals. Do not claim accuracy equivalence from a nonsignificant result.
- **H7:** Authorize **Stage 0 only, with zero paid experiments**. Further spending requires separate approval.
- **H8:** Keep the hypotheses open with their appropriately qualified evidence.
- **H9:** Park P4 unless a scientifically justified workload warrants reopening it.
- **H10:** You own technical parameters, implementation choices, and operational thresholds. Justify and document them rather than asking me to choose arbitrary values.

**An important additional requirement: benchmark selection.**

We have already researched many benchmarks. Do not assume AppWorld must be used merely because previous experiments used it.

Independently assess the suitability of existing benchmarks, including scientifically justified subsets, against the actual research questions and hypotheses.

Use our existing benchmark research first, expanding it where necessary. Evaluate construct validity, task characteristics, ground truth, statistical power, reproducibility, and compatibility with the proposed mechanisms.

One benchmark need not serve every hypothesis. Equally, multiple benchmarks must not be introduced without a decisive scientific reason.

Do not synthesize tasks or entire benchmarks merely to accommodate the implementation. Small, justified adaptations are acceptable if they preserve evaluation validity.

If no suitable existing benchmark can measure an essential research question, identify that gap rather than forcing an experiment. We can then clarify with the supervisor what needs to be measured and whether new evaluation material is justified.

**Your responsibility in Stage 0**

Integrate these decisions into the readiness assessment, investigate the remaining scientific and implementation uncertainties, and recommend a defensible experimental configuration.

You have ownership of the research process, implementation preparation, independent verification, and delegation where useful.

Do not freeze the benchmark, model choices, or experimental protocol merely to proceed with implementation. Resolve their dependencies first.

Before requesting authorization for paid experiments, establish:

1. What scientific question the experiment actually answers.
2. Why the selected benchmark and baselines can answer it.
3. Which components are being evaluated and which remain unvalidated.
4. Whether the implementation and evaluation protocol are ready.
5. What additional evidence is necessary, if any, and what it would cost.

You should independently resolve technical questions and present recommendations for consequential scientific decisions.

**Do not restart the research unnecessarily, defend V5 by default, or assume that every proposed experiment must be performed.**

The goal is a scientifically defensible thesis contribution, not simply completing an experimental checklist.
END-VERBATIM>>>
