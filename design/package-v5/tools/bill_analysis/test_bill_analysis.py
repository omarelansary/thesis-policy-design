"""Unit tests with hand-computed answers. Run:  python3 -I design/package-v5/tools/bill_analysis/test_bill_analysis.py
(The directory name has a hyphen, so the modules are imported by path, not as a package.)"""
import math
import os
import random
import sys
import unittest
import warnings

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import accounting as A  # noqa: E402
import estimators as E  # noqa: E402

P = A.PriceTable("t", input=1.0, cache_read=0.1, output=4.0)


class Accounting(unittest.TestCase):
    def test_request_bill_by_hand(self):
        row = dict(prompt=1000, cached=800, completion=100)
        self.assertAlmostEqual(A.request_bill(row, P), (200 * 1.0 + 800 * 0.1 + 100 * 4.0) / 1e6)

    def test_cache_write_premium_in_bill_and_components(self):
        p = A.PriceTable("w", 1.0, 0.1, 4.0, cache_write=1.25)
        row = dict(prompt=1000, cached=800, cache_write=100, completion=0)
        want = (100 * 1.0 + 800 * 0.1 + 100 * 1.25) / 1e6
        self.assertAlmostEqual(A.request_bill(row, p), want)
        c = A.components([row], p)
        self.assertAlmostEqual(c["cache_write"], 100 * 1.25 / 1e6)
        self.assertAlmostEqual(c["total"], want)

    def test_failed_status_costs_nothing_unknown_status_raises(self):
        self.assertEqual(A.request_bill(dict(prompt=10, cached=0, completion=1, status="error"), P), 0.0)
        self.assertEqual(A.request_bill(dict(prompt=10, cached=0, completion=1, status="timeout"), P), 0.0)
        for bad in ("success", "Error", "OK", "stop"):
            with self.assertRaises(ValueError):
                A.request_bill(dict(prompt=10, cached=0, completion=1, status=bad), P)
        with self.assertRaises(ValueError):
            A.components([dict(task="a_1", prompt=10, cached=0, completion=1, status="success")], P)

    def test_inconsistent_or_invalid_usage_is_refused_by_both_functions(self):
        bad = [dict(prompt=10, cached=9, cache_write=5, completion=0), dict(prompt=10, cached=0, completion=-5),
               dict(prompt=10, cached=None, completion=0), dict(prompt=float("nan"), cached=0, completion=0), dict(prompt=10, cached=0)]
        for row in bad:
            with self.assertRaises(ValueError):
                A.request_bill(row, P)
            with self.assertRaises(ValueError):
                A.components([row], P)

    def test_ratio_one_prices_every_input_token_alike(self):
        row = dict(prompt=1000, cached=800, completion=0)
        self.assertAlmostEqual(A.request_bill(row, P.with_read_ratio(1.0)), 1000 * 1.0 / 1e6)

    def test_components_by_hand_and_reasoning_is_informational(self):
        rows = [dict(task="a_1", prompt=1000, cached=800, completion=100, reasoning_tokens=40),
                dict(task="a_1", prompt=1200, cached=1000, completion=50, status="ok", reasoning_tokens=10),
                dict(task="a_2", prompt=500, cached=0, completion=10, status="timeout")]
        c = A.components(rows, P)
        self.assertEqual((c["requests"], c["completed"], c["reasoning"]), (3, 2, 50))
        self.assertAlmostEqual(c["fresh"], (200 + 200) * 1.0 / 1e6)
        self.assertAlmostEqual(c["cache_read"], 1800 * 0.1 / 1e6)
        self.assertAlmostEqual(c["output"], 150 * 4.0 / 1e6)
        self.assertAlmostEqual(c["total"], sum(A.request_bill(r, P) for r in rows))

    def test_price_ratio(self):
        self.assertAlmostEqual(P.r, 0.1)
        with self.assertRaises(ValueError):
            A.PriceTable("z", 0.0, 0.1, 1.0).r

    def test_cold_first_request_skips_predictor_and_failed_rows(self):
        rows = [dict(task="a_1", prompt=100, cached=0, completion=1, predictor_call=True),
                dict(task="a_1", prompt=100, cached=0, completion=0, status="error"),
                dict(task="a_1", prompt=100, cached=90, completion=1),
                dict(task="a_1", prompt=110, cached=100, completion=1),
                dict(task="a_2", prompt=100, cached=80, completion=1)]
        cold = A.cold_first_request(rows)
        self.assertEqual([r["cached"] for r in cold], [0, 0, 0, 100, 0])
        self.assertEqual(rows[2]["cached"], 90)  # input untouched
        self.assertGreater(sum(A.request_bill(r, P) for r in cold), sum(A.request_bill(r, P) for r in rows))

    def test_bill_by_task_refuses_rows_of_several_runs(self):
        rows = [dict(task="a_1", run=1, prompt=100, cached=0, completion=0), dict(task="a_1", run=2, prompt=100, cached=0, completion=0)]
        with self.assertRaises(ValueError):
            A.bill_by_task(rows, P)
        with self.assertRaises(ValueError):
            A.requests_by_task(rows)
        runs = A.split_runs(rows)
        self.assertEqual(sorted(runs), [1, 2])
        self.assertAlmostEqual(A.bill_by_task(runs[1], P)["a_1"], 100 / 1e6)

    def test_capped_tasks(self):
        rows = [dict(task="a_1", prompt=1, cached=0, completion=0)] * 50 + [dict(task="b_1", prompt=1, cached=0, completion=0)] * 5
        self.assertEqual(A.capped_tasks(rows, cap=48), {"a_1"})

    def test_sweep_accepts_generators_and_scales_only_the_read_price(self):
        rows = [dict(task="a_1", prompt=100, cached=50, completion=0), dict(task="a_2", prompt=100, cached=0, completion=0)]
        sweep = A.reprice_sweep({"x": (r for r in rows)}, P, ratios=(0.1, 1.0))
        self.assertAlmostEqual(sweep["x"][0.1], (50 * 1.0 + 50 * 0.1 + 100 * 1.0) / 1e6)
        self.assertAlmostEqual(sweep["x"][1.0], 200 / 1e6)
        pw = A.PriceTable("w", 1.0, 0.1, 4.0, cache_write=2.0).with_read_ratio(0.5)
        self.assertEqual((pw.cache_read, pw.cache_write), (0.5, 2.0))


