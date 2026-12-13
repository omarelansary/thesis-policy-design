#!/usr/bin/env python3
"""WS4 seeded scenario-clustered sampler for the held-out evaluation (RQ programme, AUTH-078). Offline; standard library only.

Reads ONLY the id list (one task id per line, e.g. ~/r3-work/aw-root-tn/data/datasets/test_challenge.txt); never task contents.
Procedure (declared in PROTOCOL-DRAFT.md section 4; no random-number generator, so it does not depend on the Python version):
  1. scenario = task id without the "_N" suffix; every scenario enters with all of its tasks (the cluster is never split);
  2. seed S = integer; sort key of a scenario = SHA-256 of f"{S}:{scenario}" (hex); scenarios ordered by key ascending = the permutation;
  3. tranches of TRANCHE scenarios are taken in permutation order; the evaluated sample is the first G scenarios (a prefix), the ablation sample the first
     GA scenarios (GA <= G; a prefix of the same permutation, so it is nested in the primary sample);
  4. schedule: tranche by tranche; inside a tranche pass-major (all pass-1 units, then all pass-2 units); inside a pass, tasks in permutation order,
     and for each task the arms in an order given by SHA-256 of f"{S}:{task}:{pass}:{arm}" (so every task's arms start within minutes of each other);
  5. the output carries SHA-256 of the id file and of the canonical output, so the draw can be re-derived and verified.
The seed is derived, not chosen: derive_seed(files) = int of the first 8 hex digits of SHA-256 over the concatenated bytes of the frozen files
(policy modules, protocol), so it cannot be tuned after the ids are seen without changing a frozen file.

  python3 -I eval_sample.py --ids F --seed N | --seed-from FILE[,FILE...] --scenarios G [--ablation-scenarios GA] [--tranche 20] [--passes 2]
                            [--arms a1,pol,bsf] [--ablation-arms pol_noexp,pol_noctl,pol_fixcfg] [--out F]"""
import argparse, hashlib, json, sys


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def derive_seed(paths):
    h = hashlib.sha256()
    for p in paths:
        with open(p, "rb") as f: h.update(f.read())
    return int(h.hexdigest()[:8], 16)


def read_ids(path):
    ids = [l.strip() for l in open(path) if l.strip()]
    if len(set(ids)) != len(ids): raise ValueError("duplicate task ids")
    return ids


def scenario_of(tid): return tid.rsplit("_", 1)[0]


def key(*parts): return hashlib.sha256(":".join(str(p) for p in parts).encode()).hexdigest()


def permutation(ids, seed):
    sc = {}
    for t in ids: sc.setdefault(scenario_of(t), []).append(t)
    order = sorted(sc, key=lambda s: key(seed, s))
    return order, {s: sorted(sc[s]) for s in sc}


def draw(ids, seed, G, GA=0, tranche=20, passes=2, arms=("a1", "pol", "bsf"), ablation_arms=()):
    order, tasks = permutation(ids, seed)
    if G > len(order): raise ValueError(f"G={G} exceeds the {len(order)} scenarios")
    GA = min(GA, G)
    sample = order[:G]; abl = order[:GA]
    sched = []
    for t0 in range(0, G, tranche):
        tr = sample[t0:t0 + tranche]; ti = t0 // tranche
        for p in range(1, passes + 1):
            for s in tr:
                for t in tasks[s]:
                    use = list(arms) + (list(ablation_arms) if s in set(abl) else [])
                    for a in sorted(use, key=lambda a: key(seed, t, p, a)): sched.append({"tranche": ti, "pass": p, "task": t, "arm": a})
    out = {"seed": seed, "ids_total": len(ids), "scenarios_total": len(order), "G": G, "GA": GA, "tranche": tranche, "passes": passes, "arms": list(arms), "ablation_arms": list(ablation_arms),
           "scenario_order": order, "sample_scenarios": sample, "ablation_scenarios": abl, "sample_tasks": [t for s in sample for t in tasks[s]], "units": len(sched), "schedule": sched}
    out["sha256_of_draw"] = hashlib.sha256(json.dumps({k: v for k, v in out.items()}, sort_keys=True).encode()).hexdigest()
    return out


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", required=True); ap.add_argument("--seed", type=int); ap.add_argument("--seed-from"); ap.add_argument("--scenarios", type=int, required=True)
    ap.add_argument("--ablation-scenarios", type=int, default=0); ap.add_argument("--tranche", type=int, default=20); ap.add_argument("--passes", type=int, default=2)
    ap.add_argument("--arms", default="a1,pol,bsf"); ap.add_argument("--ablation-arms", default=""); ap.add_argument("--out")
    a = ap.parse_args(argv)
    seed = a.seed if a.seed is not None else derive_seed(a.seed_from.split(","))
    out = draw(read_ids(a.ids), seed, a.scenarios, a.ablation_scenarios, a.tranche, a.passes, tuple(a.arms.split(",")), tuple(x for x in a.ablation_arms.split(",") if x))
    out["ids_file_sha256"] = sha256_file(a.ids)
    txt = json.dumps(out, indent=1)
    if a.out: open(a.out, "w").write(txt + "\n")
    else: print(txt)


if __name__ == "__main__":
    main(sys.argv[1:])
