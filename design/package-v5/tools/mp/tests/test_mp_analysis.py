"""Component 8 acceptance tests (AUTH-082 plan): the analysis wrapper on synthetic run directories. No real run data.
Run: python3 -B -I design/package-v5/tools/mp/tests/test_mp_analysis.py"""
import json
import math
import os
import shutil
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import mp_analysis as A  # noqa: E402
import mp_data as D  # noqa: E402


def manifest(U=6, n=3):
    users = []
    for u in range(U):
        users.append({"user": f"u{u:02d}", "sessions": [{"k": k, "task": f"t{u:02d}{k}_1", "scenario": f"sc{(u + k) % 5}"} for k in range(n)]})
    m = {"kind": "x", "U": U, "n": n, "users": users}
    m["manifest_sha256"] = D.sha256_bytes(D.canonical({k: v for k, v in m.items() if k != "manifest_sha256"}))
    return m


def write_run(root, name, arm, man, bill_of, success_of=lambda t: True, mock=False, skip=(), exc=None, with_eval=True, started=None):
    """One run directory: each task makes one request whose bill is bill_of(task) fresh tokens (all prompt, no cache, no completion)."""
    d = os.path.join(root, name)
    os.makedirs(os.path.join(d, "trace"))
    tasks, ev, calls = {}, {}, []
    for u in man["users"]:
        for s in u["sessions"]:
            t = s["task"]
            if t in skip:
                continue
            tasks[t] = {"exception": (exc or {}).get(t), "spend": bill_of(t) * 1e-6, "n_seeds": 3, "seeds_called": ["a__b"] if arm != "a1" else [], "seeds_needed": 1}
            if with_eval:
                ev[t] = {"success": success_of(t)}
            calls.append({"task": t, "status": "ok", "prompt": int(bill_of(t)), "cached": 0, "completion": 0})
    with open(os.path.join(d, "stats.json"), "w") as f:
        json.dump({"meta": {"arm": arm, "mock": mock}, "tasks": tasks}, f)
    with open(os.path.join(d, "evaluation.json"), "w") as f:
        json.dump({"individual": ev}, f)
    if started:
        with open(os.path.join(d, "run-meta.json"), "w") as f:
            json.dump({"started": started}, f)
    with open(os.path.join(d, "trace", "calls.jsonl"), "w") as f:
        for c in calls:
            f.write(json.dumps(c) + "\n")
    return d