class Estimators(unittest.TestCase):
    def test_cluster_of(self):
        self.assertEqual(E.cluster_of("50e1ac9_1"), "50e1ac9")

    def test_ratio_geomean_by_hand(self):
        treat = {"a_1": 1.0, "a_2": 2.0, "b_1": 3.0}
        comp = {"a_1": 2.0, "a_2": 2.0, "b_1": 6.0}
        self.assertAlmostEqual(E.ratio_of_totals(treat, comp), 6.0 / 10.0)
        self.assertAlmostEqual(E.geomean_ratio(treat, comp), (0.5 * 1.0 * 0.5) ** (1 / 3))

    def test_geomean_warns_about_zero_bill_tasks(self):
        with self.assertWarns(UserWarning):
            v = E.geomean_ratio({"a_1": 0.0, "b_1": 4.0}, {"a_1": 1.0, "b_1": 1.0})
        self.assertAlmostEqual(v, 4.0)

    def test_empty_and_zero_denominators_are_nan_not_errors(self):
        self.assertTrue(math.isnan(E.ratio_of_totals({"a_1": 1.0}, {"a_1": 0.0})))
        self.assertTrue(math.isnan(E.mean_difference({}, {})))
        self.assertTrue(math.isnan(E.geomean_ratio({}, {})))

    def test_tasks_present_in_only_one_arm_are_refused_or_warned(self):
        with self.assertRaises(ValueError):
            E.ratio_of_totals({"a_1": 1, "b_1": 100}, {"a_1": 2})
        with self.assertWarns(UserWarning):
            self.assertEqual(E.paired_tasks({"a_1": 1, "b_1": 1}, {"a_1": 1}, strict=False), ["a_1"])
        with self.assertRaises(ValueError):
            E.discordant_tasks({"a": 1}, {"b": 1})

    def test_winsorise_odd_even_median_zero_and_empty(self):
        comp3 = {"a_1": 2.0, "a_2": 2.0, "b_1": 2.0}
        self.assertEqual(E.winsorise({"a_1": 1.0, "a_2": 100.0}, comp3, k=5.0), {"a_1": 1.0, "a_2": 10.0})
        self.assertEqual(E.winsorise({"x": 100.0}, {"a": 1.0, "b": 3.0}, k=5.0), {"x": 10.0})  # even count: median 2
        self.assertEqual(E.winsorise({"x": 100.0}, comp3, k=3.0), {"x": 6.0})
        self.assertEqual(E.winsorise({"x": 100.0}, comp3, k=10.0), {"x": 20.0})
        with self.assertRaises(ValueError):
            E.winsorise({"x": 1.0}, {"a": 0.0, "b": 0.0, "c": 0.0})
        with self.assertRaises(ValueError):
            E.winsorise({"x": 1.0}, {})

    def test_drop_capped_pairs(self):
        self.assertEqual(E.drop_capped_pairs(["a_1", "a_2", "b_1"], {"a_1"}, {"b_1"}), ["a_2"])

    def test_ratio_of_means_uncapped_direction_and_edge_cases(self):
        treat = {"a_1": 1.0, "a_2": 9.0, "b_1": 1.0}          # a_2 is a runaway in the first arm
        comp = {"a_1": 2.0, "a_2": 2.0, "b_1": 2.0}
        self.assertAlmostEqual(E.ratio_of_means_uncapped(treat, comp, {"a_2"}, set()), 1.0 / 2.0)  # treatment / comparator
        self.assertAlmostEqual(E.ratio_of_totals(treat, comp, E.drop_capped_pairs(list(treat), {"a_2"}, set())), 2.0 / 4.0)
        self.assertTrue(math.isnan(E.ratio_of_means_uncapped(treat, comp, set(treat), set())))
        self.assertTrue(math.isnan(E.ratio_of_means_uncapped(treat, {"a_1": 0.0}, set(), set())))

    def test_quantile_by_hand(self):
        v = [10.0, 20.0, 30.0, 40.0, 50.0]
        self.assertAlmostEqual(E._quantile(v, 0.0), 10.0)
        self.assertAlmostEqual(E._quantile(v, 1.0), 50.0)
        self.assertAlmostEqual(E._quantile(v, 0.5), 30.0)
        self.assertAlmostEqual(E._quantile(v, 0.125), 15.0)   # position 0.5 between 10 and 20
        self.assertAlmostEqual(E._quantile(v, 0.9), 46.0)     # position 3.6 between 40 and 50

    def _constant(self, n=8):
        a = {f"s{i}_{j}": 0.6 for i in range(n) for j in range(3)}
        return a, {t: 0.5 for t in a}

    def test_constant_effect_gives_degenerate_interval_and_reports_diagnostics(self):
        a, b = self._constant()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = E.success_difference_ci(a, b, B=300, seed=1, min_B=100)
        self.assertEqual((r.n_clusters, r.n_tasks, r.dropped_draws, r.reliable), (8, 24, 0, False))
        for v in (r.point, r.low, r.high):
            self.assertAlmostEqual(v, 0.1)

    def test_few_clusters_warn_and_one_cluster_or_singleton_clusters_are_refused(self):
        a, b = self._constant(n=3)
        with self.assertWarns(UserWarning):
            E.success_difference_ci(a, b, B=200, min_B=100)
        with self.assertRaises(ValueError):
            E.success_difference_ci({"s0_1": 1.0, "s0_2": 0.0}, {"s0_1": 0.0, "s0_2": 0.0}, B=200, min_B=100)  # one cluster
        with self.assertRaises(ValueError):  # ids without a scenario part: every task its own cluster
            E.success_difference_ci({"t1": 1.0, "t2": 0.0, "t3": 1.0}, {"t1": 0.0, "t2": 0.0, "t3": 0.0}, B=200, min_B=100)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # explicit cluster= is accepted
            E.success_difference_ci({"t1": 1.0, "t2": 0.0, "t3": 1.0}, {"t1": 0.0, "t2": 0.0, "t3": 0.0}, B=200, min_B=100,
                                    cluster=lambda t: "x" if t == "t1" else "y")

    def test_small_B_and_non_finite_point_are_refused(self):
        a, b = self._constant()
        with self.assertRaises(ValueError):
            E.success_difference_ci(a, b, B=50)
        with self.assertRaises(ValueError):   # NaN point estimate: zero total in the comparator
            E.bill_ratio_ci({"a_1": 1.0, "b_1": 1.0}, {"a_1": 0.0, "b_1": 0.0}, B=200, min_B=100)

    def test_dropped_draws_are_counted_and_limited(self):
        # 3 clusters, two of them with a zero comparator bill: a resample made only of those two has comparator total 0 -> NaN
        # (probability (2/3)^3 = 0.30 per draw), far above the 1% limit, so the default refuses and max_dropped=0.5 reports it
        tasks = [f"s{i}_{j}" for i in range(3) for j in range(2)]
        comp = {t: (1.0 if t.startswith("s0") else 0.0) for t in tasks}
        treat = {t: 1.0 for t in tasks}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with self.assertRaises(ValueError):
                E.bill_ratio_ci(treat, comp, B=2000, min_B=100)
            r = E.bill_ratio_ci(treat, comp, B=2000, min_B=100, max_dropped=0.5)
        self.assertGreater(r.dropped_draws, 200)
        self.assertLess(r.dropped_draws, 1000)

    def test_interval_is_reproducible_brackets_the_point_and_depends_on_the_seed(self):
        rng = random.Random(7)
        treat = {f"s{i}_{j}": rng.uniform(0.5, 2.0) for i in range(20) for j in range(3)}
        comp = {t: rng.uniform(1.0, 3.0) for t in treat}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r1 = E.bill_ratio_ci(treat, comp, B=1000, seed=3)
            r2 = E.bill_ratio_ci(treat, comp, B=1000, seed=3)
            r3 = E.bill_ratio_ci(treat, comp, B=1000, seed=4)
        self.assertEqual(r1, r2)
        self.assertNotEqual((r1.low, r1.high), (r3.low, r3.high))
        self.assertLessEqual(r1.low, r1.point)
        self.assertGreaterEqual(r1.high, r1.point)

    def test_bill_ratio_interval_matches_a_hand_enumerated_case(self):
        # two clusters, constant ratio: every resample gives 0.5, so the interval collapses to the ratio
        treat = {f"s{i}_{j}": 1.0 + i for i in range(2) for j in range(2)}
        comp = {t: 2.0 * v for t, v in treat.items()}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = E.bill_ratio_ci(treat, comp, B=200, min_B=100)
        for v in (r.point, r.low, r.high):
            self.assertAlmostEqual(v, 0.5)

    def test_coverage_of_the_success_interval_on_synthetic_data(self):
        # 40 clusters, paired binary outcomes with true difference 0: coverage of 0 should be near 0.95 (loose bound, 60 replicates)
        rng = random.Random(11)
        hits = 0
        for _ in range(60):
            a, b = {}, {}
            for i in range(40):
                p = rng.random()                      # cluster difficulty shared by both arms
                for j in range(3):
                    a[f"s{i}_{j}"] = float(rng.random() < p)
                    b[f"s{i}_{j}"] = float(rng.random() < p)
            r = E.success_difference_ci(a, b, B=300, seed=5, min_B=100)
            hits += r.low <= 0.0 <= r.high
        self.assertGreaterEqual(hits / 60, 0.85)

    def test_adjusted_level_and_discordance(self):
        self.assertAlmostEqual(E.adjusted_level(0.05, 3), 1 - 0.05 / 3)
        self.assertAlmostEqual(E.adjusted_level(0.05, 1), 0.95)
        with self.assertRaises(ValueError):
            E.adjusted_level(0.05, 0)
        self.assertEqual(E.discordant_tasks({"a": 1, "b": 0, "c": 1}, {"a": 1, "b": 1, "c": 0}), ["b", "c"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
