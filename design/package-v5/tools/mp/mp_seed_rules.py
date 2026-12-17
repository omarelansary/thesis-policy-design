"""Pilot P, component 3: seed rules (AUTH-082; spec inputs/mp/ref/m3-design.md section 3 and m3b section 1). Offline; no model request.

Every rule returns an ordered list of at most m tool names (harness form). The rule functions are the offline simulator's
(inputs/mp/ref/sim_b.py) applied to store entries (what A1 executed) instead of gold need sets; on a store whose tools equal the
gold needs they give the simulator's outputs (tested on a fixed fixture).
- own_naive(store, m): the user's tools by number of earlier sessions that used them, ties by most recent session, then name.
- own_gate(store, m, theta, minc=1): tools used in >= theta of the user's included earlier sessions and >= minc times; ranked as own_naive.
  NOTE (m3b section 1): theta 0.35 and 0.5 seed 61-99% of sessions and are therefore not gates; theta 0.7 with minc 2 is (12-50%).
  Human decision 2026-12-16 (INT-T-154, WD-164): the gate is NOT a primary arm. m_own (no threshold, only the cap m) is the primary
  memory arm; m_gate (theta 0.35, the plan's value) stays an optional secondary arm; gate_sweep() reports a grid of gate settings
  offline (reporting only, never used to pick the live arms).
- own_task(store, target_instr, m, cos, tau=0.2): votes, weighted by tf-idf cosine >= tau between the target instruction and each own
  earlier instruction; idf fitted only on instructions of sessions with calendar index < k (no look-ahead; m3b fix).
- plc_pool(pool, user, target_scenario, m, count=None): pool-wide earlier-sessions popularity (M3b's P2): other users' included entries
  with index < k, every entry of the target's scenario removed, ranked by number of sessions, then name. count=c gives the
  count-matched variant (P2@: the same number of seeds as the own rule gave this session).
- rand_same_apps(store, catalogue, m, rng): m random tools from the catalogue's tools of the apps in the user's store (catalogue order).
- oracle(need, m): the target's required non-core tools, first m by name.
- plc_matched (optional arms): plc_pool cut per session to the count the named own arm gave (m3b P2@; audit S2).
- plc_family (optional, scheme A): plc_pool over other users of the same home family only (m3b P3; audit S5).
Donor assertion: plc_pool asserts that no donor entry is of the target's scenario, belongs to the target user, or is not strictly earlier.

plan_seeds() applies the arms' rules to every measured session (k >= 1) of a manifest and returns the seed plan with its hash.
"""
import json
import math
import os
import random
import re
import sys
from collections import Counter

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_data as D  # noqa: E402

STOP = set("the a an of to and in on my i me for with that is are it from all at by or as be this your you their its".split())

# Pre-registration proposal: primary cell m=3; primary memory arm m_own (INT-T-154: no gate threshold among the primary arms).
# Arm -> (rule, parameters). a1 has no seeds.
ARMS = {
    "m_own": ("own_naive", {}),
    "m_plc": ("plc_pool", {}),
    "m_rand": ("rand_same_apps", {}),
    "m_orac": ("oracle", {}),
}
# Optional arms. plc_matched (audit S2; m3b "P2@"): the pool placebo with, per session, the same number of seeds as the named own arm
# gave (0 -> no block), so the contrast is matched in seed load and in which sessions are seeded. plc_family (audit S5; m3b "P3",
# scheme A only): the pool placebo restricted to other users of the same home family.
OPTIONAL_ARMS = {"m_gate": ("own_gate", {"theta": 0.35, "minc": 1}), "m_task": ("own_task", {"tau": 0.2}),
                 "m_gate70c2": ("own_gate", {"theta": 0.7, "minc": 2}),
                 "m_plc_gate": ("plc_matched", {"match": "m_gate"}), "m_plc_task": ("plc_matched", {"match": "m_task"}),
                 "m_plc_own": ("plc_matched", {"match": "m_own"}), "m_plc_fam": ("plc_family", {}),
                 # INT-T-157 add-on (the human: "yes add the all earlier tools arm"): every tool of the user's store, no cap, ordered as own_naive; and its matched placebo
                 # (the same number of seeds per session from other users' tools), so that "the right tools" is separated from "more tokens"
                 "m_all": ("own_all", {}), "m_plc_all": ("plc_matched", {"match": "m_all"})}
UNCAPPED_ARMS = ("m_all", "m_plc_all")      # the harness does not cut their offers to m; every other arm offers at most m


def words(instr):
    return [w for w in re.findall(r"[a-z]+", instr.lower()) if w not in STOP]


