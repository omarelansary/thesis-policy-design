"""D6 round 4 ADDENDUM (supplementary, exploratory; separately authorized by the human in the session on 2026-12-06, NOT covered by round 4's original no-API limit).
Cache behaviour of tool-definition edits on the university API (ScaDS), model deepseek-ai/DeepSeek-V4.1-Flash, endpoint /chat/completions.
Synthetic prompt: one system text (~800 tokens, with a random nonce at its start so that earlier cache entries cannot match) and 20 synthetic tool definitions (~150 tokens each). No private content.
Six requests per replicate: base (cold), base again, one tool appended at the end, the same again, one tool inserted at the front, tool 10 edited in place. Reads usage fields only (token counts).
Credentials come from the environment only (SCADS_API_KEY, SCADS_BASE_URL) and are never printed. Request cap agreed: 14; 12 sent (replicate 1: six HTTP 200; replicate 2: six HTTP 429, no retry).
Run: env -i PATH="$PATH" SCADS_API_KEY=... SCADS_BASE_URL=... python3 -I design/package-v5/tools/d6r4_scads_f2a_probe.py   (do not re-run without a new authorization)"""
import json, os, sys, time, random, urllib.request, urllib.error
KEY, BASE = os.environ["SCADS_API_KEY"], os.environ["SCADS_BASE_URL"].rstrip("/")
M = "deepseek-ai/DeepSeek-V4.1-Flash"
def call(body):
    req = urllib.request.Request(BASE + "/chat/completions", data=json.dumps(body).encode(), method="POST", headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r: return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e: return e.code, {"err": e.read().decode()[:150]}
    except Exception as e: return 0, {"err": type(e).__name__}
def tool(i, tag=""):
    return {"type": "function", "function": {"name": f"tool_{tag}{i}", "description": f"Synthetic tool number {i}{tag}. " + "It performs a documented operation on a record and returns a short status string. " * 4,
            "parameters": {"type": "object", "properties": {"record_id": {"type": "string", "description": "Identifier of the record to operate on, as a string."}, "mode": {"type": "string", "enum": ["fast", "safe", "dry_run"], "description": "Execution mode."}}, "required": ["record_id"]}}}
def run(label, tools, nonce):
    body = {"model": M, "messages": [{"role": "system", "content": f"[{nonce}] You are a terse assistant. " + "Follow the instructions carefully. " * 150}, {"role": "user", "content": "Reply with the word ok. Do not call any tool."}], "tools": tools, "tool_choice": "none", "max_tokens": 8, "temperature": 0}
    s, j = call(body)
    u = j.get("usage", {}) if s == 200 else {}
    d = u.get("prompt_tokens_details") or {}
    c = u.get("prompt_cache_hit_tokens", d.get("cached_tokens"))
    print(f"{label}: status {s} prompt {u.get('prompt_tokens')} cached {c} miss {u.get('prompt_cache_miss_tokens')}" + ("" if s == 200 else f" {j}"))
    time.sleep(2)
for rep in (1, 2):
    nonce = f"{random.Random().random():.12f}"
    base = [tool(i) for i in range(20)]
    print(f"--- replicate {rep}")
    run("1 base (cold)", base, nonce)
    run("2 base again", base, nonce)
    run("3 append tool 21 at end", base + [tool(20)], nonce)
    run("4 append again (same as 3)", base + [tool(20)], nonce)
    run("5 insert new tool at front", [tool(99)] + base, nonce)
    run("6 edit tool 10 in place (middle)", base[:10] + [tool(10, "x")] + base[11:], nonce)
