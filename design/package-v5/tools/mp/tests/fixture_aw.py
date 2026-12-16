"""Pilot P test fixtures (AUTH-082): a small synthetic AppWorld data root and a loader for the reference simulator.
No real task content, no run data, no model. Deterministic (fixed seed)."""
import json
import os
import random
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MP = os.path.dirname(HERE)
PKG = os.path.dirname(os.path.dirname(MP))
SIM_B = os.path.join(PKG, "inputs", "mp", "ref", "sim_b.py")
sys.path.insert(0, MP)

VOCAB = ("playlist song album artist follow like payment request friend contact file folder note backup message call alarm "
         "library queue rate review export sum total weekly monthly oldest newest").split()
# (app signature, number of scenarios): one big family (alpha) so scheme A has a home with >= n scenarios
FAMILIES = ((("alpha",), 7), (("beta", "gamma"), 4), (("delta",), 2), (("alpha", "delta"), 2))
APIS = {a: [f"{a}.f{i}" for i in range(1, 9)] for a in ("alpha", "beta", "gamma", "delta")}


def _dump(obj, path):
    with open(path, "w") as f:
        json.dump(obj, f)


def make_root(seed=7):
    """Create a synthetic data root; returns (root_dir, n_tasks). 15 scenarios x 3 tasks; train and dev split files."""
    rng = random.Random(seed)
    root = tempfile.mkdtemp(prefix="mp-fixture-")
    data = os.path.join(root, "data")
    ids = []
    si = 0
    for apps, count in FAMILIES:
        for _ in range(count):
            scen = f"s{si:02d}{'abcdef'[si % 6]}"
            si += 1
            base = sorted({x for a in apps for x in rng.sample(APIS[a], 3)})
            topic = rng.sample(VOCAB, 4)
            for j in range(1, 4):
                t = f"{scen}_{j}"
                ids.append(t)
                need = sorted(set(base) | ({rng.choice(APIS[apps[0]])} if rng.random() < 0.5 else set()))
                req = ["supervisor.show_profile", f"{apps[0]}.login"] + need
                instr = " ".join(topic + rng.sample(VOCAB, 5)) + f" for my {rng.choice(VOCAB)}"
                d = os.path.join(data, "tasks", t, "ground_truth")
                os.makedirs(d)
                _dump(req, os.path.join(d, "required_apis.json"))
                _dump({"instruction": instr}, os.path.join(data, "tasks", t, "specs.json"))
    os.makedirs(os.path.join(data, "datasets"))
    rng.shuffle(ids)
    cut = len(ids) * 2 // 3
    for name, part in (("train", ids[:cut]), ("dev", ids[cut:])):
        with open(os.path.join(data, "datasets", f"{name}.txt"), "w") as f:
            f.write("\n".join(sorted(part)) + "\n")
    return root, len(ids)


def load_sim_b(root):
    """Execute the reference simulator's source with its data root pointed at `root` (its module-level load runs on the fixture)."""
    with open(SIM_B) as f:
        src = f.read()
    old = 'ROOT = os.path.expanduser("~/r3-work/aw-root/data/")'
    assert src.count(old) == 1, "reference simulator changed"
    src = src.replace(old, f"ROOT = {os.path.join(root, 'data') + '/'!r}")
    ns = {"__name__": "sim_b_ref", "__file__": SIM_B}
    exec(compile(src, SIM_B, "exec"), ns)
    return ns


def write_run(d, tasks, events=(), evaluation=None, arm="a1"):
    """A synthetic run directory: stats.json {"meta": {"arm", "tag", "model"}, "tasks": {...}}, events.jsonl, evaluation.json."""
    os.makedirs(d, exist_ok=True)
    _dump({"meta": {"arm": arm, "tag": os.path.basename(d), "model": "fixture-model"}, "tasks": tasks}, os.path.join(d, "stats.json"))
    with open(os.path.join(d, "events.jsonl"), "w") as f:
        for e in events:
            f.write(json.dumps(e) + "\n")
    if evaluation is not None:
        _dump({"individual": evaluation}, os.path.join(d, "evaluation.json"))
