#!/usr/bin/env python3
"""Lead (2026-12-13; AUTH-080 am. 1, INT-T-138): three diagnostic requests to GLM-5.3-Flash on the university route, to decide whether
A1's probe loop is model behaviour or a route/harness compatibility issue. Hypothesis: the GLM deployment restricts tool-call names to the
declared tools, so a direct call to a found (undeclared) tool is turned into the only declared tool with the same app prefix (spotify__login).
Reads the key file like run_launch.py (never printed); appends each request to the phase dir's diag ledger; prints names, arguments and reasoning only.
  ~/r3-work/venv/bin/python tools/rq/glm_diag.py OUT.json"""
import json, os, sys, time, urllib.request
PH = json.load(open(os.path.expanduser("~/.e-probe/rq-pilot-glmflash.json")))
KEY = open(os.path.expanduser("~/.e-probe/scads.key")).read().strip()
TOOLS = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None
def fn(name, desc, props, req):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {"type": "object", "properties": props, "required": req}}}
LOGIN = fn("spotify__login", "Login to your Spotify account.", {"username": {"type": "string"}, "password": {"type": "string"}}, ["username", "password"])
CALL = fn("tools__call", "Call any tool found with tools__search by its name with its arguments.", {"name": {"type": "string"}, "arguments": {"type": "object"}}, ["name", "arguments"])
SONGS = fn("spotify__show_song_library", "Show the songs in your Spotify song library.", {"access_token": {"type": "string"}, "page_index": {"type": "integer"}}, ["access_token"])
USER = "You are already logged in to Spotify; your access token is 'tok123'. Call the function spotify__show_song_library with access_token 'tok123' and page_index 0 now. Do not log in again."
CASES = {"D1_undeclared_with_login_and_call": [LOGIN, CALL], "D2_declared": [LOGIN, CALL, SONGS], "D3_undeclared_login_only": [LOGIN]}
out = {}
for k, tools in CASES.items():
    body = {"model": PH["model"], "messages": [{"role": "user", "content": USER}], "tools": tools, "tool_choice": "auto", "temperature": 0}
    req = urllib.request.Request(PH["base_url"].rstrip("/") + "/chat/completions", data=json.dumps(body).encode(), headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    t = time.time()
    try:
        r = json.load(urllib.request.urlopen(req, timeout=300)); m = r["choices"][0]["message"]
        out[k] = {"declared": [x["function"]["name"] for x in tools], "calls": [(c["function"]["name"], c["function"]["arguments"]) for c in (m.get("tool_calls") or [])],
                  "content": (m.get("content") or "")[:400], "reasoning": (m.get("reasoning_content") or "")[-600:], "finish": r["choices"][0]["finish_reason"], "usage": r.get("usage")}
    except Exception as e:  # noqa: BLE001
        out[k] = {"error": f"{type(e).__name__}: {str(e)[:200]}"}
    os.makedirs(PH["phase_dir"], exist_ok=True)
    with open(os.path.join(PH["phase_dir"], "diag-requests.jsonl"), "a") as f:
        f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "case": k, "secs": round(time.time() - t, 1)}) + "\n")
json.dump(out, open(sys.argv[1], "w"), indent=1); print(json.dumps(out, indent=1)[:6000])
