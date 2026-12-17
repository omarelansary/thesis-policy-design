"""L2 tests: the generation lookup with a FAKE fetcher (no network, no key). Run: python3 -B -I design/package-v5/tools/mp/tests/test_mp_genlookup.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, MP)
import mp_genlookup as G  # noqa: E402


def make_run(root, calls, mock=False):
    d = os.path.join(root, "run")
    os.makedirs(os.path.join(d, "trace"))
    with open(os.path.join(d, "trace", "calls.jsonl"), "w") as f:
        for c in calls:
            f.write(json.dumps(c) + "\n")
    with open(os.path.join(d, "stats.json"), "w") as f:
        json.dump({"meta": {"mock": mock}, "tasks": {}}, f)
    return d


CALLS = [{"task": "t1", "status": "ok", "gen": "gen-1"}, {"task": "t1", "status": "error", "gen": None}, {"task": "t1", "status": "ok", "gen": "gen-2"},
         {"task": "t2", "status": "ok", "gen": "gen-3"}]


class GenLookup(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="mp-gen-")
        self.run = make_run(self.tmp, CALLS)
        self.log = []

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def rows(self):
        with open(os.path.join(self.run, "trace", "generations.jsonl")) as f:
            return [json.loads(l) for l in f if l.strip()]

    def test_ids_come_from_successful_requests_in_order_with_their_index(self):
        self.assertEqual(G.gen_ids(self.run), [("t1", 1, "gen-1"), ("t1", 3, "gen-2"), ("t2", 1, "gen-3")])

    def test_the_response_is_stored_verbatim_and_a_second_run_fetches_nothing(self):
        calls = []

        def fetch(g):
            calls.append(g)
            return 200, {"data": {"id": g, "total_cost": 0.001, "anything": [1, 2, {"x": None}]}}
        res = G.fetch_run(self.run, fetch, sleeper=lambda s: None, log=self.log.append)
        self.assertEqual((res["requested"], res["ok"], res["not_ok"]), (3, 3, 0))
        self.assertEqual([r["response"]["data"]["anything"] for r in self.rows()], [[1, 2, {"x": None}]] * 3)
        self.assertEqual(calls, ["gen-1", "gen-2", "gen-3"])
        res = G.fetch_run(self.run, fetch, sleeper=lambda s: None, log=self.log.append)
        self.assertEqual(res["requested"], 0)
        self.assertEqual(calls, ["gen-1", "gen-2", "gen-3"])                      # nothing fetched twice
        self.assertEqual(len(self.rows()), 3)

    def test_a_404_is_retried_then_stored_as_not_ok_and_a_rerun_tries_it_again(self):
        seen = {"gen-2": 0}

        def fetch(g):
            if g == "gen-2":
                seen["gen-2"] += 1
                return 404, None
            if g == "gen-3":
                raise OSError("boom")
            return 200, {"data": {"id": g}}
        waits = []
        res = G.fetch_run(self.run, fetch, retries=2, sleeper=waits.append, log=self.log.append)
        self.assertEqual((res["ok"], res["not_ok"]), (1, 2))
        self.assertEqual(seen["gen-2"], 3)                                         # first try plus two retries
        self.assertEqual(len(waits), 4)                                            # gen-2: two waits, gen-3 (exception): two waits
        by = {r["gen"]: r for r in self.rows()}
        self.assertEqual((by["gen-2"]["ok"], by["gen-2"]["http"]), (False, 404))
        self.assertEqual(by["gen-3"]["error"], "OSError")
        res = G.fetch_run(self.run, lambda g: (200, {"data": {"id": g}}), sleeper=lambda s: None, log=self.log.append)
        self.assertEqual((res["requested"], res["ok"]), (2, 2))                    # only the two that were not ok
        self.assertEqual(len(self.rows()), 5)                                      # appended, never rewritten
        self.assertTrue(G.stored(os.path.join(self.run, "trace", "generations.jsonl"))["gen-2"]["ok"])

    def test_the_cli_refuses_without_a_go_and_a_mock_run_and_prints_no_key(self):
        env = {k: v for k, v in os.environ.items() if k != "OPENROUTER_API_KEY"}
        env["OPENROUTER_API_KEY"] = "sk-test-not-a-real-key-123456"
        cli = [sys.executable, "-B", "-I", os.path.join(MP, "mp_genlookup.py")]
        r = subprocess.run(cli + ["--run-dir", self.run, "--go-file", os.path.join(self.tmp, "nogo.json")], capture_output=True, text=True, env=env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("REFUSED", r.stderr + r.stdout)
        self.assertNotIn("sk-test", r.stdout + r.stderr)
        go = os.path.join(self.tmp, "go.json")
        with open(go, "w") as f:
            json.dump({"phase": True}, f)
        r = subprocess.run(cli + ["--run-dir", self.run, "--go-file", go], capture_output=True, text=True, env=env)
        self.assertIn("REFUSED by the live gate", r.stderr + r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.run, "trace", "generations.jsonl")))          # nothing was fetched or written
        mock = make_run(tempfile.mkdtemp(prefix="mp-gen-m-"), CALLS, mock=True)
        r = subprocess.run(cli + ["--run-dir", mock, "--go-file", go], capture_output=True, text=True, env=env)
        self.assertIn("mock run folder", r.stderr + r.stdout)
        shutil.rmtree(os.path.dirname(mock), ignore_errors=True)

    def test_the_module_does_no_network_call_unless_the_default_fetcher_is_built(self):
        src = open(os.path.join(MP, "mp_genlookup.py")).read()
        head = src.split("def default_fetcher")[0]
        self.assertNotIn("urllib", head)
        self.assertNotIn("socket", head)


class ErrorBodyKept(unittest.TestCase):
    def test_the_default_fetcher_keeps_the_error_body_and_the_response_headers_of_an_http_error(self):
        """Against a LOOPBACK server (no outside network): a 404 and a 200; the HTTP error is stored with its body and headers, and the request's Authorization header is never kept."""
        import http.server
        import threading

        seen = []

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                seen.append(self.headers.get("Authorization"))
                if "gone" in self.path:
                    body = json.dumps({"error": {"message": "generation not found yet", "code": 404}}).encode()
                    self.send_response(404)
                    self.send_header("X-Mock-Hint", "retry later")
                else:
                    body = json.dumps({"data": {"id": "x", "tokens_prompt": 5}}).encode()
                    self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        srv = http.server.HTTPServer(("127.0.0.1", 0), H)
        th = threading.Thread(target=srv.serve_forever, daemon=True)
        th.start()
        try:
            fetch = G.default_fetcher(f"http://127.0.0.1:{srv.server_address[1]}/api/v1", "sk-test-not-a-real-key")
            st, body = fetch("gone-1")
            self.assertEqual(st, 404)
            self.assertIn("generation not found yet", body["error_body"])
            self.assertEqual(body["error_headers"]["x-mock-hint"], "retry later")
            self.assertNotIn("authorization", body["error_headers"])
            self.assertNotIn("sk-test-not-a-real-key", json.dumps(body))
            st, body = fetch("ok-1")
            self.assertEqual((st, body["data"]["tokens_prompt"]), (200, 5))
        finally:
            srv.shutdown()
            srv.server_close()
        self.assertEqual(seen, ["Bearer sk-test-not-a-real-key"] * 2)           # the key went only in the request header of the loopback calls


if __name__ == "__main__":
    unittest.main()
