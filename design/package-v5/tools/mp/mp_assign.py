"""Pilot P, component 1: assignment generator (AUTH-082; spec inputs/mp/ref/m3-design.md section 2, m3b section 1).
Offline; no model request; no network. Reads the AppWorld TRAIN+DEV pool only.

Constructs U returning users of n sessions each from the 147 train+dev tasks:
- scheme B2 (personal workflow habit, dial beta): each user's habit F = union of the required non-core tools of `nseed` (2) random scenarios;
  every session picks an unused scenario with weight exp(beta x share of that scenario's tools in F). Draw order is identical to
  M3's `pop_B2_disjoint` (inputs/mp/ref/sim_b.py), so the same random state gives the same population (tested).
- scheme A (app-family owner, dial eps): home family = a natural app signature with >= n scenarios; each session comes from the home family
  with probability 1-eps, otherwise from outside it; an empty pool falls back to any available scenario (flagged per session).
- scheme null: random distinct scenarios.
Common rules (m3 section 2): one task per session; no scenario twice for a user; task-disjoint across the population (each task used at
most once); session index k is calendar time for every user (session 0 builds history, sessions 1..n-1 are measured). The solver is
greedy with random restarts from one seeded stream; the number of attempts is recorded. A scenario's need set is the union over its three
tasks (as in sim_b). The habit is stipulated, not observed (E9; pilot and mechanism level).

The manifest records the generator file's SHA-256, the pool digest, scheme, dial, U, n, seed, attempts and every session; its own hash
`manifest_sha256` is SHA-256 over the canonical JSON of everything else. Same seed, same code, same pool: same hash (tested).

CLI: python3 -I mp_assign.py --scheme B2 --beta 4 --U 20 --n 7 --seed S --out PATH       (prints counts and the hash, never task ids)
     python3 -I mp_assign.py --check PATH                                                  (re-validates a manifest against the pool)
"""
import argparse
import collections
import math
import os
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_data as D  # noqa: E402

GENERATOR = "mp_assign"
VERSION = 1
SCHEMES = ("B2", "A", "null")


class Infeasible(Exception):
    pass


class Pool:
    """Scenario index over a task pool, in the orders sim_b uses (sorted scenarios; sorted task ids within a scenario)."""

    def __init__(self, tasks):
        self.tasks = tasks
        self.SC = collections.defaultdict(list)
        for t in sorted(tasks):
            self.SC[tasks[t]["scen"]].append(t)
        self.SCEN = sorted(self.SC)
        self.NEED = {s: frozenset().union(*[tasks[t]["need"] for t in self.SC[s]]) for s in self.SCEN}
        self.SIG = {s: frozenset(D.app_of(a) for a in self.NEED[s]) for s in self.SCEN}
        fams = {}
        for s in self.SCEN:
            fams.setdefault(self.SIG[s], []).append(s)
        self.FAMS = fams                              # insertion order = first scenario in sorted order (deterministic)

    def share(self, s, F):
        need = self.NEED[s]
        return len(need & F) / len(need) if need else 0.0


def _draw_B2(P, rng, U, n, beta, nseed=2):
    """One attempt; identical draw order to sim_b.pop_B2_disjoint. Returns (users, meta) or None."""
    usedT = set()
    habit_scen = []
    Fs = []
    for _ in range(U):
        hs = rng.sample(P.SCEN, nseed)
        habit_scen.append(hs)
        Fs.append(set().union(*[P.NEED[s] for s in hs]))
    sess = [[] for _ in range(U)]
    usedS = [set() for _ in range(U)]
    for i in range(n):
        for u in rng.sample(range(U), U):
            pool = [s for s in P.SCEN if s not in usedS[u] and any(t not in usedT for t in P.SC[s])]
            if not pool:
                return None
            w = [math.exp(beta * P.share(s, Fs[u])) for s in pool]
            s = rng.choices(pool, w)[0]
            t = rng.choice([t for t in P.SC[s] if t not in usedT])
            usedT.add(t)
            usedS[u].add(s)
            sess[u].append({"k": i, "task": t, "scenario": s, "habit_share": round(P.share(s, Fs[u]), 6)})
    meta = [{"habit_scenarios": habit_scen[u], "habit_tools": sorted(Fs[u], key=D.api_key)} for u in range(U)]
    return sess, meta


def _draw_A(P, rng, U, n, eps):
    big = [sig for sig, v in P.FAMS.items() if len(v) >= n]
    if not big:
        raise Infeasible(f"no app family has >= {n} scenarios")
    homes = [rng.choice(big) for _ in range(U)]
    usedT = set()
    sess = [[] for _ in range(U)]
    usedS = [set() for _ in range(U)]
    for i in range(n):
        for u in rng.sample(range(U), U):
            avail = [s for s in P.SCEN if s not in usedS[u] and any(t not in usedT for t in P.SC[s])]
            if not avail:
                return None
            want_home = rng.random() > eps
            pool = [s for s in avail if (P.SIG[s] == homes[u]) == want_home]
            fallback = not pool
            if fallback:
                pool = avail
            s = rng.choice(pool)
            t = rng.choice([t for t in P.SC[s] if t not in usedT])
            usedT.add(t)
            usedS[u].add(s)
            sess[u].append({"k": i, "task": t, "scenario": s, "in_home": P.SIG[s] == homes[u], "wanted_home": want_home, "fallback": fallback})
    meta = [{"home_family": sorted(homes[u])} for u in range(U)]
    return sess, meta


