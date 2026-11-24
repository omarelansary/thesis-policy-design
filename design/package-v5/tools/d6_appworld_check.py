"""D6 check of AppWorld (AUTH-060): can its data support per-user memory over time? Read-only; train and dev only (the test splits are not opened); no model request. Counts only.
Run: python3 -I design/package-v5/tools/d6_appworld_check.py   (APPWORLD_ROOT overrides ~/r3-work/aw-root)
Uses the ground-truth required APIs of train and dev tasks FOR REPORTING ONLY (an upper bound on what a memory of tool needs could offer); no agent ever sees them."""
import collections
import json
import os
import random

ROOT = os.environ.get("APPWORLD_ROOT", os.path.expanduser("~/r3-work/aw-root")) + "/data/"
core = lambda a: a.split(".", 1)[0] == "supervisor" or a.split(".", 1)[1] == "login"
need, user, scen, dt, split_of = {}, {}, {}, {}, {}
for split in ("train", "dev"):
    for t in open(f"{ROOT}datasets/{split}.txt").read().split():
        sp = json.load(open(f"{ROOT}tasks/{t}/specs.json"))
        need[t] = {a for a in json.load(open(f"{ROOT}tasks/{t}/ground_truth/required_apis.json")) if not core(a)}
        user[t], scen[t], dt[t], split_of[t] = sp["supervisor"]["email"], t.split("_")[0], sp["datetime"], split
T = sorted(need)
by = collections.defaultdict(list)
for t in T:
    by[user[t]].append(t)
print(f"tasks {len(T)}, scenarios {len(set(scen.values()))}, distinct users {len(by)}; tasks per user {dict(sorted(collections.Counter(len(v) for v in by.values()).items()))}")
print(f"users in both train and dev: {sum(1 for v in by.values() if {split_of[t] for t in v} == {'train', 'dev'})}; users with >= 2 tasks: {sum(1 for v in by.values() if len(v) >= 2)} holding {sum(len(v) for v in by.values() if len(v) >= 2)} tasks")
sc = collections.defaultdict(set)
for t in T:
    sc[scen[t]].add(user[t])
print(f"scenarios whose tasks all have different users: {sum(1 for v in sc.values() if len(v) == 3)} of {len(sc)}; scenarios sharing one user: {sum(1 for v in sc.values() if len(v) == 1)}")
print(f"tasks with the fixed datetime 2023-05-18T12:00:00: {sum(1 for t in T if dt[t] == '2023-05-18T12:00:00')} of {len(T)} (no real time order among a user's tasks)")
random.seed(7)


def score(mem_of, label):
    cov, prec, n = [], [], 0
    for t in T:
        mem = mem_of(t)
        if not mem or not need[t]:
            continue
        u = set().union(*[need[x] for x in mem])
        cov.append(len(need[t] & u) / len(need[t])); prec.append(len(need[t] & u) / len(u) if u else 0); n += 1
    print(f"{label:52s} tasks {n:3d} | needed tools already in memory {sum(cov) / n:.2f} | memory tools the task needs {sum(prec) / n:.2f}")


sib = lambda t: [x for x in T if scen[x] == scen[t] and x != t]
usr = lambda t: [x for x in T if user[x] == user[t] and x != t]
rnd = lambda f: (lambda t: random.sample([x for x in T if x != t], len(f(t))) if f(t) else None)
score(sib, "scenario siblings (same template, other users)")
score(rnd(sib), "random tasks, as many as siblings")
score(usr, "the same user's other tasks (any template)")
score(rnd(usr), "random tasks, as many as the user's others")
print("tasks whose same-user other tasks include their own scenario:", sum(1 for t in T if any(scen[x] == scen[t] for x in usr(t))))
