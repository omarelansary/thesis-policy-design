"""D6 round 4 ADDENDUM (supplementary; separately authorized by the human on 2026-12-06): connectivity probe of the university API (ScaDS).
One GET /models and one tiny chat request ("Reply with the word ok.", max_tokens 16, temperature 0) per candidate model. Credentials from the environment only; never printed.
As run, the candidate list was edited between three runs (run 1: names containing GLM-5.3, DeepSeek-V4.1-Flash or MiniMax-M3 -> only DeepSeek matched; run 2: names containing GLM or MiniMax -> none; run 3: gpt-oss-120b, gemma-4-26B-A4B-it, alias-reasoning). This file takes the candidates from the command line instead.
Run: env -i PATH="$PATH" SCADS_API_KEY=... SCADS_BASE_URL=... python3 -I design/package-v5/tools/d6r4_scads_probe.py MODEL [MODEL ...]   (do not re-run without a new authorization)"""
import json, os, sys, time, urllib.request, urllib.error
KEY, BASE = os.environ.get("SCADS_API_KEY"), os.environ.get("SCADS_BASE_URL")
if not KEY or not BASE: sys.exit("env missing; nothing sent")
BASE = BASE.rstrip("/")
def call(path, body=None):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body else None, method="POST" if body else "GET", headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=90) as r: return r.status, r.read().decode("utf-8", "replace"), time.time() - t0
    except urllib.error.HTTPError as e: return e.code, e.read().decode("utf-8", "replace")[:150], time.time() - t0
    except Exception as e: return 0, type(e).__name__, time.time() - t0
s, t, dt = call("/models")
ids = []
if s == 200:
    ids = [m["id"] for m in json.loads(t).get("data", [])]
print("GET /models:", s, f"{dt:.1f}s", len(ids), "models")
print("models:", ids)
cands = sys.argv[1:]
print("candidates:", cands)
for m in cands:
    s, t, dt = call("/chat/completions", {"model": m, "messages": [{"role": "user", "content": "Reply with the word ok."}], "max_tokens": 16, "temperature": 0})
    if s == 200:
        j = json.loads(t); u = j.get("usage", {})
        print(f"{m}: 200 {dt:.1f}s prompt {u.get('prompt_tokens')} completion {u.get('completion_tokens')}")
    else:
        print(f"{m}: {s} {dt:.1f}s {t[:120]}")
    time.sleep(1)
