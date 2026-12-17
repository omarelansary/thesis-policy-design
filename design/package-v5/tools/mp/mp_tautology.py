"""Pilot P, component 7: the pre-run tautology report (AUTH-082; plan component 7; spec inputs/mp/ref/m3-design.md section 2, "Pre-run tautology report (mandatory)").
Offline; no model request; no network. REPORT ONLY: it prints numbers and the named checks; it picks no threshold, no arm and no setting, and it
does not decide whether the pilot may run (that is the human's, after reading it).

Why: ShopWorld was a tautology: the target was built from the same attributes as the history file, the placebo could not share a preference, and
the leakage check never asked whether memory contained the answer (D6-AGENT-AUDIT-3-2026-12-05.md:38; own reader 0.842, placebo 0.158, 0 of 20 share a
preference). The report asks that question of THIS manifest before any model request: can a program that reads only the store (no model) already
find the needed tools, and does the placebo do much worse for a reason other than the person?

Checks, per manifest (scheme and dial are in the manifest):
  (1) A1 success without memory (needs A1 run directories; "not available" before the A1 runs);
  (2) readers on the store: own (m_own), placebo (m_plc), random tools of the same apps (m_rand) and the oracle, each as h (offered seeds that were needed /
      offered seeds), coverage (share of the need offered) and the share of sessions seeded; plus the coverage of the FULL store (the upper bound of any
      own reader) and a printed comparison with the ShopWorld pattern (own at or above 0.842 and placebo at or below 0.158) on h and on coverage
      separately; the pattern numbers are the audit's, they are a reference, not a decision threshold (parameters --own-ceiling, --placebo-floor);
  (3) share of measured sessions whose scenario already occurs in the user's earlier sessions (must be 0 outside scheme C);
  (4) the donor-store assertion, recomputed independently of the seed rules: no donor entry is of the target user, of the target's scenario, or not
      strictly earlier; sessions with no donor entry at all are counted;
  (5) A1 success and bill by realised-recurrence band (needs A1 run directories): the recurrence of a session = share of its needed tools that occur in
      the user's earlier sessions (ground truth; reporting only).
Stores: by default the GOLD stores (what the earlier sessions needed, taken from the task ground truth; an upper bound of what A1 logs will hold,
M3 section 6); pass real stores (built from A1 logs, mp_store.py) to read the same checks on what was actually executed.
Catalogue: default is the union of the tools some task in the pool needs (a lower bound of the real catalogue, so chance is slightly overstated);
pass the real catalogue for the live report.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_data as D  # noqa: E402
import mp_seed_rules as R  # noqa: E402
import mp_store as S  # noqa: E402

SHOPWORLD = {"own": 0.842, "placebo": 0.158, "source": "D6-AGENT-AUDIT-3-2026-12-05.md:38"}
BANDS = (("0", 0.0, 0.0), ("(0,1/3]", 0.0, 1 / 3), ("(1/3,2/3]", 1 / 3, 2 / 3), ("(2/3,1]", 2 / 3, 1.0))
ARMS = ("m_own", "m_plc", "m_rand", "m_orac")


def gold_stores(manifest, tasks):
    """Stores in mp_store's format built from the tasks' ground-truth needs (every session included)."""
    users = {}
    for u in manifest["users"]:
        users[u["user"]] = [{"k": s["k"], "task": s["task"], "scenario": s["scenario"], "included": True, "reason": "gold",
                             "tools": sorted(tasks[s["task"]]["need"], key=D.api_key)} for s in u["sessions"]]
    body = {"kind": "pilot-P stores (GOLD: ground-truth needs of the earlier sessions)", "gate": "gold", "manifest_sha256": manifest.get("manifest_sha256"), "users": users}
    return {**body, "store_sha256": D.sha256_bytes(D.canonical(body))}


def band_of(x):
    for name, lo, hi in BANDS:
        if (x == 0.0 and name == "0") or (lo < x <= hi and name != "0"):
            return name
    return None


def session_rows(manifest, tasks):
    """One row per measured session: recurrence of the need in the user's earlier sessions, and scenario recurrence."""
    rows = []
    for u in manifest["users"]:
        hist, scen = set(), set()
        for s in u["sessions"]:
            need = tasks[s["task"]]["need"]
            if s["k"] >= 1:
                rows.append({"user": u["user"], "k": s["k"], "task": s["task"], "scenario": s["scenario"], "need_n": len(need),
                             "recurrence": (len(need & hist) / len(need)) if need else None, "scenario_in_history": s["scenario"] in scen})
            hist |= need
            scen.add(s["scenario"])
    return rows


