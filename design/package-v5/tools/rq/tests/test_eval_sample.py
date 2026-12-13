#!/usr/bin/env python3
"""Offline test of tools/rq/eval_sample.py on synthetic ids (and, when readable, the real test_challenge id list: ids only). Prints ALL OK."""
import collections, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import eval_sample as S

ids = [f"{s:07x}_{k}" for s in range(0x100000, 0x100000 + 60) for k in (1, 2, 3)]
ABL = ("pol_noexp", "pol_noctl", "pol_fixcfg")
d = S.draw(ids, 12345, 30, 10, 10, 2, ("a1", "pol", "bsf"), ABL)
assert d["G"] == 30 and len(d["sample_tasks"]) == 90 and d["units"] == 90 * 2 * 3 + 30 * 2 * 3, d["units"]
cnt = collections.Counter(S.scenario_of(t) for t in d["sample_tasks"]); assert set(cnt.values()) == {3} and len(cnt) == 30      # whole scenarios only
d2 = S.draw(ids, 12345, 30, 10, 10, 2, ("a1", "pol", "bsf"), ABL); assert d2["sha256_of_draw"] == d["sha256_of_draw"]            # deterministic
assert S.draw(ids, 999, 30)["sample_scenarios"] != d["sample_scenarios"]                                                          # seed matters
big = S.draw(ids, 12345, 45); assert big["sample_scenarios"][:30] == d["sample_scenarios"], "a larger G must extend the smaller sample (prefix)"
assert d["ablation_scenarios"] == d["sample_scenarios"][:10]
for u in d["schedule"]:
    if u["arm"].startswith("pol_"): assert S.scenario_of(u["task"]) in set(d["ablation_scenarios"])
seq = [(u["tranche"], u["pass"]) for u in d["schedule"]]; assert seq == sorted(seq)                                              # tranche order, pass-major inside
per = collections.defaultdict(set)
for u in d["schedule"]: per[(u["task"], u["pass"])].add(u["arm"])
assert all({"a1", "pol", "bsf"} <= v for v in per.values())
pos = collections.defaultdict(list)
for i, u in enumerate(d["schedule"]): pos[(u["task"], u["pass"])].append(i)
assert all(max(v) - min(v) == len(v) - 1 for v in pos.values())                                                                    # arms of one task-pass are adjacent
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "a.txt"); open(p, "w").write("frozen"); s1 = S.derive_seed([p]); open(p, "w").write("frozen2"); assert S.derive_seed([p]) != s1
    q = os.path.join(td, "ids.txt"); open(q, "w").write("\n".join(ids) + "\n"); assert S.read_ids(q) == ids
    open(q, "w").write("a_1\na_1\n")
    try: S.read_ids(q); raise SystemExit("duplicates must be refused")
    except ValueError: pass
try: S.draw(ids, 1, 61); raise SystemExit("G above the scenario count must be refused")
except ValueError: pass
real = os.path.expanduser("~/r3-work/aw-root-tn/data/datasets/test_challenge.txt")
if os.path.exists(real):
    r = S.read_ids(real); o, t = S.permutation(r, 20261213)
    assert len(r) == 417 and len(o) == 139 and all(len(v) == 3 for v in t.values())
    assert len(S.draw(r, 20261213, 139, 0, 20, 1, ("a1",))["sample_tasks"]) == 417
print("ALL OK")
