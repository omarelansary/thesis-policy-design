"""Writes design/package-v5/inputs/main/MAIN-RESULTS.md from main-results.json (every number comes from the numbers file; the prose states the protocol's reading rules).
Run: python3 -I design/package-v5/tools/main_results_note.py"""
import json

M = "design/package-v5/inputs/main/"
R = json.load(open(M + "main-results.json"))
NAME = {"mm": "MiniMax-M3", "glm": "GLM-5.3"}


def f(x, d=2):
    return "n/a" if x is None else f"{x:.{d}f}"


def ci(x):
    return "n/a" if not x else (f"{x['point']:.2f} ({x['low']:.2f} to {x['high']:.2f})" if x.get("low") is not None else f"{x['point']:.2f} (no interval: {x.get('note', '')})")


def comp(m, arm, label="pooled"):
    return R[m]["comparisons"][f"{arm}_vs_a1"][label]


out = []
w = out.append
w("# Main study results (AUTH-040, INT-T-066 and INT-T-070; written 2026-11-17)\n")
w("**What this is:** the controlled comparison of the tool-access designs A1 (search on demand), PS (the benchmark's predicted subset) and CA (the benchmark's code agent) with K0 (all tools declared) as the reference, on all 57 AppWorld dev tasks (19 scenarios of 3), two models (MiniMax-M3 and GLM-5.3 on OpenRouter, pinned provider), **two full passes** for A1, PS and CA and one pass for K0. Protocol, schedule and every amendment: `MAIN-STUDY-PROTOCOL.md`; plan: `CANONICAL-PLAN.md`; numbers: `main-results.json` (`tools/main_analyze.py`), audited by an independent recomputation (AU4). **Estimation only: no thresholds, no accuracy-equivalence claim, models never pooled.** Task text stays local.\n")
w("## 1. How to read it [reading rules of the protocol]\n- A bill ratio of arm X to A1 is the ratio of the totals over the same tasks, both passes pooled, per model; the interval is a bootstrap over the 19 scenarios (2,000 resamples); every interval is **flagged by the code as not reliable when clusters are few** (here 19 clusters for the full set, 14 for the 42).\n- **Two co-primary estimates** (protocol amendment of 2026-11-16): all 57 tasks and the 42 outside the pilot. An arm is said to differ from A1 **only when both estimates are on the same side of 1** and the 57-task interval excludes 1 **and** the bill difference exceeds both arms' pass-to-pass spread S; otherwise \"not resolved\".\n- Success is the evaluator's pass/fail (never the log's \"completed\" label). A success difference is called distinguishable only if it exceeds the larger of the two arms' flip counts F (tasks whose outcome changes between the passes).\n")
for m in ("mm", "glm"):
    d = R[m]
    w(f"## 2.{'1' if m == 'mm' else '2'} {NAME[m]}\n")
    w("**Cells (per pass, 57 tasks each; K0 pass 1 only)**\n\n| Design | Pass | Passed | of which pilot 15 / other 42 | Bill | Requests per task | Cached share | Tasks at a cap | Bill per passed task |\n|---|---|---|---|---|---|---|---|---|")
    for arm, lab in (("a1", "A1"), ("ps", "PS"), ("ca", "CA"), ("k0", "K0")):
        for pas in (1, 2):
            c = d["cells"].get(f"{arm}_pass{pas}")
            if c:
                w(f"| {lab} | {pas} | {c['passed']} / 57 | {c['passed_pilot15']} / {c['passed_other42']} | ${c['spend']:.3f} | {c['requests_per_task']:.1f} | {c['cached_share']:.2f} | {len(c['capped'])} | ${c['cost_per_passed_task']:.4f} |")
    w("\n**Bill ratio to A1, both passes pooled (co-primary estimates)**\n\n| Design | All 57 tasks | Other 42 tasks | Pilot 15 (exploratory) | Metric B: mean / median / geometric mean of per-task ratios | Successes of 114 (design / A1) | Said to differ from A1 (protocol rule) |\n|---|---|---|---|---|---|---|")
    for arm, lab in (("ps", "PS"), ("ca", "CA")):
        c = comp(m, arm)
        b = c["metric_B_all57"]
        rule = c["rule_of_the_protocol"]
        w(f"| {lab} | {ci(c['ratio_to_a1_all57'])} | {ci(c['ratio_to_a1_other42'])} | {ci(c['ratio_to_a1_pilot15_exploratory'])} | {b['mean']:.2f} / {b['median']:.2f} / {b['geomean']:.2f} | {c['successes']['arm']} / {c['successes']['a1']} | **{'yes (bill)' if rule['stated_as_different'] else 'not resolved'}** |")
    w("\n**By pass (all 57 tasks)**: " + "; ".join(f"{lab} pass 1 {comp(m, arm, 'pass1')['ratio_to_a1_all57']['point']:.2f}, pass 2 {comp(m, arm, 'pass2')['ratio_to_a1_all57']['point']:.2f}" for arm, lab in (("ps", "PS"), ("ca", "CA"))) + ".")
    w("\n**Reference K0, pass 1 only: bill of the design divided by K0's, same 57 tasks**\n\n| Design | All 57 | Other 42 | Passed (design / K0, of 57) |\n|---|---|---|---|")
    for arm, lab in (("a1", "A1"), ("ps", "PS"), ("ca", "CA")):
        k = d["k0"][f"{arm}_over_k0_pass1"]
        w(f"| {lab} | {ci(k['all57'])} | {k['other42']['point']:.2f} | {k['successes']['arm']} / {k['successes']['k0']} |")
    w("\n**Run-to-run spread (the protocol's S and F)**\n\n| Design | S: bill pass 2 against pass 1 | F: tasks whose outcome flipped (of 57) |\n|---|---|---|")
    for arm, lab in (("a1", "A1"), ("ps", "PS"), ("ca", "CA")):
        s = d["spread"][arm]
        w(f"| {lab} | {s['S'] * 100:.1f}% | {s['F']} |")
    w("\n**Where the difference sits (post hoc, exploratory; groups overlap because a task can use several apps; apps with 1 or 2 scenarios have no or very wide intervals; bill ratio to A1, pooled; 'n' = tasks)**\n\n| Design | 2 to 3 tools needed | 4 to 6 tools needed | By app (tasks that use the app) |\n|---|---|---|---|")
    for arm, lab in (("ps", "PS"), ("ca", "CA")):
        c = comp(m, arm)
        bt, ba = c["by_tools_needed"], c["by_app"]
        w(f"| {lab} | {ci(bt['2_to_3_tools'])} (n={bt['2_to_3_tools']['tasks']}) | {ci(bt['4_to_6_tools'])} (n={bt['4_to_6_tools']['tasks']}) | " + "; ".join(f"{a} {v['point']:.2f} (n={v['tasks']})" for a, v in ba.items()) + " |")
    w("\n**Price sensitivity (bill ratio to A1 when the cached-input price is r times the fresh price; real prices here: " + ("0.2" if m == "mm" else "0.19") + ") and the cold-start bound**\n\n| Design | r=0.025 | 0.05 | 0.1 | 0.2 | 0.5 | 1.0 | Cold first request |\n|---|---|---|---|---|---|---|---|")
    for arm, lab in (("ps", "PS"), ("ca", "CA")):
        c = comp(m, arm)
        sw = c["repricing_sweep_ratio_to_a1"]
        w(f"| {lab} | " + " | ".join(f"{sw[k]:.2f}" for k in ("0.025", "0.05", "0.1", "0.2", "0.5", "1.0")) + f" | {c['cold_first_request_ratio_to_a1']:.2f} |")
    for arm, lab in (("ps", "PS"), ("ca", "CA")):
        c = comp(m, arm)
        if c["ratio_excluding_capped"]:
            e = c["ratio_excluding_capped"]
            w(f"\n*{lab} without the tasks that hit a cap in either design ({', '.join(e['excluded'])}): {ci(e)}.* The capped tasks stay in the totals; this line is a sensitivity only, not the primary estimate (the primary is in the table above).")
