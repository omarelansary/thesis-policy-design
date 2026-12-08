"""One-request liveness probe per model, ordered by the human on 2026-12-08 (INT-T-128). Does not clear any stop flag, does not use the harness.
Reads only ~/.e-probe/scads.key and the phase file; the key is never printed. Writes a ledger file into the phase directory (so the request counts against the ceiling).
  python3 -I tools/stagec_probe.py dsflash|gptoss
"""
import json, os, sys, time, urllib.request, urllib.error
which = sys.argv[1]
pf = os.path.expanduser({"dsflash": "~/.e-probe/phaseC-dsflash.json", "gptoss": "~/.e-probe/phaseC-gptoss.json"}[which])
ph = json.load(open(pf)); key = open(os.path.expanduser("~/.e-probe/scads.key")).read().strip()
ts = lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
led = os.path.join(ph["phase_dir"], f"ledger-probe-{which}-{int(time.time())}.jsonl"); rid = f"probe-{which}-1"
def w(o): open(led, "a").write(json.dumps(o) + "\n")
w({"kind": "init", "note": "Stage C liveness probe (human order 2026-12-08)"}); w({"kind": "pending", "id": rid, "est": 0.0001, "task": "probe", "ts": ts()})
body = json.dumps({"model": ph["model"], "messages": [{"role": "user", "content": "Reply with the single word OK."}], "max_tokens": 64, "temperature": 0}).encode()
req = urllib.request.Request(ph["base_url"] + "/chat/completions", body, {"Authorization": "Bearer " + key, "Content-Type": "application/json"})
t0 = time.time(); out = {"model": ph["model"]}
try:
    r = urllib.request.urlopen(req, timeout=120); st = r.status; hd = dict(r.headers); data = json.load(r)
    out.update(http=st, reply=(data["choices"][0]["message"].get("content") or "")[:40], usage=data.get("usage"))
except urllib.error.HTTPError as e:
    st = e.code; hd = dict(e.headers); out.update(http=st, error=e.read()[:200].decode("utf8", "replace"))
except Exception as e:
    st = None; hd = {}; out.update(http=None, error=repr(e)[:200])
out["latency_s"] = round(time.time() - t0, 2)
out["limits"] = {k: v for k, v in hd.items() if k.lower().startswith("x-ratelimit") or k.lower() == "retry-after"}
w({"kind": "done", "id": rid, "spend": 0.0, "http": st, "ts": ts(), "failed": None if st == 200 else "probe-failure", **({"retry_after": hd.get("retry-after")} if st == 429 else {})})
print(json.dumps(out, indent=1))
