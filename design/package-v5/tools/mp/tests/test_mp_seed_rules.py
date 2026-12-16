"""Component 3 acceptance tests (AUTH-082 plan): rule outputs match the offline simulator inputs/mp/ref/sim_b.py on a fixed fixture.
Two levels: (1) function level: own_naive, own_gate, own_task and oracle give the simulator's lists for the same stores;
(2) aggregate level: a driver that mirrors sim_b.run_users (same calendar, same random streams) reproduces the simulator's counters for
own_naive, own_gate{35,50,70}{,c2}, own_task, oracle, P2 (plc_pool), the count-matched P2@ and P4 (rand_same_apps), m = 1, 3, 5.
Also: the donor-store assertion, and plan_seeds determinism. Run: python3 -I design/package-v5/tools/mp/tests/test_mp_seed_rules.py"""
import os
import random
import shutil
import sys
import unittest
from collections import Counter, defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fixture_aw as FX  # noqa: E402
import mp_assign as A  # noqa: E402
import mp_data as D  # noqa: E402
import mp_seed_rules as R  # noqa: E402

h = D.to_harness
dot = D.api_key


class SeedRulesVsSimulator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root, _ = FX.make_root()
        cls.tasks = D.load_tasks(cls.root)
        cls.sim = FX.load_sim_b(cls.root)
        cls.T = cls.sim["T"]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root)

    def entries(self, store_tasks):
        return [{"k": i, "task": t, "scenario": self.tasks[t]["scen"], "included": True, "tools": sorted(self.tasks[t]["need"], key=dot)} for i, t in enumerate(store_tasks)]

    def test_fixture_needs_agree(self):
        for t, v in self.tasks.items():
            self.assertEqual(v["need"], frozenset(h(a) for a in self.T[t]["need"]))

    def test_function_level(self):
        rng = random.Random(11)
        tids = sorted(self.tasks)
        df = Counter(w for t in tids for w in set(R.words(self.tasks[t]["instr"])))
        mine_cos = R.TfIdf(df, len(tids), {t: R.words(self.tasks[t]["instr"]) for t in tids})
        ref_cos = self.sim["mk_cos"](df, len(tids))
        n_checked = 0
        for _ in range(300):
            store = rng.sample(tids, rng.randint(1, 7))
            tgt = rng.choice([t for t in tids if t not in store])
            ent = self.entries(store)
            for m in (1, 3, 5):
                conv = lambda xs: [h(a) for a in xs]
                self.assertEqual(R.own_naive(ent, m), conv(self.sim["own_naive"](store, m)))
                for th in (0.35, 0.5, 0.7):
                    for mc in (1, 2):
                        self.assertEqual(R.own_gate(ent, m, th, mc), conv(self.sim["own_gate"](store, m, th, mc)))
                self.assertEqual(R.own_task(ent, tgt, m, mine_cos), conv(self.sim["own_task"](store, tgt, m, ref_cos)))
                self.assertEqual(R.oracle(self.tasks[tgt]["need"], m), conv(sorted(self.T[tgt]["need"])[:m]))
                n_checked += 1
        self.assertEqual(n_checked, 900)

    def mirror_run_users(self, draw_users, n, prng):
        """sim_b.run_users with the rules replaced by mp_seed_rules; same loops, same random-stream use, same counters."""
        sim = self.sim
        catalogue = [h(a) for a in sim["ALLAPIS"]]           # sim_b's P4 pool order (sorted dotted names)
        ACC = defaultdict(Counter)
        for users in draw_users:
            U = len(users)
            acc = defaultdict(Counter)
            df, Nd = Counter(), 0
            for k in range(1, n):
                for u in users:
                    for w in set(sim["DOCS"][u[k - 1]]):
                        df[w] += 1
                    Nd += 1
                cos = R.TfIdf(df, Nd, sim["DOCS"])
                pool = [(f"u{ui}", e) for ui, u in enumerate(users) for e in self.entries(u[:k])]
                for ui, u in enumerate(users):
                    tgt = u[k]
                    store = self.entries(u[:k])
                    need = self.tasks[tgt]["need"]
                    s = self.tasks[tgt]["scen"]
                    prng.randrange(U - 1)                    # sim_b draws its one-donor placebo (P1) here; consumed to keep the stream aligned
                    P2 = R.plc_pool(pool, f"u{ui}", s, k, 5)
                    for m in sim["MS"]:
                        offers = {"own_naive": R.own_naive(store, m)}
                        for th in sim["THETAS"]:
                            offers[f"own_gate{int(th * 100)}"] = R.own_gate(store, m, th, 1)
                            offers[f"own_gate{int(th * 100)}c2"] = R.own_gate(store, m, th, 2)
                        offers["own_task"] = R.own_task(store, tgt, m, cos)
                        offers["oracle"] = R.oracle(need, m)
                        offers["P4"] = R.rand_same_apps(store, catalogue, m, prng)
                        offers["P2"] = P2[:m]
                        self.assertEqual(R.plc_pool(pool, f"u{ui}", s, k, m), P2[:m])
                        for rn in [x for x in offers if x.startswith("own_")]:
                            c_ = len(offers[rn])
                            offers[f"P2@{rn}"] = R.plc_pool(pool, f"u{ui}", s, k, m, count=c_)
                        for name, o in offers.items():
                            hit = len(set(o) & need)
                            a = acc[(name, m)]
                            a["sess"] += 1; a["offered"] += len(o); a["hits"] += hit; a["need"] += len(need); a["seeded"] += bool(o)  # noqa: E702
                            a["any"] += hit > 0; a["full"] += need <= set(o); a["cov"] += hit / len(need)  # noqa: E702
            for key, a in acc.items():
                ACC[key].update(a)
        return ACC

    def compare(self, users_fn, n, seed):
        sim = self.sim
        rng = random.Random(seed)
        draws = [users_fn(rng) for _ in range(3)]
        draws = [d for d in draws if d]
        ref, _, _ = sim["run_users"](draws, n, random.Random(seed + 1))
        got = self.mirror_run_users(draws, n, random.Random(seed + 1))
        keys = [k for k in ref if not k[0].startswith("P1") and not k[0].startswith("P3") and "fixidf" not in k[0]]
        self.assertGreater(len(keys), 40)
        for key in keys:
            for f in ("sess", "offered", "hits", "need", "seeded", "any", "full"):
                self.assertEqual(got[key][f], ref[key][f], f"{key} {f}")
            self.assertAlmostEqual(got[key]["cov"], ref[key]["cov"], places=9, msg=str(key))
        return len(keys)

    def test_aggregate_b2_with_reuse(self):
        for seed in (1, 2, 3):
            self.compare(lambda rng: [self.sim["scheme_B2"](rng, 6, beta=4.0) for _ in range(6)], 6, seed)

    def test_aggregate_b2_disjoint(self):
        for seed in (4, 5):
            self.compare(lambda rng: self.sim["pop_B2_disjoint"](rng, 4, 5, 8.0), 5, seed)

    def test_aggregate_null(self):
        self.compare(lambda rng: [self.sim["scheme_null"](rng, 6) for _ in range(5)], 6, 9)

    def plan_counters(self, users, n, arms, home=None):
        """plan_seeds over a population given as task lists (stores = gold needs, all included), aggregated like sim_b."""
        man = {"manifest_sha256": "m" * 64, "n": n, "users": [{"user": f"u{i}", **({"home_family": sorted(home[i])} if home else {}),
                "sessions": [{"k": k, "task": t, "scenario": self.tasks[t]["scen"]} for k, t in enumerate(u)]} for i, u in enumerate(users)]}
        stores = {"gate": "any", "store_sha256": "s" * 64, "users": {f"u{i}": self.entries(u) for i, u in enumerate(users)}}
        plan = R.plan_seeds(man, stores, self.tasks, [], m=3, arms=arms)
        acc = defaultdict(Counter)
        for r in plan["sessions"]:
            need = self.tasks[r["task"]]["need"]
            for arm, o in r["offers"].items():
                hit = len(set(o) & need); a = acc[arm]  # noqa: E702
                a["sess"] += 1; a["offered"] += len(o); a["hits"] += hit; a["seeded"] += bool(o); a["full"] += need <= set(o); a["cov"] += hit / len(need)  # noqa: E702
        return acc

    def check_plan(self, users_list, n, arms, names, home=None):
        ref, _, _ = self.sim["run_users"](users_list, n, random.Random(0))
        tot = defaultdict(Counter)
        for i, users in enumerate(users_list):
            for k_, v in self.plan_counters(users, n, arms, home[i] if home else None).items():
                tot[k_].update(v)
        for arm, simname in names.items():
            for f in ("sess", "offered", "hits", "seeded", "full"):
                self.assertEqual(tot[arm][f], ref[(simname, 3)][f], f"{arm}/{simname} {f}")
            self.assertAlmostEqual(tot[arm]["cov"], ref[(simname, 3)]["cov"], places=9)

    def test_plan_seeds_equals_simulator(self):
        """Audit S3: plan_seeds itself (not a mirror) reproduces sim_b's counters, matched placebos included."""
        arms = {**R.ARMS, "m_gate": R.OPTIONAL_ARMS["m_gate"], "m_task": R.OPTIONAL_ARMS["m_task"], "m_plc_gate": R.OPTIONAL_ARMS["m_plc_gate"],
                "m_plc_task": R.OPTIONAL_ARMS["m_plc_task"], "m_plc_own": R.OPTIONAL_ARMS["m_plc_own"]}
        arms["m_rand"] = ("oracle", {})                     # the random arm draws from its own stream; replaced (rand is checked in the mirror test)
        names = {"m_own": "own_naive", "m_gate": "own_gate35", "m_task": "own_task", "m_plc": "P2", "m_orac": "oracle",
                 "m_plc_gate": "P2@own_gate35", "m_plc_task": "P2@own_task", "m_plc_own": "P2@own_naive"}
        for seed in (21, 22, 23):
            rng = random.Random(seed)
            pops = [p for p in (self.sim["pop_B2_disjoint"](rng, 4, 5, 4.0) for _ in range(3)) if p]
            self.check_plan(pops, 5, arms, names)

    def test_plan_seeds_family_placebo_equals_simulator(self):
        """Audit S5: plc_family = sim_b's same-family pooled placebo P3 (scheme A)."""
        for seed in (31, 32):
            rng = random.Random(seed)
            pops = [[self.sim["scheme_A"](rng, 5, eps=0.25) for _ in range(6)] for _ in range(2)]
            home = [[u.group for u in p] for p in pops]
            self.check_plan(pops, 5, {"m_plc_fam": R.OPTIONAL_ARMS["m_plc_fam"]}, {"m_plc_fam": "P3"}, home)

    def test_matched_placebo_needs_an_own_arm(self):
        with self.assertRaises(ValueError):
            self.plan_counters([["s00a_1", "s01b_1"]], 2, {"m_plc_gate": R.OPTIONAL_ARMS["m_plc_gate"]})

    def test_mutations_are_detected(self):
        """The mutation check of the build log, kept: each deliberate rule error makes the simulator comparison fail."""
        orig = (R.own_naive, R.own_gate, R.donors)
        muts = [("own_naive", lambda s, m: sorted({a for e in s for a in e["tools"]}, key=dot)[:m]),
                ("own_gate", lambda s, m, th, mc=1: orig[0](s, m)),
                ("donors", lambda pool, user, scen, k, users=None: [e for u, e in pool if u != user])]
        try:
            for name, f in muts:
                setattr(R, name, f)
                with self.assertRaises(AssertionError, msg=name):
                    self.compare(lambda rng: [self.sim["scheme_B2"](rng, 6, beta=4.0) for _ in range(6)], 6, 1)
                R.own_naive, R.own_gate, R.donors = orig
        finally:
            R.own_naive, R.own_gate, R.donors = orig

    def test_donor_assertion(self):
        pool = [("u1", {"k": 0, "task": "x_1", "scenario": "x", "tools": ["alpha__f1"]}), ("u1", {"k": 0, "task": "y_1", "scenario": "y", "tools": ["alpha__f2"]}),
                ("u0", {"k": 0, "task": "z_1", "scenario": "z", "tools": ["alpha__f3"]})]
        ds = R.donors(pool, "u0", "x", 1)
        self.assertEqual([e["scenario"] for e in ds], ["y"])            # own user and target scenario removed
        with self.assertRaises(AssertionError):
            R.donors(pool, "u0", "x", 0)                              # a donor at k >= target k is look-ahead

    def test_plan_seeds_is_deterministic_and_disjoint(self):
        import mp_store as S
        man = A.generate(self.tasks, "B2", {"beta": 4.0}, 4, 5, 77)
        man["manifest_sha256"] = D.sha256_bytes(D.canonical(man))
        stores = {"gate": "any", "store_sha256": "s" * 64, "users": {u["user"]: self.entries([s["task"] for s in u["sessions"]]) for u in man["users"]}}
        for u in man["users"]:
            for e, s in zip(stores["users"][u["user"]], u["sessions"]):
                e["k"] = s["k"]
        cat = sorted({a for v in self.tasks.values() for a in v["need"]} | {"alpha__f8", "delta__f8"}, key=dot)
        p1 = R.plan_seeds(man, stores, self.tasks, cat, m=3, seed=5)
        p2 = R.plan_seeds(man, stores, self.tasks, cat, m=3, seed=5)
        self.assertEqual(p1["seeds_sha256"], p2["seeds_sha256"])
        self.assertEqual(len(p1["sessions"]), 4 * 4)
        for r in p1["sessions"]:
            self.assertEqual(set(r["offers"]), set(R.ARMS))
            self.assertTrue(all(len(o) <= 3 for o in r["offers"].values()))
        p3 = R.plan_seeds(man, stores, self.tasks, cat, m=3, seed=6)
        self.assertNotEqual(p1["seeds_sha256"], p3["seeds_sha256"])     # only the random arm depends on the seed
        diff = {a for r1, r3 in zip(p1["sessions"], p3["sessions"]) for a in r1["offers"] if r1["offers"][a] != r3["offers"][a]}
        self.assertLessEqual(diff, {"m_rand"})
        sc = R.score(p1, self.tasks)
        self.assertEqual(sc["m_orac"]["h"], 1.0)
        self.assertNotIn("m_gate", R.ARMS)                              # INT-T-154: no gate threshold among the primary arms
        sw = R.gate_sweep(man, stores, self.tasks, cat, m=3)
        self.assertEqual(len(sw["cells"]), 1 + len(R.GATE_GRID) * len(R.MINC_GRID))
        self.assertEqual(sw["cells"]["m_own"], sc["m_own"])             # the reference arm equals the plan's m_own
        gated = R.plan_seeds(man, stores, self.tasks, cat, m=3, arms={"g": R.OPTIONAL_ARMS["m_gate"]})
        self.assertEqual(sw["cells"]["gate_t0.35_c1"], R.score(gated, self.tasks)["g"])
        for th in R.GATE_GRID:                                          # a stricter minc never seeds more sessions
            self.assertLessEqual(sw["cells"][f"gate_t{th:g}_c2"]["seeded"], sw["cells"][f"gate_t{th:g}_c1"]["seeded"])
        self.assertIsNotNone(S)


if __name__ == "__main__":
    unittest.main(verbosity=2)
