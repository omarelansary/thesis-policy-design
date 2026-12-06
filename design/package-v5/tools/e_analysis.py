"""Stage A analysis per method notes N1 and N2 (lead, 2026-12-06): exact small-sample reporting for E0 cells, pooled variant rows, and the solo/concurrent interference check. Offline; stdlib only.
  python3 -I tools/e_analysis.py cells PLAN:LEDGER [PLAN:LEDGER ...]            per-cell counts, exact intervals, labels, extension demand
  python3 -I tools/e_analysis.py interference PLAN:LEDGER ... --other LEDGER [LEDGER ...]   control retention and latency, solo vs concurrent windows
"""
import json, math, os, statistics, sys, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e_probe as E

KEY = ("control", "fresh", "append_tool", "append_defs_msg", "append_turn", "remove_last")


def binom_cdf(k, n, p): return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, k + 1))


def clopper_pearson(k, n, alpha=0.05):
    """Exact two-sided interval for a proportion (bisection on the binomial CDF)."""
    # lower: smallest p with P(X >= k) >= alpha/2 ; upper: largest p with P(X <= k) >= alpha/2
    def lower():
        if k == 0: return 0.0
        a, b = 0.0, 1.0
        for _ in range(60):
            m = (a + b) / 2
            if 1 - binom_cdf(k - 1, n, m) < alpha / 2: a = m
            else: b = m
        return (a + b) / 2
    def upper():
        if k == n: return 1.0
        a, b = 0.0, 1.0
        for _ in range(60):
            m = (a + b) / 2
            if binom_cdf(k, n, m) > alpha / 2: a = m
            else: b = m
        return (a + b) / 2
    return round(lower(), 3), round(upper(), 3)


def load(pairs):
    """Merge PLAN:LEDGER pairs (original, resumed, extension plans) for one model: returns plan-like dict and a family->rows dict (HTTP 200 only) and all rows."""
    fams = {}; plan0 = None; allrows = []
    for pr in pairs:
        pp, ll = pr.split(":"); p = json.load(open(pp)); plan0 = plan0 or p
        assert p["kind"] == "e0" and p["model"] == plan0["model"]
        for f in p["families"]: fams.setdefault(f["id"], f)
        allrows += [json.loads(l) for l in open(ll)]
    rows = {}
    for r in allrows:
        if r["http"] == 200: rows.setdefault(r["family"], {})[r["step"]] = r
    return plan0, fams, rows, allrows


def family_values(plan, fams, rows):
    out = []
    for fid, f in fams.items():
        r = rows.get(fid, {}); w = r.get(f"warm{plan['warm'] - 1}"); p = r.get("probe"); c = r.get("recheck"); p2 = r.get("probe2")
        if not (w and p and w["usage"]["cached"] is not None and p["usage"]["cached"] is not None): out.append({"f": f, "complete": False}); continue
        cw = w["usage"]["cached"]; cp = p["usage"]["cached"]
        out.append({"f": f, "complete": True, "cw": cw, "Rw": cp / cw if cw else None, "Rw2": (p2["usage"]["cached"] / cw) if (p2 and cw) else None, "Rback": (c["usage"]["cached"] / cw) if (c and cw) else None,
                    "leak": cp / p["usage"]["prompt"], "gap": (p["t"] - p["latency_s"]) - w["t"], "gap_completion": p["t"] - w["t"], "prompt": p["usage"]["prompt"], "lat": p["latency_s"], "t": p["t"], "pos": f["meta"]["pos"]})
    return out


def label(rs):
    hi = sum(1 for x in rs if x >= 0.9); lo = sum(1 for x in rs if x <= 0.2); n = len(rs)
    if n and hi == n: return "preserved"
    if n and lo == n: return "broken"
    if n and max(rs) - min(rs) <= 0.10 and lo == 0 and hi == 0: return "partial-consistent"  # all families partial and within 0.10 of each other (for example a change late in the prompt keeps the share before it)
    return "mixed"


