"""Tests of mp_budget, mp_go and mp_nonet (component 6: the budget guard with fake costs, the live gate, the offline network block).
No model request, no network. Run: python3 -I test_mp_budget.py"""
import itertools
import json
import math
import os
import random
import socket
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import mp_budget as B  # noqa: E402
import mp_go as G  # noqa: E402
import mp_nonet as N  # noqa: E402

PRICE = (0.70e-6, 0.13e-6, 2.2e-6)


def gb_settle(u, price, est):
    """The group-B harness's own lines (tools/v5_pilot_gb.py, after the response), copied here as the reference for the equivalence test."""
    anomaly = None
    if not isinstance(u, dict):
        anomaly, prompt, cached, write, completion, computed, billed = "usage missing", 0, 0, 0, 0, est, None
    else:
        det, cdet = u.get("prompt_tokens_details") or {}, u.get("completion_tokens_details") or {}
        prompt, cached, completion = u.get("prompt_tokens") or 0, det.get("cached_tokens") or 0, u.get("completion_tokens") or 0
        write = det.get("cache_write_tokens") or 0
        computed = (prompt - cached - write) * price[0] + cached * price[1] + write * price[0] + completion * price[2]
        billed = u.get("cost")
        if not isinstance(billed, (int, float)) or isinstance(billed, bool) or not math.isfinite(billed) or billed <= 0:
            anomaly = f"provider cost unusable ({billed!r})" if (prompt + completion) > 0 else None
    spend = max(computed, billed if isinstance(billed, (int, float)) and math.isfinite(billed) and billed > 0 else 0.0)
    if anomaly:
        spend = max(spend, est)
    return anomaly, prompt, cached, write, completion, computed, billed, spend


def ledger(lines):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "ledger.jsonl")
    with open(p, "w") as f:
        for r in lines:
            f.write((r if isinstance(r, str) else json.dumps(r)) + "\n")
    return p


class CapsTests(unittest.TestCase):
    def test_caps(self):
        self.assertTrue(B.check_caps(20.0))
        self.assertTrue(B.check_caps(35.0, 35.0))
        self.assertTrue(B.check_caps(20.0, 35.0))
        for bad in ((36, 35), (20, 36), (0, 35), (-1, 35), (float("nan"), 35), (True, 35), ("20", 35), (22, 21)):
            with self.assertRaises(ValueError, msg=str(bad)):
                B.check_caps(*bad)
        self.assertEqual((B.REPORT_AT_DEFAULT, B.HARD_CAP_MAX), (20.0, 35.0))       # INT-T-157: hard cap 35, report-only level 20


class LedgerTests(unittest.TestCase):
    def test_total_counts_done_and_unmatched_pending(self):
        p = ledger([{"kind": "init"}, {"kind": "pending", "id": "a", "est": 0.5}, {"kind": "done", "id": "a", "spend": 0.2},
                    {"kind": "pending", "id": "b", "est": 0.3}])
        self.assertAlmostEqual(B.ledger_total(p), 0.5)          # a: done 0.2 (the estimate no longer counts), b: pending 0.3
        self.assertEqual(B.request_count(p), 1)

    def test_strict_parsing(self):
        for bad in ("not json", {"kind": "mystery"}, {"kind": "done", "id": "a", "spend": -1}, {"kind": "done", "id": "a", "spend": "x"},
                    {"kind": "done", "id": "a", "spend": float("inf")}, {"kind": "pending", "id": "a"}, {"nokind": 1}):
            with self.assertRaises(B.BudgetStop, msg=str(bad)):
                B.ledger_total(ledger([bad]))
        with self.assertRaises(B.BudgetStop):
            B.ledger_total(os.path.join(tempfile.mkdtemp(), "missing.jsonl"))

    def test_a_smaller_ledger_is_not_trusted_over_the_traces(self):
        root = tempfile.mkdtemp()
        for name, mock, costs in (("r1", False, [0.4, 0.6]), ("r2", True, [9.0]), ("r3", False, [0.5])):
            os.makedirs(os.path.join(root, name, "trace"))
            with open(os.path.join(root, name, "run-meta.json"), "w") as f:
                json.dump({"mock": mock}, f)
            with open(os.path.join(root, name, "trace", "calls.jsonl"), "w") as f:
                for c in costs:
                    f.write(json.dumps({"cost": c, "computed_cost": c / 2}) + "\n")
        tr = B.trace_total(root)
        self.assertAlmostEqual(tr, 1.5)                          # mock run skipped
        p = ledger([{"kind": "init"}, {"kind": "done", "id": "a", "spend": 0.2}])
        self.assertAlmostEqual(B.ledger_total(p, tr), 1.5)
        self.assertAlmostEqual(B.ledger_total(p, 0.0), 0.2)


