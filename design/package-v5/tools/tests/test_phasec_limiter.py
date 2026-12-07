"""Offline test of the aggregate limiter (v5_phasec.py PhaseLimiter, AUTH-076): three processes of one model against a LOCAL mock server (dummy key; nothing leaves the machine):
total attempts never exceed the ceiling, requests per minute and requests in flight and the minimum gap hold across processes, and an HTTP 500 (internal retry by AppWorld) is counted as an attempt.
Run from the repository root: python3 -I design/package-v5/tools/tests/test_phasec_limiter.py   (takes about two minutes)"""
import json, os, shutil, subprocess, sys, threading, time, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HOME = os.path.expanduser("~"); PY = HOME + "/r3-work/venv/bin/python"
TASKS = "design/package-v5/inputs/main/MAIN-TASKS.json"; IDS = json.load(open(TASKS))["tasks"]; RUNS = "design/package-v5/inputs/pilot/local/runs-scads"; ok = True
SC = "/tmp/claude-1000/s/323883559803/scratchpad/limiter-test"; shutil.rmtree(SC, ignore_errors=True); os.makedirs(SC)
LOCK = threading.Lock(); S = {"n": 0, "t": [], "inflight": 0, "max_inflight": 0, "fail_at": None}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        self.rfile.read(int(self.headers.get("content-length", 0)))
        with LOCK:
            S["n"] += 1; n = S["n"]; S["t"].append(time.monotonic()); S["inflight"] += 1; S["max_inflight"] = max(S["max_inflight"], S["inflight"])
        time.sleep(1.5)
        with LOCK: S["inflight"] -= 1
        if S["fail_at"] == n:
            b = b'{"error": {"message": "boom"}}'; self.send_response(500); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b); return
        call = {"id": f"c{n}", "type": "function", "function": {"name": "supervisor__show_profile", "arguments": "{}"}}
        d = {"id": f"m{n}", "object": "chat.completion", "created": 0, "model": "m", "choices": [{"index": 0, "finish_reason": "tool_calls", "message": {"role": "assistant", "content": "", "tool_calls": [call]}}],
             "usage": {"prompt_tokens": 5000, "completion_tokens": S.get("comp", 20), "total_tokens": 5020, "prompt_tokens_details": {"cached_tokens": 4900}, "completion_tokens_details": {"reasoning_tokens": 0}}}
        b = json.dumps(d).encode(); self.send_response(200)
        for k, v in S.get("hdr", {}).items(): self.send_header("x-ratelimit-model_per_key-" + k, str(v))
        self.send_response(200) if False else None; self.send_header("content-type", "application/json"); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)


srv = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); BASE = f"http://127.0.0.1:{srv.server_port}/v1"


def check(name, cond, detail=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + detail)); ok = ok and cond


def phase(**kw):
    c = {"auth": "AUTH-076", "phase": True, "stage": "C", "model": "deepseek-ai/DeepSeek-V4.1-Flash", "base_url": BASE, "arms": ["a1"], "request_ceiling": 7, "min_interval_floor_s": 1, "max_processes": 3,
         "max_requests_per_min": 5, "max_parallel": 2, "out_tokens_per_min": 6000, "aggregate_min_interval_s": 1.0, "phase_dir": SC + "/phase",
         "expires": (datetime.date.today() + datetime.timedelta(days=3)).isoformat()}; c.update(kw)
    p = SC + "/phase.json"; json.dump(c, open(p, "w")); return p


def launch(tag, tid, pf):
    shutil.rmtree(f"{RUNS}/{tag}", ignore_errors=True)
    env = {"PATH": os.environ["PATH"], "HOME": HOME, "SCADS_API_KEY": "dummy", "SCADS_BASE_URL": BASE, "E_PHASE_AUTH_FILE": pf}
    return subprocess.Popen([PY, "design/package-v5/tools/v5_phasec.py", "--tag", tag, "--arm", "a1", "--model", "deepseek-ai/DeepSeek-V4.1-Flash", "--price", "0.2,0.02,0.6", "--task-file", TASKS, "--ids", tid, "--min-interval", "1"],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)