class Analysis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="mp-an-")
        self.man = manifest()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def two(self, f=0.9, **kw):
        base = lambda t: 1000 + 10 * (hash(t) % 7)
        a = write_run(self.tmp, "a", "a1", self.man, lambda t: 1000 + (sum(map(ord, t)) % 7) * 10)
        m = write_run(self.tmp, "m", "m_own", self.man, lambda t: f * (1000 + (sum(map(ord, t)) % 7) * 10), **kw)
        return a, m

    def test_the_ratio_and_the_interval_recover_a_known_effect(self):
        a, m = self.two(0.9)
        rep = A.analyse(self.man, {"a1": [a], "m_own": [m]}, B=400)
        c = rep["contrasts"][0]
        self.assertEqual(c["contrast"], "m_own/a1")
        self.assertAlmostEqual(c["point"]["ratio_of_totals"], 0.9, places=6)
        self.assertAlmostEqual(c["point"]["geomean_ratio"], 0.9, places=6)
        iv = c["interval_users"]["ratio_of_totals"]
        self.assertAlmostEqual(iv["lo"], 0.9, places=4)
        self.assertAlmostEqual(iv["hi"], 0.9, places=4)
        self.assertEqual(c["reading_users"]["ratio_of_totals"], "interval below 1")
        self.assertEqual(c["success_descriptive"]["difference"], 0.0)

    def test_only_measured_sessions_enter(self):
        a, m = self.two()
        rep = A.analyse(self.man, {"a1": [a], "m_own": [m]}, B=50)
        self.assertEqual(rep["contrasts"][0]["pairs"], 6 * 2)        # k >= 1 only

    def test_a_task_missing_in_one_arm_leaves_the_pair_out_and_is_counted(self):
        a = write_run(self.tmp, "a", "a1", self.man, lambda t: 1000)
        m = write_run(self.tmp, "m", "m_own", self.man, lambda t: 900, skip=("t001_1",), exc={"t012_1": "RuntimeError"})
        c = A.analyse(self.man, {"a1": [a], "m_own": [m]}, B=50)["contrasts"][0]
        self.assertEqual((c["pairs"], c["missing_in_arm"], c["missing_in_base"]), (10, 2, 0))

    def test_success_difference_is_arm_minus_base(self):
        a = write_run(self.tmp, "a", "a1", self.man, lambda t: 1000, success_of=lambda t: t.endswith("1_1"))
        m = write_run(self.tmp, "m", "m_own", self.man, lambda t: 1000, success_of=lambda t: True)
        c = A.analyse(self.man, {"a1": [a], "m_own": [m]}, B=50)["contrasts"][0]
        self.assertAlmostEqual(c["point"]["success_diff"], 0.5, places=9)       # base succeeds on the k=1 sessions only; the arm on all 12

    def test_refusals(self):
        a, m = self.two()
        with self.assertRaisesRegex(A.AnalysisError, "meta.arm is 'a1', not 'm_own'"):
            A.analyse(self.man, {"a1": [a], "m_own": [a]})
        mk = write_run(self.tmp, "mk", "m_own", self.man, lambda t: 900, mock=True)
        with self.assertRaisesRegex(A.AnalysisError, "mock"):
            A.analyse(self.man, {"a1": [a], "m_own": [mk]})
        rep = A.analyse(self.man, {"a1": [a], "m_own": [m, m]}, B=50)                          # the same directory twice counts once
        self.assertEqual(rep["arms_detail"]["m_own"]["valid_records_not_used"], {})
        bad = dict(self.man, U=99)
        with self.assertRaisesRegex(A.AnalysisError, "hash"):
            A.analyse(bad, {"a1": [a], "m_own": [m]})

    def test_the_bootstrap_is_reproducible_and_the_default_contrasts(self):
        a, m = self.two(0.9)
        p = write_run(self.tmp, "p", "m_plc", self.man, lambda t: 950)
        r1 = A.analyse(self.man, {"a1": [a], "m_own": [m], "m_plc": [p]}, B=200, seed=3)
        r2 = A.analyse(self.man, {"a1": [a], "m_own": [m], "m_plc": [p]}, B=200, seed=3)
        self.assertEqual(json.dumps(r1, sort_keys=True), json.dumps(r2, sort_keys=True))
        self.assertEqual([c["contrast"] for c in r1["contrasts"]], ["m_own/a1", "m_plc/a1", "m_own/m_plc"])

    def test_an_interval_that_contains_one_is_read_as_such(self):
        rng_bill = {}
        for i, u in enumerate(self.man["users"]):
            for s in u["sessions"]:
                rng_bill[s["task"]] = (1.6 if (i % 2) else 0.5) * 1000
        a = write_run(self.tmp, "a", "a1", self.man, lambda t: 1000)
        m = write_run(self.tmp, "m", "m_own", self.man, lambda t: rng_bill[t])
        c = A.analyse(self.man, {"a1": [a], "m_own": [m]}, B=400)["contrasts"][0]
        self.assertEqual(c["reading_users"]["ratio_of_totals"], "interval contains 1")

    def test_the_design_figure_reproduces_the_m3b_table(self):
        t = A.mde_table(20, 6)                                     # m3b section 3, U=20 n=7 (S=6 measured)
        self.assertEqual([round(100 * t[k], 1) for k in "LMH"], [13.8, 21.5, 29.0])
        t = A.mde_table(30, 6)
        self.assertEqual(round(100 * t["L"], 1), 11.4)
        self.assertIsNone(A.mde_design(0, 6, 0.15))

    def test_the_report_has_no_verdict_words(self):
        a, m = self.two(0.9)
        text = A.format_report(A.analyse(self.man, {"a1": [a], "m_own": [m]}, B=100))
        for w in ("PASS", "FAIL", "SUPPORTED", "REJECT", "HELPS", "NOT HELP", "equivalent", "non-inferior"):
            self.assertNotIn(w.lower(), text.lower())
        self.assertIn("smallest resolvable", text)

    def test_the_bill_follows_the_billing_equation(self):
        calls = [{"status": "ok", "prompt": 1000, "cached": 900, "completion": 10}, {"status": "error", "prompt": 0, "cached": 0, "completion": 0}]
        self.assertAlmostEqual(A.bill_ft(calls), 100 + 0.08 * 900 + 4 * 10)                       # raw, as measured

    def test_r1_cold_start_prices_request_one_uncached_in_every_arm(self):
        calls = [{"status": "ok", "prompt": 1000, "cached": 900, "completion": 10}, {"status": "ok", "prompt": 1100, "cached": 1000, "completion": 5}]
        raw = (100 + 72 + 40) + (100 + 80 + 20)
        cold = (1000 + 0 + 40) + (100 + 80 + 20)                                                   # request 1: cached counted as 0
        self.assertAlmostEqual(A.bill_ft(calls, cold_first=False), raw)
        self.assertAlmostEqual(A.bill_ft(calls, cold_first=True), cold)
        # a failed first attempt does not use up the cold start: the first SUCCESSFUL request is the one priced uncached
        self.assertAlmostEqual(A.bill_ft([{"status": "error", "prompt": 0, "cached": 0, "completion": 0}] + calls, cold_first=True), cold)
        # a warm arm and a cold arm with the same tokens but different request-1 caching have the same primary bill
        warm = [dict(calls[0], cached=900), calls[1]]
        coldr = [dict(calls[0], cached=0), calls[1]]
        self.assertAlmostEqual(A.bill_ft(warm, cold_first=True), A.bill_ft(coldr, cold_first=True))
        self.assertNotAlmostEqual(A.bill_ft(warm), A.bill_ft(coldr))

    def test_r2_the_sweep_is_reported_and_the_primary_is_r008_cold(self):
        a, m = self.two(0.9)
        rep = A.analyse(self.man, {"a1": [a], "m_own": [m]}, B=100)
        c = rep["contrasts"][0]
        self.assertEqual(c["primary_bill"], "cold@0.08")
        self.assertEqual(sorted(c["bill_variants"]), sorted(f"{k}@{r:g}" for k in ("cold", "raw") for r in (0.02, 0.08, 0.23)))
        self.assertAlmostEqual(c["bill_variants"]["cold@0.08"]["ratio_of_totals"], c["point"]["ratio_of_totals"])
        self.assertIn("raw@0.23", A.format_report(rep))
        self.assertEqual(rep["bill"]["sweep_r"], [0.02, 0.08, 0.23])

    def test_the_primary_ignores_a_warm_first_request_but_the_raw_secondary_shows_it(self):
        # same tokens in both arms; the arm's request 1 was served warm (cached 900), the base's cold: the primary ratio is 1, the raw ratio is below 1
        calls = lambda cached1: [{"status": "ok", "prompt": 1000, "cached": cached1, "completion": 10}, {"status": "ok", "prompt": 1100, "cached": 1000, "completion": 5}]
        recs = {}
        for name, cached1 in (("a1", 0), ("m_own", 900)):
            d = write_run(self.tmp, name, name, self.man, lambda t: 1000)
            with open(os.path.join(d, "trace", "calls.jsonl"), "w") as f:
                for u in self.man["users"]:
                    for s in u["sessions"]:
                        for c in calls(cached1):
                            f.write(json.dumps(dict(c, task=s["task"])) + "\n")
            recs[name] = d
        c = A.analyse(self.man, {"a1": [recs["a1"]], "m_own": [recs["m_own"]]}, B=100)["contrasts"][0]
        self.assertAlmostEqual(c["point"]["ratio_of_totals"], 1.0, places=9)
        self.assertLess(c["bill_variants"]["raw@0.08"]["ratio_of_totals"], 1.0)
        self.assertGreater(c["arm_descriptives"]["arm"]["request1_cached_share"], c["arm_descriptives"]["base"]["request1_cached_share"])

    def test_a_pipeline_test_can_read_mock_runs_and_says_so(self):
        a = write_run(self.tmp, "a", "a1", self.man, lambda t: 1000, mock=True)
        m = write_run(self.tmp, "m", "m_own", self.man, lambda t: 900, mock=True)
        rep = A.analyse(self.man, {"a1": [a], "m_own": [m]}, B=50, allow_mock=True)
        self.assertTrue(rep["pipeline_test_only"])
        self.assertTrue(A.format_report(rep).startswith("PIPELINE TEST ONLY"))
        with self.assertRaisesRegex(A.AnalysisError, "mock"):
            A.analyse(self.man, {"a1": [a], "m_own": [m]})


