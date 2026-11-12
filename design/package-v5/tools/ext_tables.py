"""Rewrites the tables of design/package-v5/inputs/pilot/EXTENSION-RESULTS.md (between the TABLES markers) from ext-results.json and pilot-results.json.
Run after ext_analyze.py: python3 -I design/package-v5/tools/ext_tables.py"""
import json

P = "design/package-v5/inputs/pilot/"
r = json.load(open(P + "ext-results.json"))
pr = json.load(open(P + "pilot-results.json"))["models"]
LABEL = [("ks30", "KS-30 (30 declared, oracle-complete)"), ("ks60", "KS-60"), ("ks120", "KS-120"), ("ks250", "KS-250"),
         ("ps", "PS, benchmark predicted subset"), ("a1m", "A1M, A1 + sibling memory seeds (10 sibling tasks)"),
         ("ca", "CA, benchmark ReAct code agent, no tools"), ("a1r2", "A1, repeat run"), ("car2", "CA, repeat run"), ("psr2", "PS, repeat run"), ("a1mr2", "A1M, repeat run"),
         ("a1x", "A1M, cross-scenario seeds (12 tasks of scenarios 2 to 5)")]


def fmt(x):
    return "n/a" if not x else (f"{x['point']:.2f} ({x['low']:.2f} to {x['high']:.2f})" if x.get("low") is not None else f"{x['point']:.2f}")


out = []
for m, name in (("mm", "MiniMax-M3"), ("glm", "GLM-5.3")):
    k0, a1 = pr[m]["k0"], pr[m]["a1"]
    out.append(f"\n**{name}** (ratio = arm bill / baseline bill, ratio of totals on the same tasks; scenario-bootstrap interval in brackets, flagged unreliable throughout: 2 to 5 clusters)\n")
    out.append("| Arm | Tasks | Bill | Ratio to K0 | Ratio to A1 | Success | Requests per task | Cached share |\n|---|---|---|---|---|---|---|---|")
    out.append(f"| K0, all 469 declared (pilot) | 15 | ${k0['spend']:.3f} | 1 | {k0['spend'] / a1['spend']:.2f} | {k0['passed']} / 15 | {k0['requests_per_task']:.1f} | {k0['cached_share']:.2f} |")
    out.append(f"| A1, fixed surface (pilot, first run) | 15 | ${a1['spend']:.3f} | {a1['spend'] / k0['spend']:.2f} | 1 | {a1['passed']} / 15 | {a1['requests_per_task']:.1f} | {a1['cached_share']:.2f} |")
    for arm, lab in LABEL:
        v = r[m].get(arm)
        if v:
            out.append(f"| {lab} | {v['tasks']} | ${v['spend']:.3f} | {fmt(v.get('ratio_vs_k0'))} | {fmt(v.get('ratio_vs_a1'))} | {v['passed']} / {v['tasks']} | {v['requests_per_task']:.1f} | {v['cached_share']:.2f} |")
    rows = [(a, r[m][a]["repeat"]) for a in ("a1r2", "car2", "psr2", "a1mr2") if a in r[m] and "repeat" in r[m][a]]
    if rows:
        out.append("\nRun-to-run variation (the repeat against the first run, same tasks):\n\n| Arm | Success first / repeat | Tasks that flipped | Bill ratio repeat / first | Per-task bill ratio range |\n|---|---|---|---|---|")
        for a, rp in rows:
            first = r[m][rp["first_run"]]["passed"] if rp["first_run"] in r[m] else pr[m][rp["first_run"]]["passed"]
            out.append(f"| { {'a1r2': 'A1', 'car2': 'CA', 'psr2': 'PS', 'a1mr2': 'A1M'}[a] } | {first} / {r[m][a]['passed']} | {rp['flips']} of {r[m][a]['tasks']} | {rp['ratio_second_over_first']['point']:.2f} | {rp['per_task_ratio_min_max'][0]:.2f} to {rp['per_task_ratio_min_max'][1]:.2f} |")
    sw = r[m].get("sweep")
    if sw:
        out.append(f"\nKS sweep, bill of KS-N over A1's: {', '.join(f'{n} tools {v:.2f}' for n, v in sorted(sw['ratio_ks_over_a1_by_size'].items(), key=lambda kv: int(kv[0])))}; interpolated crossing of 1: {sw['breakeven_size']} tools.")
tbl = "\n".join(out)
doc = open(P + "EXTENSION-RESULTS.md").read()
if "<!--TABLES-->" in doc:
    a, rest = doc.split("<!--TABLES-->", 1)
    _, b = rest.split("<!--/TABLES-->", 1)
    doc = a + "<!--TABLES-->" + tbl + "\n<!--/TABLES-->" + b
else:
    i = doc.index("## 2. Results [O]\n") + len("## 2. Results [O]\n")
    j = doc.index("\n**KS sweep, MiniMax")
    doc = doc[:i] + "<!--TABLES-->" + tbl + "\n<!--/TABLES-->\n" + doc[j:]
open(P + "EXTENSION-RESULTS.md", "w").write(doc)
print(tbl)
