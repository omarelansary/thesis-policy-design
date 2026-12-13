#!/usr/bin/env python3
"""WS5 (RQ programme): data-root switch and task-file validation for the policy harness `tools/v5_policy.py`. Pure Python, standard library only, offline.

Splits:
  dev            default. Task ids must be in <aw_root>/data/datasets/dev.txt.      Data root: aw_root (train/dev install).
  train          Task ids must be in <aw_root>/data/datasets/train.txt.             Data root: aw_root.
  test_challenge Held-out. Data root: test_root (default ~/r3-work/aw-root-tn). Task ids must come from a FROZEN task file whose sha256 is passed on the
                 command line and must equal the file's hash; every id must be listed in <test_root>/data/datasets/test_challenge.txt (an id list, never task content),
                 and no id may be a dev or train id. Nothing under <root>/data/tasks/ is opened here.
Dev and train tasks can never run in held-out mode, and held-out ids never in dev/train mode (checked in both directions).
Only id lists and the task file are read."""
import hashlib, json, os, pathlib

SPLITS = ("dev", "train", "test_challenge")
DEFAULT_AW_ROOT = os.path.expanduser("~/r3-work/aw-root")
DEFAULT_TEST_ROOT = os.path.expanduser("~/r3-work/aw-root-tn")
HELDOUT_REFUSED_ARMS = ("a1s", "a1sp", "ks", "a1m")      # arms that read the task's ground truth (oracle information) or a memory file: never on held-out tasks


class SplitError(Exception):
    pass


def sha256_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def read_ids(path):
    try:
        return [l.strip() for l in open(path) if l.strip()]
    except OSError as e:
        raise SplitError(f"cannot read the id list {path} ({type(e).__name__})") from None


def resolve_split(split, task_file, task_file_sha256=None, ids=None, limit=None, aw_root=DEFAULT_AW_ROOT, test_root=DEFAULT_TEST_ROOT):
    """Returns {"split", "data_dir", "ids", "allowed", "task_file_sha256", "heldout"} or raises SplitError. `ids` (a subset of the task file) and `limit` as in the pilot harness."""
    if split not in SPLITS:
        raise SplitError(f"unknown split {split!r}")
    heldout = split == "test_challenge"
    try:
        raw = open(task_file, "rb").read()
        doc = json.loads(raw)
    except Exception as e:  # noqa: BLE001
        raise SplitError(f"the task file cannot be read ({type(e).__name__})") from None
    got = hashlib.sha256(raw).hexdigest()
    allowed = doc.get("tasks") if isinstance(doc, dict) else None
    if not isinstance(allowed, list) or not allowed or not all(isinstance(t, str) and t for t in allowed):
        raise SplitError("the task file needs a non-empty list of task id strings under the key 'tasks'")
    if len(set(allowed)) != len(allowed):
        raise SplitError("the task file lists a task id twice")
    if task_file_sha256 and task_file_sha256.lower() != got:
        raise SplitError(f"the task file hash {got} does not match the hash given on the command line {task_file_sha256}")
    if heldout and not task_file_sha256:
        raise SplitError("held-out mode needs --task-file-sha256 (the hash of the frozen task file)")
    aw_data, test_data = pathlib.Path(aw_root) / "data", pathlib.Path(test_root) / "data"
    dev, train = set(read_ids(aw_data / "datasets" / "dev.txt")), set(read_ids(aw_data / "datasets" / "train.txt"))
    if heldout:
        pool = set(read_ids(test_data / "datasets" / "test_challenge.txt"))
        bad = [t for t in allowed if t not in pool]
        if bad:
            raise SplitError(f"{len(bad)} task ids of the task file are not in test_challenge.txt (first: {bad[0]})")
        leak = [t for t in allowed if t in dev or t in train]
        if leak:
            raise SplitError(f"{len(leak)} task ids of the task file are dev or train tasks (first: {leak[0]}); they cannot run in held-out mode")
        data_dir = test_data
    else:
        pool = dev if split == "dev" else train
        bad = [t for t in allowed if t not in pool]
        if bad:
            raise SplitError(f"{len(bad)} task ids are not in {split}.txt (first: {bad[0]}); {'train tasks need --split train' if split == 'dev' and bad[0] in train else 'held-out ids cannot run here'}")
        try:
            held = set(read_ids(test_data / "datasets" / "test_challenge.txt"))
        except SplitError:
            held = set()
        if any(t in held for t in allowed):
            raise SplitError("a task id of the task file is a test_challenge id; held-out tasks run only with --split test_challenge")
        data_dir = aw_data
    sel = list(ids) if ids else list(allowed)
    extra = [t for t in sel if t not in set(allowed)]
    if extra:
        raise SplitError(f"not in the task file: {extra[:5]}")
    if limit:
        sel = sel[:limit]
    return {"split": split, "data_dir": str(data_dir), "ids": sel, "allowed": list(allowed), "task_file_sha256": got, "heldout": heldout}


def make_task_file(path, tasks, note, **extra):
    """Writes a task file (JSON) with the ids as given and returns its sha256; used to freeze a held-out sample or to make a train pilot sample."""
    doc = {"note": note, **extra, "tasks": list(tasks)}
    txt = json.dumps(doc, indent=1) + "\n"
    pathlib.Path(path).write_text(txt)
    return hashlib.sha256(txt.encode()).hexdigest()


def seeded_scenario_sample(ids, n_scenarios, seed):
    """A seeded, scenario-clustered subset: scenarios = id without the `_N` suffix; all tasks of the drawn scenarios, in the original order. Ids only."""
    import random
    scen = sorted({t.rsplit("_", 1)[0] for t in ids})
    pick = set(random.Random(seed).sample(scen, min(n_scenarios, len(scen))))
    return [t for t in ids if t.rsplit("_", 1)[0] in pick]


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="validate a task file for a split (reads id lists only)")
    ap.add_argument("--split", default="dev", choices=SPLITS)
    ap.add_argument("--task-file", required=True)
    ap.add_argument("--task-file-sha256")
    ap.add_argument("--aw-root", default=DEFAULT_AW_ROOT)
    ap.add_argument("--test-root", default=DEFAULT_TEST_ROOT)
    a = ap.parse_args()
    try:
        r = resolve_split(a.split, a.task_file, a.task_file_sha256, aw_root=a.aw_root, test_root=a.test_root)
    except SplitError as e:
        raise SystemExit(f"REFUSED: {e}")
    print(json.dumps({k: (v if k not in ("ids", "allowed") else len(v)) for k, v in r.items()}))
