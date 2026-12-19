#!/usr/bin/env python3
"""Phase B missing-cell bound and the two readings of the rerun rule (lead, 2026-12-18; PROTOCOL-DRAFT 5.3, INT-T-152, INT-T-155, INT-T-160).
Offline; standard library only; no model request. Reuses eval_analyze.py's loader, bill and interval functions unchanged.

Readings (DESIGN-DECISIONS, INT-T-152 entry: "report the 5.3 reading beside the implemented reading; the choice is for the human with the auditor"):
  implemented  the records as run: a task-pass that finished after more than 3 provider-failure attempts keeps its result; the 8 DeepSeek
               missing cells (driver rule, INT-T-152/155/160) are absent.
  strict       5.3 literally: attempts after the third provider-failure attempt are disregarded; a task-pass whose first three attempts all ended
               in a counted provider failure is a missing cell even if a later attempt finished.
Counted provider failure = a harness STOP line for that task whose reason starts with one of --reasons (default: INT-T-160, true timeouts only).
For each reading: complete-case contrasts (matched task-passes) and the 5.3 bound (missing cells counted as failures at their accrued bill: every
successful request of the task-pass in its run folders, up to and including the folder of the third counted failure for the strict reading).

  python3 -I missing_bound.py --runs DIR --prefix scds-c1 --arms a1,pol_nocon,pol --contrasts pol:a1,pol:pol_nocon,pol_nocon:a1 [--reasons R1,R2] [--out F]
"""
import argparse, collections, glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_analyze as ea  # noqa: E402

TIMEOUT = "two failed model calls in a row (APITimeoutError"


def folders(runs, prefix, arm, p=1):
    """Unit folders of one arm, grouped by unit: {base tag: [base, -r2, ...]} in rerun order."""
    pat = re.compile("^" + re.escape(f"{prefix}-{arm}-p{p}") + r"-c(\d+)(-r(\d+))?$")
    g = collections.defaultdict(list)
    for d in glob.glob(os.path.join(runs, f"{prefix}-{arm}-p{p}-c*")):
        m = pat.match(os.path.basename(d))
        if m and os.path.isdir(d):
            g[int(m.group(1))].append((int(m.group(3) or 1), d))
    return {c: [d for _, d in sorted(v)] for c, v in g.items()}


def task_history(dirs, reasons):
    """Per task: list of (folder, ok_rows, finished, counted_stop) in rerun order."""
    h = collections.defaultdict(list)
    for d in dirs:
        try: st = json.load(open(d + "/stats.json"))["tasks"]
        except Exception: st = {}
        rows = collections.defaultdict(list)
        try:
            for l in open(d + "/trace/calls.jsonl"):
                r = json.loads(l); rows[r["task"]].append(r)
        except Exception: pass
        stops = collections.defaultdict(list)
        try:
            for l in open(d + "/progress.log"):
                m = re.search(r" STOP at .*?\((\w+_\d+)\): (.*)$", l)
                if m: stops[m.group(1)].append(m.group(2))
        except Exception: pass
        for tid in set(st) | set(rows) | set(stops):
            rs = sorted(rows.get(tid, []), key=lambda r: int(str(r["id"]).rsplit("-", 1)[1]))
            ok = [{"prompt": r.get("prompt") or 0, "cached": r.get("cached") or 0, "completion": r.get("completion") or 0, "n_tools": r.get("n_tools"), "ts": r.get("ts")} for r in rs if r.get("status") == "ok"]
            rec = st.get(tid) or {}
            fin = bool(rec) and rec.get("exception") != "Stop"
            counted = any(w.startswith(tuple(reasons)) for w in stops.get(tid, []))
            h[tid].append({"dir": os.path.basename(d), "ok": ok, "finished": fin, "counted": counted})
    return h


