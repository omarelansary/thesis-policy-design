#!/usr/bin/env python3
"""WS23, health of the running second test: finished runs, faults and speed only. It never prints solved tasks or bills.  ws23_health.py trial|test"""
import collections, glob, json, os, re, sys, time
st = sys.argv[1]; ALL = {"trial": 135, "test": 2520}[st]; L = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/" + {"trial": "runs-ws23-trial", "test": "runs-ws23"}[st] + "/"
N, E, last, first, U = collections.Counter(), collections.Counter(), collections.defaultdict(float), time.time(), collections.Counter()
for d in glob.glob(L + "sc*"):
    m, p, a = re.search(r"/sc(\w\w)-g(\d)-(\w+)-p1", d).groups(); f = d + "/trace/calls.jsonl"
    if os.path.exists(d + "/run-meta.json"): first = min(first, os.path.getctime(d + "/run-meta.json"))
    if os.path.exists(f): last[m] = max(last[m], os.path.getmtime(f))
    try: S = json.load(open(d + "/stats.json"))["tasks"]
    except (OSError, ValueError, KeyError): S = {}
    for t, r in S.items():
        if r.get("exception") == "Stop": E[m, a + " broken off"] += 1; continue
        N[m, a] += 1; U[m, p] += 1
        if r.get("exception"): E[m, a + " exception " + str(r["exception"])[:50]] += 1
        elif r.get("terminated") not in ("completed_called", "step_cap"): E[m, a + " ended " + str(r.get("terminated"))[:40]] += 1
    try: s = open(d + "/console.log", errors="ignore").read(); E[m, a + " our code in a traceback"] += len(re.findall(r'File "[^"]*(?:policy_modules|run_hooks|ws8_memory)[^"]*", line', s))
    except OSError: pass
h = (time.time() - first) / 3600; n = sum(N.values()); print(f"{time.strftime('%F %H:%M')}  {n} of {ALL} runs finished in {h:.1f} h" + (f"; at this speed {(ALL - n) / (n / h):.0f} h more" if n else ""))
for m in ("ds", "gl", "gp"): print(m, {a: N[m, a] for a in ("a1", "m5_rabk", "m5_noexp", "ca", "k0")}, "first/later tasks", U[m, "1"], U[m, "2"], f"last request {(time.time() - last[m]) / 60:.0f} min ago", {k[1]: v for k, v in E.items() if k[0] == m and v})
