"""Offline test of the Stage C live gate (v5_phasec.py, AUTH-075): refusals before any request, a live run against a LOCAL mock server (no university route, a dummy key), request counting, the 429 stop flag.
No request leaves the machine. Run from the repository root: python3 -I design/package-v5/tools/tests/test_phasec_gate.py"""
import json, os, shutil, subprocess, sys, threading, datetime, tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
HOME = os.path.expanduser("~"); PY = HOME + "/r3-work/venv/bin/python"
TASKS = "design/package-v5/inputs/main/MAIN-TASKS.json"; RUNS = "design/package-v5/inputs/pilot/local/runs-scads"; ID = json.load(open(TASKS))["tasks"][0]; ok = True
SC = "/tmp/claude-1000/s/323883559803/scratchpad/gate-test"; shutil.rmtree(SC, ignore_errors=True); os.makedirs(SC)
STATE = {"n": 0, "mode": "ok"}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        self.rfile.read(int(self.headers.get("content-length", 0))); STATE["n"] += 1
        if STATE["mode"] == "429" and STATE["n"] >= 2:
            b = json.dumps({"error": {"message": "litellm.RateLimitError: Rate limit exceeded for model_per_key", "type": "rate_limit"}}).encode()
            self.send_response(429); self.send_header("retry-after", "7"); self.send_header("content-type", "application/json"); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b); return
        call = {"id": f"c{STATE['n']}", "type": "function", "function": {"name": "supervisor__show_profile" if STATE["n"] < 3 else "supervisor__complete_task", "arguments": "{}" if STATE["n"] < 3 else '{"status": "fail"}'}}
        d = {"id": f"m{STATE['n']}", "object": "chat.completion", "created": 0, "model": "m", "choices": [{"index": 0, "finish_reason": "tool_calls", "message": {"role": "assistant", "content": "", "tool_calls": [call]}}],
             "usage": {"prompt_tokens": 5000 + 100 * STATE["n"], "completion_tokens": 20, "total_tokens": 5020, "prompt_tokens_details": {"cached_tokens": 0 if STATE["n"] == 1 else 4900}, "completion_tokens_details": {"reasoning_tokens": 0}}}
        b = json.dumps(d).encode(); self.send_response(200); self.send_header("content-type", "application/json"); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)


srv = HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); BASE = f"http://127.0.0.1:{srv.server_port}/v1"


def check(name, cond, detail=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + detail)); ok = ok and cond


def phase(**kw):
    c = {"auth": "AUTH-076", "phase": True, "stage": "C", "model": "deepseek-ai/DeepSeek-V4.1-Flash", "base_url": BASE, "arms": ["a1", "ta"], "request_ceiling": 50, "min_interval_floor_s": 1, "max_processes": 3, "max_requests_per_min": 30, "max_parallel": 3, "out_tokens_per_min": 6000, "aggregate_min_interval_s": 0.5,
         "phase_dir": SC + "/phase", "expires": (datetime.date.today() + datetime.timedelta(days=3)).isoformat()}; c.update(kw)
    p = SC + "/phase.json"; json.dump(c, open(p, "w")); return p


def run(tag, arm, pf, *extra):
    shutil.rmtree(f"{RUNS}/{tag}", ignore_errors=True)
    env = {"PATH": os.environ["PATH"], "HOME": HOME, "SCADS_API_KEY": "dummy", "SCADS_BASE_URL": BASE}
    if pf: env["E_PHASE_AUTH_FILE"] = pf
    return subprocess.run([PY, "design/package-v5/tools/v5_phasec.py", "--tag", tag, "--arm", arm, "--model", "deepseek-ai/DeepSeek-V4.1-Flash", "--price", "0.2,0.02,0.6", "--task-file", TASKS, "--ids", ID, "--min-interval", "1", *extra],
                          capture_output=True, text=True, timeout=300, env=env)


r = run("gate-none", "a1", None); check("a live run without a phase file is refused before any request", r.returncode != 0 and "phase authorisation" in (r.stdout + r.stderr) and STATE["n"] == 0, r.stdout[-200:] + r.stderr[-200:])
r = run("gate-model", "a1", phase(model="openai/gpt-oss-120b")); check("a phase file for another model is refused", r.returncode != 0 and "model" in (r.stdout + r.stderr) and STATE["n"] == 0)
r = run("gate-arm", "a1s", phase()); check("an arm not in the phase file is refused", r.returncode != 0 and "arm" in (r.stdout + r.stderr) and STATE["n"] == 0)
r = run("gate-exp", "a1", phase(expires="2020-01-01")); check("an expired phase file is refused", r.returncode != 0 and "expired" in (r.stdout + r.stderr) and STATE["n"] == 0)
r = run("gate-floor", "a1", phase(min_interval_floor_s=8)); check("an interval below the file's floor is refused", r.returncode != 0 and "floor" in (r.stdout + r.stderr) and STATE["n"] == 0)
r = run("gate-url", "a1", phase(base_url="https://elsewhere.example/v1")); check("a base URL that differs from the file's is refused", r.returncode != 0 and "base_url" in (r.stdout + r.stderr) and STATE["n"] == 0)
# a live run against the local server: completes, counted in the phase ledger
STATE.update(n=0, mode="ok"); r = run("gate-ok", "a1", phase())
led = [json.loads(l) for f in os.listdir(SC + "/phase") if f.startswith("ledger-") for l in open(SC + "/phase/" + f)] if os.path.isdir(SC + "/phase") else []
done = [x for x in led if x.get("kind") == "done"]
check("a live run against a local mock server completes and every request is a done line of the phase ledger", r.returncode == 0 and len(done) == STATE["n"] and STATE["n"] >= 3, f"rc {r.returncode} n {STATE['n']} done {len(done)} {r.stdout[-300:]} {r.stderr[-300:]}")
# ceiling
STATE.update(n=0, mode="ok"); r = run("gate-ceil", "a1", phase(request_ceiling=len(done) + 1))
check("the ceiling counts every ledger in the phase directory and stops the run", r.returncode != 0 and "ceiling" in (r.stdout + r.stderr), r.stdout[-300:] + r.stderr[-300:])
# 429: stop flag, no retry, a second process refuses to send while the flag exists
shutil.rmtree(SC + "/phase", ignore_errors=True); STATE.update(n=0, mode="429"); r = run("gate-429", "a1", phase())
flags = [f for f in os.listdir(SC + "/phase") if f.startswith("STOP-")] if os.path.isdir(SC + "/phase") else []
n_after = STATE["n"]
check("an HTTP 429 writes the stop flag, is not retried (exactly one request after the first success)", len(flags) == 1 and n_after == 2 and r.returncode != 0, f"flags {flags} n {n_after} rc {r.returncode} {r.stdout[-300:]}")
STATE["mode"] = "ok"; r = run("gate-429b", "a1", phase())
check("while the flag exists no request is sent", STATE["n"] == n_after and r.returncode != 0 and "stop flag" in (r.stdout + r.stderr), f"n {STATE['n']} {r.stdout[-300:]}")
shutil.rmtree(SC + "/phase", ignore_errors=True); os.makedirs(SC + "/phase"); open(SC + "/phase/STOP-manual", "w").write("x"); STATE.update(n=0, mode="ok"); r = run("gate-manual", "a1", phase())
check("a manual STOP-* file in the phase directory stops the run before any request", STATE["n"] == 0 and r.returncode != 0, f"n {STATE['n']} {r.stdout[-200:]}")
print("ALL OK" if ok else "FAILURES"); sys.exit(0 if ok else 1)
