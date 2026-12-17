"""A FAKE harness for the driver tests (no AppWorld, no model, no network): it writes run directories in the format of v5_pilot_mp.py and obeys a script of directives,
one per invocation. Test-only. Directives (JSON list in the file named by FAKE_SCRIPT; the position is kept in FAKE_SCRIPT + '.idx'):
  rc (exit code, default 0); valid (how many of the given tasks to complete, default all); no_eval (write no evaluation.json: a run killed before its evaluation);
  fail (task ids with an exception); unplaceable (task ids recorded as SeedUnplaceable); hold (write HOLD.json). An exhausted script means: everything succeeds."""
import argparse
import datetime
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import mp_data as D  # noqa: E402
import mp_resources as RES  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tag")
ap.add_argument("--arm")
ap.add_argument("--runs-root", default="")
ap.add_argument("--ledger", default="")
ap.add_argument("--ids", nargs="*", default=[])
ap.add_argument("--seed-plan-sha256", default="")
ap.add_argument("--task-file", default="")
a, _unknown = ap.parse_known_args()
state = os.environ["FAKE_STATE"]
runs = a.runs_root or os.path.join(state, "runs")
lock = None
try:
    lock = RES.hold_lock(os.path.join(os.path.dirname(runs), "harness.lock"))       # the real rule: one harness process at a time
except RES.LockBusy:
    sys.exit(99)
script, idx = [], 0
sp = os.environ.get("FAKE_SCRIPT")
if sp and os.path.exists(sp):
    script = json.load(open(sp))
    ip = sp + ".idx"
    idx = int(open(ip).read()) if os.path.exists(ip) else 0
dv = script[idx] if idx < len(script) else {}
if sp and os.path.exists(sp) and not dv.get("sticky"):
    open(sp + ".idx", "w").write(str(idx + 1))
rc = dv.get("rc", 0)
tasks_all = D.load_tasks(os.environ["FAKE_ROOT"])
d = os.path.join(runs, a.tag)
os.makedirs(os.path.join(d, "trace"))
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
json.dump({"started": now, "arm": a.arm}, open(os.path.join(d, "run-meta.json"), "w"))
tmap, ev, n_valid = {}, {}, 0
limit = dv.get("valid", len(a.ids))
ledger = os.path.join(os.path.dirname(runs), "ledger-mock.jsonl" if "--mock" in sys.argv else "ledger.jsonl")
if not os.path.exists(ledger):
    open(ledger, "w").write(json.dumps({"kind": "init"}) + "\n")
if rc == 6:
    ids = []
else:
    ids = a.ids
for i, t in enumerate(ids):
    if t in dv.get("fail", []):
        tmap[t] = {"exception": "RuntimeError", "terminated": "exception", "spend": 0.0}
        continue
    if t in dv.get("unplaceable", []):
        tmap[t] = {"exception": "SeedUnplaceable", "seeds_dropped": ["x__y"], "spend": 0.0}
        continue
    if n_valid >= limit:
        break
    n_valid += 1
    tmap[t] = {"exception": None, "terminated": "completed_called", "spend": 0.01, "n_seeds": 0 if a.arm == "a1" else 2, "seeds_called": []}
    ev[t] = {"success": True}
    with open(os.path.join(d, "trace", "calls.jsonl"), "a") as f:
        for r in range(3):
            f.write(json.dumps({"task": t, "status": "ok", "prompt": 1000, "cached": 0 if r == 0 else 900, "completion": 50, "latency_s": 2.0 + r, "cost": 0.0001, "computed_cost": 0.0001,
                                "provider": "Inferact vLLM", "tools_sha": "abc123abc123", "reasoning_tokens": 10, "usage": {"prompt_tokens": 1000, "completion_tokens": 50}}) + "\n")
    if a.arm == "a1":
        with open(os.path.join(d, "events.jsonl"), "a") as f:
            for n in sorted(tasks_all[t]["need"])[:3]:
                f.write(json.dumps({"task": t, "type": "call", "route": "run", "inner": n}) + "\n")
    with open(ledger, "a") as f:
        f.write(json.dumps({"kind": "pending", "id": f"{a.tag}-{i}", "est": 0.01}) + "\n")
        f.write(json.dumps({"kind": "done", "id": f"{a.tag}-{i}", "spend": 0.01}) + "\n")
json.dump({"meta": {"arm": a.arm, "mock": True, "tag": a.tag, "seed_plan_sha256": a.seed_plan_sha256 or None}, "tasks": tmap}, open(os.path.join(d, "stats.json"), "w"))
if not dv.get("no_eval"):
    json.dump({"individual": ev, "per_task_errors": {}}, open(os.path.join(d, "evaluation.json"), "w"))
if dv.get("hold") or rc == 5:
    json.dump({"ts": now, "run": a.tag, "reason": "fake hold"}, open(os.path.join(os.path.dirname(runs), "HOLD.json"), "w"))
sys.exit(rc)
