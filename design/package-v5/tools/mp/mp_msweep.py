"""Pilot P: what other numbers of offered seeds (m) would have covered (INT-T-157: "3 is not a hard cap ... just save aside the value for analysis"). Offline; no model request; no network.
REPORTING ONLY, like `gate_sweep`: nothing here picks a value of m for the run. m = 3 is the number of seeds OFFERED per session; it is not a limit on the tools a task may use
(the tools array stays A1's two wrappers, so the agent finds any other tool by search); the run logs seeds offered, seeds called, tools found by search beyond the seeds and the
distinct tools used (task records: `seeds`, `seeds_called`, `found_beyond_seeds`, `used_beyond_seeds`, `distinct_noncore_used`).
sweep(): the seed rules are applied with a huge cap, so each arm's FULL ranked list for every measured session is known from the store; for k = 1, 2, ... the report gives
  - seeds offered (mean of min(k, list length)),
  - coverage of the GOLD need (share of the needed non-core tools in the first k of the list, over sessions with a need),
  - hit rate (share of sessions with at least one needed tool among the first k),
  - precision (share of the offered seeds that were needed),
  - and, when run directories are given, coverage of the tools the agent actually EXECUTED in that arm (observed use; seeds included), so the report says what a different m
    would have put in front of the agent for the tools it really used.
Arms with a deterministic ranking only (own_naive, own_gate, own_task, plc_pool); the random and the oracle arm have no ranking to sweep.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_data as D  # noqa: E402
import mp_resume as RS  # noqa: E402
import mp_seed_rules as R  # noqa: E402
import mp_store as ST  # noqa: E402

BIG = 10 ** 6
RANKED_RULES = ("own_naive", "own_gate", "own_task", "plc_pool")


def full_lists(manifest, stores, tasks, catalogue, arms=None, seed=0):
    """{arm: {task: ranked list}} with no cap, for the arms whose rule ranks tools."""
    spec = {a: (R.ARMS.get(a) or R.OPTIONAL_ARMS[a]) for a in (arms or list(R.ARMS) + [x for x in R.OPTIONAL_ARMS if x != "m_plc_fam"])}
    spec = {a: v for a, v in spec.items() if v[0] in RANKED_RULES}
    plan = R.plan_seeds(manifest, stores, tasks, catalogue, BIG, spec, seed)
    return {a: {r["task"]: list(r["offers"][a]) for r in plan["sessions"]} for a in spec}


def observed_use(arm, run_dirs):
    """{task: set of non-core tools executed in the arm's valid record}, read with the store builder's own rule."""
    s = RS.settle(run_dirs)
    out = {}
    for t, d in s["valid"].items():
        out[t] = set(ST.read_run_dir(d, arm).get(t, {}).get("tools", []))
    return out


def sweep(manifest, stores, tasks, catalogue, arms=None, kmax=None, seed=0, observed=None):
    """{arm: [{"k", "seeds_offered", "gold_coverage", "hit_rate", "precision", "observed_coverage"} ...]}; `observed` = {arm: {task: set}}."""
    lists = full_lists(manifest, stores, tasks, catalogue, arms, seed)
    measured = [s["task"] for u in manifest["users"] for s in u["sessions"] if s["k"] >= 1]
    out = {}
    for arm, by_task in lists.items():
        top = max((len(v) for v in by_task.values()), default=0)
        K = min(top, kmax) if kmax else top
        rows = []
        for k in range(1, max(K, 1) + 1):
            offered, cov, hit, prec, ocov = [], [], [], [], []
            for t in measured:
                got = by_task.get(t, [])[:k]
                need = set(tasks[t]["need"])
                offered.append(len(got))
                if need:
                    cov.append(len(need & set(got)) / len(need))
                    hit.append(1.0 if need & set(got) else 0.0)
                if got:
                    prec.append(len(need & set(got)) / len(got))
                used = (observed or {}).get(arm, {}).get(t)
                if used:
                    ocov.append(len(used & set(got)) / len(used))
            mean = lambda x: (sum(x) / len(x)) if x else None  # noqa: E731
            rows.append({"k": k, "seeds_offered": mean(offered), "gold_coverage": mean(cov), "hit_rate": mean(hit), "precision": mean(prec), "observed_coverage": mean(ocov)})
        out[arm] = rows
    return out


def format_sweep(rep):
    lines = ["What other values of m would have covered (reporting only; m = 3 is the number OFFERED, not a limit on use)"]
    for arm, rows in sorted(rep.items()):
        lines.append(f"\n{arm}: k | seeds offered | gold coverage | hit rate | precision | observed-use coverage")
        for r in rows:
            f = lambda x: "n/a" if x is None else f"{x:.3f}"  # noqa: E731
            lines.append(f"  {r['k']:>2} | {f(r['seeds_offered'])} | {f(r['gold_coverage'])} | {f(r['hit_rate'])} | {f(r['precision'])} | {f(r['observed_coverage'])}")
    return "\n".join(lines)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--stores", required=True, help="a store JSON (mp_store.py output, or GOLD from mp_tautology)")
    ap.add_argument("--arm-dir", action="append", default=[], help="ARM=DIR[,DIR...]: run directories of a seeded arm, for the observed-use column (repeat)")
    ap.add_argument("--kmax", type=int, default=10)
    ap.add_argument("--root", default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.manifest) as f:
        man = json.load(f)
    with open(a.stores) as f:
        stores = json.load(f)
    tasks = D.load_tasks(a.root)
    cat = sorted({n for t in tasks.values() for n in t["need"]}, key=D.api_key)
    obs = {}
    for spec in a.arm_dir:
        arm, dirs = spec.split("=", 1)
        obs[arm] = observed_use(arm, dirs.split(","))
    rep = sweep(man, stores, tasks, cat, kmax=a.kmax, seed=a.seed, observed=obs or None)
    with open(a.out, "w") as f:
        json.dump(rep, f, indent=1, sort_keys=True)
        f.write("\n")
    print(format_sweep(rep))
