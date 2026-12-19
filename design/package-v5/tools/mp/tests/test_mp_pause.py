"""Tests of the pauses (AUTH-087, INT-T-163): `run --stop-after-step`, and the read-only `status` report (done / partly done / not started, valid task-runs of planned, dollars of the cap,
the last exit code, holds in a row). Mock runs of the FAKE harness on a synthetic data root: no model, no key, no network. Run this file alone: python3 -B -I test_mp_pause.py
(a mock run needs memory: run it only when at least 3 GB is available)."""
import contextlib
import io
import json
import os
import sys
import unittest
from unittest import mock

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import mp_driver as DR  # noqa: E402
from test_mp_driver import DriverBase  # noqa: E402


def listing(path):
    return sorted((os.path.join(d, f), os.path.getsize(os.path.join(d, f))) for d, _ds, fs in os.walk(path) for f in fs)


class PauseAfterStep(DriverBase):
    def test_pause_after_a_step_then_resume_runs_only_what_is_left(self):
        plan = self.plan()
        self.assertEqual(self.go(plan, stop_after_step="primary-b8"), 0, self.logs[-3:])
        self.assertIn("PAUSE: step primary-b8 done", self.logs)
        st = DR.read_state(DR.Paths(self.state, True))
        self.assertEqual({k for k, v in st["steps"].items() if v["status"] == "done"}, {"a1", "primary-b8"})        # the next step did not start
        self.assertNotIn("primary-b0", st["steps"])
        self.assertEqual(st["paused_after"], "primary-b8")
        self.assertEqual(st["last_exit"]["code"], 0)
        self.assertTrue(os.path.exists(os.path.join(self.state, "reports", "step-primary-b8.json")))               # its records are written before the pause
        tags1 = [x["tag"] for x in st["attempts"]]
        # second pause: two steps (primary-b0 and the first control) run, then the driver stops again
        self.assertEqual(self.go(plan, stop_after_step="ctl1"), 0, self.logs[-3:])
        self.assertIn("PAUSE: step ctl1 done", self.logs)
        st = DR.read_state(DR.Paths(self.state, True))
        self.assertEqual({k for k, v in st["steps"].items() if v["status"] == "done"}, {"a1", "primary-b8", "primary-b0", "ctl1"})
        self.assertEqual([x["tag"] for x in st["attempts"]][:len(tags1)], tags1)                                   # nothing already done ran again
        # a pause at a step that is already done runs nothing
        n = len(st["attempts"])
        self.assertEqual(self.go(plan, stop_after_step="primary-b8"), 0)
        self.assertEqual(len(DR.read_state(DR.Paths(self.state, True))["attempts"]), n)
        self.assertTrue(any("already done" in x for x in self.logs))
        self.assertIn("PAUSE: step primary-b8 done", self.logs)
        # no option: the rest runs to the end, the pause mark is cleared, every valid task-run is there once
        self.assertEqual(self.go(plan), 0)
        st = DR.read_state(DR.Paths(self.state, True))
        self.assertTrue(all(v["status"] == "done" for v in st["steps"].values()))
        self.assertNotIn("paused_after", st)
        self.assertEqual(st["last_exit"]["why"], "all steps done")
        rep = DR.status_report(plan, self.state, True)
        self.assertEqual(rep["task_runs_valid"], rep["task_runs_planned"])
        self.assertTrue(all(r["kind"] == "done" for r in rep["steps"]))

    def test_an_unknown_step_is_refused_before_anything_runs(self):
        plan = self.plan()
        with self.assertRaises(SystemExit) as cm:
            self.go(plan, stop_after_step="primary-b9")
        self.assertIn("not a step of this plan", str(cm.exception))
        self.assertFalse(os.path.exists(os.path.join(self.state, "runs")))
        self.assertFalse(os.path.exists(os.path.join(self.state, "driver-state.json")))

    def test_the_cli_takes_the_option(self):
        plan = self.plan()
        pp = os.path.join(self.state + ".plan.json")
        DR.dump(pp, plan)
        with contextlib.redirect_stdout(io.StringIO()):
            ap_rc = DR.main(["run", "--plan", pp, "--state-dir", self.state, "--mock", "--harness", DR.os.path.join(HERE, "fake_harness.py"), "--python", sys.executable, "--stop-after-step", "a1"])
        self.assertEqual(ap_rc, 0)
        st = DR.read_state(DR.Paths(self.state, True))
        self.assertEqual({k for k, v in st["steps"].items() if v["status"] == "done"}, {"a1"})
        self.assertEqual(st["paused_after"], "a1")


