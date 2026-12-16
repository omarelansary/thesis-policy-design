"""Component 1 acceptance tests (AUTH-082 plan): same seed -> same manifest hash; U=20, n=7 feasible on the 147 train+dev tasks;
no scenario twice for a user; task-disjoint; draw order identical to the reference simulator's pop_B2_disjoint.
Run: python3 -I design/package-v5/tools/mp/tests/test_mp_assign.py   (single process)"""
import json
import os
import random
import shutil
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fixture_aw as FX  # noqa: E402
import mp_assign as A  # noqa: E402
import mp_data as D  # noqa: E402

REAL_ROOT = D.default_root()
HAVE_REAL = os.path.exists(os.path.join(REAL_ROOT, "data", "datasets", "train.txt"))


class FixtureAssign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root, cls.n_tasks = FX.make_root()
        cls.tasks = D.load_tasks(cls.root)
        cls.sim = FX.load_sim_b(cls.root)
        cls.tmp = tempfile.mkdtemp(prefix="mp-assign-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root)
        shutil.rmtree(cls.tmp)

    def test_loader_rejects_test_splits(self):
        for s in ("test_normal", "test_challenge"):
            with self.assertRaises(ValueError):
                D.load_tasks(self.root, splits=(s,))

    def test_same_seed_same_hash_and_bytes(self):
        hs, blobs = [], []
        for i in range(2):
            m = A.generate(self.tasks, "B2", {"beta": 4.0, "nseed": 2}, 4, 5, 123)
            p = os.path.join(self.tmp, f"m{i}.json")
            hs.append(D.write_hashed(p, m, "manifest_sha256"))
            with open(p, "rb") as f:
                blobs.append(f.read())
        self.assertEqual(hs[0], hs[1])
        self.assertEqual(blobs[0], blobs[1])
        m2 = A.generate(self.tasks, "B2", {"beta": 4.0, "nseed": 2}, 4, 5, 124)
        self.assertNotEqual(D.sha256_bytes(D.canonical(m2)), D.sha256_bytes(D.canonical(A.generate(self.tasks, "B2", {"beta": 4.0, "nseed": 2}, 4, 5, 123))))
        with open(os.path.join(self.tmp, "m0.json")) as f:
            loaded = json.load(f)
        self.assertTrue(D.check_hashed(loaded, "manifest_sha256"))
        loaded["users"][0]["sessions"][0]["task"] = "tampered"
        self.assertFalse(D.check_hashed(loaded, "manifest_sha256"))

    def test_rules_hold_for_every_scheme(self):
        for scheme, params in (("B2", {"beta": 0.0}), ("B2", {"beta": 8.0}), ("A", {"eps": 0.0}), ("A", {"eps": 0.25}), ("null", {})):
            for seed in range(20):
                m = A.generate(self.tasks, scheme, params, 4, 5, seed)
                self.assertEqual(A.validate(m, self.tasks)[-1], "task-disjoint population")

    def test_b2_draw_order_matches_reference(self):
        P = A.Pool(self.tasks)
        for seed in range(30):
            for beta in (0.0, 4.0, 8.0):
                ref = self.sim["pop_B2_disjoint"](random.Random(seed), 4, 5, beta)
                got = A._draw_B2(P, random.Random(seed), 4, 5, beta)
                if ref is None:
                    self.assertIsNone(got)
                else:
                    self.assertEqual(ref, [[s["task"] for s in u] for u in got[0]])

    def test_infeasible_is_reported(self):
        with self.assertRaises(A.Infeasible):
            A.generate(self.tasks, "null", {}, 10, 5, 1)        # 50 > 45 tasks

    def test_validate_catches_violations(self):
        m = A.generate(self.tasks, "null", {}, 4, 5, 3)
        bad = json.loads(json.dumps(m))
        bad["users"][1]["sessions"][0]["task"] = bad["users"][0]["sessions"][0]["task"]
        bad["users"][1]["sessions"][0]["scenario"] = bad["users"][0]["sessions"][0]["scenario"]
        with self.assertRaises(AssertionError):
            A.validate(bad, self.tasks)

    def test_beta_raises_recurrence(self):
        rho = {}
        for beta in (0.0, 8.0):
            v = [A.recurrence(A.generate(self.tasks, "B2", {"beta": beta}, 4, 5, s), self.tasks)["rho"] for s in range(40)]
            rho[beta] = sum(v) / len(v)
        self.assertGreater(rho[8.0], rho[0.0])


@unittest.skipUnless(HAVE_REAL, "train+dev data root not present")
class RealPoolFeasibility(unittest.TestCase):
    """U=20, n=7 from the 147 train+dev tasks (m3 section 2). Prints counts only, never task ids."""

    @classmethod
    def setUpClass(cls):
        cls.tasks = D.load_tasks(REAL_ROOT)

    def test_pool_is_147(self):
        self.assertEqual(len(self.tasks), 147)
        self.assertEqual(len({t["scen"] for t in self.tasks.values()}), 49)

    def test_u20_n7_feasible(self):
        report = []
        for scheme, params in (("B2", {"beta": 0.0}), ("B2", {"beta": 4.0}), ("B2", {"beta": 8.0}), ("A", {"eps": 0.25}), ("null", {})):
            att, rho = [], []
            for seed in range(10):
                m = A.generate(self.tasks, scheme, params, 20, 7, seed)
                A.validate(m, self.tasks)
                att.append(m["attempts"])
                rho.append(A.recurrence(m, self.tasks)["rho"])
            report.append(f"{scheme} {params}: 10/10 seeds feasible, attempts max {max(att)}, mean realised rho {sum(rho) / len(rho):.3f}")
        print("\n  " + "\n  ".join(report))


if __name__ == "__main__":
    unittest.main(verbosity=2)
