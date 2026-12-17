"""Tests of the run rules added after checkpoint 3 (INT-T-157, checkpoint 4): throttling is waited out (no early death), a long streak writes a hold and exits cleanly,
the error body and headers are kept, the report-only level, the memory floor, one process at a time, a seed that cannot be placed, discovery logging, RSS.
The harness copy runs with the MOCK model (no key, no network, no request), ONE process at a time under `nice`, in scratch folders. Needs the AppWorld install of
~/r3-work (train/dev only). Run: python3 -I test_mp_resilience.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
MP = os.path.dirname(HERE)
sys.path.insert(0, MP)
import mp_assign as A  # noqa: E402
import mp_data as D  # noqa: E402
import mp_resources as RES  # noqa: E402
import mp_seed_rules as R  # noqa: E402

HARNESS = os.path.join(MP, "v5_pilot_mp.py")
VENV_PY = os.path.expanduser("~/r3-work/venv/bin/python")
AW_ROOT = os.path.expanduser("~/r3-work/aw-root")
FAST = ["--retry-wait-s", "0", "--retry-wait-cap-s", "0"]          # tests never sleep


def run(args, timeout=1800):
    e = {k: v for k, v in os.environ.items() if k not in ("OPENROUTER_API_KEY", "SCADS_API_KEY", "OPENAI_API_KEY")}
    r = subprocess.run(["nice", "-n", "19", VENV_PY, "-B", HARNESS] + args, capture_output=True, text=True, timeout=timeout, env=e, cwd=tempfile.mkdtemp())
    return r.returncode, r.stdout + r.stderr


def rj(path):
    with open(path) as f:
        return json.load(f)


def lines(path):
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


@unittest.skipUnless(os.path.exists(VENV_PY) and os.path.isdir(AW_ROOT), "the AppWorld install of ~/r3-work is absent")
class ResilienceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.tasks = D.load_tasks(AW_ROOT)
        man = A.generate(cls.tasks, "B2", {"beta": 4.0}, 4, 3, 7)
        man["manifest_sha256"] = D.sha256_bytes(D.canonical(man))
        users = {}
        for u in man["users"]:
            users[u["user"]] = [{"k": s["k"], "task": s["task"], "scenario": s["scenario"], "included": True, "tools": sorted(cls.tasks[s["task"]]["need"], key=D.api_key)} for s in u["sessions"]]
        stores = {"gate": "any", "store_sha256": "s" * 64, "users": users}
        cat = sorted({a for v in cls.tasks.values() for a in v["need"]}, key=D.api_key)
        plan = R.plan_seeds(man, stores, cls.tasks, cat, m=3, arms=dict(R.ARMS), seed=1)
        cls.plan = plan
        cls.pick = [r for r in plan["sessions"] if r["k"] == 1 and r["offers"]["m_own"]][:2]
        assert len(cls.pick) == 2
        cls.man = man
        cls.plan_path = os.path.join(cls.tmp, "plan.json")
        cls.plan_sha = D.write_hashed(cls.plan_path, plan, "seeds_sha256")
        cls.tf = os.path.join(cls.tmp, "tasks.json")
        with open(cls.tf, "w") as f:
            json.dump({"kind": "pilot-P task file", "manifest_sha256": man["manifest_sha256"], "tasks": [r["task"] for r in cls.pick], "k": {r["task"]: 1 for r in cls.pick}}, f)

    def go(self, name, arm="a1", extra=(), expect_rc=0, plan=None, tf=None):
        scratch = tempfile.mkdtemp()
        runs = os.path.join(scratch, "runs")
        pp, ps = plan or (self.plan_path, self.plan_sha)
        args = ["--tag", name, "--arm", arm, "--model", "mock/model", "--mock", "--task-file", tf or self.tf, "--runs-root", runs, "--ledger", os.path.join(scratch, "ledger.jsonl")] + list(extra)
        if arm != "a1":
            args += ["--seed-plan", pp, "--seed-plan-sha256", ps]
        rc, out = run(args)
        self.assertEqual(rc, expect_rc, msg=out[-3000:])
        return scratch, os.path.join(runs, name)

    def test_a_429_is_waited_out_and_the_request_repeated(self):
        scratch, d = self.go("t429", extra=FAST + ["--mock-fault", "http_429_then_ok"])
        rows = lines(os.path.join(d, "trace", "calls.jsonl"))
        bad = [r for r in rows if r["status"] == "error"]
        self.assertEqual(len(bad), 2)
        for r in bad:
            self.assertEqual(r["http"], 429)
            self.assertIn("rate limited", r["error_body"])                             # the error body is kept
            self.assertEqual(r["error_headers"].get("retry-after"), "1")                # and the headers
            self.assertEqual(r["error_headers"].get("x-mock"), "yes")
        self.assertTrue(all(r["status"] == "ok" for r in rows[2:]))
        st = rj(os.path.join(d, "stats.json"))
        self.assertIsNone(st.get("stopped"))
        self.assertEqual(st["transient_failures"], 2)
        self.assertTrue(all(t["exception"] is None for t in st["tasks"].values()))       # no task was lost to the throttling
        self.assertEqual(len(st["tasks"]), 2)
        led = lines(os.path.join(scratch, "ledger-mock.jsonl"))
        failed = [r for r in led if r.get("failed")]
        self.assertEqual([r["spend"] for r in failed], [0.0, 0.0])                      # a rate-limit refusal generated nothing: ledgered at 0
        self.assertFalse(os.path.exists(os.path.join(scratch, "HOLD.json")))
        # the scripted model was not advanced by the failed attempts: the first task still ends by calling complete_task
        self.assertEqual(st["tasks"][self.pick[0]["task"]]["terminated"], "completed_called")

    def test_a_5xx_failure_is_also_retried_and_ledgered_at_the_estimate(self):
        scratch, d = self.go("t500", extra=FAST + ["--mock-fault", "http_500_then_ok", "--price", "0.7,0.13,2.2"])
        bad = [r for r in lines(os.path.join(d, "trace", "calls.jsonl")) if r["status"] == "error"]
        self.assertEqual([r["http"] for r in bad], [500, 500])
        led = [r for r in lines(os.path.join(scratch, "ledger-mock.jsonl")) if r.get("failed")]
        self.assertTrue(all(r["spend"] > 0 for r in led))                              # a server error may have been billed: kept at the estimate, as before
        self.assertIsNone(rj(os.path.join(d, "stats.json")).get("stopped"))

    def test_a_long_streak_writes_a_hold_and_exits_cleanly_without_losing_the_task(self):
        scratch, d = self.go("thold", extra=FAST + ["--mock-fault", "http_429_always", "--hold-after", "3"], expect_rc=5)
        hold = rj(os.path.join(scratch, "HOLD.json"))
        self.assertIn("3 transient failures in a row", hold["reason"])
        self.assertEqual(hold["run"], "thold")
        st = rj(os.path.join(d, "stats.json"))
        rec = st["tasks"][self.pick[0]["task"]]
        self.assertEqual(rec["exception"], "Hold")                                       # not a failure of the task: it has no valid record and will be run again
        rows = lines(os.path.join(d, "trace", "calls.jsonl"))
        self.assertEqual([r["status"] for r in rows], ["error"] * 3)
        self.assertEqual(len(st["tasks"]), 1)
        self.assertFalse(os.path.exists(os.path.join(d, "evaluation.json")) and rj(os.path.join(d, "evaluation.json"))["individual"])

    def test_the_report_level_writes_a_report_and_the_run_goes_on(self):
        scratch, d = self.go("treport", extra=["--report-at", "0.005"])
        rep = rj(os.path.join(scratch, "spend-report-0.005.json"))
        self.assertGreaterEqual(rep["ledger_total_dollars"], 0.005)
        self.assertEqual(rep["run"], "treport")
        st = rj(os.path.join(d, "stats.json"))
        self.assertIsNone(st.get("stopped"))
        self.assertEqual(len(st["tasks"]), 2)
        self.assertGreater(len(lines(os.path.join(d, "trace", "calls.jsonl"))), 10)       # it kept going after the report
        with open(os.path.join(d, "progress.log")) as f:
            self.assertIn("SPEND REPORT", f.read())

    def test_below_the_memory_floor_nothing_is_started(self):
        scratch, d = self.go("tmem", extra=["--mem-floor-mb", "100000000"], expect_rc=6)
        st = rj(os.path.join(d, "stats.json"))
        self.assertEqual(st["tasks"], {})
        self.assertIn("memory", st["stopped"])
        self.assertFalse(os.path.exists(os.path.join(d, "trace", "calls.jsonl")))

    def test_only_one_harness_process_at_a_time(self):
        scratch = tempfile.mkdtemp()
        lock = RES.hold_lock(os.path.join(scratch, "harness.lock"))                       # another process (this one) holds the lock
        try:
            rc, out = run(["--tag", "tlock", "--arm", "a1", "--model", "mock/model", "--mock", "--task-file", self.tf, "--runs-root", os.path.join(scratch, "runs"),
                           "--ledger", os.path.join(scratch, "ledger.jsonl")])
        finally:
            RES.release_lock(lock)
        self.assertNotEqual(rc, 0)
        self.assertIn("held by another process", out)
        self.assertIn("nothing was run", out)
        self.assertFalse(os.path.exists(os.path.join(scratch, "runs", "tlock")))

    def test_rss_is_recorded(self):
        scratch, d = self.go("trss")
        st = rj(os.path.join(d, "stats.json"))
        self.assertGreater(st["peak_rss_mb"], 50)
        self.assertTrue(all(t["rss_mb"] > 50 for t in st["tasks"].values()))
        print(f"\nRSS of one mock harness process: peak {st['peak_rss_mb']} MB; per task {[t['rss_mb'] for t in st['tasks'].values()]} MB", file=sys.stderr)

    def test_a_seed_that_cannot_be_placed_is_recorded_and_the_run_goes_on(self):
        plan = json.loads(json.dumps(self.plan))
        bad_task = self.pick[0]["task"]
        for r in plan["sessions"]:
            if r["task"] == bad_task:
                r["offers"]["m_own"] = ["spotify__no_such_tool_anywhere"] + list(r["offers"]["m_own"][:1])
        plan.pop("seeds_sha256", None)
        pp = os.path.join(tempfile.mkdtemp(), "plan-bad.json")
        ps = D.write_hashed(pp, plan, "seeds_sha256")
        scratch, d = self.go("tunplaceable", arm="m_own", plan=(pp, ps), expect_rc=0)
        st = rj(os.path.join(d, "stats.json"))
        self.assertIsNone(st.get("stopped"))                                              # no stop
        rec = st["tasks"][bad_task]
        self.assertEqual(rec["exception"], "SeedUnplaceable")
        self.assertIn("spotify__no_such_tool_anywhere", rec["seeds_dropped"])             # listed
        rows = lines(os.path.join(d, "trace", "calls.jsonl"))
        self.assertEqual([r for r in rows if r["task"] == bad_task], [])                  # no request was made for it
        other = st["tasks"][self.pick[1]["task"]]
        self.assertIsNone(other["exception"])                                              # the next task ran normally
        self.assertTrue([r for r in rows if r["task"] == self.pick[1]["task"]])
        self.assertNotIn(bad_task, rj(os.path.join(d, "evaluation.json"))["individual"])   # missing in this arm, not scored

    def test_a_seeded_task_can_search_and_call_a_tool_that_is_not_a_seed_and_it_is_logged(self):
        scratch, d = self.go("tdiscover", arm="m_own", extra=["--mock-script", "discover"])
        st = rj(os.path.join(d, "stats.json"))
        ev = lines(os.path.join(d, "events.jsonl"))
        hit = 0
        for r in self.pick:
            rec = st["tasks"][r["task"]]
            seeds = set(rec["seeds"])
            self.assertTrue(seeds)
            self.assertEqual(rec["seeds_offered"], len(seeds))
            ran = [e["inner"] for e in ev if e["task"] == r["task"] and e.get("route") == "run" and e.get("inner")]
            beyond = [n for n in ran if n not in seeds and not D.is_core(n)]
            self.assertTrue(beyond, (r["task"], ran))                                       # the agent ran a tool that was not offered
            self.assertEqual(set(rec["used_beyond_seeds"]), set(beyond))
            self.assertTrue(set(beyond) <= set(rec["found_beyond_seeds"]), rec)            # it was found by search, not guessed
            self.assertEqual(rec["distinct_noncore_used"], len({n for n in ran if not D.is_core(n)}))
            self.assertEqual(rec["seeds_called"], [])                                        # no seed was called in this script: the seed list is not a limit on use
            hit += 1
        self.assertEqual(hit, 2)


if __name__ == "__main__":
    unittest.main()