def cells(pairs):
    plan, fams, rows, allrows = load(pairs); vals = family_values(plan, fams, rows); cs = {}
    for v in vals: cs.setdefault((v["f"]["size"], v["f"]["variant"], v["f"]["gap_s"]), []).append(v)
    out = []
    for (size, var, gap), vs in sorted(cs.items()):
        ok = [v for v in vs if v["complete"] and v["cw"] and v["cw"] > 0]; med_cw = statistics.median(v["cw"] for v in ok) if ok else 0
        used = [v for v in ok if v["cw"] >= 0.5 * med_cw]; n = len(used); rs = [v["Rw"] for v in used]
        if not n: out.append({"size": size, "variant": var, "gap_s": gap, "n": 0, "n_planned": len(vs)}); continue
        hi = sum(1 for x in rs if x >= 0.9); lo = sum(1 for x in rs if x <= 0.2)
        row = {"size": size, "variant": var, "gap_s": gap, "n": n, "n_planned": len(vs), "n_warm_failed": len(ok) - n, "n_incomplete": len(vs) - len(ok), "n_ge_0.9": hi, "ci_ge_0.9": clopper_pearson(hi, n), "n_le_0.2": lo, "n_mid": n - hi - lo,
               "Rw_min": round(min(rs), 3), "Rw_median": round(statistics.median(rs), 3), "Rw_max": round(max(rs), 3), "median_interval_coverage": round(1 - 2 * 0.5 ** n, 3) if n >= 2 else None,
               "Rw2_median": round(statistics.median([v["Rw2"] for v in used if v["Rw2"] is not None]), 3) if any(v["Rw2"] is not None for v in used) else None,
               "Rback_median": round(statistics.median([v["Rback"] for v in used if v["Rback"] is not None]), 3) if any(v["Rback"] is not None for v in used) else None,
               "leak_median": round(statistics.median(v["leak"] for v in used), 3), "prompt_median": statistics.median(v["prompt"] for v in used), "realised_gap_median": round(statistics.median(v["gap"] for v in used), 1),
               "pos_tools_first": round(used[0]["pos"]["tools_first"], 3), "pos_system_first": round(used[0]["pos"]["system_first"], 3), "label": label(rs)}
        row["needs_extension"] = (var in KEY and (row["label"] == "mixed") and n < 12)
        out.append(row)
    return out


def pooled(rows):
    by = {}
    for r in rows:
        if r.get("n"): by.setdefault(r["variant"], []).append(r)
    out = []
    for v, rs in sorted(by.items()):
        labs = {r["label"] for r in rs}; n = sum(r["n"] for r in rs); hi = sum(r["n_ge_0.9"] for r in rs); lo = sum(r["n_le_0.2"] for r in rs)
        claim = ("pooled claim allowed: all cells preserved" if labs == {"preserved"} else "pooled claim allowed: all cells broken" if labs == {"broken"} else "all cells partial-consistent: report retention against the position expectation by cell" if labs == {"partial-consistent"} else "no pooled claim: cells disagree or are mixed")
        out.append({"variant": v, "cells": len(rs), "families": n, "n_ge_0.9": hi, "ci_ge_0.9": clopper_pearson(hi, n), "n_le_0.2": lo, "labels": sorted(labs), "claim": claim})
    return out


def interference(pairs, others, window_s=120):
    plan, fams, rows, allrows = load(pairs); ot = sorted(json.loads(l)["t"] for f in others for l in open(f)); vals = [v for v in family_values(plan, fams, rows) if v["complete"] and v["f"]["variant"] == "control" and v["cw"]]
    import bisect
    def conc(t):
        i = bisect.bisect_left(ot, t - window_s); return i < len(ot) and ot[i] <= t + window_s
    g = {"solo": [], "concurrent": []}
    for v in vals: g["concurrent" if conc(v["t"]) else "solo"].append(v)
    res = {}
    for k, vs in g.items(): res[k] = {"n_control": len(vs), "Rw_median": round(statistics.median(v["Rw"] for v in vs), 3) if vs else None, "probe_latency_median_s": round(statistics.median(v["lat"] for v in vs), 2) if vs else None}
    n429 = {"solo": 0, "concurrent": 0}
    for r in allrows:
        if r["http"] == 429: n429["concurrent" if conc(r["t"]) else "solo"] += 1
    res["http429"] = n429; s, c = res["solo"], res["concurrent"]
    if s["n_control"] >= 6 and c["n_control"] >= 6:
        det = abs(s["Rw_median"] - c["Rw_median"]) > 0.10 or (s["probe_latency_median_s"] and c["probe_latency_median_s"] / s["probe_latency_median_s"] > 1.5) or (n429["concurrent"] > 0 and n429["solo"] == 0)
        res["verdict"] = "INTERFERENCE DETECTED: run remaining blocks sequentially" if det else "no interference detected at the declared criteria"
    else: res["verdict"] = "untested: fewer than 6 control families in a window"
    return res


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("cells"); c.add_argument("pairs", nargs="+")
    i = sp.add_parser("interference"); i.add_argument("pairs", nargs="+"); i.add_argument("--other", nargs="+", required=True)
    a = ap.parse_args()
    if a.cmd == "cells":
        rows = cells(a.pairs)
        for r in rows: print(json.dumps(r))
        print("POOLED"); [print(json.dumps(r)) for r in pooled(rows)]
        print("EXTENSION_DEMAND", sum(1 for r in rows if r.get("needs_extension")), "cells; families to add (2 each):", 2 * sum(1 for r in rows if r.get("needs_extension")))
    else: print(json.dumps(interference(a.pairs, a.other), indent=1))


if __name__ == "__main__": main()
