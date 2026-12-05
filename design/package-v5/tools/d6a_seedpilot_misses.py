"""D6 agent, P-A Phase G addendum (exploratory; not in protocol D6A-03): where do the seed arms win and lose? Cross-tab, per replicate, of
(gold tool among the offered seeds?) x (arm hit) x (N hit) over non-core sessions, using analyse() of d6a_seedpilot_analyze.py unchanged. Counts only, no per-session output.
Run: ~/r3-work/venv/bin/python design/package-v5/tools/d6a_seedpilot_misses.py DIR"""
import collections
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("an", HERE / "d6a_seedpilot_analyze.py")
an = importlib.util.module_from_spec(spec)
spec.loader.exec_module(an)

if __name__ == "__main__":
    d = pathlib.Path(sys.argv[1])
    U = json.load(open(HERE.parent / "inputs/pilot/local/d6a/seedpilot/units.json", encoding="utf-8"))
    rows = [json.loads(l) for l in open(d / "results.jsonl")]
    out = an.analyse(d, an.load_tools(), rows, U["units"], U["core"])
    print(f"{d.name}: non-core sessions; rows = (gold among the arm's seeds), columns = (N hit, arm hit)")
    for rep, per in out.items():
        for a in "OMXL":
            if a not in per:
                continue
            t = collections.Counter()
            for s, m in per[a].items():
                if m["gold_core"] or s not in per["N"]:
                    continue
                t[(bool(m["gold_in_seeds"]), bool(per["N"][s]["hit"]), bool(m["hit"]))] += 1
            print(f"rep {rep} arm {a}:")
            for g in (True, False):
                n = sum(v for k, v in t.items() if k[0] == g)
                print(f"   gold in seeds={g!s:5s} n={n:3d}: both hit {t[(g, True, True)]:3d}; N miss & arm hit {t[(g, False, True)]:3d}; N hit & arm miss {t[(g, True, False)]:3d}; both miss {t[(g, False, False)]:3d}")
    # run-to-run noise: same session, same arm, two replicates (N and M)
    if 1 in out and 2 in out:
        for a in "NM":
            ids = [s for s, m in out[1][a].items() if not m["gold_core"] and s in out[2][a]]
            flips = sum(out[1][a][s]["hit"] != out[2][a][s]["hit"] for s in ids)
            print(f"replicate disagreement, arm {a}: {flips} of {len(ids)} non-core sessions have a different hit in replicate 1 and 2 ({flips / len(ids):.3f})")