pf = phase(); ps = [launch(f"lim-{i}", IDS[3 * i], pf) for i in range(3)]; outs = [p.communicate(timeout=600) for p in ps]
ts = sorted(S["t"]); gaps = [b - a for a, b in zip(ts, ts[1:])]
led = [json.loads(l) for f in sorted(os.listdir(SC + "/phase")) if f.startswith("ledger-") for l in open(SC + "/phase/" + f)]
done = [x for x in led if x.get("kind") == "done"]
check("total attempts equal the ceiling exactly with three processes racing (no overshoot)", S["n"] == 7 and len(done) == 7, f"server {S['n']} ledger done {len(done)}")
check("every process stopped on the ceiling, none crashed otherwise", all("ceiling" in (o[0] + o[1]) for o in outs), str([o[0][-150:] for o in outs]))
check("aggregate minimum gap between any two sends holds (>= 0.95 s)", min(gaps) >= 0.95, f"min gap {min(gaps):.2f}")
check("no more than max_requests_per_min (5) in any 60 s window", all(sum(1 for u in ts if t0 <= u < t0 + 60) <= 5 for t0 in ts), str([round(t - ts[0], 1) for t in ts]))
check("no more than max_parallel (2) requests in flight at the server", S["max_inflight"] <= 2, f"max in flight {S['max_inflight']}")
# internal retry: HTTP 500 on the second request; AppWorld retries; both attempts are counted
shutil.rmtree(SC + "/phase", ignore_errors=True); S.update(n=0, t=[], fail_at=2); pf = phase(request_ceiling=40, max_requests_per_min=30, max_parallel=3)
p = launch("lim-retry", IDS[0], pf); o = p.communicate(timeout=300)
led = [json.loads(l) for f in sorted(os.listdir(SC + "/phase")) if f.startswith("ledger-") for l in open(SC + "/phase/" + f)]; done = [x for x in led if x.get("kind") == "done"]
st = json.load(open(SC + "/phase/limiter-state.json"))
check("an HTTP 500 and AppWorld's retry are both counted: ledger done lines, server requests and the shared counter agree", len(done) == S["n"] == st["issued"] and any(x.get("http") == 500 for x in done), f"ledger {len(done)} server {S['n']} issued {st['issued']} {o[0][-200:]}")
# adaptation: the route reports a lower limit than the phase file (limit-requests 20, parallel 1): the gap becomes 63/20 = 3.15 s and one request in flight, whatever the file says
shutil.rmtree(SC + "/phase", ignore_errors=True); S.update(n=0, t=[], fail_at=None, max_inflight=0, hdr={"limit-requests": 20, "limit-tokens": 4000, "limit-max_parallel_requests": 1}); pf = phase(request_ceiling=9, max_requests_per_min=60, max_parallel=3, aggregate_min_interval_s=0.5)
ps = [launch(f"lim-ad{i}", IDS[3 * i], pf) for i in range(2)]; [p.communicate(timeout=600) for p in ps]
ts = sorted(S["t"]); gaps = [b - a for a, b in zip(ts, ts[1:])]
check("after the first responses the limiter follows the route's lower limits: gap at least 3.1 s and one request in flight", len(ts) == 9 and min(gaps[1:]) >= 3.1 and S["max_inflight"] <= 2, f"n {len(ts)} gaps {[round(g, 1) for g in gaps]} max inflight {S['max_inflight']}")
# a reply larger than the token window: the next request waits about a minute after its completion (token accounting by completion time)
shutil.rmtree(SC + "/phase", ignore_errors=True); S.update(n=0, t=[], max_inflight=0, comp=5000, hdr={"limit-requests": 60, "limit-tokens": 4000, "limit-max_parallel_requests": 3}); pf = phase(request_ceiling=2, max_requests_per_min=60, max_parallel=3, aggregate_min_interval_s=0.5, out_tokens_per_min=4000)
p = launch("lim-tok", IDS[0], pf); p.communicate(timeout=300); ts = sorted(S["t"])
check("a 5,000-token reply makes the next send wait about a minute (token window by completion time)", len(ts) == 2 and ts[1] - ts[0] >= 55, f"{[round(x - ts[0], 1) for x in ts]}")
print("ALL OK" if ok else "FAILURES"); sys.exit(0 if ok else 1)
