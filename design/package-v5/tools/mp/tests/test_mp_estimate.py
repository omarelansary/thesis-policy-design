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
        self.assertIn("hard cap $35", t)
        self.assertIn("report-only level $20", t)
        self.assertIn("Inferact as listed 17 Dec", t)
        self.assertIn("Inferact as billed 16 Dec", t)
        self.assertNotIn("(assumed", t)                                           # the output price is known now: no assumed rows

    def test_the_17_dec_list_row_reproduces_the_auditors_figure(self):
        """Audit CP3 section 4: one population (4 seeded arms) $5.49 at the 17 Dec list, two populations $10.98 (same code, same study cells)."""
        o = E.estimate()
        one = o["cost"]["Inferact as listed 17 Dec"]["mean"]["total"]
        self.assertAlmostEqual(one, 5.49, delta=0.02)
        self.assertAlmostEqual(2 * one, 10.98, delta=0.04)
        self.assertAlmostEqual(o["cost"]["study list (GMICloud)"]["mean"]["total"], 8.69, delta=0.01)

    def test_the_full_plan(self):
        f = E.full_plan()
        self.assertEqual([s["step"] for s in f["steps"]], ["a1", "primary-b8", "primary-b0", "ctl1", "optall-b8", "optall-b0", "ctl2", "opt2-b8", "opt2-b0", "ctl3", "optgate-b8", "optgate-b0", "ctl4"])
        runs = {s["step"]: s["task_runs"] for s in f["steps"]}
        self.assertEqual(runs["a1"], 147)                                         # A1 once on every train+dev task, shared
        self.assertEqual((runs["primary-b8"], runs["optgate-b8"], runs["optall-b0"], runs["opt2-b0"]), (480, 240, 240, 480))
        self.assertEqual(runs["ctl1"], 20)
        self.assertEqual(f["total"]["task_runs"], 147 + 2 * (480 + 240 + 240 + 480) + 4 * 20)
        self.assertTrue(41000 < f["total"]["requests"] < 43500)                  # without the add-on arms: about 34,600 (auditor); with m_all and m_plc_all and four controls: about 42,100
        d = list(f["total"]["days_at_one_process"].values())
        self.assertTrue(5.2 < d[0] < 5.7, d)                                     # about 5 days at one process without throttling
        self.assertEqual(d, sorted(d))                                           # throttling only adds time
        c17 = f["total"]["cost"]["Inferact as listed 17 Dec"]
        self.assertTrue(c17["lighter pass"] < c17["mean"] < c17["heavier pass"])
        self.assertAlmostEqual(sum(s["cost"]["Inferact as listed 17 Dec"]["mean"] for s in f["steps"]), c17["mean"], places=9)
        # the many-tool arms carry their real block: a bigger block costs more, and the default is named when no report is given
        big = E.full_plan(blocks={"b8": {"m_all": {"tokens_mean_est": 6000.0}, "m_plc_all": {"tokens_mean_est": 6000.0}}, "b0": {"m_all": {"tokens_mean_est": 6000.0}, "m_plc_all": {"tokens_mean_est": 6000.0}}})
        self.assertGreater(big["total"]["cost"]["Inferact as listed 17 Dec"]["mean"], c17["mean"])
        self.assertEqual(big["assumptions"]["all_block_tokens"]["b8"]["m_all"], 6000.0)
        self.assertIn("default", f["assumptions"]["all_block_source"])
        self.assertIn("mp_blocks", big["assumptions"]["all_block_source"])
        # F2: four controls of 20 tasks cost about $0.7 at the 17 Dec list and about 3.5 hours (the auditor's figures)
        nc = E.full_plan(controls=0)
        extra = f["total"]["cost"]["Inferact as listed 17 Dec"]["mean"] - nc["total"]["cost"]["Inferact as listed 17 Dec"]["mean"]
        self.assertTrue(0.6 < extra < 0.8, extra)
        self.assertTrue(3.0 < (f["total"]["requests"] - nc["total"]["requests"]) * 11 / 3600 < 4.0)
        self.assertEqual([s["step"] for s in nc["steps"]].count("ctl1"), 0)
        # AUTH-086: the estimate also states the plan at the rates measured in smoke 2 ($0.0107 and 81 s per task-run): about $33 and 2.9 days, under the $35 cap
        m = f["total"]["at_measured_rates"]
        self.assertAlmostEqual(m["cost"], 3107 * 0.0107, places=6)
        self.assertTrue(33.0 < m["cost"] < 33.5, m["cost"])
        self.assertTrue(2.8 < m["days_at_one_process"] < 3.0, m)
        t = E.fmt_full(f)
        self.assertIn("TOTAL", t)
        self.assertIn("MEASURED RATES", t)
        self.assertIn("hard cap $35", t)


if __name__ == "__main__":
    unittest.main()