class GuardTests(unittest.TestCase):
    def test_the_hard_cap_is_the_only_stop(self):
        self.assertTrue(B.guard(19.95, 0.10))                   # the old stop level of 10 and the report level of 20 do not stop anything
        self.assertTrue(B.guard(25.0, 0.10, 35.0))
        with self.assertRaises(B.BudgetStop) as c:
            B.guard(34.95, 0.10, 35.0)
        self.assertIn("HARD CAP", str(c.exception))
        with self.assertRaises(B.BudgetStop) as c:
            B.guard(35.5, 0.10)
        self.assertIn("HARD CAP", str(c.exception))
        with self.assertRaises(ValueError):
            B.guard(1.0, 0.1, 36.0)                              # a cap above the hard maximum is refused outright
        self.assertTrue(B.guard(1.0, 0.1, 35.0, requests=10 ** 6, max_requests=0))       # no request counter by default
        with self.assertRaises(B.BudgetStop):
            B.guard(1.0, 0.1, 35.0, requests=500, max_requests=500)                       # an explicit counter still works
        self.assertTrue(B.guard(1.0, 0.1, 35.0, requests=499, max_requests=500))

    def test_the_report_level_writes_once_and_never_stops(self):
        d = tempfile.mkdtemp()
        self.assertIsNone(B.report_level(19.99, 20.0, d))
        self.assertEqual(os.listdir(d), [])
        p = B.report_level(20.01, 20.0, d, {"run": "r1", "requests": 7})
        self.assertTrue(p and os.path.exists(p))
        body = json.load(open(p))
        self.assertEqual((body["level_dollars"], body["run"], body["requests"]), (20.0, "r1", 7))
        self.assertIn("continues", body["kind"])
        self.assertIsNone(B.report_level(25.0, 20.0, d))        # once only: a later request or a restarted run does not write it again
        self.assertEqual(json.load(open(p))["ledger_total_dollars"], 20.01)
        self.assertTrue(B.guard(25.0, 0.10, 35.0))              # and the guard lets the run go on

    def test_simulated_run_with_fake_costs_reports_at_20_and_stops_only_at_the_hard_cap(self):
        rng = random.Random(5)
        p = ledger([{"kind": "init"}])
        d = tempfile.mkdtemp()
        n, stopped, reported_at = 0, None, None
        while True:
            try:
                B.guard(B.ledger_total(p), 0.50, 35.0, requests=B.request_count(p))
            except B.BudgetStop as e:
                stopped = str(e)
                break
            n += 1
            est = round(rng.uniform(0.2, 0.9), 4)
            with open(p, "a") as f:
                f.write(json.dumps({"kind": "pending", "id": f"r{n}", "est": est}) + "\n")
                cost = round(rng.uniform(0.05, 0.09) * 5, 4)       # each fake cost (at most 0.45) is below the reserve of 0.50
                f.write(json.dumps({"kind": "done", "id": f"r{n}", "spend": cost}) + "\n")
            if B.report_level(B.ledger_total(p), 20.0, d) and reported_at is None:
                reported_at = n
            self.assertLessEqual(B.ledger_total(p), 35.0)         # never above the hard cap, request by request
        self.assertIn("HARD CAP", stopped)
        self.assertIsNotNone(reported_at)                          # the report came first and the run went on
        self.assertGreater(n, reported_at + 10)
        self.assertGreater(B.ledger_total(p), 34.0)
        self.assertEqual(B.request_count(p), n)

    def test_state_is_total_and_count_from_one_read(self):
        p = ledger([{"kind": "init"}, {"kind": "done", "id": "a", "spend": 0.2}, {"kind": "pending", "id": "b", "est": 0.3}, {"kind": "done", "id": "c", "spend": 0.1}])
        total, n = B.state(p)
        self.assertAlmostEqual(total, 0.6)
        self.assertEqual(n, 2)
        self.assertAlmostEqual(B.state(p, 5.0)[0], 5.0)

    def test_a_reused_tag_is_caught_as_a_duplicate_id(self):
        for lines in ([{"kind": "pending", "id": "t-1", "est": 0.1}, {"kind": "pending", "id": "t-1", "est": 0.1}],
                      [{"kind": "done", "id": "t-1", "spend": 0.1}, {"kind": "done", "id": "t-1", "spend": 0.1}]):
            with self.assertRaises(B.BudgetStop):
                B.ledger_total(ledger(lines))
        B.ledger_total(ledger([{"kind": "pending", "id": "t-1", "est": 0.1}, {"kind": "done", "id": "t-1", "spend": 0.1}]))       # pending then done is the normal pair

    def test_the_guard_takes_the_larger_of_reserve_and_estimate(self):
        # the harness passes max(reserve, est): an expensive request near the stop level is refused although the reserve alone would pass
        self.assertTrue(B.guard(9.50, max(0.10, 0.05), 10.0))
        with self.assertRaises(B.BudgetStop):
            B.guard(9.50, max(0.10, 0.80), 10.0)
        with self.assertRaises(B.BudgetStop) as c:
            B.guard(14.5, max(0.10, 0.80), 15.0, 15.0)
        self.assertIn("HARD CAP", str(c.exception))

    def test_a_request_in_flight_counts_at_its_estimate(self):
        p = ledger([{"kind": "init"}, {"kind": "done", "id": "a", "spend": 9.0}, {"kind": "pending", "id": "b", "est": 0.95}])
        with self.assertRaises(B.BudgetStop):
            B.guard(B.ledger_total(p), 0.10, 10.0)                # 9.95 + 0.10 > 10