def readings(runs, prefix, arm, reasons, p=1):
    """Returns (implemented, strict, info): dicts {(p, tid): record} with missing cells as bound records flagged 'missing'."""
    tok_arm, _, pfx = arm.partition("@"); pfx = pfx or prefix
    base = ea.load_arm(runs, pfx, tok_arm, (p,))
    impl_bound, strict_bound, info = {}, {}, {"missing_implemented": [], "missing_strict_extra": [], "finished_after_3_counted": []}
    for c, dirs in folders(runs, pfx, tok_arm, p).items():
        for tid, hist in task_history(dirs, reasons).items():
            k = (p, tid)
            if k not in base:          # never finished: a missing cell under both readings
                acc = [q for a in hist for q in a["ok"]]
                ncount = sum(a["counted"] for a in hist)
                rec = {"ok": acc, "n_all": 0, "success": False, "term": "missing", "scen": tid.split("_")[0], "exception": True, "refused": False,
                       "place_order": False, "policy_stop": False, "difficulty": None, "missing": True}
                impl_bound[k] = rec; strict_bound[k] = rec
                info["missing_implemented"].append({"task": tid, "chunk": c, "counted_failures": ncount, "attempt_folders": len(hist)})
                continue
            n, upto = 0, None
            for i, a in enumerate(hist):
                if a["finished"]: break
                if a["counted"]:
                    n += 1
                    if n == 3: upto = i; break
            if upto is not None:       # three counted failures before it finished: missing under the strict reading
                acc = [q for a in hist[:upto + 1] for q in a["ok"]]
                strict_bound[k] = {**base[k], "ok": acc, "success": False, "term": "missing", "exception": True, "missing": True}
                info["missing_strict_extra"].append({"task": tid, "chunk": c, "finished_in": next(a["dir"] for a in hist if a["finished"]),
                                                     "attempt_folders_before_finish": sum(1 for a in hist if not a["finished"])})
                info["finished_after_3_counted"].append(tid)
    impl = {k: v for k, v in base.items()}
    strict = {k: v for k, v in base.items() if k not in strict_bound}
    impl_b = {**impl, **impl_bound}
    strict_b = {**strict, **strict_bound}
    return impl, strict, impl_b, strict_b, info


def short(A, B, boot, seed):
    keys = sorted(set(A) & set(B))
    if not keys: return None
    r = ea.ratio_ci(A, B, lambda x: ea.bill(x, ea.R_REF), keys, boot, seed)
    a = ea.acc_diff(A, B, keys, boot, seed)
    lab = "resolved cheaper" if r["boot95"][1] < 1 else "resolved dearer" if r["boot95"][0] > 1 else "not resolved"
    return {"matched_task_passes": len(keys), "scenarios": len({k[1].split("_")[0] for k in keys}),
            "missing_in_A": sum(1 for k in keys if A[k].get("missing")), "missing_in_B": sum(1 for k in keys if B[k].get("missing")),
            "bill_ratio": r["ratio"], "bill_boot95": r["boot95"], "bill_label": lab,
            "acc_A": a["acc_A"], "acc_B": a["acc_B"], "acc_diff": a["diff"], "acc_boot95": a["boot95"], "acc_t95": a["t95"],
            "loss_bounded_at_m_boot": {m: v["boot_lower_above_-m"] for m, v in a["vs_margins"].items()}}


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True); ap.add_argument("--prefix", required=True); ap.add_argument("--arms", required=True)
    ap.add_argument("--contrasts", required=True); ap.add_argument("--reasons", default=TIMEOUT)
    ap.add_argument("--boot", type=int, default=2000); ap.add_argument("--seed", type=int, default=20261213); ap.add_argument("--out")
    a = ap.parse_args(argv)
    reasons = [r for r in a.reasons.split(",") if r]
    R = {arm: readings(a.runs, a.prefix, arm, reasons) for arm in a.arms.split(",")}
    out = {"prefix": a.prefix, "counted_reasons": reasons, "estimation_only": True,
           "per_arm": {arm: {"finished_records": len(R[arm][0]), "strict_records": len(R[arm][1]), **R[arm][4]} for arm in R}, "contrasts": {}}
    for c in a.contrasts.split(","):
        x, y = c.split(":")
        out["contrasts"][f"{x}/{y}"] = {
            "implemented_complete_case": short(R[x][0], R[y][0], a.boot, a.seed),
            "implemented_bound_missing_as_failures": short(R[x][2], R[y][2], a.boot, a.seed),
            "strict_complete_case": short(R[x][1], R[y][1], a.boot, a.seed),
            "strict_bound_missing_as_failures": short(R[x][3], R[y][3], a.boot, a.seed)}
    s = json.dumps(out, indent=1)
    if a.out:
        open(a.out, "w").write(s + "\n")
    print(s)


if __name__ == "__main__":
    main(sys.argv[1:])
