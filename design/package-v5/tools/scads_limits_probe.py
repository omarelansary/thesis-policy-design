"""ScaDS limit probe (AUTH-041, INT-T-067). Free university API (LiteLLM proxy). Reads SCADS_API_KEY and SCADS_BASE_URL from the environment only; never prints or stores them.
Sends at most 60 requests in all (tiny: max_tokens 8, no tools, no task text), plus read-only GETs of the model list and the key/model information endpoints
(whitelisted limit fields only). One short burst per target model, stopped at the first HTTP 429 (whose text states the limit), 75 s between models.
Run: env -i PATH=... SCADS_API_KEY=... SCADS_BASE_URL=... python3 -I design/package-v5/tools/scads_limits_probe.py"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

KEY, BASE = os.environ.get("SCADS_API_KEY"), os.environ.get("SCADS_BASE_URL")
if not KEY or not BASE:
    sys.exit("SCADS_API_KEY and SCADS_BASE_URL must be set; nothing was sent")
BASE = BASE.rstrip("/")
SENT = [0]
LIMIT_WORDS = re.compile(r"(ratelimit|rate-limit|retry-after|x-litellm|limit)", re.I)


def call(path, body=None):
    if body is not None:
        if SENT[0] >= 60:
            raise SystemExit("request cap of 60 reached")
        SENT[0] += 1
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body is not None else None, method="POST" if body is not None else "GET",
                                 headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8", "replace"), time.time() - t0
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode("utf-8", "replace"), time.time() - t0
    except Exception as e:  # noqa: BLE001
        return 0, {}, f"{type(e).__name__}", time.time() - t0


def hdrs(h):
    return {k.lower(): v for k, v in h.items() if LIMIT_WORDS.search(k)}


out = {"requests_sent": 0}
s, h, txt, t = call("/models")
ids = []
if s == 200:
    js = json.loads(txt)
    data = js.get("data", [])
    ids = [m.get("id") for m in data]
    extra = sorted({k for m in data for k in m if k not in ("id", "object", "created", "owned_by")})
    out["models_endpoint"] = {"status": s, "count": len(ids), "ids": ids, "extra_fields": extra}
else:
    out["models_endpoint"] = {"status": s}
WHITE_KEY = ("rpm_limit", "tpm_limit", "max_parallel_requests", "model_rpm_limit", "model_tpm_limit", "max_budget", "budget_duration", "models", "soft_budget", "spend")
for path in ("/key/info", "/v1/key/info", "/model/info", "/v1/model/info"):
    s, h, txt, t = call(path)
    rec = {"status": s}
    if s == 200:
        try:
            js = json.loads(txt)
        except Exception:  # noqa: BLE001
            js = {}
        if "info" in js:                                         # key info: limit fields only
            rec["key_limits"] = {k: v for k, v in js["info"].items() if k in WHITE_KEY and k != "models"}
        if "data" in js:                                         # model info: per model, limit-like fields only
            keep = {}
            for m in js["data"]:
                name = m.get("model_name")
                mi, lp = m.get("model_info") or {}, m.get("litellm_params") or {}
                keep[name] = {k: v for k, v in {**{f"info.{a}": mi.get(a) for a in ("max_input_tokens", "max_output_tokens", "max_tokens")},
                                                **{f"params.{a}": lp.get(a) for a in ("rpm", "tpm", "max_parallel_requests")}}.items() if v is not None}
            rec["model_limits"] = keep
    out[path] = rec
pick = []
for pat in (r"glm[-_. ]?5[._-]?3(?!.*flash)", r"minimax[-_. ]?m3(?!.*flash)", r"deepseek"):
    m = [i for i in ids if i and re.search(pat, i, re.I)]
    if m:
        pick.append(m[0])
out["targets"] = pick
out["bursts"] = {}
for n, model in enumerate(pick):
    if n:
        time.sleep(75)
    log = []
    for k in range(12):
        s, h, txt, t = call("/chat/completions", {"model": model, "messages": [{"role": "user", "content": "Reply with the word ok."}], "max_tokens": 8, "temperature": 0})
        e = {"i": k + 1, "status": s, "latency_s": round(t, 2), "headers": hdrs(h)}
        if s == 200:
            try:
                u = json.loads(txt).get("usage") or {}
                e["usage"] = {a: u.get(a) for a in ("prompt_tokens", "completion_tokens", "total_tokens")}
            except Exception:  # noqa: BLE001
                pass
        else:
            e["error_text"] = txt[:400]
        log.append(e)
        if s in (429, 401, 403) or s == 0:
            break
        time.sleep(0.4)
    out["bursts"][model] = log
out["requests_sent"] = SENT[0]
json.dump(out, open("design/package-v5/inputs/main/SCADS-LIMITS-RAW.json", "w"), indent=1)
print(json.dumps({k: (v if k != "models_endpoint" else {a: b for a, b in v.items() if a != "ids"} | {"has_ids": len(v.get("ids", []))}) for k, v in out.items()}, indent=1)[:6000])