def _draw_null(P, rng, U, n):
    usedT = set()
    sess = [[] for _ in range(U)]
    usedS = [set() for _ in range(U)]
    for i in range(n):
        for u in rng.sample(range(U), U):
            avail = [s for s in P.SCEN if s not in usedS[u] and any(t not in usedT for t in P.SC[s])]
            if not avail:
                return None
            s = rng.choice(avail)
            t = rng.choice([t for t in P.SC[s] if t not in usedT])
            usedT.add(t)
            usedS[u].add(s)
            sess[u].append({"k": i, "task": t, "scenario": s})
    return sess, [{} for _ in range(U)]


def draw(P, rng, scheme, params, U, n):
    if scheme == "B2":
        return _draw_B2(P, rng, U, n, float(params["beta"]), int(params.get("nseed", 2)))
    if scheme == "A":
        return _draw_A(P, rng, U, n, float(params["eps"]))
    if scheme == "null":
        return _draw_null(P, rng, U, n)
    raise ValueError(f"unknown scheme {scheme!r}")


def generate(tasks, scheme, params, U, n, seed, max_attempts=200):
    """The manifest (a dict, without its hash). Raises Infeasible if no attempt succeeds."""
    if U * n > len(tasks):
        raise Infeasible(f"U x n = {U * n} exceeds the pool of {len(tasks)} tasks (task-disjoint)")
    P = Pool(tasks)
    rng = random.Random(seed)
    for a in range(1, max_attempts + 1):
        got = draw(P, rng, scheme, params, U, n)
        if got:
            sess, meta = got
            break
    else:
        raise Infeasible(f"no feasible population in {max_attempts} attempts")
    users = [{"user": f"u{u:02d}", **meta[u], "sessions": sess[u]} for u in range(U)]
    return {
        "kind": "pilot-P assignment manifest",
        "generator": {"name": GENERATOR, "version": VERSION, "file_sha256": D.sha256_file(os.path.abspath(__file__)),
                      "data_module_sha256": D.sha256_file(D.__file__)},
        "population": {"splits": list(D.SPLITS), "n_tasks": len(tasks), "pool_sha256": D.pool_digest(tasks)},
        "scheme": scheme, "params": dict(sorted(params.items())), "U": U, "n": n, "seed": seed, "attempts": a,
        "task_disjoint": True, "users": users,
        "label": "pilot, mechanism level (E9): the habit is stipulated; realised recurrence is reported",
    }


def validate(manifest, tasks):
    """Raise AssertionError on any violation of the common rules; return a list of check names passed."""
    done = []
    assert manifest["population"]["pool_sha256"] == D.pool_digest(tasks), "pool differs from the manifest's"
    done.append("pool digest")
    seen = set()
    for u in manifest["users"]:
        ss = u["sessions"]
        assert len(ss) == manifest["n"], f"{u['user']}: {len(ss)} sessions"
        assert [s["k"] for s in ss] == list(range(manifest["n"])), f"{u['user']}: session indices"
        scen = [s["scenario"] for s in ss]
        assert len(set(scen)) == len(scen), f"{u['user']}: a scenario appears twice"
        for s in ss:
            assert s["task"] in tasks, f"unknown task in {u['user']}"
            assert tasks[s["task"]]["scen"] == s["scenario"], "scenario label"
            assert s["task"] not in seen, "a task is used twice in the population"
            seen.add(s["task"])
    assert len(manifest["users"]) == manifest["U"]
    done += ["n sessions per user", "no scenario twice per user", "task-disjoint population"]
    return done


def recurrence(manifest, tasks):
    """Realised recurrence on ground truth (reporting only): mean over measured sessions of |need & union of the user's earlier needs| / |need|."""
    by_k = collections.defaultdict(list)
    for u in manifest["users"]:
        hist = set()
        for s in u["sessions"]:
            need = tasks[s["task"]]["need"]
            if s["k"] > 0 and need:
                by_k[s["k"]].append(len(need & hist) / len(need))
            hist |= need
    allv = [v for vs in by_k.values() for v in vs]
    return {"rho": sum(allv) / len(allv) if allv else None, "rho_by_k": {k: sum(v) / len(v) for k, v in sorted(by_k.items())}, "sessions": len(allv)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scheme", choices=SCHEMES)
    ap.add_argument("--beta", type=float)
    ap.add_argument("--nseed", type=int, default=2)
    ap.add_argument("--eps", type=float)
    ap.add_argument("--U", type=int, default=20)
    ap.add_argument("--n", type=int, default=7)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--out")
    ap.add_argument("--check")
    ap.add_argument("--root", default=None)
    a = ap.parse_args(argv)
    tasks = D.load_tasks(a.root)
    if a.check:
        import json
        with open(a.check) as f:
            m = json.load(f)
        assert D.check_hashed(m, "manifest_sha256"), "manifest hash mismatch"
        print("checks:", ", ".join(validate(m, tasks)), "| hash ok", m["manifest_sha256"])
        return 0
    params = {"B2": {"beta": a.beta, "nseed": a.nseed}, "A": {"eps": a.eps}, "null": {}}[a.scheme]
    if any(v is None for v in params.values()) or a.seed is None or not a.out:
        ap.error("scheme dial, --seed and --out are required")
    m = generate(tasks, a.scheme, params, a.U, a.n, a.seed)
    validate(m, tasks)
    h = D.write_hashed(a.out, m, "manifest_sha256")
    r = recurrence(m, tasks)
    print(f"scheme {a.scheme} {params} U={a.U} n={a.n} seed={a.seed}: attempts {m['attempts']}, realised rho {r['rho']:.3f} over {r['sessions']} measured sessions; manifest_sha256 {h}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