class SettleTests(unittest.TestCase):
    def test_equals_the_group_b_rules_on_a_grid(self):
        costs = [None, "0.05", 0, -5.0, 0.0001, 0.2, float("nan")]       # a boolean cost is left out: the group-B line would ledger it as 1 dollar, settle() as an anomaly at the estimate
        usages = [None, {}, {"prompt_tokens": 0, "completion_tokens": 0}]
        for c in costs:
            usages.append({"prompt_tokens": 5000, "completion_tokens": 60, "prompt_tokens_details": {"cached_tokens": 4800, "cache_write_tokens": 0}, "cost": c})
            usages.append({"prompt_tokens": 5000, "completion_tokens": 60, "prompt_tokens_details": {"cached_tokens": 1000, "cache_write_tokens": 500}, "cost": c})
            usages.append({"prompt_tokens": 0, "completion_tokens": 0, "cost": c})
        for u, est in itertools.product(usages, (0.05, 1.0)):
            ref = gb_settle(u, PRICE, est)
            s = B.settle(u, PRICE, est)
            got = (s["anomaly"], s["prompt"], s["cached"], s["write"], s["completion"], s["computed"], s["billed"], s["spend"])
            for a, b in zip(ref, got):
                if isinstance(a, float) and math.isnan(a):
                    self.assertTrue(isinstance(b, float) and math.isnan(b))
                else:
                    self.assertEqual(a, b, msg=f"{u} {est}")

    def test_a_boolean_cost_is_an_anomaly(self):
        u = {"prompt_tokens": 5000, "completion_tokens": 60, "cost": True}
        s = B.settle(u, PRICE, 0.05)
        self.assertIn("cost unusable", s["anomaly"])
        self.assertGreaterEqual(s["spend"], 0.05)

    def test_fake_cost_cases(self):
        ok = {"prompt_tokens": 10000, "completion_tokens": 100, "prompt_tokens_details": {"cached_tokens": 9000}, "cost": 0.004}
        s = B.settle(ok, PRICE, 0.2)
        self.assertIsNone(s["anomaly"])
        self.assertAlmostEqual(s["spend"], max(1000 * PRICE[0] + 9000 * PRICE[1] + 100 * PRICE[2], 0.004))
        for bad in (None, 0, -1.0, "x", float("nan")):
            u = dict(ok, cost=bad)
            s = B.settle(u, PRICE, 0.2)
            self.assertIn("cost unusable", s["anomaly"])
            self.assertGreaterEqual(s["spend"], 0.2)              # an anomaly is ledgered at no less than the estimate
        s = B.settle(None, PRICE, 0.2)
        self.assertEqual((s["anomaly"], s["spend"]), ("usage missing", 0.2))


