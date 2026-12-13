#!/usr/bin/env python3
"""WS5: throughput model from stored Stage C evidence (offline; reads inputs/stagec/phase-*/limits-series.jsonl and inputs/pilot/local/runs-scads/sc{ds,gp}-*/trace/calls.jsonl; no request).
  python3 -I tools/rq/run_throughput.py [--out inputs/rq/ws5/throughput.json]   prints tables and writes the JSON
Quantities: requests per active hour by number of concurrent processes (mean number of live run folders per active minute) and by UTC hour band; mean output tokens and latency per request; limits seen per UTC hour
(modal request/min, parallel, output tokens/min); the bounds a harness with the Stage C limiter can reach: requests/min (0.7 x limit when the limit is 4 or more, the limiter's headroom rule), output tokens/min
(0.9 x limit / mean output per request) and parallel ((limit - 1) x 60 / mean latency); expected hours for N requests."""
import collections, datetime, glob, json, os, statistics, sys

PK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUNS = os.path.join(PK, "inputs/pilot/local/runs-scads")
PHASE = {"dsflash": os.path.join(PK, "inputs/stagec/phase-dsflash"), "gptoss": os.path.join(PK, "inputs/stagec/phase-gptoss")}
PREFIX = {"dsflash": "scds-", "gptoss": "scgp-"}


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else float("nan")


def traces(mt):
    rows = []
    for d in glob.glob(os.path.join(RUNS, PREFIX[mt] + "*")):
        f = os.path.join(d, "trace/calls.jsonl")
        if not os.path.exists(f):
            continue
        run = os.path.basename(d)
        for l in open(f):
            try:
                r = json.loads(l)
                rows.append((r["ts"], run, r.get("status"), r.get("completion") or 0, r.get("latency_s") or 0.0, r.get("task")))
            except Exception:
                pass
    return rows


def limits(mt):
    out = []
    for l in open(os.path.join(PHASE[mt], "limits-series.jsonl")):
        try:
            r = json.loads(l)
            out.append(r)
        except Exception:
            pass
    return out


def analyse(mt):
    rows = traces(mt)
    hours = collections.defaultdict(lambda: {"n": 0, "runs": set(), "out": 0})
    for ts, run, st, comp, lat, task in rows:
        h = ts[:13]
        hours[h]["n"] += 1
        hours[h]["runs"].add(run)
        hours[h]["out"] += comp
    ok = [r for r in rows if r[2] == "ok"]
    mean_out = statistics.mean(r[3] for r in ok)
    mean_lat = statistics.mean(r[4] for r in ok if r[4] > 0)
    # only hours with at least 20 requests count as "active" (partial hours at the edge of a run are not a rate)
    active = {h: v for h, v in hours.items() if v["n"] >= 20}
    # process count of an hour = mean number of live runs per active minute (a run is live in a minute with a request in it or in the minute before or after);
    # the number of distinct run folders in the hour would overcount (sequential runs of one process) and is not used
    mins = collections.defaultdict(set)
    for ts, run, *_ in rows:
        mins[ts[:16]].add(run)
    def mnext(k, d):
        t = datetime.datetime.strptime(k, "%Y-%m-%dT%H:%M") + datetime.timedelta(minutes=d)
        return t.strftime("%Y-%m-%dT%H:%M")
    conc = collections.defaultdict(list)
    for k in mins:
        live = mins[k] | mins.get(mnext(k, -1), set()) | mins.get(mnext(k, 1), set())
        conc[k[:13]].append(len(live))
    for h, v in active.items():
        v["procs"] = max(1, round(statistics.mean(conc[h]))) if conc.get(h) else 1
    byproc = collections.defaultdict(list)
    for h, v in active.items():
        byproc[min(v["procs"], 6)].append(v["n"])
    byband = collections.defaultdict(list)
    for h, v in active.items():
        hh = int(h[11:13])
        byband[f"{hh // 6 * 6:02d}-{hh // 6 * 6 + 5:02d} UTC"].append(v["n"])
    lim = limits(mt)
    limhour = collections.defaultdict(collections.Counter)
    for r in lim:
        if r["lim"][0] is not None:
            limhour[int(r["ts"][11:13])][tuple(r["lim"])] += 1
    n429 = sum(1 for r in lim if r["st"] == 429)
    tok_per_min = [v["out"] / 60 for v in active.values()]
    hl = collections.defaultdict(collections.Counter)      # modal limit set per UTC hour (date and hour), to relate the achieved rate to the tier in force
    for r in lim:
        if r["lim"][0] is not None:
            hl[r["ts"][:13]][tuple(r["lim"])] += 1
    tier = collections.defaultdict(lambda: collections.defaultdict(list))
    for h, v in active.items():
        if h in hl:
            t = ",".join(hl[h].most_common(1)[0][0])
            tier[t][min(v["procs"], 6)].append(v["n"])
    by_tier = {t: {str(k): {"hours": len(x), "median_req_per_hour": statistics.median(x), "max": max(x), "median_per_process": round(statistics.median(x) / k)} for k, x in sorted(d.items())} for t, d in tier.items()}
    return {"requests_in_traces": len(rows), "ok_requests": len(ok), "mean_output_tokens": round(mean_out, 1), "mean_latency_s": round(mean_lat, 2), "active_hours": len(active),
            "per_process_count": {str(k): {"hours": len(v), "median": statistics.median(v), "p90": pct(v, .9), "max": max(v)} for k, v in sorted(byproc.items())},
            "per_utc_band": {k: {"hours": len(v), "median": statistics.median(v), "max": max(v)} for k, v in sorted(byband.items())},
            "achieved_by_limit_tier_and_processes": by_tier, "output_tokens_per_min_in_active_hours": {"median": round(statistics.median(tok_per_min)), "p90": round(pct(tok_per_min, .9)), "max": round(max(tok_per_min))},
            "limits_seen": {str(h): [{"limits(req/min,parallel,out tok/min)": list(k), "responses": n} for k, n in c.most_common(2)] for h, c in sorted(limhour.items())},
            "limits_overall": [{"limits": list(k), "responses": n} for k, n in collections.Counter(tuple(r["lim"]) for r in lim if r["lim"][0] is not None).most_common(6)],
            "responses_429": n429, "responses_total": len(lim)}


def bounds(rpm, par, tok, mean_out, mean_lat):
    """Requests per hour the Stage C limiter can reach: min of the three bounds."""
    b_rpm = (0.7 * rpm if rpm >= 4 else rpm) * 60
    b_tok = 0.9 * tok / mean_out * 60
    b_par = max(1.0, par - 1) * 60 / mean_lat * 60
    return {"req_per_hour_rpm": round(b_rpm), "req_per_hour_tokens": round(b_tok), "req_per_hour_parallel": round(b_par), "binding": min((b_rpm, "requests/min"), (b_tok, "output tokens/min"), (b_par, "parallel"))[1], "req_per_hour": round(min(b_rpm, b_tok, b_par))}


def hours_for(n, rate):
    return round(n / rate, 1) if rate else float("inf")


if __name__ == "__main__":
    res = {}
    for mt in PHASE:
        a = analyse(mt)
        a["bounds_by_limit_set"] = {}
        for ls in a["limits_overall"]:
            rpm, par, tok = (float(x) for x in ls["limits"])
            a["bounds_by_limit_set"][",".join(ls["limits"])] = bounds(rpm, par, tok, a["mean_output_tokens"], a["mean_latency_s"])
        res[mt] = a
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    txt = json.dumps(res, indent=1)
    if out:
        open(out, "w").write(txt + "\n")
    print(txt)
