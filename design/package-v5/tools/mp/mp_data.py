"""Pilot P (seeded memory on A1; AUTH-082): shared data helpers. Offline; no model request; no network.

Loads the AppWorld TRAIN and DEV task pool only (never test_normal or test_challenge): task id, scenario, instruction, and the
non-core required APIs (ground truth; used for the assignment habit of scheme B2, for the oracle arm and for scoring only).
Tool names use the harness form `app__api` everywhere (events.jsonl and the tools array use it); AppWorld's own form is `app.api`.
Name order for every tie-break is `api_key` (the AppWorld dotted form), so orderings match the offline simulator
(inputs/mp/ref/sim_b.py), which works on dotted names.
"""
import hashlib
import json
import os

SPLITS = ("train", "dev")          # the only splits this pilot may read (AUTH-082; AUTH-078 item 3)
FORBIDDEN_SPLITS = ("test_normal", "test_challenge")


def default_root():
    return os.environ.get("APPWORLD_ROOT", os.path.expanduser("~/r3-work/aw-root"))


def to_harness(dotted):
    app, api = dotted.split(".", 1)
    return f"{app}__{api}"


def app_of(name):
    return name.split("__", 1)[0]


def api_key(name):
    """Sort key: the AppWorld dotted form (app.api)."""
    app, api = name.split("__", 1)
    return f"{app}.{api}"


def is_core(name):
    app, api = name.split("__", 1)
    return app == "supervisor" or api == "login"


def load_tasks(root=None, splits=SPLITS):
    """{task_id: {"split", "scen", "instr", "need": frozenset of non-core harness names}} for the given splits (train/dev only)."""
    for s in splits:
        if s in FORBIDDEN_SPLITS or s not in SPLITS:
            raise ValueError(f"split {s!r} is not allowed in pilot P (train and dev only)")
    data = os.path.join(root or default_root(), "data")
    out = {}
    for split in splits:
        with open(os.path.join(data, "datasets", f"{split}.txt")) as f:
            ids = f.read().split()
        for t in ids:
            with open(os.path.join(data, "tasks", t, "specs.json")) as f:
                sp = json.load(f)
            with open(os.path.join(data, "tasks", t, "ground_truth", "required_apis.json")) as f:
                req = json.load(f)
            need = frozenset(n for n in (to_harness(a) for a in req) if not is_core(n))
            out[t] = {"split": split, "scen": t.split("_")[0], "instr": sp["instruction"], "need": need}
    return out


def canonical(obj):
    """Canonical JSON bytes: the form every hash in pilot P is taken over."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def pool_digest(tasks):
    """Hash of the task pool as the generator sees it (ids, scenarios, need sets)."""
    return sha256_bytes(canonical([[t, tasks[t]["scen"], sorted(tasks[t]["need"], key=api_key)] for t in sorted(tasks)]))


def write_hashed(path, obj, hash_field):
    """Write obj with obj[hash_field] = sha256 of the canonical JSON of obj without that field; return the hash."""
    body = {k: v for k, v in obj.items() if k != hash_field}
    h = sha256_bytes(canonical(body))
    with open(path, "w") as f:
        json.dump({**body, hash_field: h}, f, indent=1, sort_keys=True)
        f.write("\n")
    return h


def check_hashed(obj, hash_field):
    body = {k: v for k, v in obj.items() if k != hash_field}
    return sha256_bytes(canonical(body)) == obj.get(hash_field)