class GoGateTests(unittest.TestCase):
    TABLE = "| AUTH-083 | human | x |\n| AUTH-090 | human | pilot P live |\n"
    RUN = dict(arm="m_own", model="deepseek/deepseek-v4.1-flash-1214", provider="Inferact vLLM", base="https://openrouter.ai/api/v1/",
               hard_cap=35.0, task_file_sha256="ab" * 32, seed_plan_sha256="cd" * 32, seeded=True, today="2026-12-20", auth_table=TABLE,
               m=3, block_mode="defs", price="0.14,0.014,0.28", max_requests_total=0, harness_sha256="ef" * 32)
    GO = {"phase": True, "auth": "AUTH-090", "model": "deepseek/deepseek-v4.1-flash-1214", "provider": "Inferact vLLM",
          "base_url": "https://openrouter.ai/api/v1", "arms": ["a1", "m_own"], "report_at": 20.0, "hard_cap": 35.0, "expires": "2026-12-31",
          "task_file_sha256": ["ab" * 32, "12" * 32], "seed_plan_sha256": "cd" * 32, "m": 3, "block_mode": "defs", "price": "0.14,0.014,0.28",
          "max_requests_total": 0, "harness_sha256": "ef" * 32}

    def test_a_complete_go_admits(self):
        self.assertEqual(G.check_go(dict(self.GO), **self.RUN), [])
        self.assertEqual(G.check_go({**self.GO, "task_file_sha256": "ab" * 32}, **self.RUN), [])        # one hash or a list of hashes (a1 and seeded task files)
        self.assertEqual(G.check_go({**self.GO, "seed_plan_sha256": ["00" * 32, "cd" * 32]}, **self.RUN), [])   # one plan per population, added after the shared A1 run
        self.assertTrue(G.check_go({**self.GO, "seed_plan_sha256": ["00" * 32]}, **self.RUN))

    def test_each_failure_is_named(self):
        cases = {"phase": {"phase": False}, "auth": {"auth": "nope"}, "model": {"model": "x"}, "provider": {"provider": "y"}, "base_url": {"base_url": "http://x"},
                 "arm": {"arms": ["a1"]}, "caps": {"report_at": 36.0, "hard_cap": 36.0}, "expired": {"expires": "2026-12-19"},
                 "task_file_sha256": {"task_file_sha256": ["00"]}, "seed_plan_sha256": {"seed_plan_sha256": "00"}, "pre-registered seed cap": {"m": 5},
                 "block_mode": {"block_mode": "names"}, "price": {"price": "1,1,1"}, "max_requests_total": {"max_requests_total": 9000},
                 "harness_sha256": {"harness_sha256": "00"}}
        for name, change in cases.items():
            probs = G.check_go({**self.GO, **change}, **self.RUN)
            self.assertTrue(any(name in x for x in probs), msg=f"{name}: {probs}")
        self.assertTrue(G.check_go({**self.GO}, **{**self.RUN, "hard_cap": 36.0}))          # above the go file's hard cap
        self.assertTrue(G.check_go({**self.GO, "hard_cap": 30.0}, **self.RUN))               # a run may not ask for more than the go file allows
        self.assertTrue(G.check_go({**self.GO}, **{**self.RUN, "max_requests_total": 8999}))   # the run's counter must equal the go's (0 = none)
        self.assertTrue(G.check_go({**self.GO}, **{**self.RUN, "price": ""}))
        self.assertTrue(G.check_go("x", **self.RUN))

    def test_the_row_must_exist_and_be_newer_than_the_record_rows(self):
        for a in ("AUTH-082", "AUTH-083", "AUTH-020", "AUTH-001"):
            self.assertTrue(any("never admits" in x for x in G.check_go({**self.GO, "auth": a}, **self.RUN)), a)
        probs = G.check_go({**self.GO, "auth": "AUTH-091"}, **self.RUN)
        self.assertTrue(any("not a row" in x for x in probs), probs)                         # a go that names a row nobody wrote
        self.assertEqual(G.check_go({**self.GO, "auth": "AUTH-091"}, **{**self.RUN, "auth_table": self.TABLE + "| AUTH-091 | human | y |\n"}), [])

    def test_helper_modes_check_only_the_authorisation_fields(self):
        self.assertEqual(G.check_go(dict(self.GO), helper=True, today="2026-12-20", auth_table=self.TABLE), [])
        self.assertTrue(G.check_go({**self.GO, "auth": "AUTH-082"}, helper=True, today="2026-12-20", auth_table=self.TABLE))
        self.assertTrue(G.check_go({**self.GO, "auth": "AUTH-999"}, helper=True, today="2026-12-20", auth_table=self.TABLE))
        self.assertTrue(G.check_go({**self.GO, "expires": "2026-12-01"}, helper=True, today="2026-12-20", auth_table=self.TABLE))
        self.assertTrue(G.check_go({**self.GO, "hard_cap": 36.0}, helper=True, today="2026-12-20", auth_table=self.TABLE))
        self.assertTrue(G.check_go({**self.GO, "phase": False}, helper=True, today="2026-12-20", auth_table=self.TABLE))

    def test_a1_needs_no_seed_plan_or_m(self):
        run = {**self.RUN, "arm": "a1", "seeded": False, "seed_plan_sha256": None, "m": None, "block_mode": None}
        go = {k: v for k, v in self.GO.items() if k not in ("seed_plan_sha256", "m", "block_mode")}
        self.assertEqual(G.check_go(go, **run), [])


