"""Tests of the smoke 2 audit changes (AUTH-086, INT-T-162): T4 tasks ended by a provider HTTP 400 are listed per arm and every contrast also gives the ratio without them;
T2 the descriptive own-tool overlap of every arm's seeds. Synthetic run directories; no model.
Run: python3 -B -I test_mp_smoke2fixes.py"""
import json
import os
import sys
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import mp_analysis as A  # noqa: E402
import mp_livecheck as LC  # noqa: E402
import test_mp_cp4fixes as C  # noqa: E402


def add_400(d, tasks):
    """A provider HTTP 400 as the LAST request of each task (the smoke-2 case: a dangling tool call refused)."""
    with open(os.path.join(d, "trace", "calls.jsonl"), "a") as f:
        for t in tasks:
            f.write(json.dumps({"task": t, "status": "error", "http": 400, "prompt": 0, "cached": 0, "completion": 0}) + "\n")


class ProviderFourHundred(C.Base):
    def test_tasks_ended_by_a_400_are_listed_and_the_ratio_is_also_given_without_them(self):
        a1 = C.write_run(self.tmp, "a1-001", "a1", self.all)
        m = C.write_run(self.tmp, "p-m_own-w0-001", "m_own", self.meas, factor=0.5)
        victim = self.meas[3]
        add_400(m, [victim])
        rep = A.analyse(self.man, {"a1": [a1], "m_own": [m]}, B=100)
        self.assertEqual(rep["arms_detail"]["m_own"]["tasks_ended_by_provider_400"], [victim])
        self.assertEqual(rep["arms_detail"]["a1"]["tasks_ended_by_provider_400"], [])
        c = rep["contrasts"][0]
        w = c["without_provider_400"]
        self.assertEqual((w["pairs_excluded"], w["tasks_ended_400_arm"], w["tasks_ended_400_base"], w["pairs"]), (1, 1, 0, c["pairs"] - 1))
        self.assertIsNotNone(w["ratio_of_totals"])
        self.assertEqual(c["pairs"], len(self.meas))                      # the primary ratio keeps the task: it is a valid record, scored as it ended
        t = A.format_report(rep)
        self.assertIn("tasks ended by a provider 400 (arm / base): 1 / 0", t)
        self.assertIn(victim, t)

    def test_without_any_400_nothing_is_excluded_and_the_text_says_so(self):
        a1 = C.write_run(self.tmp, "a1-001", "a1", self.all)
        m = C.write_run(self.tmp, "p-m_own-w0-001", "m_own", self.meas, factor=0.5)
        rep = A.analyse(self.man, {"a1": [a1], "m_own": [m]}, B=100)
        w = rep["contrasts"][0]["without_provider_400"]
        self.assertEqual((w["pairs_excluded"], w["ratio_of_totals"]), (0, None))
        self.assertIn("none excluded", A.format_report(rep))

    def test_a_400_in_the_middle_of_a_task_does_not_count_as_its_end(self):
        a1 = C.write_run(self.tmp, "a1-001", "a1", self.all)
        m = C.write_run(self.tmp, "p-m_own-w0-001", "m_own", self.meas)
        t0 = self.meas[0]
        with open(os.path.join(m, "trace", "calls.jsonl")) as fh:
            rows = [json.loads(line) for line in fh]
        with open(os.path.join(m, "trace", "calls.jsonl"), "w") as f:
            for r in rows:
                if r["task"] == t0:
                    f.write(json.dumps({"task": t0, "status": "error", "http": 400, "prompt": 0, "cached": 0, "completion": 0}) + "\n")
                f.write(json.dumps(r) + "\n")                              # the 400 comes first, a good request follows: the task went on
        rep = A.analyse(self.man, {"a1": [a1], "m_own": [m]}, B=50)
        self.assertEqual(rep["arms_detail"]["m_own"]["tasks_ended_by_provider_400"], [])


