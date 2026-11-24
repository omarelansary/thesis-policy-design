"""D5 task-file builder (DRAFT; AUTH-061). Usage: python3 -I d5_tasks.py SPLIT_IDS_FILE OUT_JSON --seed N --chunks K
Reads ONE file of task ids (one per line: the id list of a split, e.g. `datasets/dev.txt`; ids only, never task content), groups the ids by scenario (the part of the id before `_`: a string rule, nothing is opened),
shuffles the scenarios with a seeded generator, deals them into K chunks of nearly equal size and writes {note, seed, split_file_sha256, scenario_order, chunks, tasks} in the format of MAIN-TASKS.json.
Offline preparation: the tests run it on the dev id list only; the id list of a test split is read only when the human has authorized the run. Deterministic: the same file and seed give the same output."""
import argparse
import collections
import hashlib
import json
import random

ap = argparse.ArgumentParser()
ap.add_argument("split_file")
ap.add_argument("out")
ap.add_argument("--seed", type=int, required=True)
ap.add_argument("--chunks", type=int, required=True)
a = ap.parse_args()
raw = open(a.split_file, "rb").read()
ids = [l.strip() for l in raw.decode().splitlines() if l.strip()]
assert len(ids) == len(set(ids)) and all("_" in t for t in ids), "ids must be unique and look like <scenario>_<n>"
sc = collections.OrderedDict()
for t in sorted(ids):
    sc.setdefault(t.split("_")[0], []).append(t)
order = sorted(sc)
random.Random(a.seed).shuffle(order)
chunks = [[] for _ in range(a.chunks)]
for s in order:                                   # each scenario goes to the currently smallest chunk (ties: the first), so scenarios are never split and sizes stay close
    min(chunks, key=len).extend(sc[s])
tasks = [t for c in chunks for t in c]
json.dump(dict(note=f"D5 task file built by d5_tasks.py from a split id list (seed {a.seed}); chunks keep scenarios whole", seed=a.seed, split_file_sha256=hashlib.sha256(raw).hexdigest(),
               scenario_order=order, chunks=chunks, tasks=tasks), open(a.out, "w"), indent=1)
print(f"{len(tasks)} tasks, {len(order)} scenarios, chunk sizes {[len(c) for c in chunks]}")
