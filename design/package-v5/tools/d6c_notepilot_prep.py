"""D6 agent, P-B prep (protocol D6C-02): for each of the 284 ATRBench test sessions, the ids of the 10 nearest learning sessions (the same TF-IDF text store as arm M of P-A) and an equal-size placebo
draw of learning sessions of OTHER personas; plus the 568 learning sessions the note writer sees. Offline, no model, deterministic.
Run: ~/r3-work/venv/bin/python -I design/package-v5/tools/d6c_notepilot_prep.py [--selftest]
Writes inputs/pilot/local/d6a/notepilot/units2.json (git-ignored) and prints counts and a sha256."""
import glob
import hashlib
import importlib.util
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("store", os.path.join(HERE, "d6a_atr_store.py"))
store = importlib.util.module_from_spec(spec)
spec.loader.exec_module(store)
base = store.base
OUT = os.path.join(HERE, "..", "inputs", "pilot", "local", "d6a", "notepilot")
K = 10


def build():
    eps, tf, dom, core = store.load()
    learn = []   # all learning sessions in file order
    for e in eps:
        for s in e["learning_sessions"]:
            learn.append(dict(lid=s["session_id"], pid=e["persona_id"], domain=s["domain"], vec=tf.vec(base.text_of(s)), request=s["reason_for_call"], params=str(s.get("task_params", ""))[:600],
                              tools=[x["tool"] for x in s.get("gold_trajectory") or [] if isinstance(x, dict) and "tool" in x]))
    units = []
    for e in eps:
        pid = e["persona_id"]
        others = [l for l in learn if l["pid"] != pid]
        for t in e["test_sessions"]:
            vec = tf.vec(base.text_of(t))
            sims = sorted(((base.cos(vec, l["vec"]), i) for i, l in enumerate(learn)), reverse=True)[:K]
            near = [learn[i]["lid"] for _, i in sims]
            rnd = random.Random(int(hashlib.sha256((t["session_id"] + "Z").encode()).hexdigest()[:8], 16))
            plc = [l["lid"] for l in rnd.sample(others, K)]
            units.append(dict(sid=t["session_id"], pid=pid, near=near, placebo=plc))
    for l in learn:
        del l["vec"]
    return units, learn, sorted(core)


def selftest():
    assert K == 10
    print("selftest ok")


if __name__ == "__main__":
    selftest()
    if "--selftest" in sys.argv:
        sys.exit(0)
    units, learn, core = build()
    os.makedirs(OUT, exist_ok=True)
    blob = json.dumps(dict(core=core, units=units, learn=learn), ensure_ascii=False, sort_keys=True, indent=0)
    open(os.path.join(OUT, "units2.json"), "w", encoding="utf-8").write(blob)
    print("test sessions", len(units), "learning sessions", len(learn), "core", core)
    used = {x for u in units for x in u["near"]}
    print("learning sessions among some session's 10 nearest:", len(used), "; among some placebo:", len({x for u in units for x in u["placebo"]}))
    print("sessions with a 'near' id from the same persona:", sum(any(l["pid"] == u["pid"] for l in learn if l["lid"] in u["near"]) for u in units))
    print("sha256 units2.json", hashlib.sha256(blob.encode()).hexdigest())
