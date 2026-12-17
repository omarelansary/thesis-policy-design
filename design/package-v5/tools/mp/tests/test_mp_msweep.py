"""Tests of mp_msweep (INT-T-157: what other values of m would have covered; reporting only). Synthetic data root; no model, no network.
Run: python3 -B -I test_mp_msweep.py"""
import json
import os
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import fixture_aw as FX  # noqa: E402
import mp_assign as AS  # noqa: E402
import mp_data as D  # noqa: E402
import mp_msweep as MS  # noqa: E402
import mp_seed_rules as R  # noqa: E402
import mp_tautology as TT  # noqa: E402


class Sweep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root, _ = FX.make_root()
        cls.tasks = D.load_tasks(root)
        cls.man = AS.generate(cls.tasks, "B2", {"beta": 8.0, "nseed": 2}, 4, 4, 5)
        cls.man["manifest_sha256"] = D.sha256_bytes(D.canonical({k: v for k, v in cls.man.items() if k != "manifest_sha256"}))
        cls.stores = TT.gold_stores(cls.man, cls.tasks)
        cls.cat = sorted({n for t in cls.tasks.values() for n in t["need"]}, key=D.api_key)

    def test_coverage_grows_with_k_and_k3_matches_the_plan_the_run_would_use(self):
        rep = MS.sweep(self.man, self.stores, self.tasks, self.cat, arms=["m_own", "m_plc"])
        self.assertEqual(sorted(rep), ["m_own", "m_plc"])
        for arm, rows in rep.items():
            cov = [r["gold_coverage"] for r in rows if r["gold_coverage"] is not None]
            self.assertEqual(cov, sorted(cov), arm)                                        # more seeds never cover less
            hit = [r["hit_rate"] for r in rows if r["hit_rate"] is not None]
            self.assertEqual(hit, sorted(hit), arm)
            off = [r["seeds_offered"] for r in rows]
            self.assertEqual(off, sorted(off))
            self.assertTrue(all(r["seeds_offered"] <= r["k"] for r in rows))
        # the k = 3 row is what plan_seeds gives with m = 3 (the value the run uses)
        plan = R.plan_seeds(self.man, self.stores, self.tasks, self.cat, 3, {"m_own": R.ARMS["m_own"]}, seed=0)
        cov = []
        for r in plan["sessions"]:
            need = set(self.tasks[r["task"]]["need"])
            if need:
                cov.append(len(need & set(r["offers"]["m_own"])) / len(need))
        k3 = next(r for r in rep["m_own"] if r["k"] == 3)
        self.assertAlmostEqual(k3["gold_coverage"], sum(cov) / len(cov), places=12)

    def test_the_random_and_the_oracle_arms_are_not_swept(self):
        rep = MS.sweep(self.man, self.stores, self.tasks, self.cat)
        self.assertNotIn("m_rand", rep)
        self.assertNotIn("m_orac", rep)
        self.assertIn("m_own", rep)
        self.assertIn("m_gate", rep)

    def test_observed_use_coverage_from_run_directories(self):
        d = tempfile.mkdtemp()
        session = next(s for u in self.man["users"] for s in u["sessions"] if s["k"] == 2)
        t = session["task"]
        need = sorted(self.tasks[t]["need"])
        json.dump({"meta": {"arm": "m_own"}, "tasks": {t: {"exception": None, "terminated": "completed_called"}}}, open(os.path.join(d, "stats.json"), "w"))
        json.dump({"individual": {t: {"success": True}}}, open(os.path.join(d, "evaluation.json"), "w"))
        with open(os.path.join(d, "events.jsonl"), "w") as f:
            for n in need[:2]:
                f.write(json.dumps({"task": t, "type": "call", "route": "run", "inner": n}) + "\n")
        obs = MS.observed_use("m_own", [d])
        self.assertEqual(obs, {t: set(need[:2])})
        rep = MS.sweep(self.man, self.stores, self.tasks, self.cat, arms=["m_own"], observed={"m_own": obs})
        vals = [r["observed_coverage"] for r in rep["m_own"] if r["observed_coverage"] is not None]
        self.assertTrue(vals)
        self.assertEqual(vals, sorted(vals))
        self.assertIn("observed-use coverage", MS.format_sweep(rep))
        self.assertTrue(all(r["observed_coverage"] is None for r in MS.sweep(self.man, self.stores, self.tasks, self.cat, arms=["m_own"])["m_own"]))


if __name__ == "__main__":
    unittest.main()