class RerunRules(unittest.TestCase):
    """INT-T-157: reruns happen in their own run directories; the analysis merges them and says which record counts (the first complete one)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="mp-an2-")
        self.man = manifest()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_the_first_complete_record_counts_and_the_others_are_listed(self):
        a = write_run(self.tmp, "a", "a1", self.man, lambda t: 1000)
        first = write_run(self.tmp, "m1", "m_own", self.man, lambda t: 900, started="2026-12-20T10:00:00Z")
        later = write_run(self.tmp, "m2", "m_own", self.man, lambda t: 500, started="2026-12-20T11:00:00Z")      # a rerun of the same tasks: not used
        rep = A.analyse(self.man, {"a1": [a], "m_own": [later, first]}, B=50)                                   # the order of the arguments does not matter
        self.assertAlmostEqual(rep["contrasts"][0]["point"]["ratio_of_totals"], 0.9, places=9)
        nu = rep["arms_detail"]["m_own"]["valid_records_not_used"]
        self.assertEqual(len(nu), 6 * 3)                                                                         # every task of the manifest (6 users x 3 sessions) has an unused second record
        self.assertTrue(all(v == ["m2"] for v in nu.values()))

    def test_a_record_with_an_evaluation_beats_an_earlier_one_without(self):
        a = write_run(self.tmp, "a", "a1", self.man, lambda t: 1000)
        killed = write_run(self.tmp, "m1", "m_own", self.man, lambda t: 500, with_eval=False, started="2026-12-20T10:00:00Z")    # the run died before its evaluation
        redo = write_run(self.tmp, "m2", "m_own", self.man, lambda t: 900, started="2026-12-20T11:00:00Z")
        rep = A.analyse(self.man, {"a1": [a], "m_own": [killed, redo]}, B=50)
        self.assertAlmostEqual(rep["contrasts"][0]["point"]["ratio_of_totals"], 0.9, places=9)
        self.assertIsNotNone(rep["contrasts"][0]["point"]["success_diff"])                                       # the scored record was used

    def test_seeds_that_could_not_be_placed_are_listed_as_missing(self):
        a = write_run(self.tmp, "a", "a1", self.man, lambda t: 1000)
        bad = "t011_1"
        m = write_run(self.tmp, "m", "m_own", self.man, lambda t: 900, skip=(bad,))
        st = json.load(open(os.path.join(m, "stats.json")))
        st["tasks"][bad] = {"exception": "SeedUnplaceable", "seeds_dropped": ["x__y"]}
        json.dump(st, open(os.path.join(m, "stats.json"), "w"))
        rep = A.analyse(self.man, {"a1": [a], "m_own": [m]}, B=50)
        self.assertEqual(rep["arms_detail"]["m_own"]["tasks_with_unplaceable_seeds"], {bad: ["x__y"]})
        self.assertEqual(rep["contrasts"][0]["missing_in_arm"], 1)
        self.assertIn("could not be placed", A.format_report(rep))

    def test_discovery_fields_are_reported_per_session(self):
        a = write_run(self.tmp, "a", "a1", self.man, lambda t: 1000)
        m = write_run(self.tmp, "m", "m_own", self.man, lambda t: 900)
        st = json.load(open(os.path.join(m, "stats.json")))
        for t in st["tasks"]:
            st["tasks"][t].update(used_beyond_seeds=["a__x", "a__y"], found_beyond_seeds=["a__x", "a__y", "a__z"], distinct_noncore_used=3)
        json.dump(st, open(os.path.join(m, "stats.json"), "w"))
        c = A.analyse(self.man, {"a1": [a], "m_own": [m]}, B=50)["contrasts"][0]
        self.assertEqual(c["arm_descriptives"]["arm"]["used_beyond_seeds_per_session"], 2.0)
        self.assertEqual(c["arm_descriptives"]["arm"]["found_beyond_seeds_per_session"], 3.0)


if __name__ == "__main__":
    unittest.main()