class TaskFileTests(unittest.TestCase):
    def test_task_file_and_offers(self):
        import mp_tasks as T
        import mp_data as D
        man = {"kind": "m", "n": 3, "users": [{"user": "u0", "sessions": [{"k": 0, "task": "a_1", "scenario": "a"}, {"k": 1, "task": "b_1", "scenario": "b"}, {"k": 2, "task": "c_1", "scenario": "c"}]},
                                             {"user": "u1", "sessions": [{"k": 0, "task": "d_1", "scenario": "d"}, {"k": 1, "task": "e_1", "scenario": "e"}, {"k": 2, "task": "f_1", "scenario": "f"}]}]}
        man["manifest_sha256"] = D.sha256_bytes(D.canonical(man))
        d = tempfile.mkdtemp()
        tf = os.path.join(d, "t.json")
        body = T.write_task_file(tf, man, k_min=1)
        self.assertEqual(body["tasks"], ["b_1", "c_1", "e_1", "f_1"])             # user by user, in session order
        self.assertEqual(body["k"]["e_1"], 1)
        with self.assertRaises(ValueError):
            T.write_task_file(tf, {**man, "manifest_sha256": "0" * 64})
        plan = {"kind": "p", "manifest_sha256": man["manifest_sha256"], "arms": {"m_own": ["own_naive", {}]},
                "sessions": [{"user": "u0", "k": 1, "task": "b_1", "offers": {"m_own": ["x__a"]}}, {"user": "u0", "k": 2, "task": "c_1", "offers": {"m_own": []}},
                             {"user": "u1", "k": 1, "task": "e_1", "offers": {"m_own": ["x__b"]}}, {"user": "u1", "k": 2, "task": "f_1", "offers": {"m_own": []}}]}
        pp = os.path.join(d, "p.json")
        sha = D.write_hashed(pp, plan, "seeds_sha256")
        offers, ks = T.load_offers(pp, "m_own", sha, body)
        self.assertEqual(offers["b_1"], ["x__a"])
        plan_m = {**plan, "m": 3}
        pm = os.path.join(d, "pm.json")
        shm = D.write_hashed(pm, plan_m, "seeds_sha256")
        self.assertTrue(T.load_offers(pm, "m_own", shm, body, m=3))
        with self.assertRaises(ValueError):
            T.load_offers(pm, "m_own", shm, body, m=2)                            # --m must equal the plan's m (audit S6)
        with self.assertRaises(ValueError):
            T.load_offers(pp, "m_own", "00" * 32, body)                           # not the plan the run was given
        with self.assertRaises(ValueError):
            T.load_offers(pp, "m_gate", sha, body)                                # arm absent from the plan
        with self.assertRaises(ValueError):
            T.load_offers(pp, "m_own", sha, {**body, "manifest_sha256": "1" * 64})  # another manifest
        late = {**body, "tasks": body["tasks"] + ["g_1"], "k": {**body["k"], "g_1": 2}}
        with self.assertRaises(ValueError):
            T.load_offers(pp, "m_own", sha, late)                                 # a later session outside the plan would run unseeded
        first = {**body, "tasks": body["tasks"] + ["a_1"], "k": {**body["k"], "a_1": 0}}
        self.assertIn("a_1", T.load_offers(pp, "m_own", sha, first)[1])           # a first session may be absent from the plan
        with open(pp) as f:
            tampered = json.load(f)
        tampered["sessions"][0]["offers"]["m_own"] = ["x__zzz"]
        with open(pp, "w") as f:
            json.dump(tampered, f)
        with self.assertRaises(ValueError):
            T.load_offers(pp, "m_own", sha, body)                                 # the plan's own hash no longer matches


