"""ScaDS limit probe, part 2 (AUTH-041): one tiny request per remaining chat model to read its limit headers, and one request with a ~4,000-token prompt on a model with room
(DeepSeek) to see whether the token limit counts input tokens. Same rules as part 1 (environment-only credentials, whitelisted headers, at most 60 requests in all across both parts)."""
import json, os, sys, time, urllib.error, urllib.request
KEY, BASE = os.environ.get("SCADS_API_KEY"), os.environ.get("SCADS_BASE_URL")
if not KEY or not BASE: sys.exit("SCADS_API_KEY and SCADS_BASE_URL must be set; nothing was sent")
BASE = BASE.rstrip("/")
def call(body):
    req = urllib.request.Request(BASE + "/chat/completions", data=json.dumps(body).encode(), method="POST", headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=120) as r: return r.status, dict(r.headers), r.read().decode("utf-8", "replace"), time.time() - t0
    except urllib.error.HTTPError as e: return e.code, dict(e.headers), e.read().decode("utf-8", "replace"), time.time() - t0
    except Exception as e: return 0, {}, type(e).__name__, time.time() - t0
def lim(h): return {k.replace("x-ratelimit-model_per_key-", ""): v for k, v in {k.lower(): v for k, v in h.items()}.items() if k.startswith("x-ratelimit")}
out = {}
for m in ("MiniMaxAI/MiniMax-M3.1-Flash", "zai-org/GLM-5.3-Flash", "openai/gpt-oss-120b", "Qwen/Qwen3.8-27B", "mistralai/Mistral-Large-4", "meta-llama/Llama-3.3-70B-Instruct", "google/gemma-4-26B-A4B-it"):
    s, h, t, dt = call({"model": m, "messages": [{"role": "user", "content": "Reply with the word ok."}], "max_tokens": 8, "temperature": 0})
    out[m] = {"status": s, "limits": lim(h), "error": t[:200] if s != 200 else None}
    time.sleep(1)
# does the token limit count input tokens? one DeepSeek request with a long prompt, remaining before and after
m = "deepseek-ai/DeepSeek-V4.1-Flash"
s1, h1, _, _ = call({"model": m, "messages": [{"role": "user", "content": "Reply with the word ok."}], "max_tokens": 8, "temperature": 0})
long = ("alpha beta gamma delta " * 800) + "Reply with the word ok."
s2, h2, t2, _ = call({"model": m, "messages": [{"role": "user", "content": long}], "max_tokens": 8, "temperature": 0})
u = (json.loads(t2).get("usage") or {}) if s2 == 200 else {}
s3, h3, _, _ = call({"model": m, "messages": [{"role": "user", "content": "Reply with the word ok."}], "max_tokens": 8, "temperature": 0})
out["token_limit_counts_input"] = {"remaining_tokens_before": lim(h1).get("remaining-tokens"), "long_request_prompt_tokens": u.get("prompt_tokens"), "remaining_tokens_after_long": lim(h3).get("remaining-tokens"), "statuses": [s1, s2, s3]}
json.dump(out, open("design/package-v5/inputs/main/SCADS-LIMITS-RAW2.json", "w"), indent=1)
print(json.dumps(out, indent=1))
