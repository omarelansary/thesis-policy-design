"""Pilot P, component 2: per-user tool stores built from A1 run logs (AUTH-082; spec inputs/mp/ref/m3-design.md section 3, V5-R13).
Offline; no model request; no network.

Record rule (V5-R13; as tools/build_memory_seeds_gb.py): a session's record is the ordered list of NON-CORE tools the A1 run EXECUTED through
tools__call (events.jsonl lines with type == "call" and route == "run"; the inner name), in order of first execution. No model call, no
summary, no gold. Open loop: every memory arm reads the same A1 history, so A1 of session k is the comparator for k and history for k+1...
Run records cut by a harness stop or crash (stats.json exception not in (None, "TaskCap")) are dropped, as in the group B builder: the task
was rerun. Exactly one valid record per manifest task is required (two are an error: no silent choice between reruns).

Gate (which records enter the store; m3 section 3 "no runaway, harness exception or step cap"; sweep {any, success}):
- "any":     terminated in ("completed_called", "ended_without_complete"): excludes task_cap (runaway), step_cap, exception, refused_400,
             policy_stop.
- "success": as "any" and evaluation.json says success.
A gated-out or missing session stays in the store as an entry with included = false and no tools, so the history length and the
calendar are explicit; the seed rules count only included entries.
Optional catalogue {name: definition}: each tool gets the SHA-256 of its definition's canonical JSON (for the expiry/catalogue check, V5-R14).

Output: {"kind", "gate", "manifest_sha256", "sources": [per run dir: name and file hashes], "users": {user: [entries]}, "store_sha256"}.
Inputs are read in sorted order, so the same logs give byte-identical stores (tested).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_data as D  # noqa: E402
import mp_resume as RS  # noqa: E402

GATES = ("any", "success")
GOOD_END = ("completed_called", "ended_without_complete")


class StoreError(Exception):
    pass


def read_run_dir(d, arm="a1"):
    """{task: {"tools": [...], "exception", "terminated", "success"}} for the valid (not stopped) records of one A1 run directory.
    Refuses a directory whose stats.json meta.arm is not `arm` (audit S1: a seeded-arm log would turn the open loop into a closed loop)."""
    stats, why = RS.read_stats(d)
    if stats is None:
        if why == "no stats.json":
            return {}                       # a run that was stopped or killed before it recorded anything: no record, nothing to refuse
        raise StoreError(f"{os.path.basename(os.path.normpath(d))}: {why}; quarantine it (the driver renames a torn stats.json)")
    got = (stats.get("meta") or {}).get("arm")
    if got != arm:
        raise StoreError(f"{os.path.basename(os.path.normpath(d))}: meta.arm is {got!r}, not {arm!r}")
    ev_path = os.path.join(d, "evaluation.json")
    evaluation = {}
    if os.path.exists(ev_path):
        with open(ev_path) as f:
            evaluation = json.load(f).get("individual", {})
    tools = {}
    ev_file = os.path.join(d, "events.jsonl")
    if os.path.exists(ev_file):                 # absent when no task ran in this directory
        with open(ev_file) as f:
            for line in f:
                if not line.strip():
                    continue
                e = json.loads(line)
                if e.get("type") != "call" or e.get("route") != "run":
                    continue
                inner = e.get("inner")
                if not inner or "__" not in inner or D.is_core(inner):
                    continue
                lst = tools.setdefault(e["task"], [])
                if inner not in lst:
                    lst.append(inner)
    out = {}
    for t, r in stats.get("tasks", {}).items():
        if r.get("exception") not in (None, "TaskCap"):
            continue
        ev = evaluation.get(t)
        out[t] = {"tools": tools.get(t, []), "exception": r.get("exception"), "terminated": r.get("terminated"),
                  "success": (bool(ev.get("success")) if isinstance(ev, dict) else None), "has_eval": isinstance(ev, dict)}
    return out


def source_entry(d):
    ent = {"run_dir": os.path.basename(os.path.normpath(d))}
    stats, _why = RS.read_stats(d)
    meta = (stats or {}).get("meta") or {}
    ent.update({"arm": meta.get("arm"), "tag": meta.get("tag"), "model": meta.get("model")})
    for fn in ("events.jsonl", "stats.json", "evaluation.json"):
        p = os.path.join(d, fn)
        ent[fn.replace(".", "_") + "_sha256"] = D.sha256_file(p) if os.path.exists(p) else None
    return ent


def collect(run_dirs, tasks_wanted):
    """{task: record} for the manifest's tasks, from all run dirs. Several valid records for one task (a rerun after a kill): the FIRST COMPLETE one counts
    (mp_resume: runs ordered by start time, then name; a record with an evaluation beats one without); the others are returned in `collect.unused`."""
    cands = {}
    for d in RS.ordered_dirs(run_dirs):
        for t, r in read_run_dir(d).items():
            if t in tasks_wanted:
                cands.setdefault(t, []).append((d, r, r.get("has_eval", False)))
    recs, unused = {}, {}
    for t, c in cands.items():
        (d, r, _e), rest = RS.pick_first_complete(c)
        recs[t] = r
        if rest:
            unused[t] = [os.path.basename(os.path.normpath(x[0])) for x in rest]
    collect.unused = unused
    return recs


collect.unused = {}


def gate_ok(rec, gate):
    if gate not in GATES:
        raise ValueError(gate)
    if rec["terminated"] not in GOOD_END:
        return False, f"terminated:{rec['terminated']}"
    if gate == "success" and rec["success"] is not True:
        return False, "not_success" if rec["success"] is False else "no_evaluation"
    return True, "ok"


def build(manifest, run_dirs, gate, catalogue=None, allow_missing=False):
    """The stores (dict, with store_sha256)."""
    wanted = {s["task"] for u in manifest["users"] for s in u["sessions"]}
    recs = collect(run_dirs, wanted)
    missing = sorted(wanted - set(recs))
    if missing and not allow_missing:
        raise StoreError(f"{len(missing)} manifest tasks have no valid A1 record")
    users = {}
    for u in manifest["users"]:
        ents = []
        for s in u["sessions"]:
            r = recs.get(s["task"])
            if r is None:
                ents.append({"k": s["k"], "task": s["task"], "scenario": s["scenario"], "included": False, "reason": "missing", "tools": []})
                continue
            ok, why = gate_ok(r, gate)
            e = {"k": s["k"], "task": s["task"], "scenario": s["scenario"], "included": ok, "reason": why, "tools": r["tools"] if ok else [],
                 "a1_success": r["success"], "a1_terminated": r["terminated"]}
            if catalogue is not None and ok:
                e["schema_sha256"] = {n: (D.sha256_bytes(D.canonical(catalogue[n])) if n in catalogue else None) for n in r["tools"]}
            ents.append(e)
        users[u["user"]] = ents
    body = {"kind": "pilot-P stores (open loop, from A1)", "gate": gate, "manifest_sha256": manifest.get("manifest_sha256"),
            "sources": [source_entry(d) for d in sorted(run_dirs, key=lambda p: os.path.basename(os.path.normpath(p)))],
            "unused_valid_records": dict(sorted(collect.unused.items())),         # a task with several valid records: the first complete one was used (mp_resume)
            "builder_sha256": D.sha256_file(os.path.abspath(__file__)), "users": users}
    return {**body, "store_sha256": D.sha256_bytes(D.canonical(body))}


def write(path, stores):
    body = {k: v for k, v in stores.items() if k != "store_sha256"}
    return D.write_hashed(path, body, "store_sha256")


def history(stores, user, k):
    """Included entries of `user` with session index < k (the store as seen at the start of session k)."""
    return [e for e in stores["users"][user] if e["k"] < k and e["included"]]


def pool_history(stores, k):
    """[(user, entry)] of every user's included entries with index < k (calendar time; no look-ahead)."""
    return [(u, e) for u in sorted(stores["users"]) for e in stores["users"][u] if e["k"] < k and e["included"]]


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--gate", choices=GATES, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--allow-missing", action="store_true")
    a = ap.parse_args()
    with open(a.manifest) as f:
        m = json.load(f)
    assert D.check_hashed(m, "manifest_sha256"), "manifest hash mismatch"
    st = build(m, a.runs, a.gate, allow_missing=a.allow_missing)
    h = write(a.out, st)
    n_inc = sum(e["included"] for es in st["users"].values() for e in es)
    n_all = sum(len(es) for es in st["users"].values())
    print(f"gate {a.gate}: {n_inc} of {n_all} sessions included; store_sha256 {h}")
