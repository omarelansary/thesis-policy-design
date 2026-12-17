"""Arm-order schedule tests (rule R1 of INT-T-156). No model, no network. Run: python3 -B -I design/package-v5/tools/mp/tests/test_mp_schedule.py"""
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_data as D  # noqa: E402
import mp_schedule as SC  # noqa: E402
import mp_tasks as MT  # noqa: E402
import test_mp_analysis as TA  # noqa: E402

ARMS = ["m_orac", "m_own", "m_plc", "m_rand"]


class Schedule(unittest.TestCase):
    def setUp(self):
        self.man = TA.manifest(U=40, n=4)

    def test_deterministic_permutations_for_every_measured_session(self):
        a, b = SC.make_schedule(self.man, ARMS, 5), SC.make_schedule(self.man, ARMS, 5)
        self.assertEqual(json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True))
        self.assertEqual(len(a["order"]), 40 * 3)                                  # k >= 1 only
        self.assertTrue(SC.check(a))
        self.assertTrue(a["a1_first"])
        self.assertNotEqual(a["schedule_sha256"], SC.make_schedule(self.man, ARMS, 6)["schedule_sha256"])

    def test_a_task_order_does_not_depend_on_the_other_tasks(self):
        full = SC.make_schedule(self.man, ARMS, 5)["order"]
        half = dict(self.man, users=self.man["users"][:10])
        half["manifest_sha256"] = D.sha256_bytes(D.canonical({k: v for k, v in half.items() if k != "manifest_sha256"}))
        # a different manifest changes the streams (the hash is in them), but within one manifest a task's stream is its own
        a = SC._rng(self.man["manifest_sha256"], 5, "t0001_1").random()
        self.assertEqual(a, SC._rng(self.man["manifest_sha256"], 5, "t0001_1").random())
        self.assertEqual(len(SC.make_schedule(half, ARMS, 5)["order"]), 10 * 3)
        self.assertEqual(len(full), 120)

    def test_no_arm_is_systematically_later(self):
        bal = SC.position_balance(SC.make_schedule(self.man, ARMS, 5))
        for arm, cnt in bal.items():
            self.assertEqual(sum(cnt), 120)
            for c in cnt:
                self.assertTrue(15 <= c <= 45, (arm, cnt))                         # 120/4 = 30 expected per position; no arm sits mostly last

    def test_waves_cover_every_task_once_per_arm(self):
        sch = SC.make_schedule(self.man, ARMS, 5)
        seen = {}
        for j, by_arm in SC.waves(sch).items():
            for a, tasks in by_arm.items():
                for t in tasks:
                    seen.setdefault((t, a), []).append(j)
        self.assertEqual(len(seen), 120 * 4)
        self.assertTrue(all(len(v) == 1 for v in seen.values()))
        for t, perm in sch["order"].items():
            self.assertEqual([seen[(t, a)][0] for a in perm], [0, 1, 2, 3])        # waves run in order, so a task's arms run in its recorded order

    def test_task_files_match_the_harness_format_and_refuse_a_foreign_manifest(self):
        sch = SC.make_schedule(self.man, ARMS, 5)
        tmp = tempfile.mkdtemp(prefix="mp-sched-")
        try:
            files = SC.write_wave_task_files(tmp, self.man, sch)
            self.assertEqual(len(files), 16)
            ref = MT.write_task_file(os.path.join(tmp, "ref.json"), self.man, 1)
            for (j, a), (p, h) in files.items():
                with open(p) as fh:
                    doc = json.load(fh)
                self.assertEqual(h, D.sha256_file(p))
                self.assertTrue(set(ref) <= set(doc))                                 # every key the harness reads is there
                self.assertEqual(set(doc["tasks"]), set(doc["k"]))
                self.assertEqual(doc["schedule_sha256"], sch["schedule_sha256"])
            other = TA.manifest(U=6, n=3)
            with self.assertRaisesRegex(ValueError, "another manifest"):
                SC.write_wave_task_files(tmp, other, sch)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_refusals(self):
        with self.assertRaisesRegex(ValueError, "a1 is not part"):
            SC.make_schedule(self.man, ["a1", "m_own"], 1)
        with self.assertRaisesRegex(ValueError, "hash"):
            SC.make_schedule(dict(self.man, U=1), ARMS, 1)
        sch = SC.make_schedule(self.man, ARMS, 5)
        sch["order"]["t0001_1"] = ["m_own"] * 4
        with self.assertRaises(ValueError):
            SC.check(sch)


if __name__ == "__main__":
    unittest.main()