class StatusReport(DriverBase):
    def test_before_any_run_everything_is_not_started_and_nothing_is_written(self):
        plan = self.plan()
        before = listing(self.state)
        rep = DR.status_report(plan, self.state, True)
        self.assertEqual(listing(self.state), before)                                                              # a reading, not a write
        self.assertTrue(all(r["kind"] == "not started" for r in rep["steps"]))
        self.assertEqual([r["step"] for r in rep["steps"]], [s["id"] for s in plan["steps"]])
        self.assertIsNone(rep["dollars_spent_ledger"])
        self.assertIsNone(rep["projected_total_dollars"])
        self.assertIsNone(rep["last_driver_exit"])
        text = DR.format_status(rep)
        self.assertIn("no ledger yet", text)
        self.assertIn("holds in a row: 0 of 3", text)
        self.assertIn(f"hard cap ${plan['hard_cap']}", text)

    def test_partly_done_done_and_the_last_exit_after_a_forced_stop(self):
        plan = self.plan()
        self.assertEqual(self.go(plan, stop_after_runs=1), 12)
        rep = DR.status_report(plan, self.state, True)
        a1 = rep["steps"][0]
        self.assertEqual(a1["kind"], "partly done")
        self.assertTrue(0 < a1["task_runs_valid"] < a1["task_runs_planned"])
        self.assertEqual(rep["steps"][1]["kind"], "not started")
        self.assertEqual(rep["last_driver_exit"]["code"], 12)
        self.assertEqual(rep["last_harness_run"]["rc"], 0)
        self.assertEqual(self.go(plan, stop_after_step="a1"), 0)
        rep = DR.status_report(plan, self.state, True)
        self.assertEqual(rep["steps"][0]["kind"], "done")
        self.assertEqual(rep["paused_after"], "a1")
        self.assertIn("paused after step a1", DR.format_status(rep))

    def test_projection_and_dollars_come_from_the_ledger_and_the_valid_count(self):
        plan = self.plan()
        self.go(plan, stop_after_step="a1")
        paths = DR.Paths(self.state, True)
        open(paths.ledger, "a").close()                                                                            # the file must exist for the reading
        with mock.patch.object(DR.MPB, "ledger_total", return_value=1.5):
            rep = DR.status_report(plan, self.state, True)
        self.assertEqual(rep["dollars_spent_ledger"], 1.5)
        self.assertEqual(rep["projected_total_dollars"], round(1.5 / rep["task_runs_valid"] * rep["task_runs_planned"], 2))
        self.assertIn("$1.5000; hard cap $35.0", DR.format_status(rep))

    def test_the_cli_prints_a_table_or_json_and_writes_nothing(self):
        plan = self.plan()
        pp = os.path.join(self.state + ".plan.json")
        DR.dump(pp, plan)
        before = listing(self.state)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(DR.main(["status", "--plan", pp, "--state-dir", self.state, "--mock"]), 0)
        self.assertIn("not started", out.getvalue())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(DR.main(["status", "--plan", pp, "--state-dir", self.state, "--mock", "--json"]), 0)
        self.assertEqual(json.loads(out.getvalue())["plan_sha256"], plan["plan_sha256"])
        self.assertEqual(listing(self.state), before)


if __name__ == "__main__":
    unittest.main()
