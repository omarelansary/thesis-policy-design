"""D6 agent round 2, step 1 (correction 6): one unit for truncation, for P-A (DeepSeek, GLM) and P-B: the number of non-core sessions in which ANY stored answer of the arm ended at the cap
(finish == 'length'; read-phase cap 4,000 tokens), and the contrasts after excluding sessions truncated in either arm of the pair. Scoring of hits is analyse() of d6a_seedpilot_analyze.py unchanged.
Run: ~/r3-work/venv/bin/python -I design/package-v5/tools/d6r2_truncation.py seedpilot/ds | seedpilot/glm | notepilot/ds   (path under inputs/pilot/local/d6a/)"""
import collections
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("an", HERE / "d6a_seedpilot_analyze.py")
an = importlib.util.module_from_spec(spec)
spec.loader.exec_module(an)
BASE = HERE.parent / "inputs/pilot/local/d6a"


def trunc_flags(rows):
    """{arm: {sid: bool}} replicate 1; a reused arm (step 0, 'reused' = N) copies N's flag."""
    t = collections.defaultdict(dict)
    reused = {}
    for r in rows:
        if r.get("rep", 1) != 1:
            continue
        if r.get("step") == 0 and r.get("reused"):
            reused[(r["arm"], r["sid"])] = r["reused"]
            continue
        t[r["arm"]][r["sid"]] = t[r["arm"]].get(r["sid"], False) or r.get("finish") == "length"
    for (arm, sid), src in reused.items():
        t[arm][sid] = t[src].get(sid, False)
    return t


def boot_diff(per, a, b, ids):
    d = collections.defaultdict(list)
    for s in ids:
        d[per[a][s]["pid"]].append(per[a][s]["hit"] - per[b][s]["hit"])
    return an.fmt(an.boot(d), True)


def main(sub):
    d = BASE / sub
    notes = sub.startswith("notepilot")
    U = json.load(open(BASE / "seedpilot/units.json", encoding="utf-8"))
    units = U["units"]
    if notes:
        for u in units:
            for a in "FGZ":
                u["seeds"][a] = []
        an.ARMS = "NMFGZ"
    rows = [json.loads(l) for l in open(d / "results.jsonl")]
    per = an.analyse(d, an.load_tools(), rows, units, U["core"])[1]
    t = trunc_flags(rows)
    nc = {u["sid"] for u in units if not u["gold_core"]}
    print(f"{sub}: replicate 1; non-core sessions in which any answer of the arm ended at the cap, of the non-core sessions with results")
    for a in an.ARMS:
        if a in per:
            ids = [s for s in per[a] if s in nc]
            print(f"  {a}: {sum(t[a].get(s, False) for s in ids)} of {len(ids)}")
    pairs = (("F", "N"), ("M", "F"), ("F", "Z"), ("M", "N"), ("M", "Z")) if notes else (("M", "N"), ("O", "N"), ("O", "X"), ("M", "X"), ("M", "O"))
    print("contrasts in hit: all sessions present in both arms | excluding sessions truncated in either arm")
    for a, b in pairs:
        if a not in per or b not in per:
            continue
        ids = [s for s in per[a] if s in per[b] and s in nc]
        keep = [s for s in ids if not (t[a].get(s) or t[b].get(s))]
        print(f"  {a} - {b}: n={len(ids)} {boot_diff(per, a, b, ids)} | n={len(keep)} {boot_diff(per, a, b, keep)}")


if __name__ == "__main__":
    if "--selftest" in sys.argv or len(sys.argv) < 2:
        print("selftest ok")
        sys.exit(0)
    main(sys.argv[1])