class TfIdf:
    """sim_b.mk_cos: smoothed idf over the given document frequencies; vectors cached per task."""

    def __init__(self, df, N, docs):
        self.df, self.N, self.docs, self.cache = df, N, docs, {}

    def vec(self, t):
        v = self.cache.get(t)
        if v is None:
            c = Counter(self.docs[t])
            v = {w: (1 + math.log(n)) * (math.log((self.N + 1) / (self.df.get(w, 0) + 1)) + 1) for w, n in c.items()}
            nr = math.sqrt(sum(x * x for x in v.values())) or 1
            v = {w: x / nr for w, x in v.items()}
            self.cache[t] = v
        return v

    def __call__(self, a, b):
        vb = self.vec(b)
        return sum(x * vb.get(w, 0) for w, x in self.vec(a).items())


def _freq(store):
    c, last = Counter(), {}
    for i, e in enumerate(store):
        for a in set(e["tools"]):
            c[a] += 1
            last[a] = i
    return c, last


def own_naive(store, m):
    c, last = _freq(store)
    return [a for a, _ in sorted(c.items(), key=lambda x: (-x[1], -last[x[0]], D.api_key(x[0])))[:m]]


def own_all(store):
    """Every tool of the user's earlier sessions, in own_naive's order (no cap)."""
    return own_naive(store, 10 ** 9)


def own_gate(store, m, theta, minc=1):
    c, last = _freq(store)
    n = len(store)
    keep = [(a, k) for a, k in c.items() if k / n >= theta and k >= minc]
    return [a for a, _ in sorted(keep, key=lambda x: (-x[1], -last[x[0]], D.api_key(x[0])))[:m]]


def own_task(store, target_task, m, cos, tau=0.2):
    sc = Counter()
    for e in store:
        s = cos(target_task, e["task"])
        if s >= tau:
            for a in set(e["tools"]):
                sc[a] += s
    return [a for a, _ in sorted(sc.items(), key=lambda x: (-x[1], D.api_key(x[0])))[:m]]


def ranked_counts(c, m):
    return [a for a, v in sorted(((a, v) for a, v in c.items() if v > 0), key=lambda x: (-x[1], D.api_key(x[0])))[:m]]


def donors(pool, user, target_scenario, k, users=None):
    """The placebo's donor entries (optionally only from `users`); asserts the donor-store rules."""
    out = [e for u, e in pool if u != user and e["scenario"] != target_scenario and (users is None or u in users)]
    for e in out:
        assert e["scenario"] != target_scenario and e["k"] < k, "donor-store assertion failed"
    return out


def plc_pool(pool, user, target_scenario, k, m, count=None, users=None):
    ds = donors(pool, user, target_scenario, k, users)
    c = Counter(a for e in ds for a in set(e["tools"]))
    return ranked_counts(c, m if count is None else min(m, count))


def rand_same_apps(store, catalogue, m, rng):
    apps = {D.app_of(a) for e in store for a in e["tools"]}
    pool = [a for a in catalogue if D.app_of(a) in apps]
    return rng.sample(pool, min(m, len(pool)))


def oracle(need, m):
    return sorted(need, key=D.api_key)[:m]


def rng_for(seed, user, k, arm):
    return random.Random(f"pilotP|{seed}|{user}|{k}|{arm}")