def donor_check(manifest, stores):
    """Independent recomputation of the donor rules for every measured session (no call into the seed rules)."""
    viol, n, zero, counts, disagree = [], 0, 0, [], 0
    for u in manifest["users"]:
        for s in u["sessions"]:
            k = s["k"]
            if k < 1:
                continue
            n += 1
            donors = [(v, e) for v, ents in stores["users"].items() for e in ents if v != u["user"] and e["scenario"] != s["scenario"] and e["k"] < k and e["included"]]
            counts.append(len(donors))
            used = {e["task"] for e in R.donors(S.pool_history(stores, k), u["user"], s["scenario"], k)}      # what the seed rules would use (tasks are unique in the population)
            disagree += (used != {e["task"] for v, e in donors})
            zero += (not donors)
            for v, e in donors:
                if v == u["user"] or e["scenario"] == s["scenario"] or not e["k"] < k:
                    viol.append((u["user"], k, v, e["task"]))
    counts.sort()
    return {"sessions": n, "violations": len(viol), "disagreements_with_seed_rules": disagree, "sessions_without_donor": zero, "donor_entries_min": counts[0] if counts else None,
            "donor_entries_median": counts[len(counts) // 2] if counts else None}


def _mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def report(manifest, tasks, stores=None, a1_dirs=None, m=3, catalogue=None, seed=0, own_ceiling=SHOPWORLD["own"], placebo_floor=SHOPWORLD["placebo"]):
    if not D.check_hashed(manifest, "manifest_sha256"):
        raise ValueError("the manifest hash does not match its content")
    stores = stores or gold_stores(manifest, tasks)
    if stores.get("manifest_sha256") != manifest.get("manifest_sha256"):
        raise ValueError("the stores were built for another manifest")
    catalogue = sorted(catalogue if catalogue is not None else {n for t in tasks.values() for n in t["need"]}, key=D.api_key)
    arms = {a: R.ARMS[a] for a in ARMS}
    plan = R.plan_seeds(manifest, stores, tasks, catalogue, m, arms, seed)
    sc = R.score(plan, tasks)
    rows = session_rows(manifest, tasks)
    with_need = [r for r in rows if r["recurrence"] is not None]
    out = {"kind": "pilot-P pre-run tautology report", "manifest_sha256": manifest["manifest_sha256"], "scheme": manifest.get("scheme"), "params": manifest.get("params"),
           "U": manifest.get("U"), "n": manifest.get("n"), "m": m, "stores": stores.get("kind"), "store_sha256": stores.get("store_sha256"),
           "seeds_sha256_of_this_report": plan["seeds_sha256"], "catalogue_tools": len(catalogue), "measured_sessions": len(rows),
           "sessions_without_need": len(rows) - len(with_need)}
    # (2) readers
    out["readers"] = {a: sc[a] for a in ARMS}
    out["full_store_coverage"] = _mean([r["recurrence"] for r in with_need])
    pat = {}
    for metric in ("h", "coverage"):
        o, p = sc["m_own"][metric], sc["m_plc"][metric]
        pat[metric] = {"own": o, "placebo": p, "own_at_or_above_ceiling": (o is not None and o >= own_ceiling), "placebo_at_or_below_floor": (p is not None and p <= placebo_floor)}
    out["shopworld_pattern"] = {"reference": {"own": own_ceiling, "placebo": placebo_floor, "source": SHOPWORLD["source"]}, "by_metric": pat,
                                "note": "a reference to the audit's numbers, not a decision threshold; the pilot's reading is the human's"}
    # (3) scenario recurrence
    share = sum(r["scenario_in_history"] for r in rows) / len(rows) if rows else None
    out["scenario_in_history"] = {"share": share, "must_be_zero": manifest.get("scheme") != "C", "violated": (manifest.get("scheme") != "C" and bool(share))}
    # (4) donor assertion
    out["donor_assertion"] = donor_check(manifest, stores)
    # (1) and (5) A1 outcomes
    if a1_dirs:
        import mp_analysis as AN
        a1, _ = AN.load_arm(a1_dirs, "a1")
        allv = list(a1.values())
        meas = [a1[r["task"]] for r in rows if r["task"] in a1]
        out["a1"] = {"records": len(allv), "success_all": _mean([1.0 if r["success"] else 0.0 for r in allv if r["success"] is not None]),
                     "success_measured": _mean([1.0 if r["success"] else 0.0 for r in meas if r["success"] is not None]), "measured_with_record": len(meas), "measured": len(rows)}
        by = {name: [] for name, _, _ in BANDS}
        for r in with_need:
            if r["task"] in a1:
                by[band_of(r["recurrence"])].append(a1[r["task"]])
        out["a1_by_recurrence_band"] = {b: {"sessions": len(v), "success": _mean([1.0 if x["success"] else 0.0 for x in v if x["success"] is not None]),
                                            "bill_per_session": _mean([x["bill"] for x in v])} for b, v in by.items()}
    else:
        out["a1"] = None
        out["a1_by_recurrence_band"] = None
        out["a1_note"] = "not available before the A1 runs: checks (1) and (5) are filled in from the A1 run directories (--a1)"
    # realised recurrence per band without A1 (the design's own spread)
    out["sessions_by_recurrence_band"] = {name: sum(1 for r in with_need if band_of(r["recurrence"]) == name) for name, _, _ in BANDS}
    return out


def fmt(x, d=3):
    return "n/a" if x is None else f"{x:.{d}f}"


def format_report(r):
    L = [f"Pre-run tautology report ({r['scheme']} {r['params']}, U={r['U']}, n={r['n']}, m={r['m']}); stores: {r['stores']}; {r['measured_sessions']} measured sessions "
         f"({r['sessions_without_need']} without a non-core need)",
         f"(2) readers on the store (no model): h = offered seeds that were needed / offered; coverage = share of the need offered; seeded = share of sessions with any seed"]
    for a in ARMS:
        x = r["readers"][a]
        L.append(f"    {a:7s} h {fmt(x['h'])}  coverage {fmt(x['coverage'])}  seeded {fmt(x['seeded'], 2)}  offered/session {fmt(x['offered_per_session'], 2)}")
    L.append(f"    full store covers {fmt(r['full_store_coverage'])} of the need (upper bound of any own reader)")
    for metric, v in r["shopworld_pattern"]["by_metric"].items():
        L.append(f"    ShopWorld reference (own >= {r['shopworld_pattern']['reference']['own']}, placebo <= {r['shopworld_pattern']['reference']['placebo']}) on {metric}: "
                 f"own {fmt(v['own'])} ({'at or above' if v['own_at_or_above_ceiling'] else 'below'}), placebo {fmt(v['placebo'])} ({'at or below' if v['placebo_at_or_below_floor'] else 'above'})")
    s = r["scenario_in_history"]
    L.append(f"(3) sessions whose scenario is already in the user's history: {fmt(s['share'])}  (must be 0 outside scheme C: {'VIOLATED' if s['violated'] else 'ok'})")
    d = r["donor_assertion"]
    L.append(f"(4) donor assertion over {d['sessions']} sessions: violations {d['violations']}, disagreements with the seed rules {d['disagreements_with_seed_rules']}, sessions without any donor {d['sessions_without_donor']}, donor entries min {d['donor_entries_min']} median {d['donor_entries_median']}")
    L.append(f"    sessions by realised-recurrence band: {r['sessions_by_recurrence_band']}")
    if r["a1"]:
        a = r["a1"]
        L.append(f"(1) A1 success without memory: all {fmt(a['success_all'])} ({a['records']} records), measured sessions {fmt(a['success_measured'])} ({a['measured_with_record']} of {a['measured']})")
        L.append("(5) A1 by recurrence band: " + "; ".join(f"{b}: n={v['sessions']}, success {fmt(v['success'])}, bill {fmt(v['bill_per_session'], 0)}" for b, v in r["a1_by_recurrence_band"].items()))
    else:
        L.append(f"(1), (5): {r['a1_note']}")
    return "\n".join(L)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--stores", default=None, help="stores built from A1 logs (default: gold stores from the ground truth)")
    ap.add_argument("--a1", nargs="*", default=None, help="A1 run directories (checks 1 and 5)")
    ap.add_argument("--catalogue", default=None, help="JSON list of non-core tool names (harness form)")
    ap.add_argument("--m", type=int, default=3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--own-ceiling", type=float, default=SHOPWORLD["own"])
    ap.add_argument("--placebo-floor", type=float, default=SHOPWORLD["placebo"])
    ap.add_argument("--root", default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.manifest) as f:
        man = json.load(f)
    st = json.load(open(a.stores)) if a.stores else None
    if st is not None and not D.check_hashed(st, "store_sha256"):
        raise SystemExit("the stores' hash does not match their content")
    cat = json.load(open(a.catalogue)) if a.catalogue else None
    rep = report(man, D.load_tasks(a.root), st, a.a1, a.m, cat, a.seed, a.own_ceiling, a.placebo_floor)
    with open(a.out, "w") as f:
        json.dump(rep, f, indent=1, sort_keys=True)
        f.write("\n")
    print(format_report(rep))
