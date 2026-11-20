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
    else:
        w("(not run yet)")
w("\n## 3. What the data support [I]\n")
SUPPORT_PLACEHOLDER
open(D + "GROUPB-RESULTS.md", "w").write("\n".join(out) + "\n")
print("written", len("\n".join(out)), "characters")
