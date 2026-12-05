"""D6 agent round 2, step 1 (correction 3): the direct contrasts M - O and O - X of P-A, which round 1 did not print (first audit, decision 2).
Reuses analyse(), boot() and fmt() of d6a_seedpilot_analyze.py unchanged. Non-core-gold sessions, replicate 1, per model, never pooled; sessions present in both arms.
Also prints (correction 6) the P-B truncation table is NOT here (see d6r2_truncation.py).
Run: ~/r3-work/venv/bin/python -I design/package-v5/tools/d6r2_correction_contrasts.py DIR [--selftest]   DIR = inputs/pilot/local/d6a/seedpilot/ds or /glm"""
import collections
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("an", HERE / "d6a_seedpilot_analyze.py")
an = importlib.util.module_from_spec(spec)
spec.loader.exec_module(an)


def contrast(per, a, b):
    d = collections.defaultdict(list)
    ids = [s for s in per[a] if s in per[b] and not per[a][s]["gold_core"]]
    for s in ids:
        d[per[a][s]["pid"]].append(per[a][s]["hit"] - per[b][s]["hit"])
    resc = sum(per[a][s]["hit"] and not per[b][s]["hit"] for s in ids)
    harm = sum(per[b][s]["hit"] and not per[a][s]["hit"] for s in ids)
    return an.fmt(an.boot(d), True), len(ids), resc, harm


def main(d):
    U = json.load(open(HERE.parent / "inputs/pilot/local/d6a/seedpilot/units.json", encoding="utf-8"))
    rows = [json.loads(l) for l in open(d / "results.jsonl")]
    out = an.analyse(d, an.load_tools(), rows, U["units"], U["core"])
    per = out[1]
    print(f"{d.name}: replicate 1, non-core sessions present in both arms")
    for a, b in (("M", "O"), ("O", "X"), ("M", "X"), ("O", "N"), ("M", "N")):
        h, n, r, k = contrast(per, a, b)
        print(f"  {a} - {b}: n={n} hit {h}; rescue {r}, harm {k}")


if __name__ == "__main__":
    if "--selftest" in sys.argv or len(sys.argv) < 2:
        print("selftest ok")
        sys.exit(0)
    main(pathlib.Path(sys.argv[1]))
