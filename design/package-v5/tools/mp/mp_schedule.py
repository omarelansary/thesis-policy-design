"""Pilot P: the per-task order of the seeded arms (rule R1 of INT-T-156, "yes to the two fairness rules"; audit RV-0030 S10). Offline; no model request.
Whichever arm of a task runs later could otherwise get a warm first request (the head of the prompt is shared by all arms). The primary bill prices request 1
as uncached in every arm (mp_analysis); this module also RANDOMISES the order of the seeded arms for every task, seeded and recorded, so that no arm is
systematically later. A1 may stay first (the open-loop store needs A1's sessions before the seeded arms run); `a1_first` is recorded.
- make_schedule(manifest, arms, seed): {task: [arms in order]} for every measured session (k >= 1); each task's permutation comes from its own stream
  (sha256 of manifest hash, seed and task), so it does not depend on the other tasks or on their order. Hashed (schedule_sha256).
- waves(schedule): wave j = the arm each task runs in position j; {j: {arm: [tasks]}}. A run of the harness takes one arm and one task file, so the
  waves are run in order j = 0, 1, ..., one harness run per (wave, arm) with that wave's task file.
- write_wave_task_files(out_dir, manifest, schedule): one task file per (wave, arm) in the format of mp_tasks.write_task_file (plus the schedule hash).
The schedule is a pre-run record: its hash goes into the pre-registration with the manifest and the seed plan. It does not choose arms or settings.
"""
import hashlib
import json
import os
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_data as D  # noqa: E402


def _rng(manifest_sha, seed, task):
    return random.Random(int.from_bytes(hashlib.sha256(f"{manifest_sha}|{seed}|{task}".encode()).digest()[:8], "big"))


def make_schedule(manifest, arms, seed):
    if not D.check_hashed(manifest, "manifest_sha256"):
        raise ValueError("the manifest hash does not match its content")
    arms = sorted(arms)
    if len(set(arms)) != len(arms) or not arms:
        raise ValueError("arms must be a non-empty list without repeats")
    if "a1" in arms:
        raise ValueError("a1 is not part of the shuffle: it runs first (open-loop store) and is recorded as such")
    order = {}
    for u in manifest["users"]:
        for s in u["sessions"]:
            if s["k"] >= 1:
                perm = list(arms)
                _rng(manifest["manifest_sha256"], seed, s["task"]).shuffle(perm)
                order[s["task"]] = perm
    body = {"kind": "pilot-P arm-order schedule", "manifest_sha256": manifest["manifest_sha256"], "seed": seed, "arms": arms, "a1_first": True, "order": order}
    return {**body, "schedule_sha256": D.sha256_bytes(D.canonical(body))}


def check(schedule):
    if not D.check_hashed(schedule, "schedule_sha256"):
        raise ValueError("the schedule hash does not match its content")
    for t, perm in schedule["order"].items():
        if sorted(perm) != schedule["arms"]:
            raise ValueError(f"{t}: the order is not a permutation of the arms")
    return True


def waves(schedule):
    check(schedule)
    out = {}
    for t, perm in schedule["order"].items():
        for j, a in enumerate(perm):
            out.setdefault(j, {}).setdefault(a, []).append(t)
    return {j: {a: out[j][a] for a in sorted(out[j])} for j in sorted(out)}


def position_balance(schedule):
    """{arm: [number of tasks in which the arm runs at position j]}: how far from balanced the realised order is (reporting)."""
    n = len(schedule["arms"])
    cnt = {a: [0] * n for a in schedule["arms"]}
    for perm in schedule["order"].values():
        for j, a in enumerate(perm):
            cnt[a][j] += 1
    return cnt


def write_wave_task_files(out_dir, manifest, schedule):
    """Files `wave{j}-{arm}.json`; returns {(j, arm): (path, sha256)}. Refuses a schedule of another manifest."""
    if schedule["manifest_sha256"] != manifest["manifest_sha256"]:
        raise ValueError("the schedule was made for another manifest")
    k_of = {s["task"]: s["k"] for u in manifest["users"] for s in u["sessions"]}
    os.makedirs(out_dir, exist_ok=True)
    out = {}
    for j, by_arm in waves(schedule).items():
        for a, tasks in by_arm.items():
            body = {"kind": "pilot-P task file", "manifest_sha256": manifest["manifest_sha256"], "k_min": 1, "wave": j, "arm": a,
                    "schedule_sha256": schedule["schedule_sha256"], "tasks": tasks, "k": {t: k_of[t] for t in tasks}}
            path = os.path.join(out_dir, f"wave{j}-{a}.json")
            with open(path, "w") as f:
                json.dump(body, f, indent=1, sort_keys=True)
                f.write("\n")
            out[(j, a)] = (path, D.sha256_file(path))
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--arms", nargs="+", required=True, help="the seeded arms (not a1)")
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True, help="the schedule JSON")
    ap.add_argument("--task-files", default=None, help="folder for the per-wave task files")
    a = ap.parse_args()
    with open(a.manifest) as f:
        man = json.load(f)
    sch = make_schedule(man, a.arms, a.seed)
    with open(a.out, "w") as f:
        json.dump(sch, f, indent=1, sort_keys=True)
        f.write("\n")
    print(f"{len(sch['order'])} tasks, arms {sch['arms']}, schedule_sha256 {sch['schedule_sha256']}")
    print("tasks per arm and position:", position_balance(sch))
    if a.task_files:
        for (j, arm), (p, h) in sorted(write_wave_task_files(a.task_files, man, sch).items()):
            print(f"  wave {j} {arm}: {p} sha256 {h}")
