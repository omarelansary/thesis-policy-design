#!/usr/bin/env python3
"""WS21, health of the running final test. Counts finished runs, faults and speed only; it never prints solved tasks or bills, so that nothing is read before the end."""
import collections, glob, json, os, re, time
L = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/runs-ws21/"; N = collections.Counter(); E = collections.Counter(); C = collections.Counter(); first = time.time(); last = collections.defaultdict(float)
for d in glob.glob(L + "sc*"):
    m, a = re.search(r"/sc(\w\w)-f1-(\w+)-p1", d).groups(); f = d + "/trace/calls.jsonl"
    if os.path.exists(f): first = min(first, os.path.getctime(d + "/run-meta.json") if os.path.exists(d + "/run-meta.json") else os.path.getmtime(f)); last[m] = max(last[m], os.path.getmtime(f))
    try: S = json.load(open(d + "/stats.json"))["tasks"]
    except (OSError, ValueError, KeyError): S = {}
    for t, r in S.items():
        if r.get("exception") == "Stop": E[m, "stopped"] += 1
        else: N[m, a] += 1; E[m, "exception " + str(r["exception"])[:60]] += bool(r.get("exception"))
    try: s = open(d + "/console.log", errors="ignore").read(); C[m, "our code in a traceback"] += len(re.findall(r'File "[^"]*(?:policy_modules|run_hooks|ws8_memory)[^"]*", line', s))
    except OSError: pass
h = (time.time() - first) / 3600; n = sum(N.values()); print(f"{n} of 2484 runs finished in {h:.1f} h" + (f"; at this speed {(2484 - n) / (n / h):.0f} h more" if n else ""))
for m in ("ds", "gl", "gp"): print(m, {a: N[m, a] for a in ("a1", "m3_rabk", "m5_rabk")}, f"last request {(time.time() - last[m]) / 60:.0f} min ago", {k[1]: v for k, v in (E + C).items() if k[0] == m and v})