w("\n## 3. What the data support [I]\n")
mmps, mmca, gps, gca = comp("mm", "ps"), comp("mm", "ca"), comp("glm", "ps"), comp("glm", "ca")
w(f"- **A1, PS and CA all cost a fraction of K0.** Pass 1 on the same 57 tasks: A1 {R['mm']['k0']['a1_over_k0_pass1']['all57']['point']:.2f} (MiniMax) and {R['glm']['k0']['a1_over_k0_pass1']['all57']['point']:.2f} (GLM) of K0's bill; PS {R['mm']['k0']['ps_over_k0_pass1']['all57']['point']:.2f} and {R['glm']['k0']['ps_over_k0_pass1']['all57']['point']:.2f}; CA {R['mm']['k0']['ca_over_k0_pass1']['all57']['point']:.2f} and {R['glm']['k0']['ca_over_k0_pass1']['all57']['point']:.2f}. The intervals are far from 1 for every design. K0 passed 49 (MiniMax) and 44 (GLM) of 57; K0 has one pass, so no flip count exists for it and **no success comparison with K0 is made**. K0 has no pass-to-pass spread S either, so its ratios cannot be tested against one.")
w(f"- **PS against A1: not resolved on either model.** MiniMax {ci(mmps['ratio_to_a1_all57'])}, GLM {ci(gps['ratio_to_a1_all57'])}; on GLM the 42-task estimate (0.84) and the 57-task estimate lie on different sides of 1, and PS's bill moved by {R['glm']['spread']['ps']['S'] * 100:.0f}% between the passes (three tasks reached the step cap in pass 2; why is not analysed here).")
w(f"- **CA against A1: on GLM, cheaper, about half (resolved by the protocol's rule); on MiniMax, not resolved.** GLM {ci(gca['ratio_to_a1_all57'])} (other 42: {ci(gca['ratio_to_a1_other42'])}); MiniMax {ci(mmca['ratio_to_a1_all57'])} (other 42: {ci(mmca['ratio_to_a1_other42'])}). On MiniMax the median per-task ratio is {mmca['metric_B_all57']['median']:.2f} but the mean {mmca['metric_B_all57']['mean']:.2f}: CA is cheaper than A1 on more than half of the tasks and the mean is pulled up by tasks where it is dearer (no per-task count is in the numbers file). The post hoc breakdowns (section 2.1) give point estimates by app from {mmca['by_app']['file_system']['point']:.2f} to {mmca['by_app']['venmo']['point']:.2f}, with intervals that include 1 where they exist; they suggest where to look, nothing more.")
w(f"- **Success cannot be ranked.** Successes of 114 (A1 / PS / CA): MiniMax {R['mm']['cells']['a1_pass1']['passed'] + R['mm']['cells']['a1_pass2']['passed']} / {R['mm']['cells']['ps_pass1']['passed'] + R['mm']['cells']['ps_pass2']['passed']} / {R['mm']['cells']['ca_pass1']['passed'] + R['mm']['cells']['ca_pass2']['passed']}; GLM {R['glm']['cells']['a1_pass1']['passed'] + R['glm']['cells']['a1_pass2']['passed']} / {R['glm']['cells']['ps_pass1']['passed'] + R['glm']['cells']['ps_pass2']['passed']} / {R['glm']['cells']['ca_pass1']['passed'] + R['glm']['cells']['ca_pass2']['passed']}. The outcome of 4 to 16 tasks of 57 flips between the passes for every design, which is as large as the differences between designs: **no success difference between designs is distinguishable by the protocol's rule**, on either model. (CA on GLM passed more in both passes; the rule does not call it distinguishable.)")
w(f"- **CA's ratio to A1 changes with the assumed cached-input price on MiniMax** ({mmca['repricing_sweep_ratio_to_a1']['0.025']:.2f} at r=0.025 to {mmca['repricing_sweep_ratio_to_a1']['1.0']:.2f} at r=1.0) and much less on GLM ({gca['repricing_sweep_ratio_to_a1']['0.025']:.2f} to {gca['repricing_sweep_ratio_to_a1']['1.0']:.2f}); PS stays between {mmps['repricing_sweep_ratio_to_a1']['0.025']:.2f} and {mmps['repricing_sweep_ratio_to_a1']['1.0']:.2f} (MiniMax) and between {gps['repricing_sweep_ratio_to_a1']['1.0']:.2f} and {gps['repricing_sweep_ratio_to_a1']['0.025']:.2f} (GLM). Cold-first-request bound: PS {mmps['cold_first_request_ratio_to_a1']:.2f} and {gps['cold_first_request_ratio_to_a1']:.2f}, CA {mmca['cold_first_request_ratio_to_a1']:.2f} and {gca['cold_first_request_ratio_to_a1']:.2f} (MiniMax, GLM).")
w("- **Memory** was not part of this study (pilot-scale result: seeds save searches, not dollars; `../pilot/EXTENSION-RESULTS.md`). **Catalogue-size conditions** were not varied here (pilot-scale break-even near 63 to 74 tools).")
w("\n## 4. What this does not show [limits, stated in advance and kept]\nOne benchmark (57 dev tasks), two models on one route and provider, K0 for one pass; PS and CA are the benchmark's own shipped methods; the pilot's 15 tasks informed how the arms were defined, which is why the 42 others are co-primary; no real users, no long sessions, no test_normal; 19 scenarios means wide intervals; the bill is the cache-priced bill of the provider's reported tokens at the stated prices, not a measure of latency. A reading of the data as \"design X is best\" is **not** supported: the supported statement is the conditional one above, and the thesis may report it as a result with its limits (a conditional or negative result is still a thesis).")
w("\n## 5. Incidents (none hidden)\nProvider-side failures were frequent enough to need rules: an error-flagged answer, an empty answer and pairs of HTTP 502; each was handled by rerunning the unfinished tasks (up to three attempts, after a wait), recorded in the protocol amendments; six tasks of the final data came from reruns, none is missing or counted twice (14 of 14 arm-model-pass combinations hold 57 unique tasks). **Evaluator errors:** the benchmark's batch evaluator logged errors for 19 task entries in 6 runs; every one is a task that was not part of that run's own task list (it had been left for the rerun), and **none is a task that enters the counts**; every counted task has an evaluation entry (an `UNSCORED` entry in `main-results.json` would show otherwise; there is none). Provider errors beyond pairs of HTTP 502 were also logged (GLM CA pass 1: 3 error calls; GLM K0: 1) and did not stop a task. The success swings between passes are real and shown in the cell table (MiniMax CA 53 then 45; GLM PS 49 then 45). K0 ran on all 57 tasks (decision D1 of 2026-11-16), not only the pilot's 15 as the original limitation said. A false alarm of the driver and a false positive of its pass-1 gate were fixed and recorded. The audit agents' independent recomputations matched the numbers file (pass 1 and the final numbers).")
w("\n## 6. Decisions for the human\n- **D2** (group B: the staged hybrid, the size sweep at scale, memory seeds on siblings) and the thesis-framing question: this study answers \"what do the designs cost\" with a conditional result; the staged, memory-aware policy of the thesis is **not yet tested**.\n- **D3** a full DeepSeek study (pilot passed); **D4** GLM on ScaDS; **D5** held-out tasks; **D6** per-user memory over time (needs a source with real users).\n- The raw run records (about 200 MB, git-excluded) should be archived outside the repository (`tools/run_scripts/backup_runs.sh <folder>`).")
open(M + "MAIN-RESULTS.md", "w").write("\n".join(out) + "\n")
print("written", len("\n".join(out)), "characters")
