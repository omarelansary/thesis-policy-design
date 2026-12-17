"""Cost-estimate arithmetic tests. No model, no network. Run: python3 -B -I design/package-v5/tools/mp/tests/test_mp_estimate.py"""
import json
import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import mp_estimate as E  # noqa: E402


class Estimate(unittest.TestCase):
    def test_the_study_cell_is_reproduced_at_the_study_price(self):
        with open(E.SRC) as f:
            cells = json.load(f)["ds"]["cells"]
        for k in ("a1_pass1", "a1_pass2"):
            v = E.per_task(cells[k])
            self.assertAlmostEqual(E.cost(v, E.STUDY_PRICE, 0.0, cells[k]["tasks"]), cells[k]["spend"], places=6)

    def test_the_plan_counts_and_the_request_total(self):
        r = E.plan_runs(20, 7, 4)
        self.assertEqual((r["a1"], r["seeded_each"], r["task_runs"]), (140, 120, 620))
        o = E.estimate()
        self.assertTrue(8000 < o["requests"]["mean"] < 8800)                      # the plan's own figure is about 8,400 requests

    def test_more_arms_cost_more_and_the_block_adds_a_little(self):
        a, b = E.estimate(seeded_arms=4), E.estimate(seeded_arms=5)
        for name in a["cost"]:
            self.assertGreater(b["cost"][name]["mean"]["total"], a["cost"][name]["mean"]["total"])
        z, x = E.estimate(extra_prompt=0.0), E.estimate(extra_prompt=1000.0)
        for name in z["cost"]:
            self.assertGreater(x["cost"][name]["mean"]["seeded"], z["cost"][name]["mean"]["seeded"])
            self.assertAlmostEqual(x["cost"][name]["mean"]["a1"], z["cost"][name]["mean"]["a1"])
            self.assertLess(x["cost"][name]["mean"]["seeded"] / z["cost"][name]["mean"]["seeded"], 1.2)

    def test_the_printout_names_the_caps_and_the_assumptions(self):
        t = E.fmt(E.estimate())
        self.assertIn("hard cap $15", t)
        self.assertIn("(assumed", t)


if __name__ == "__main__":
    unittest.main()
