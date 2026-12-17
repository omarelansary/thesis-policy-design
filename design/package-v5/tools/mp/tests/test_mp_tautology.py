"""Component 7 acceptance tests (AUTH-082 plan): the pre-run tautology report. Synthetic fixture data root only; no model, no run data.
Run: python3 -B -I design/package-v5/tools/mp/tests/test_mp_tautology.py"""
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fixture_aw as FX  # noqa: E402
import mp_assign as A  # noqa: E402
import mp_data as D  # noqa: E402
import mp_tautology as T  # noqa: E402
import test_mp_analysis as TA  # noqa: E402


class Tautology(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root, _ = FX.make_root()
        cls.tasks = D.load_tasks(cls.root)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root)

    def man(self, scheme="B2", U=6, n=4, seed=1, **p):
        params = {"B2": {"beta": 4.0, "nseed": 2}, "A": {"eps": 0.0}, "null": {}}[scheme] if not p else p
        m = A.generate(self.tasks, scheme, params, U, n, seed)
        m["manifest_sha256"] = D.sha256_bytes(D.canonical({k: v for k, v in m.items() if k != "manifest_sha256"}))
        return m

    def test_the_report_is_deterministic_and_has_every_check(self):
        m = self.man()
        r1, r2 = T.report(m, self.tasks), T.report(m, self.tasks)
        self.assertEqual(json.dumps(r1, sort_keys=True), json.dumps(r2, sort_keys=True))
        for k in ("readers", "full_store_coverage", "shopworld_pattern", "scenario_in_history", "donor_assertion", "sessions_by_recurrence_band"):
            self.assertIn(k, r1)
        self.assertIsNone(r1["a1"])
        self.assertIn("not available before the A1 runs", T.format_report(r1))
        self.assertEqual(r1["measured_sessions"], 6 * 3)

    def test_the_oracle_is_the_ceiling_and_the_full_store_bounds_the_own_reader(self):
        r = T.report(self.man(), self.tasks)
        rd = r["readers"]
        self.assertAlmostEqual(rd["m_orac"]["h"], 1.0)
        self.assertLessEqual(rd["m_own"]["coverage"], r["full_store_coverage"] + 1e-9)
        self.assertLessEqual(rd["m_own"]["coverage"], rd["m_orac"]["coverage"] + 1e-9)

    def test_no_scenario_recurs_outside_scheme_c_and_the_donor_assertion_holds(self):
        for scheme in ("B2", "A", "null"):
            r = T.report(self.man(scheme), self.tasks)
            self.assertEqual(r["scenario_in_history"]["share"], 0.0, scheme)
            self.assertFalse(r["scenario_in_history"]["violated"])
            self.assertEqual(r["donor_assertion"]["violations"], 0)

    def test_a_manifest_that_repeats_a_scenario_is_flagged(self):
        m = self.man()
        u = m["users"][0]
        u["sessions"][2] = dict(u["sessions"][2], scenario=u["sessions"][1]["scenario"])
        m["manifest_sha256"] = D.sha256_bytes(D.canonical({k: v for k, v in m.items() if k != "manifest_sha256"}))
        r = T.report(m, self.tasks)
        self.assertTrue(r["scenario_in_history"]["violated"])
        self.assertIn("VIOLATED", T.format_report(r))

    def test_the_donor_check_agrees_with_the_seed_rules_and_a_planted_leak_is_seen(self):
        m = self.man()
        st = T.gold_stores(m, self.tasks)
        res = T.donor_check(m, st)
        self.assertEqual((res["violations"], res["disagreements_with_seed_rules"]), (0, 0))
        # plant a rule bug: a donor function that lets the target's own scenario through is caught as a disagreement
        orig = T.R.donors
        T.R.donors = lambda pool, user, scen, k, users=None: [e for u, e in pool if u != user and e["k"] < k]
        try:
            self.assertGreater(T.donor_check(m, st)["disagreements_with_seed_rules"], 0)
        finally:
            T.R.donors = orig

    def test_the_shopworld_reference_flags_a_tautological_manifest(self):
        # a population in which every user repeats one habit exactly (own at ceiling) and the others share no tool (placebo at floor) is the pattern
        r = T.report(self.man("B2"), self.tasks, own_ceiling=0.0, placebo_floor=1.0)    # parameters pushed to the extremes: both flags set
        self.assertTrue(all(v["own_at_or_above_ceiling"] and v["placebo_at_or_below_floor"] for v in r["shopworld_pattern"]["by_metric"].values()))
        r = T.report(self.man("B2"), self.tasks)
        self.assertEqual(r["shopworld_pattern"]["reference"]["own"], 0.842)

    def test_stores_for_another_manifest_and_a_bad_hash_are_refused(self):
        m, m2 = self.man(seed=1), self.man(seed=2)
        with self.assertRaisesRegex(ValueError, "another manifest"):
            T.report(m, self.tasks, T.gold_stores(m2, self.tasks))
        bad = dict(m, U=99)
        with self.assertRaisesRegex(ValueError, "hash"):
            T.report(bad, self.tasks)

    def test_a1_checks_by_recurrence_band(self):
        m = self.man()
        tmp = tempfile.mkdtemp(prefix="mp-taut-")
        try:
            # A1 run over every manifest task: success only for sessions 0 and 1 of each user
            first = {s["task"] for u in m["users"] for s in u["sessions"] if s["k"] < 2}
            d = TA.write_run(tmp, "a1", "a1", m, lambda t: 1000, success_of=lambda t: t in first)
            r = T.report(m, self.tasks, a1_dirs=[d])
            self.assertEqual(r["a1"]["measured_with_record"], r["a1"]["measured"])
            self.assertEqual(sum(v["sessions"] for v in r["a1_by_recurrence_band"].values()), r["measured_sessions"] - r["sessions_without_need"])
            self.assertIn("(5) A1 by recurrence band", T.format_report(r))
            self.assertAlmostEqual(r["a1"]["success_all"], len(first) / 24)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_band_edges(self):
        self.assertEqual([T.band_of(x) for x in (0.0, 0.2, 1 / 3, 0.5, 2 / 3, 0.9, 1.0)], ["0", "(0,1/3]", "(0,1/3]", "(1/3,2/3]", "(1/3,2/3]", "(2/3,1]", "(2/3,1]"])

    def test_the_report_has_no_verdict(self):
        text = T.format_report(T.report(self.man(), self.tasks)).lower()
        for w in ("reject", "accept", "pass", "approved", "go ahead"):
            self.assertNotIn(w, text)


if __name__ == "__main__":
    unittest.main()
