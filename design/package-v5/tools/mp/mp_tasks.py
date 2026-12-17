"""Pilot P, component 5 (part): the run lists and seed-plan loading of the harness copy (AUTH-082). Offline; no model request.
- write_task_file(): the task list of one run (`{"tasks": [...]}` as the harness reads it), user by user in session order, with each task's session index
  `k` and the manifest hash. Seeded arms normally run sessions k >= 1 (session 0 has no history: no block, identical to A1's).
- load_offers(): the seed plan of component 3 for one arm as {task: [tool names]}, after checking the plan's own hash against the one the run was given.
  A task of a seeded arm that is neither in the plan nor a first session (k = 0) is refused: a later session must never run unseeded by accident.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_data as D  # noqa: E402


def task_ids(manifest, k_min=0):
    out = []
    for u in manifest["users"]:
        for s in u["sessions"]:
            if s["k"] >= k_min:
                out.append((s["task"], s["k"]))
    return out


def write_task_file(path, manifest, k_min=0):
    if not D.check_hashed(manifest, "manifest_sha256"):
        raise ValueError("the manifest hash does not match its content")
    pairs = task_ids(manifest, k_min)
    body = {"kind": "pilot-P task file", "manifest_sha256": manifest["manifest_sha256"], "k_min": k_min,
            "tasks": [t for t, _ in pairs], "k": {t: k for t, k in pairs}}
    with open(path, "w") as f:
        json.dump(body, f, indent=1, sort_keys=True)
        f.write("\n")
    return body


def load_offers(plan_path, arm, expected_sha, task_doc, m=None):
    """Returns ({task: [names]}, {task: k}). Raises ValueError on any mismatch."""
    with open(plan_path) as f:
        plan = json.load(f)
    if not D.check_hashed(plan, "seeds_sha256"):
        raise ValueError("the seed plan's hash does not match its content")
    if str(plan["seeds_sha256"]).lower() != str(expected_sha).lower():
        raise ValueError("the seed plan is not the one named by --seed-plan-sha256")
    if m is not None and plan.get("m") != m:
        raise ValueError(f"the plan was made for m = {plan.get('m')}, the run was given --m {m}")
    if arm not in plan["arms"]:
        raise ValueError(f"arm {arm} is not in the seed plan (arms: {sorted(plan['arms'])})")
    if task_doc.get("manifest_sha256") != plan.get("manifest_sha256"):
        raise ValueError("the task file and the seed plan come from different manifests")
    offers = {}
    for r in plan["sessions"]:
        if r["task"] in offers:
            raise ValueError(f"task {r['task']} appears twice in the seed plan")
        offers[r["task"]] = list(r["offers"][arm])
    ks = task_doc.get("k") or {}
    for t in task_doc["tasks"]:
        if t not in offers and ks.get(t) != 0:
            raise ValueError(f"task {t} is not in the seed plan and is not a first session: it would run unseeded")
    return offers, ks


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="write the task file of one run from a manifest (components 1 and 5)")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--k-min", type=int, default=0, help="first session index to include (seeded arms: 1; session 0 has no history)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.manifest) as f:
        man = json.load(f)
    body = write_task_file(a.out, man, a.k_min)
    print(f"{len(body['tasks'])} tasks (k >= {a.k_min}); manifest_sha256 {body['manifest_sha256']}")
