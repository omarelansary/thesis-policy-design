"""API-granular catalogue subsets for the break-even band (AUTH-037 Stage 0; no model request; counts only).
App-granular subsets cannot reach 10 to 30 definitions with usable task counts (STAGE0-OFFLINE-RESULTS section 3). At API granularity a declared subset
of REAL definitions can: here, greedily the most frequently needed non-core APIs of train and dev, counting the tasks all of whose needed APIs are covered.
These subsets are ORACLE-selected (every declared definition is needed by some task), so the distractors are all relevant and search difficulty is atypical:
they test the cost side of the break-even on real tasks, not search under realistic confusability. Core = supervisor APIs and logins (always declared).
Run: python3 -I design/package-v5/tools/api_subset_sweep.py
"""
import collections
import json
import os

DATA = os.path.expanduser("~/r3-work/aw-root/data")


def is_core(n):
    app, rest = n.split("__", 1)
    return app == "supervisor" or rest == "login"


ids = []
for sp in ("train", "dev"):
    ids += [(sp, l.strip()) for l in open(f"{DATA}/datasets/{sp}.txt") if l.strip()]
need = {t: {r.replace(".", "__") for r in json.load(open(f"{DATA}/tasks/{t}/ground_truth/required_apis.json"))} for _, t in ids}
need = {t: {n for n in v if not is_core(n)} for t, v in need.items()}
freq = collections.Counter(n for v in need.values() for n in v)
order = [n for n, _ in sorted(freq.items(), key=lambda x: (-x[1], x[0]))]
print(f"{len(freq)} distinct non-core APIs are needed by some of the {len(ids)} train and dev tasks")
print("declared non-core definitions (greedy by frequency; core always declared in addition) -> tasks fully covered")
for budget in (10, 20, 30, 40, 60, 80, len(order)):
    chosen = set(order[:budget])
    ok = [t for t in need if need[t] <= chosen]
    dev = [t for sp, t in ids if sp == "dev" and need[t] <= chosen]
    print(f"  {min(budget, len(order)):3d} definitions: tasks {len(ok):3d} ({len({t.split('_')[0] for t in ok}):2d} scenarios; dev {len(dev):2d})")
