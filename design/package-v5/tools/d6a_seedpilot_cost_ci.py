"""D6 agent, P-A exploratory addendum (NOT in protocol D6A-03, which gave the bill-shaped cost as a point value): paired, persona-clustered bootstrap
intervals for the bill-shaped cost difference per session, and the split of the cost into an output part (5 x completion tokens) and an input part.
Uses analyse() of d6a_seedpilot_analyze.py unchanged; same bootstrap (20 clusters, 2,000 resamples, seed 1). Read-only on the results file.
Run: ~/r3-work/venv/bin/python design/package-v5/tools/d6a_seedpilot_cost_ci.py DIR [--selftest]   DIR = .../seedpilot/ds (or glm)
Reported for r = 0.05 only (r = 0.1 and 0.025 differ by under 1% in the first analysis). Non-core-gold sessions."""
import collections
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("an", HERE / "d6a_seedpilot_analyze.py")
an = importlib.util.module_from_spec(spec)
spec.loader.exec_module(an)
R = 0.05


def out_cost(rows):
    """5 x (completion tokens of both steps) per (sid, arm, rep); reused arms copy N."""
    cell = collections.defaultdict(dict)
    for r in rows:
        cell[(r["sid"], r["arm"], r["rep"])][r["step"]] = r
    res = {}
    for (sid, arm, rep), c in cell.items():
        if 0 in c and c[0].get("reused"):
            c = cell.get((sid, "N", rep), {})
        res[(sid, arm, rep)] = 5 * sum(s["completion_tokens"] for k, s in c.items() if k in (1, 2))
    return res


def paired(per, oc, a, b, rep, scaled, part):
    """dict persona -> list of per-session differences a - b for non-core sessions; part in total|output|input"""
    key = f"cost250_{R}" if scaled else f"cost{R}"
    d = collections.defaultdict(list)
    for s, ma in per[a].items():
        if s not in per[b] or ma["gold_core"]:
            continue
        mb = per[b][s]

        def val(m, arm):
            tot = m[key]
            o = oc[(s, arm, rep)]
            return tot if part == "total" else (o if part == "output" else tot - o)
        d[ma["pid"]].append(val(ma, a) - val(mb, b))
    return d


def selftest():
    rows = [dict(sid="s", arm="N", rep=1, step=1, completion_tokens=10), dict(sid="s", arm="N", rep=1, step=2, completion_tokens=4),
            dict(sid="s", arm="M", rep=1, step=0, reused="N")]
    oc = out_cost(rows)
    assert oc[("s", "N", 1)] == 70 and oc[("s", "M", 1)] == 70
    print("selftest ok")


if __name__ == "__main__":
    selftest()
    if "--selftest" in sys.argv or len(sys.argv) < 2:
        sys.exit(0)
    d = pathlib.Path(sys.argv[1])
    U = json.load(open(HERE.parent / "inputs/pilot/local/d6a/seedpilot/units.json", encoding="utf-8"))
    rows = [json.loads(l) for l in open(d / "results.jsonl")]
    out = an.analyse(d, an.load_tools(), rows, U["units"], U["core"])
    oc = out_cost(rows)
    print(f"{d.name}: paired bill-shaped cost difference per non-core session, r={R}; measured tokens | definitions scaled to 250 tokens; mean (95% interval, persona-clustered bootstrap)")
    base_cost = {}
    for rep, per in out.items():
        for a, b in (("O", "N"), ("M", "N"), ("X", "N"), ("L", "N"), ("O", "X"), ("M", "X")):
            if a not in per or b not in per:
                continue
            for part in ("total", "output", "input"):
                cells = []
                for scaled in (False, True):
                    cells.append(an.fmt(an.boot(paired(per, oc, a, b, rep, scaled, part)), True).replace("(", "(").replace(" to ", " to "))
                print(f"rep {rep} {a}-{b} {part:6s}: {cells[0]:>34s} | {cells[1]:>34s}")
            n = [m[f"cost{R}"] for s, m in per[b].items() if not m["gold_core"]]
            print(f"    (cost of {b} per non-core session: {sum(n) / len(n):.0f})")
