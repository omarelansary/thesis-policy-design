"""Audit item S8 (checkpoint 4, task 10): the REAL HTTP body, not only the arguments. The harness copy runs with the mock agent's flag `--mock-http`: the OpenAI SDK sends its
real request to a FAKE server on 127.0.0.1 (a thread of this test), which records the raw JSON body and the headers and answers like an OpenAI-compatible chat endpoint.
No model, no key (the SDK gets the placeholder `no-key-offline`), no outside network: the harness blocks every non-loopback connection in --mock. Checked on the wire:
the tools array is A1's, byte for byte, in every request of every arm; the messages of a seeded request equal A1's but for the seed block; the provider pin and `usage`;
the exact set of top-level keys; a retried request after a 429 is the same bytes; the error body and headers of a real SDK error are kept. One harness process at a time.
Run: python3 -I test_mp_loopback.py"""
import hashlib
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
MP = os.path.dirname(HERE)
sys.path.insert(0, MP)
import mp_assign as A  # noqa: E402
import mp_data as D  # noqa: E402
import mp_seed_rules as R  # noqa: E402

HARNESS = os.path.join(MP, "v5_pilot_mp.py")
VENV_PY = os.path.expanduser("~/r3-work/venv/bin/python")
AW_ROOT = os.path.expanduser("~/r3-work/aw-root")
EXPECTED_KEYS = {"model", "messages", "tools", "tool_choice", "parallel_tool_calls", "temperature", "seed", "max_tokens", "provider", "usage"}