class OwnToolOverlap(unittest.TestCase):
    def fixtures(self):
        store = {"users": {"u0": [{"k": 0, "included": True, "tools": ["a", "b"]}, {"k": 1, "included": True, "tools": ["b", "c"]}, {"k": 2, "included": False, "tools": []}],
                           "u1": [{"k": 0, "included": True, "tools": ["x", "a"]}, {"k": 1, "included": True, "tools": ["y"]}]}}
        plan = {"sessions": [
            {"user": "u0", "k": 2, "offers": {"m_own": ["b", "a", "c"], "m_plc": ["a", "x", "y"]}},
            {"user": "u1", "k": 1, "offers": {"m_own": ["x", "a"], "m_plc": ["a", "b"]}}]}
        return plan, store

    def test_the_share_of_seeds_that_are_the_users_own_earlier_tools(self):
        plan, store = self.fixtures()
        o = A.own_tool_overlap(plan, store)
        self.assertEqual((o["m_own"]["seeds"], o["m_own"]["own_earlier"], o["m_own"]["share"]), (5, 5, 1.0))          # by construction
        self.assertEqual((o["m_plc"]["seeds"], o["m_plc"]["own_earlier"]), (5, 2))                                      # u0: a is own, x and y are not; u1: a is own, b is not
        self.assertAlmostEqual(o["m_plc"]["share"], 0.4)
        self.assertEqual(o["m_plc"]["sessions_with_any_own"], 2)

    def test_only_earlier_included_sessions_count_and_an_arm_without_seeds_has_no_share(self):
        plan, store = self.fixtures()
        plan["sessions"].append({"user": "u0", "k": 1, "offers": {"m_own": ["a"], "m_plc": [], "m_task": []}})
        o = A.own_tool_overlap(plan, store)
        self.assertIsNone(o["m_task"]["share"])
        self.assertEqual(o["m_plc"]["sessions"], 3)
        s2 = {"users": {"u0": [{"k": 0, "included": False, "tools": ["a"]}], "u1": []}}
        self.assertEqual(A.own_tool_overlap({"sessions": [{"user": "u0", "k": 1, "offers": {"m_plc": ["a"]}}]}, s2)["m_plc"]["own_earlier"], 0)       # a gated-out session is no history

    def test_analyse_carries_it_and_the_report_prints_the_placebo_arms(self):
        man = C.manifest()
        a1 = C.write_run(self.tmp, "a1-001", "a1", [s["task"] for u in man["users"] for s in u["sessions"]])
        meas = [s["task"] for u in man["users"] for s in u["sessions"] if s["k"] >= 1]
        m = C.write_run(self.tmp, "p-m_plc-w0-001", "m_plc", meas)
        plan, store = self.fixtures()
        rep = A.analyse(man, {"a1": [a1], "m_plc": [m]}, B=50, seed_plan=plan, store=store)
        self.assertEqual(rep["own_tool_overlap"]["m_plc"]["own_earlier"], 2)
        t = A.format_report(rep)
        self.assertIn("m_plc 2/5 = 0.40", t)
        self.assertNotIn("m_own 5/5", t)                                 # only the placebo arms are printed; the JSON has all
        self.assertIsNone(A.analyse(man, {"a1": [a1], "m_plc": [m]}, B=50)["own_tool_overlap"])

    def setUp(self):
        import tempfile
        self.tmp = tempfile.mkdtemp(prefix="mp-s2-")

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)


class LiveFolderCheck(unittest.TestCase):
    """S5: the snapshot used in place of "the live folder must not exist"."""
    def test_unchanged_added_removed_and_resized_are_told_apart(self):
        import tempfile
        import shutil
        root = tempfile.mkdtemp(prefix="mp-live-")
        try:
            live = os.path.join(root, "live")
            self.assertIsNone(LC.snapshot(live))
            self.assertEqual(LC.changes(None, LC.snapshot(live)), [])                     # absent before and after: unchanged
            os.makedirs(os.path.join(live, "runs"))
            with open(os.path.join(live, "ledger.jsonl"), "w") as f:
                f.write("a\n")
            b = LC.snapshot(live)
            self.assertEqual(LC.changes(b, LC.snapshot(live)), [])                        # the folder may exist: reading it changes nothing
            with open(os.path.join(live, "ledger.jsonl"), "a") as f:
                f.write("b\n")
            self.assertEqual(LC.changes(b, LC.snapshot(live)), ["changed ledger.jsonl"])
            b = LC.snapshot(live)
            os.makedirs(os.path.join(live, "runs", "x"))
            self.assertIn("added runs/x", LC.changes(b, LC.snapshot(live)))
            self.assertEqual(LC.changes(None, b), ["the live folder appeared"])
            shutil.rmtree(live)
            self.assertEqual(LC.changes(b, LC.snapshot(live)), ["the live folder disappeared"])
        finally:
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=1)