def plan_seeds(manifest, stores, tasks, catalogue, m=3, arms=None, seed=0):
    """Seed plan for every measured session. `catalogue`: ordered list of non-core tool names (for rand_same_apps).
    Returns {"sessions": [...], "seeds_sha256", ...}; the hash covers manifest and store hashes, arms, m, seed and every offer."""
    import mp_store as S
    arms = dict(arms or ARMS)
    for a, (rule, p) in arms.items():
        if rule == "plc_matched" and (p["match"] not in arms or arms[p["match"]][0] in ("plc_matched", "plc_pool", "plc_family")):
            raise ValueError(f"{a}: plc_matched needs an own arm in the same plan, got {p['match']!r}")
    order = sorted(arms, key=lambda a: arms[a][0] == "plc_matched")      # matched placebos after the arms they match
    family = {u["user"]: tuple(u.get("home_family") or ()) for u in manifest["users"]}
    docs = {s["task"]: words(tasks[s["task"]]["instr"]) for u in manifest["users"] for s in u["sessions"]}
    rows = []
    for k in range(1, manifest["n"]):
        earlier = [s["task"] for u in manifest["users"] for s in u["sessions"] if s["k"] < k]
        df = Counter(w for t in earlier for w in set(docs[t]))
        cos = TfIdf(df, len(earlier), docs)
        pool = S.pool_history(stores, k)
        for u in manifest["users"]:
            s = u["sessions"][k]
            store = S.history(stores, u["user"], k)
            offers = {}
            for arm in order:
                rule, p = arms[arm]
                if rule == "own_naive":
                    o = own_naive(store, m)
                elif rule == "own_all":
                    o = own_all(store)
                elif rule == "own_gate":
                    o = own_gate(store, m, p["theta"], p.get("minc", 1)) if store else []
                elif rule == "own_task":
                    o = own_task(store, s["task"], m, cos, p.get("tau", 0.2))
                elif rule == "plc_pool":
                    o = plc_pool(pool, u["user"], s["scenario"], k, m, p.get("count"))
                elif rule == "plc_matched":
                    o = plc_pool(pool, u["user"], s["scenario"], k, max(m, len(offers[p["match"]])), len(offers[p["match"]]))        # m_plc_all: matched to m_all, which may exceed m
                elif rule == "plc_family":
                    if not family[u["user"]]:
                        raise ValueError("plc_family needs scheme A (home_family in the manifest)")
                    same = {v for v, f in family.items() if f == family[u["user"]]}
                    o = plc_pool(pool, u["user"], s["scenario"], k, m, None, same)
                elif rule == "rand_same_apps":
                    o = rand_same_apps(store, catalogue, m, rng_for(seed, u["user"], k, arm))
                elif rule == "oracle":
                    o = oracle(tasks[s["task"]]["need"], m)
                else:
                    raise ValueError(rule)
                offers[arm] = o
            rows.append({"user": u["user"], "k": k, "task": s["task"], "scenario": s["scenario"], "store_sessions": len(store), "offers": {a: offers[a] for a in sorted(offers)},
                         "donor_sessions": len(donors(pool, u["user"], s["scenario"], k))})
    body = {"kind": "pilot-P seed plan", "manifest_sha256": manifest.get("manifest_sha256"), "store_sha256": stores.get("store_sha256"),
            "gate": stores.get("gate"), "m": m, "seed": seed, "arms": {a: [r, p] for a, (r, p) in sorted(arms.items())},
            "catalogue_sha256": D.sha256_bytes(D.canonical(list(catalogue))), "rules_sha256": D.sha256_file(os.path.abspath(__file__)),
            "sessions": rows}
    return {**body, "seeds_sha256": D.sha256_bytes(D.canonical(body))}


def score(plan, tasks):
    """Offline diagnostics per arm against ground truth (reporting only): h = needed/offered, coverage, share of sessions seeded."""
    out = {}
    for arm in plan["arms"]:
        off = hit = seeded = 0
        cov = 0.0
        for r in plan["sessions"]:
            o = r["offers"][arm]
            need = tasks[r["task"]]["need"]
            off += len(o)
            hit += len(set(o) & need)
            seeded += bool(o)
            cov += len(set(o) & need) / len(need) if need else 0
        n = len(plan["sessions"])
        out[arm] = {"h": hit / off if off else None, "coverage": cov / n if n else None, "seeded": seeded / n if n else None, "offered_per_session": off / n if n else None}
    return out


GATE_GRID = (0.35, 0.5, 0.7)
MINC_GRID = (1, 2)


def gate_sweep(manifest, stores, tasks, catalogue, m=3, thetas=GATE_GRID, mincs=MINC_GRID):
    """Offline gate sweep (INT-T-154, option c): score() of own_gate for every (theta, minc) cell, with m_own as the no-threshold
    reference. Reporting only: no model request, and the result is never used to choose a live arm or setting."""
    arms = {"m_own": ARMS["m_own"]}
    for th in thetas:
        for mc in mincs:
            arms[f"gate_t{th:g}_c{mc}"] = ("own_gate", {"theta": th, "minc": mc})
    plan = plan_seeds(manifest, stores, tasks, catalogue, m, arms, seed=0)
    return {"m": m, "thetas": list(thetas), "mincs": list(mincs), "seeds_sha256": plan["seeds_sha256"], "cells": score(plan, tasks)}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--stores", required=True)
    ap.add_argument("--catalogue", required=True, help="JSON list of non-core tool names (harness form)")
    ap.add_argument("--m", type=int, default=3)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--root", default=None)
    a = ap.parse_args()
    with open(a.manifest) as f1, open(a.stores) as f2, open(a.catalogue) as f3:
        man, st, cat = json.load(f1), json.load(f2), json.load(f3)
    assert D.check_hashed(man, "manifest_sha256") and D.check_hashed(st, "store_sha256"), "hash mismatch"
    assert st["manifest_sha256"] == man["manifest_sha256"], "stores were built for another manifest"
    tasks = D.load_tasks(a.root)
    plan = plan_seeds(man, st, tasks, sorted(cat, key=D.api_key), a.m, seed=a.seed)
    h = D.write_hashed(a.out, plan, "seeds_sha256")
    print(f"{len(plan['sessions'])} measured sessions; seeds_sha256 {h}")
    for arm, sc in score(plan, tasks).items():
        print(f"  {arm}: h {sc['h'] if sc['h'] is None else round(sc['h'], 3)}, seeded {sc['seeded']:.2f}, coverage {sc['coverage']:.3f}")