class Fake(http.server.BaseHTTPRequestHandler):
    """Records every POST body (raw bytes) and answers. `fail_first` = number of leading requests answered 429."""
    log = []
    fail_first = 0
    base = None

    def log_message(self, *a):
        pass

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        cls = type(self)
        cls.log.append({"path": self.path, "raw": raw, "auth": self.headers.get("Authorization"), "ctype": self.headers.get("Content-Type")})
        if len([x for x in cls.log if x["path"].endswith("/chat/completions")]) <= cls.fail_first:
            body = json.dumps({"error": {"message": "rate limited (loopback)", "code": 429}}).encode()
            self.send_response(429)
            self.send_header("Retry-After", "1")
            self.send_header("X-Loopback", "yes")
        else:
            req = json.loads(raw)
            n_tool = sum(1 for m in req["messages"] if m.get("role") == "tool")      # AppWorld's own demos contain tool messages: count only those after the first request
            cls.base = n_tool if cls.base is None else min(cls.base, n_tool)
            step = 1 + n_tool - cls.base
            script = [("tools__search", {"query": "show profile of the user"}), ("tools__call", {"name": "supervisor__show_profile", "arguments": {}}),
                      ("supervisor__complete_task", {"status": "fail"})]
            name, args = script[min(step, len(script)) - 1]
            prompt = 5200 + 300 * step
            cached = 0 if step == 1 else prompt - 200
            body = json.dumps({"id": f"gen-loop-{len(cls.log)}", "object": "chat.completion", "created": 0, "model": req["model"], "provider": "Inferact vLLM",
                               "choices": [{"index": 0, "finish_reason": "tool_calls", "message": {"role": "assistant", "content": "", "tool_calls": [
                                   {"id": f"call_{step}", "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}]}}],
                               "usage": {"prompt_tokens": prompt, "completion_tokens": 60, "total_tokens": prompt + 60, "prompt_tokens_details": {"cached_tokens": cached},
                                         "completion_tokens_details": {"reasoning_tokens": 20}, "cost": round(((prompt - cached) * 0.034 + cached * 0.009 + 60 * 0.46) / 1e6, 8)}}).encode()
            self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def start_server(fail_first=0):
    handler = type("H", (Fake,), {"log": [], "fail_first": fail_first, "base": None})
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, handler


def run(args):
    e = {k: v for k, v in os.environ.items() if k not in ("OPENROUTER_API_KEY", "SCADS_API_KEY", "OPENAI_API_KEY", "HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY")}
    e["NO_PROXY"] = "127.0.0.1,localhost"
    r = subprocess.run(["nice", "-n", "19", VENV_PY, "-B", HARNESS] + args, capture_output=True, text=True, timeout=1800, env=e, cwd=tempfile.mkdtemp())
    return r.returncode, r.stdout + r.stderr


def lines(path):
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


@unittest.skipUnless(os.path.exists(VENV_PY) and os.path.isdir(AW_ROOT), "the AppWorld install of ~/r3-work is absent")
class LoopbackBody(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        tasks = D.load_tasks(AW_ROOT)
        man = A.generate(tasks, "B2", {"beta": 4.0}, 4, 3, 7)
        man["manifest_sha256"] = D.sha256_bytes(D.canonical(man))
        users = {}
        for u in man["users"]:
            users[u["user"]] = [{"k": s["k"], "task": s["task"], "scenario": s["scenario"], "included": True, "tools": sorted(tasks[s["task"]]["need"], key=D.api_key)} for s in u["sessions"]]
        cat = sorted({a for v in tasks.values() for a in v["need"]}, key=D.api_key)
        plan = R.plan_seeds(man, {"gate": "any", "store_sha256": "s" * 64, "users": users}, tasks, cat, m=3, arms=dict(R.ARMS), seed=1)
        cls.pick = [r for r in plan["sessions"] if r["k"] == 1 and r["offers"]["m_own"]][:1]
        cls.plan_path = os.path.join(cls.tmp, "plan.json")
        cls.plan_sha = D.write_hashed(cls.plan_path, plan, "seeds_sha256")
        cls.tf = os.path.join(cls.tmp, "tasks.json")
        with open(cls.tf, "w") as f:
            json.dump({"kind": "pilot-P task file", "manifest_sha256": man["manifest_sha256"], "tasks": [cls.pick[0]["task"]], "k": {cls.pick[0]["task"]: 1}}, f)

    def go(self, arm, fail_first=0, extra=()):
        srv, handler = start_server(fail_first)
        try:
            scratch = tempfile.mkdtemp()
            args = ["--tag", f"loop-{arm}", "--arm", arm, "--model", "deepseek/deepseek-v4.1-flash-1214", "--mock", "--mock-http", "--base", f"http://127.0.0.1:{srv.server_address[1]}/v1",
                    "--task-file", self.tf, "--runs-root", os.path.join(scratch, "runs"), "--ledger", os.path.join(scratch, "ledger.jsonl"), "--retry-wait-s", "0", "--retry-wait-cap-s", "0"] + list(extra)
            if arm != "a1":
                args += ["--seed-plan", self.plan_path, "--seed-plan-sha256", self.plan_sha]
            rc, out = run(args)
            self.assertEqual(rc, 0, msg=out[-3000:])
        finally:
            srv.shutdown()
            srv.server_close()
        posts = [x for x in handler.log if x["path"].endswith("/chat/completions")]
        return posts, os.path.join(scratch, "runs", f"loop-{arm}")

    def test_the_wire_body_of_a1_and_a_seeded_arm(self):
        pa, da = self.go("a1")
        pm, dm = self.go("m_own")
        self.assertGreaterEqual(len(pa), 3)
        self.assertEqual(len(pa), len(pm))
        bodies_a, bodies_m = [json.loads(x["raw"]) for x in pa], [json.loads(x["raw"]) for x in pm]
        for x in pa + pm:
            self.assertEqual(x["path"], "/v1/chat/completions")
            self.assertEqual(x["auth"], "Bearer no-key-offline")                       # only the offline placeholder ever left the process
            self.assertTrue(x["ctype"].startswith("application/json"))
        for b in bodies_a + bodies_m:
            self.assertEqual(set(b), EXPECTED_KEYS)                                      # exactly these top-level keys: nothing added or dropped by the SDK path
            self.assertEqual(b["provider"], {"order": ["Inferact vLLM"], "allow_fallbacks": False})
            self.assertEqual(b["usage"], {"include": True})
            self.assertEqual((b["model"], b["temperature"], b["seed"], b["max_tokens"], b["tool_choice"], b["parallel_tool_calls"]),
                             ("deepseek/deepseek-v4.1-flash-1214", 0.0, 100, 16384, "auto", True))
            self.assertEqual(len(b["tools"]), 17)
        # the tools array is A1's, byte for byte, in every request of both arms
        arrays = {json.dumps(b["tools"], sort_keys=True) for b in bodies_a + bodies_m}
        self.assertEqual(len(arrays), 1)
        raw_arrays = {json.dumps(json.loads(x["raw"])["tools"], separators=(",", ":")) for x in pa + pm}
        self.assertEqual(len(raw_arrays), 1)
        sha12 = hashlib.sha256(json.dumps(bodies_a[0]["tools"], sort_keys=True).encode()).hexdigest()[:12]
        self.assertEqual({c["tools_sha"] for c in lines(os.path.join(da, "trace", "calls.jsonl")) + lines(os.path.join(dm, "trace", "calls.jsonl"))}, {sha12})   # what the harness logged is what went on the wire
        # the messages: a seeded request equals A1's but for the seed block, which sits at the start of the final user message
        for ba, bm in zip(bodies_a, bodies_m):
            self.assertEqual(len(ba["messages"]), len(bm["messages"]))
            diff = [i for i, (x, y) in enumerate(zip(ba["messages"], bm["messages"])) if x != y]
            self.assertEqual(diff, [diff[0]] if diff else [])
        first_a, first_m = bodies_a[0]["messages"], bodies_m[0]["messages"]
        self.assertEqual(first_a[:-1], first_m[:-1])
        self.assertTrue(first_m[-1]["content"].startswith("Tools you used in earlier sessions"))
        self.assertTrue(first_m[-1]["content"].endswith("\n\n" + first_a[-1]["content"]))
        for name in self.pick[0]["offers"]["m_own"]:
            self.assertIn(f'"name": "{name}"', first_m[-1]["content"])
        self.assertNotIn("Tools you used in earlier sessions", json.dumps(first_a))

    def test_a_429_over_http_is_retried_with_the_same_bytes_and_its_body_and_headers_are_kept(self):
        posts, d = self.go("a1", fail_first=2)
        raws = [x["raw"] for x in posts]
        self.assertEqual(raws[0], raws[1])                                               # the retry is the very same request
        self.assertEqual(raws[1], raws[2])
        rows = lines(os.path.join(d, "trace", "calls.jsonl"))
        bad = [r for r in rows if r["status"] == "error"]
        self.assertEqual(len(bad), 2)
        for r in bad:
            self.assertEqual(r["http"], 429)
            self.assertIn("rate limited (loopback)", r["error_body"])                  # a REAL SDK error carries the body and the headers we keep
            self.assertEqual(r["error_headers"]["retry-after"], "1")
            self.assertEqual(r["error_headers"]["x-loopback"], "yes")
            self.assertNotIn("authorization", json.dumps(r).lower())
        ok = [r for r in rows if r["status"] == "ok"]
        self.assertTrue(ok)
        self.assertIsInstance(ok[0]["usage"], dict)                                      # L1 on the wire path too
        self.assertEqual(ok[0]["usage"]["prompt_tokens"], ok[0]["prompt"])


if __name__ == "__main__":
    unittest.main()
