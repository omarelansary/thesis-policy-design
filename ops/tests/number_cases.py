#!/usr/bin/env python3
"""Guard for numbers and quotations (RESEARCH-PRINCIPLES rule 13, INT-T-217). Called by map_cases.py; also runs alone.
1. HEADLINE-NUMBERS.json: each headline number is computed again from its data file and must stand in the text exactly like that.
2. Every RESULTS*.md under inputs/rq dated 2026-12-26 or later, and every PROTOCOL*.md dated 2026-12-27 or later, has a section '## Comparable runs'; in results it carries the verdict line of compare_check.py.
3. Every quotation in literature/LIBRARY.md ('> "..." [arXiv id]') stands word for word in the stored abstract."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; RQ = ROOT / "design/package-v5/inputs/rq"


def value(e):
    d = json.load(open(ROOT / e["data"]))
    if "count" in e: return sum(all(str(r[int(k)]) in (v if isinstance(v, list) else [v]) for k, v in e["count"].items()) for r in d)
    for k in e["path"]: d = d[k]
    return d


def check():
    f, n, q = [], 0, 0
    for e in json.load(open(RQ / "HEADLINE-NUMBERS.json")):
        n += 1
        try: s = e.get("format", "{}").format(value(e) * e.get("times", 1))
        except Exception as x: f.append(f"number {e['id']}: cannot be computed ({type(x).__name__} {x})"); continue
        want = e["text"].replace("@", s)
        for d in e["in"]:
            if want not in (ROOT / d).read_text(): f.append(f"number {e['id']}: data gives '{want}', not found in {d}")
    for p in sorted(RQ.rglob("*.md")):
        d = re.search(r"(\d{4}-\d\d-\d\d)", p.name); kind = "r" if p.name.startswith("RESULTS") else "p" if p.name.startswith("PROTOCOL") else ""
        if not d or not kind or d[1] < ("2026-12-26" if kind == "r" else "2026-12-27"): continue
        m = re.search(r"\n## Comparable runs\n(.*?)(?=\n## |\Z)", p.read_text(), re.S)
        if not m: f.append(f"comparison gate: {p.parent.name}/{p.name} has no '## Comparable runs' section")
        elif kind == "r" and "COMPARABLE" not in m[1]: f.append(f"comparison gate: {p.parent.name}/{p.name} shows no verdict of compare_check.py")
    A = json.load(open(RQ / "literature/arxiv.json"))
    for t, i in re.findall(r'^> "(.+)" \[(\d{4}\.\d{5})\]$', (RQ / "literature/LIBRARY.md").read_text(), re.M):
        q += 1
        if t not in A.get(i, {}).get("abs", ""): f.append(f"quotation not in the abstract of {i}: {t[:60]}")
    return f, n, q


if __name__ == "__main__":
    f, n, q = check(); [print("FAIL", x) for x in f]; print(f"{'NUMBERS OK' if not f else 'NUMBERS FAILED'}: {n} headline numbers, {q} quotations, {len(f)} fail"); sys.exit(1 if f else 0)