class NetworkBlockTests(unittest.TestCase):
    """The blocker is installed in a child process, so the test process's sockets stay normal."""

    def run_child(self, code):
        import subprocess
        r = subprocess.run([sys.executable, "-B", "-I", "-c", "import sys; sys.path.insert(0, %r)\n%s" % (os.path.dirname(HERE), code)], capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout.strip(), r.stderr.strip()

    def test_non_loopback_connect_and_resolution_are_refused_before_any_packet(self):
        code = ("import socket, mp_nonet as N\nN.block_network()\nN.block_network()\nout = []\n"
                "for addr in (('203.0.113.1', 443), ('api.example.invalid', 443)):\n"
                "    try:\n        socket.create_connection(addr, timeout=1)\n        out.append('connected')\n"
                "    except N.NetworkBlocked:\n        out.append('blocked')\n    except OSError as e:\n        out.append('os:' + type(e).__name__)\n"
                "try:\n    socket.getaddrinfo('openrouter.ai', 443)\n    out.append('resolved')\nexcept N.NetworkBlocked:\n    out.append('blocked')\n"
                "s = socket.socket()\ntry:\n    s.connect(('203.0.113.1', 80)); out.append('connected')\nexcept N.NetworkBlocked:\n    out.append('blocked')\nfinally:\n    s.close()\n"
                "print(','.join(out))")
        rc, out, err = self.run_child(code)
        self.assertEqual((rc, out), (0, "blocked,blocked,blocked,blocked"), msg=err)

    def test_loopback_and_unix_sockets_still_work(self):
        code = ("import socket, mp_nonet as N\nN.block_network()\n"
                "srv = socket.socket(); srv.bind(('127.0.0.1', 0)); srv.listen(1)\n"
                "c = socket.socket(); c.connect(('127.0.0.1', srv.getsockname()[1])); c.close(); srv.close()\n"
                "a, b = socket.socketpair(); a.close(); b.close()\nprint('ok')")
        rc, out, err = self.run_child(code)
        self.assertEqual((rc, out), (0, "ok"), msg=err)


if __name__ == "__main__":
    unittest.main(verbosity=1)
