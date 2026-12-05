"""D6 agent, P-A prep (protocol D6A-03): builds the 284 units with the seeds of each arm. Offline, no model. Deterministic.
Run: python3 -I design/package-v5/tools/d6a_seedpilot_prep.py [--selftest]
Writes inputs/pilot/local/d6a/seedpilot/units.json (git-ignored) and prints a summary (counts, empty-seed arms, sha256 of units.json).
Arms: N no seeds; O own_dom_append m=3; M mix_text m=3 (label-free); X placebo (pool_dom_eq, one draw per session); L own_freq m=3. Seeds are non-core only."""
import collections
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
OUT = os.path.join(HERE, "..", "inputs", "pilot", "local", "d6a", "seedpilot")
ARMS = {"O": "own_dom_append", "M": "mix_text", "X": "pool_dom_eq", "L": "own_freq"}
M = 3


def build():
    eps, tf, dom, core = store.load()
    units = []
    for e in eps:
        pid = e["persona_id"]
        own = [store.Sess(base.gold_set(s), s["domain"], tf.vec(base.text_of(s)), i, s["reason_for_call"]) for i, s in enumerate(e["learning_sessions"])]
        pool = [store.Sess(base.gold_set(s), s["domain"], tf.vec(base.text_of(s)), i, s["reason_for_call"]) for f in eps if f["persona_id"] != pid for i, s in enumerate(f["learning_sessions"])]
        for ti, t in enumerate(e["test_sessions"]):
            gold = t["labels"]["task_success"]["required_actions"][0]["tool"]
            vec = tf.vec(base.text_of(t))
            seeds = {"N": []}
            for arm, pol in ARMS.items():
                rnd = random.Random(int(hashlib.sha256((t["session_id"] + arm).encode()).hexdigest()[:8], 16))
                seeds[arm] = store.offer(pol, own, t["domain"], vec, pool, core, M, rnd, t.get("reason_for_call", t.get("instruction", "")))
            units.append(dict(sid=t["session_id"], pid=pid, domain=t["domain"], instr=t["instruction"], gold=gold, gold_core=gold in core, seeds=seeds))
    return units, sorted(core)


def selftest():
    assert M == 3 and set(ARMS) == {"O", "M", "X", "L"}
    print("selftest ok")


if __name__ == "__main__":
    selftest()
    if "--selftest" in sys.argv:
        sys.exit(0)
    units, core = build()
    os.makedirs(OUT, exist_ok=True)
    blob = json.dumps(dict(core=core, units=units), ensure_ascii=False, sort_keys=True, indent=0)
    open(os.path.join(OUT, "units.json"), "w", encoding="utf-8").write(blob)
    print("units", len(units), "core", core, "gold in core", sum(u["gold_core"] for u in units))
    for arm in ("N", "O", "M", "X", "L"):
        sizes = collections.Counter(len(u["seeds"][arm]) for u in units)
        hit = sum(u["gold"] in u["seeds"][arm] for u in units)
        print(f"arm {arm}: seed-list sizes {dict(sorted(sizes.items()))}; gold among seeds in {hit} of {len(units)} sessions")
    same = sum(1 for u in units if all(u["seeds"][a] == u["seeds"]["O"] for a in ("M", "X")))
    print("sessions where O, M and X have identical seeds:", same)
    print("sha256 units.json", hashlib.sha256(blob.encode()).hexdigest())
