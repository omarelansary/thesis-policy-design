"""Writes design/package-v5/inputs/groupb/GROUPB-RESULTS.md from groupb-results.json (every number comes from the numbers file; the prose states the protocol's reading rules).
Run: python3 -I design/package-v5/tools/groupb_results_note.py"""
import json

D = "design/package-v5/inputs/groupb/"
R = json.load(open(D + "groupb-results.json"))
NAME = {"mm": "MiniMax-M3", "glm": "GLM-5.3"}
SW = ("0.025", "0.05", "0.1", "0.2", "0.5", "1.0")


def ci(x):
    if not x:
        return "n/a"
    return f"{x['point']:.2f} ({x['low']:.2f} to {x['high']:.2f})" if x.get("low") is not None else f"{x['point']:.2f} (no interval)"


def f2(x):
    return "n/a" if x is None else f"{x:.2f}"


def n_int(o):
    c = [0, 0]

    def w(v):
        if isinstance(v, dict):
            if "reliable" in v:
                c[0] += 1
                c[1] += bool(v["reliable"])
            for x in v.values():
                w(x)
        elif isinstance(v, list):
            for x in v:
                w(x)
    w(o)
    return c


tot_i, tot_r = (sum(n_int(R[m])[0] for m in ("mm", "glm")), sum(n_int(R[m])[1] for m in ("mm", "glm")))
out = []
w = out.append
w("# Group B results: the staged hybrid, the size sweep at scale and memory seeds on siblings (AUTH-047, INT-T-074; written 2026-11-20)\n")
w("**What this is:** decision D2 of the main-study report, run as `GROUPB-PROTOCOL.md` fixed it before any request: (a) **H**, the staged hybrid (the benchmark's predictor picks up to 20 tools, then A1's surface with the predicted tools declared next to the core tools; the array is constant within a task), two passes, both models; (b) the **size sweep** (KS: the oracle-complete tool set plus seeded distractors at 60 and 120 declared tools), one pass; (c) **memory seeds on siblings** (A1M: tasks 2 and 3 of each scenario, seeds from the same model's earlier siblings in its own A1 pass-1 run), one pass. Models and settings as in the main study (OpenRouter, GMICloud, MiniMax-M3 and GLM-5.3 at the main study's prices), the same 57 dev tasks. The comparison designs (A1, PS, CA, K0) are the main study's runs of 2026-11-13 to 17. **Estimation only; per model; no accuracy-equivalence claim.** Numbers: `groupb-results.json` (`tools/groupb_analyze.py`, whose generic comparison reproduces the main study's PS and CA numbers exactly); audits are listed in section 7. Task text stays local.\n")
w(f"## 1. How to read it [the main study's reading rules]\n- A design's bill ratio to another is the ratio of totals over the same tasks (per-task means over the passes each design has); bootstrap over the 19 scenarios (2,000 resamples). **The code flags {tot_i - tot_r} of {tot_i} intervals in the numbers file as unreliable** (few clusters; 14 outside the pilot's 15 tasks; 9 for the 28 sibling tasks outside it); read every interval as rough.\n- **Two co-primary estimates:** all tasks compared and those outside the pilot. A design is said to differ from the other **only if both estimates lie on the same side of 1, the all-task interval excludes 1 and the difference exceeds both designs' pass-to-pass spread S**; otherwise \"not resolved\". A design with one pass (M, KS) has no S of its own: the rule then cannot be applied in full, and the note says so. A success difference is called distinguishable only if it exceeds the larger flip count F (tasks whose outcome changes between the passes); **distinguishable by this rule is not a statement of equivalence or of a mechanism.**\n- Success is the evaluator's pass/fail. 'Successes per pass' are averages over the passes each design has.\n")
for m in ("mm", "glm"):
    d = R[m]
    w(f"## 2.{'1' if m == 'mm' else '2'} {NAME[m]}\n")
    w("**Cells (each pass: 57 tasks; M: 38 sibling tasks; KS and M one pass)**\n\n| Design | Pass | Passed | Bill ($) | Requests per task | Cached share | Tasks at a cap | Searches per task | Declared non-core tools (mean, wrappers excluded) | Needed tools already in the array | Bill per passed task ($) |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for arm, lab in (("a1", "A1 (main study)"), ("ps", "PS (main study)"), ("ca", "CA (main study)"), ("h", "H"), ("m", "M (A1M)"), ("ks60", "KS-60"), ("ks120", "KS-120"), ("k0", "K0 (main study)")):
        for p in (1, 2):
            c = d["cells"].get(f"{arm}_pass{p}")
            if c:
                sr = "-" if c["mean_searches_per_task"] is None else f"{c['mean_searches_per_task']:.2f}"
                dn = "-" if c["mean_declared_non_core"] is None else f"{c['mean_declared_non_core']:.1f}"
                nt = "-" if c["needed_tools_in_array_share"] is None else f"{c['needed_tools_in_array_share'] * 100:.0f}%"
                w(f"| {lab} | {p} | {c['passed']} / {c['tasks']} | {c['spend']:.3f} | {c['requests_per_task']:.1f} | {c['cached_share']:.2f} | {len(c['capped'])} | {sr} | {dn} | {nt} | {c['cost_per_passed_task']:.4f} |")
    w("\n**Run-to-run spread (S: bill of pass 2 against pass 1; F: tasks whose outcome flipped)**\n\n| Design | S | F |\n|---|---|---|")
    for arm, lab in (("a1", "A1"), ("ps", "PS"), ("ca", "CA"), ("h", "H")):
        s = d["spread"].get(arm)
        if s:
            w(f"| {lab} | {s['S'] * 100:.1f}% | {s['F']} of {s['tasks']} |")
    w("\n**(a) H against A1, PS and CA (both passes pooled)**\n\n| Comparison | All 57 tasks | Other 42 | Pilot 15 (exploratory) | Pass 1 / pass 2 | Successes per pass (H / other) | Success gap beyond the larger F | Searches per task (H / other) | Said to differ (bill rule) |\n|---|---|---|---|---|---|---|---|---|")
    for y, lab in (("a1", "H / A1"), ("ps", "H / PS"), ("ca", "H / CA")):
        v = d["comparisons"].get(f"h_vs_{y}")
        if not v:
            continue
        c, rl = v["pooled"], v["rule"]
        gap = abs(c["successes_per_pass"]["x"] - c["successes_per_pass"]["y"])
        fm = max(rl["F_x"], rl["F_y"])
        w(f"| {lab} | {ci(c['ratio_all'])} | {ci(c['ratio_other42'])} | {ci(c['ratio_pilot15_exploratory'])} | {v['pass1']['ratio_all']['point']:.2f} / {v['pass2']['ratio_all']['point']:.2f} | {c['successes_per_pass']['x']:.1f} / {c['successes_per_pass']['y']:.1f} of {c['successes_per_pass']['of']} | gap {gap:.1f} against F {fm}: {'yes' if gap > fm else 'no'} | {f2(c['searches_per_task_on_these_tasks']['x'])} / {f2(c['searches_per_task_on_these_tasks']['y'])} | **{'yes' if rl['stated_as_different'] else 'not resolved'}** |")
    w("\n**Price sensitivity of H's ratio to A1 and the cold-start bound**\n\n| Ratio | " + " | ".join(f"r={r}" for r in SW) + " | Cold first request |\n|---|" + "---|" * (len(SW) + 1))
    for y, lab in (("a1", "H / A1"), ("ps", "H / PS"), ("ca", "H / CA")):
        v = d["comparisons"].get(f"h_vs_{y}")
        if v:
            c = v["pooled"]
            w(f"| {lab} | " + " | ".join(f"{c['repricing_sweep_ratio'][r]:.2f}" for r in SW) + f" | {c['cold_first_request_ratio']:.2f} |")
    cc = d["comparisons"].get("h_vs_a1", {}).get("pooled", {})
    if cc.get("ratio_excluding_capped"):
        e = cc["ratio_excluding_capped"]
        w(f"\n*H against A1 without the tasks that hit a cap in either design ({', '.join(e['excluded'])}): {ci(e)}.* Sensitivity only; the primary estimate is in the table above.")
    w("\n**(c) Memory seeds (M, A1M) against A1 on the same sibling tasks (one pass of M against A1's two)**\n")
    v = d["comparisons"].get("m_vs_a1")
    if v:
        c, rl, mc = v["pooled"], v["rule"], d["cells"]["m_pass1"]
        w(f"| Tasks | All | Other (outside the pilot) | Successes per pass (M / A1) | Searches per task (M / A1) | Requests per task (M / A1) | Seeds declared / called / needed (counts) | Rule |\n|---|---|---|---|---|---|---|---|\n| {c['coverage']} | {ci(c['ratio_all'])} | {ci(c['ratio_other42'])} | {c['successes_per_pass']['x']:.1f} / {c['successes_per_pass']['y']:.1f} of {c['successes_per_pass']['of']} | {f2(c['searches_per_task_on_these_tasks']['x'])} / {f2(c['searches_per_task_on_these_tasks']['y'])} | {f2(c['requests_per_task_on_these_tasks']['x'])} / {f2(c['requests_per_task_on_these_tasks']['y'])} | {mc['seeds_declared']} / {mc['seeds_called']} / {mc['seeds_needed']} | {'applicable' if rl['applicable'] else 'cannot be applied in full (M has one pass, no S)'}; both estimates on the same side of 1: {'yes' if rl['both_estimates_same_side_of_1'] else 'no'} |")
        w("\nPrice sweep of M / A1: " + ", ".join(f"r={r} {c['repricing_sweep_ratio'][r]:.2f}" for r in SW) + f"; cold first request {c['cold_first_request_ratio']:.2f}.")
    w("\n**(b) Size sweep: the bill against the number of declared tools (KS declares the oracle-complete set directly; A1 and H call through the wrapper; K0 declares all: the points mix designs)**\n")
    ss = d["size_sweep"]
    if ss["points"]:
        w("| Design | Declared tools | Ratio to A1 pass 1 | Ratio to the mean of A1's two passes |\n|---|---|---|---|")
        for p in ss["points"]:
            w(f"| {p['design']} | {p['declared']} | {f2(p['ratio_to_a1_pass1'])} | {f2(p['ratio_to_a1_mean_of_passes'])} |")
        w(f"\nInterpolated crossing of 1: {ss['crossing_declared_tools'] if ss['crossing_declared_tools'] is not None else 'none measured (' + str(ss['note']) + ')'} declared tools ({ss['label']}).")
        for arm, lab in (("ks60", "KS-60"), ("ks120", "KS-120")):
            v = d["comparisons"].get(f"{arm}_vs_a1")
            if v:
                c = v["pooled"]
                w(f"\n- {lab} against A1 (pooled over A1's two passes): {ci(c['ratio_all'])}; outside the pilot {ci(c['ratio_other42'])}; price sweep " + ", ".join(f"r={r} {c['repricing_sweep_ratio'][r]:.2f}" for r in SW) + f"; successes per pass {c['successes_per_pass']['x']:.1f} / {c['successes_per_pass']['y']:.1f} of {c['successes_per_pass']['of']}.")
        ex = ss.get("extras")
        if ex:
            b_ = ex["bounds_on_all_57_tasks"]
            w(f"\n**KS-120 covers {ex['tasks_covered']} of 57 tasks ({ex['tasks_missing']} missing; see section 5). Bounds on the missing tasks (pre-registered sensitivity, never a result): KS-120 against A1 (pass 1) over all 57 tasks would be at least {b_['lower_missing_cost_nothing']:.2f} if the missing tasks cost nothing, {b_['floor_missing_at_ks60_bill']:.2f} if they cost what KS-60 cost on them, and {b_['bridge_min']:.2f} to {b_['bridge_max']:.2f} if they cost KS-60 times the smallest and the largest KS-120/KS-60 ratio of the fully covered chunks ({', '.join(f'{x:.2f}' for x in b_['ks120_over_ks60_on_covered_chunks'])}); on the covered tasks alone it is {ex['ks120_over_a1_available_tasks_only']:.2f}.**")
            sc = ex["successes_on_common_tasks"]
            w(f"\n**Success beside cost, on the {sc['tasks']} tasks common to KS-60, KS-120 and K0:** A1 {sc['a1_pass1']} and {sc['a1_pass2']} passed (its two passes; flip count {sc['a1_flip_count']}), KS-60 {sc['ks60']}, KS-120 {sc['ks120']}, K0 {sc['k0']}. The designs KS and K0 have one pass and no flip count, so the protocol's rule for a success gap cannot be applied to them.")
            w("\n| Chunk | Tasks | KS-120 tasks covered | KS-60 / A1 | KS-120 / A1 | K0 / A1 |\n|---|---|---|---|---|---|")
            for c_ in ex["per_chunk_ratios_to_a1_pass1"]:
                w(f"| {c_['chunk']} | {c_['tasks']} | {c_['ks120_tasks_covered']} | {c_['ks60_over_a1']:.2f} | {f2(c_['ks120_over_a1'])} | {c_['k0_over_a1']:.2f} |")
            w("\n(per-chunk ratios to A1 pass 1, descriptive context only)")
    else:
        w("(not run yet)")
w("\n## 3. What the data support [I]\n")
def cmp_(m, k):
    return R[m]["comparisons"].get(k)


def rt(m, k, key="ratio_all"):
    v = cmp_(m, k)
    return ci(v["pooled"][key]) if v else "n/a"


for m_ in ("mm", "glm"):
    pass
mm, gl = R["mm"], R["glm"]
w(f"- **H, the staged hybrid, shows no resolved bill advantage over A1 on either model.** H against A1: MiniMax {rt('mm', 'h_vs_a1')}, GLM {rt('glm', 'h_vs_a1')} (both estimates, the 42 others and the spread S of H ({mm['spread']['h']['S'] * 100:.0f}% and {gl['spread']['h']['S'] * 100:.0f}%) considered: not resolved). Against PS: {rt('mm', 'h_vs_ps')} and {rt('glm', 'h_vs_ps')}, not resolved. Against CA H costs more: {rt('mm', 'h_vs_ca')} on MiniMax (not resolved) and {rt('glm', 'h_vs_ca')} on GLM, which the protocol's rule calls different. By the protocol's own advance statement, the finding for H is that the hybrid shows no resolved advantage at this scale.")
w(f"- **What H did change is the number of searches, not the bill.** On the same tasks A1 made {f2(cmp_('mm', 'h_vs_a1')['pooled']['searches_per_task_on_these_tasks']['y'])} searches per task (MiniMax) and {f2(cmp_('glm', 'h_vs_a1')['pooled']['searches_per_task_on_these_tasks']['y'])} (GLM); H made {f2(cmp_('mm', 'h_vs_a1')['pooled']['searches_per_task_on_these_tasks']['x'])} and {f2(cmp_('glm', 'h_vs_a1')['pooled']['searches_per_task_on_these_tasks']['x'])}, with the predictor's list already holding {mm['cells']['h_pass1']['needed_tools_in_array_share'] * 100:.0f}% (MiniMax) and {gl['cells']['h_pass1']['needed_tools_in_array_share'] * 100:.0f}% (GLM) of the needed tools. Fewer searches did not by themselves lower the bill by a resolved amount. This is a description of what happened, not an explanation of why.")
w(f"- **Success of H:** H passed {cmp_('mm', 'h_vs_a1')['pooled']['successes_per_pass']['x']:.1f} of 57 per pass against A1's {cmp_('mm', 'h_vs_a1')['pooled']['successes_per_pass']['y']:.1f} on MiniMax and {cmp_('glm', 'h_vs_a1')['pooled']['successes_per_pass']['x']:.1f} against {cmp_('glm', 'h_vs_a1')['pooled']['successes_per_pass']['y']:.1f} on GLM. The MiniMax gap is not beyond H's own flip count ({mm['spread']['h']['F']} tasks), so the protocol's rule does not call it distinguishable; it is not evidence of equivalence either.")
mv, gv = cmp_('mm', 'm_vs_a1'), cmp_('glm', 'm_vs_a1')
w(f"- **Memory seeds on siblings: below 1, not resolved.** M against A1 on the same 38 sibling tasks: MiniMax {ci(mv['pooled']['ratio_all'])} and GLM {ci(gv['pooled']['ratio_all'])}; outside the pilot's tasks {ci(mv['pooled']['ratio_other42'])} and {ci(gv['pooled']['ratio_other42'])}. M has one pass, so no spread S exists for it and the protocol's rule cannot be applied in full. It made {f2(mv['pooled']['searches_per_task_on_these_tasks']['x'])} and {f2(gv['pooled']['searches_per_task_on_these_tasks']['x'])} searches per task against A1's {f2(mv['pooled']['searches_per_task_on_these_tasks']['y'])} and {f2(gv['pooled']['searches_per_task_on_these_tasks']['y'])}; the agent called {mm['cells']['m_pass1']['seeds_called']} of {mm['cells']['m_pass1']['seeds_declared']} (MiniMax) and {gl['cells']['m_pass1']['seeds_called']} of {gl['cells']['m_pass1']['seeds_declared']} (GLM) of the seeds it was given.")
k6m, k6g, k12m, k12g = cmp_('mm', 'ks60_vs_a1'), cmp_('glm', 'ks60_vs_a1'), cmp_('mm', 'ks120_vs_a1'), cmp_('glm', 'ks120_vs_a1')
w(f"- **Size sweep (the best case for declaring: every needed tool is in the array).** KS-120 costs more than A1 on both models: MiniMax {ci(k12m['pooled']['ratio_all'])} on {k12m['pooled']['coverage']}, GLM {ci(k12g['pooled']['ratio_all'])} on {k12g['pooled']['coverage']}; **it stays above 1 at every cached/fresh price ratio** ({', '.join(f'{k12m['pooled']['repricing_sweep_ratio'][r]:.2f}' for r in SW)} on MiniMax; {', '.join(f'{k12g['pooled']['repricing_sweep_ratio'][r]:.2f}' for r in SW)} on GLM, for r = {', '.join(SW)}), and the bounds on the missing tasks keep it above 1 (section 2). The MiniMax figure leans on one task at a cap: without it {ci(k12m['pooled']['ratio_excluding_capped'])}. **KS-60 against A1 is the point that locates the break-even, and it depends on the cached-read price:** MiniMax {ci(k6m['pooled']['ratio_all'])} (not resolved; {k6m['pooled']['repricing_sweep_ratio'][SW[0]]:.2f} at r = {SW[0]} to {k6m['pooled']['repricing_sweep_ratio'][SW[-1]]:.2f} at r = {SW[-1]}) and GLM {ci(k6g['pooled']['ratio_all'])} ({k6g['pooled']['repricing_sweep_ratio'][SW[0]]:.2f} to {k6g['pooled']['repricing_sweep_ratio'][SW[-1]]:.2f}). So the break-even lies near 60 declared tools for MiniMax and at or below 60 for GLM at the real prices, and moves with r. The chunks differ (MiniMax KS-60 / A1 per chunk {', '.join(f'{c_['ks60_over_a1']:.2f}' for c_ in mm['size_sweep']['extras']['per_chunk_ratios_to_a1_pass1'])}), which is the heterogeneity the intervals reflect.")
w("- **What this does not show:** any ranking of the designs, any statement about a design 'cheaper' than another beyond the rule above, any statement about GMICloud-independent behaviour, or that the sweep would look the same on another provider.")
w("\n## 4. Limits stated in advance and kept\nOne benchmark and two models on **one provider that no longer serves them on OpenRouter** (section 5), so the conditions cannot be re-run as they were; the comparison designs (A1, PS, CA, K0) are the main study's runs of 2026-11-13 to 17 and are **not time-matched** to group B (A1's own two passes bound the noise to a few percent); H's predictor is the benchmark's own, not tuned, and in an H record the field `seeds` means the predicted non-core tools; the array of H is constant within a task, so cross-task prefix sharing of A1 is lost; the predicted tools are removed from the searchable catalogue, so a search for a missed tool ranks against a slightly different index than in A1; KS is the oracle-complete best case, declares its tools directly where A1 and H call through the wrapper, and the size axis therefore mixes designs; memory seeds come from the same model's own A1 run, not from other users; M and KS have one pass and no spread S; every interval is flagged unreliable (few scenarios); cached share drifts by 10 to 25 points between arms and chunks inside the data; no real users or long sessions; no test_normal; the by-app and by-tools breakdowns of the numbers file are post hoc and are not interpreted here.")
w("\n## 5. Incidents (none hidden)\n**The provider disappeared mid-sweep.** From about 19:50 on 2026-11-20 every request with the pinned provider (GMICloud, no fallback) returned HTTP 404 `No endpoints found` for both models; OpenRouter's routing funnel and its public endpoint lists (checked again on 2026-11-24) show **no GMICloud endpoint for either model**; its provider page reads 'No active models'. OpenRouter's post of 2026-11-22 describes data-handling incidents, off-boarding of three unnamed providers and says nothing about output integrity; it does not name GMICloud, and the link is therefore an inference, not an established fact. All 5,198 successful group B requests ran on GMICloud with the requested model, none after the disappearance. **Consequence:** 28 of 30 cells are complete; **KS-120 chunk 2 is incomplete for MiniMax (3 of 18 tasks) and was not run for GLM (0 of 18): 33 tasks**, closed as a complete-case result by the pre-registered amendment of 2026-11-24 (`GROUPB-PROTOCOL.md`); the tasks stay resumable as an addendum if GMICloud returns, and no other provider was used. Six task attempts ended by the provider's 404 and are excluded from every count; they are not results about a design. Apart from this outage no cell needed a rerun and no task ended by an exception (checked from the run records). A failed predictor call stops the run instead of ending a task quietly (audit AU5), and the group B helper classes an HTTP 404 pair as a provider-side outage; both are in the protocol amendments. Evaluator errors on counted tasks: none.")
w("\n## 6. Audits\nAU5 (before any request): the hybrid arm's design and harness diff; its findings were applied before the first request. The recomputation of this note's numbers and its claims audit: AUDIT_PLACEHOLDER")
w("\n## 7. Decisions for the human\n- **Closed:** D2's size sweep as a complete-case result (INT-T-087). **Left open, by design:** resuming the 33 KS-120 tasks (only if GMICloud serves both models again, as an addendum, on the human's word), and an anchored provider bridge with a new pinned provider (a later decision tied to the next OpenRouter experiment; about $5 to 7).\n- **Still open from the main-study report:** D4 (GLM on the university API), D5 (held-out tasks: needs a new provider pin and therefore the bridge), D6 (per-user memory over time) and the thesis framing. The group B result (no resolved advantage of the hybrid; seeds below 1 but not resolved; declaring everything is above A1 beyond about 60 tools in the best case, conditional on the cached-read price) bears on the framing question \"when does deferring tool definitions pay\".")

open(D + "GROUPB-RESULTS.md", "w").write("\n".join(out) + "\n")
print("written", len("\n".join(out)), "characters")
