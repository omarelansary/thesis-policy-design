#!/usr/bin/env python3
"""WS27, how much waiting time the smarter search adds (AUTH-121).  ws27_latency.py      from the repository root; at most 120 embedding requests, one after another; nothing about the queries' text is printed.
Queries: different ones written by the models in the practice runs. Every second query over a new connection (as the agents do it), the others over a connection kept open. Then, on this computer: the comparison with all tools, and the keyword ranking."""
import glob, json, os, pathlib, sys, time
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; F = PK / "inputs/rq/ws27"; sys.path[:0] = [str(HERE), str(PK / "tools/fixed_surface")]


def mid(v): v = sorted(v); return {"n": len(v), "middle": round(v[len(v) // 2], 3), "slowest 10% from": round(v[len(v) * 9 // 10], 3), "longest": round(v[-1], 3)}


def child():
    import policy_modules_search as MS, fixed_surface as fs, requests
    url, key = os.environ["SCADS_BASE_URL"], os.environ.pop("SCADS_API_KEY"); Q = sorted({s["query"] for f in glob.glob(str(PK / "inputs/pilot/local/runs-ws27*/*/queries.jsonl")) if "ws27-test" not in f for l in open(f) for s in json.loads(l)["searches"] if isinstance(s["query"], str) and s["query"].strip()})[:120]
    MS.setup(MS.client(url, key)); B = fs.BM25(list(MS.docs().values())); T = {"new connection": [], "connection kept open": [], "comparing with 469 tools, here": [], "keywords, here": []}; bad = 0; new = MS.S["ask"]; ses = requests.Session(); real = requests.post
    for i, q in enumerate(Q):
        requests.post = ses.post if i % 2 else real; t = time.perf_counter()
        try: v, _ = new([MS.INSTR + q])
        except Exception as e: bad += 1; print("failed:", type(e).__name__); continue  # noqa: BLE001
        T["connection kept open" if i % 2 else "new connection"].append(time.perf_counter() - t); t = time.perf_counter(); s = [MS.dot(v[0], x) for x in MS.S["vec"]]; sorted(range(len(s)), key=lambda k: -s[k]); T["comparing with 469 tools, here"].append(time.perf_counter() - t)
        t = time.perf_counter(); B.rank(q); T["keywords, here"].append(time.perf_counter() - t); time.sleep(.2)
    o = {"when_utc": time.strftime("%FT%TZ", time.gmtime()), "different queries": len(Q), "failed": bad, "seconds": {k: mid(v) for k, v in T.items()}}; p = F / "latency.json"; L = json.load(open(p)) if p.exists() else []; p.write_text(json.dumps(L + [o], indent=1)); print(json.dumps(o, indent=1))


if __name__ == "__main__":
    if "--price" in sys.argv: child()
    else:
        s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}; p = F / "live/phase-vectors.json"
        exec(compile(s.replace('"tools/v5_policy.py"', '"tools/rq/ws27_latency.py"'), "run_launch(ws27 latency)", "exec"), g); g["main"](["--phase-file", str(p), "--"])
