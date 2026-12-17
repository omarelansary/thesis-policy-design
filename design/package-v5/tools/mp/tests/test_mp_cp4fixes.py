"""Tests of the checkpoint-4 audit fixes (INT-T-159): F1 matched contrasts by default with the realised seed counts, F2 the A1 drift controls (never the baseline, listed as
not run when not reached, printed beside the arm-vs-A1 contrasts), F3 tasks with a retry wait and the bill ratio without them. Synthetic run directories; no model.
Run: python3 -B -I test_mp_cp4fixes.py"""
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import mp_analysis as A  # noqa: E402
import mp_data as D  # noqa: E402


def manifest(U=6, n=3):
    users = [{"user": f"u{u:02d}", "sessions": [{"k": k, "task": f"t{u:02d}{k}_1", "scenario": f"sc{(u + k) % 5}"} for k in range(n)]} for u in range(U)]
    m = {"kind": "x", "U": U, "n": n, "users": users}
    m["manifest_sha256"] = D.sha256_bytes(D.canonical({k: v for k, v in m.items() if k != "manifest_sha256"}))
    return m


def base_bill(t):
    return 1000 + (sum(map(ord, t)) % 7) * 10


def write_run(root, name, arm, tasks, factor=1.0, n_seeds=0, waited=(), old_style_waits=(), n429=(), bill_boost=1.0, meta_arm=None):
    """Each task: one 429 error row for the tasks in n429, then one ok request of factor x base_bill (x bill_boost for the tasks in `waited`)."""
    d = os.path.join(root, name)
    os.makedirs(os.path.join(d, "trace"))
    st, ev, calls = {}, {}, []
    for t in tasks:
        st[t] = {"exception": None, "spend": 1e-6, "n_seeds": n_seeds, "seeds_called": [], "seeds_needed": 0}
        ev[t] = {"success": True}
        if t in n429 or t in old_style_waits:
            calls.append({"task": t, "status": "error", "http": 429, "prompt": 0, "cached": 0, "completion": 0})
        row = {"task": t, "status": "ok", "prompt": int(factor * base_bill(t) * (bill_boost if t in waited else 1.0)), "cached": 0, "completion": 0}
        if t not in old_style_waits:                        # logs of the new harness carry the field; `old_style_waits` mimic older logs without it
            row["waits_before"] = 1 if t in waited else 0
            row["waited_s"] = 70.0 if t in waited else 0.0
        calls.append(row)
    with open(os.path.join(d, "stats.json"), "w") as f:
        json.dump({"meta": {"arm": meta_arm or arm, "mock": False}, "tasks": st}, f)
    with open(os.path.join(d, "evaluation.json"), "w") as f:
        json.dump({"individual": ev}, f)
    with open(os.path.join(d, "trace", "calls.jsonl"), "w") as f:
        for c in calls:
            f.write(json.dumps(c) + "\n")
    return d


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="mp-cp4-")
        self.man = manifest()
        self.meas = [s["task"] for u in self.man["users"] for s in u["sessions"] if s["k"] >= 1]
        self.all = [s["task"] for u in self.man["users"] for s in u["sessions"]]

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class MatchedPairs(Base):
    def test_every_matched_pair_is_computed_by_default_and_only_when_both_arms_exist(self):
        dirs = {"a1": [write_run(self.tmp, "a1", "a1", self.all)]}
        for arm in ("m_own", "m_plc", "m_plc_own", "m_all", "m_plc_all", "m_gate", "m_task", "m_plc_task"):         # m_gate has no placebo run here
            dirs[arm] = [write_run(self.tmp, arm, arm, self.meas, 0.9)]
        rep = A.analyse(self.man, dirs, B=100)
        names = [c["contrast"] for c in rep["contrasts"]]
        for pair in ("m_own/m_plc", "m_own/m_plc_own", "m_all/m_plc_all", "m_task/m_plc_task"):
            self.assertIn(pair, names)
        self.assertNotIn("m_gate/m_plc_gate", names)                                                 # the placebo arm did not run: no pair
        self.assertTrue(all(f"{a}/a1" in names for a in dirs if a != "a1"))                         # every arm against A1 as before
        self.assertEqual(len(names), 8 + 4)

    def test_the_realised_seed_counts_of_both_arms_are_reported(self):
        a1 = write_run(self.tmp, "a1", "a1", self.all)
        x = write_run(self.tmp, "m_all", "m_all", self.meas, 0.9, n_seeds=6)
        y = write_run(self.tmp, "m_plc_all", "m_plc_all", self.meas, 0.95, n_seeds=4)
        rep = A.analyse(self.man, {"a1": [a1], "m_all": [x], "m_plc_all": [y]}, B=100)
        c = next(c for c in rep["contrasts"] if c["contrast"] == "m_all/m_plc_all")
        self.assertEqual(c["seed_counts"]["arm_mean"], 6.0)
        self.assertEqual(c["seed_counts"]["base_mean"], 4.0)
        self.assertEqual(c["seed_counts"]["sessions_arm_longer"], len(self.meas))
        self.assertEqual(c["seed_counts"]["sessions_arm_shorter"], 0)
        self.assertIn("realised seeds per session (arm / base): 6.00 / 4.00", A.format_report(rep))


class RetryWaits(Base):
    def test_tasks_with_a_wait_are_counted_and_the_ratio_is_also_given_without_them(self):
        waited = set(self.meas[:2])
        a1 = write_run(self.tmp, "a1", "a1", self.all)
        m = write_run(self.tmp, "m_own", "m_own", self.meas, 0.9, waited=waited, bill_boost=3.0)         # the waits cost 3x (a cold cache) in this arm only
        rep = A.analyse(self.man, {"a1": [a1], "m_own": [m]}, B=200)
        c = rep["contrasts"][0]
        self.assertGreater(c["point"]["ratio_of_totals"], 1.0)                                         # with them the arm looks worse than A1 ...
        ww = c["without_waited"]
        self.assertEqual((ww["tasks_with_wait_arm"], ww["tasks_with_wait_base"], ww["pairs_excluded"]), (2, 0, 2))
        self.assertAlmostEqual(ww["ratio_of_totals"], 0.9, places=6)                                   # ... and without them it is the true 0.9
        self.assertEqual(rep["arms_detail"]["m_own"]["tasks_with_a_retry_wait"], 2)
        self.assertEqual(rep["arms_detail"]["a1"]["tasks_with_a_retry_wait"], 0)
        t = A.format_report(rep)
        self.assertIn("tasks with a retry wait (arm / base): 2 / 0", t)
        self.assertIn("without those 2 pairs 0.900", t)

    def test_logs_without_the_field_use_a_429_row_followed_by_a_good_request(self):
        old = set(self.meas[:1])
        a1 = write_run(self.tmp, "a1", "a1", self.all)
        m = write_run(self.tmp, "m_own", "m_own", self.meas, 0.9, old_style_waits=old)
        rep = A.analyse(self.man, {"a1": [a1], "m_own": [m]}, B=100)
        self.assertEqual(rep["arms_detail"]["m_own"]["tasks_with_a_retry_wait"], 1)

    def test_the_retry_wait_field_is_written_by_the_harness_copy(self):
        """The generated harness records `waits_before` and `waited_s` on the request that follows a wait (mock 429, wait 0 s)."""
        VENV = os.path.expanduser("~/r3-work/venv/bin/python")
        ROOT = os.path.expanduser("~/r3-work/aw-root")
        if not (os.path.exists(VENV) and os.path.isdir(ROOT)):
            self.skipTest("AppWorld install absent")
        import subprocess
        mp = os.path.dirname(HERE)
        sys.path.insert(0, mp)
        tasks = D.load_tasks(ROOT)
        tid = sorted(tasks)[0]
        tf = os.path.join(self.tmp, "tf.json")
        with open(tf, "w") as f:
            json.dump({"kind": "task file", "tasks": [tid], "k": {}}, f)
        scratch = tempfile.mkdtemp()
        e = {k: v for k, v in os.environ.items() if k not in ("OPENROUTER_API_KEY", "SCADS_API_KEY", "OPENAI_API_KEY")}
        r = subprocess.run(["nice", "-n", "19", VENV, "-B", os.path.join(mp, "v5_pilot_mp.py"), "--tag", "w", "--arm", "a1", "--model", "mock/model", "--mock", "--task-file", tf,
                            "--runs-root", os.path.join(scratch, "runs"), "--ledger", os.path.join(scratch, "ledger.jsonl"), "--mock-fault", "http_429_then_ok",
                            "--retry-wait-s", "0", "--retry-wait-cap-s", "0"], capture_output=True, text=True, timeout=900, env=e, cwd=tempfile.mkdtemp())
        self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-2000:])
        with open(os.path.join(scratch, "runs", "w", "trace", "calls.jsonl")) as f:
            rows = [json.loads(x) for x in f if x.strip()]
        ok = [x for x in rows if x["status"] == "ok"]
        self.assertEqual(ok[0]["waits_before"], 2)                 # the mock fails the first two attempts, so two waits precede the first good request
        self.assertTrue(all(x["waits_before"] == 0 for x in ok[1:]))
        self.assertTrue(all("waited_s" in x for x in ok))
        rec, _m, _u = A.load_run(os.path.join(scratch, "runs", "w"))
        self.assertTrue(rec[tid]["waited"])


class Controls(Base):
    def ctl(self, name, factor, tasks, **kw):
        return write_run(self.tmp, name, "a1", tasks, factor, **kw)

    def test_a_control_is_compared_with_the_original_a1_on_the_same_tasks_and_printed_beside_the_arm_contrasts(self):
        a1 = write_run(self.tmp, "a1", "a1", self.all)
        m = write_run(self.tmp, "m_own", "m_own", self.meas, 0.8)
        late = write_run(self.tmp, "m_task", "m_task", self.meas, 0.8)
        ctl_tasks = self.meas[:5]
        controls = [{"id": "ctl1", "after_step": "primary-b0", "covers": ["m_own"], "dirs": [self.ctl("ctl1-001", 1.25, ctl_tasks, n429=set(ctl_tasks[:1]))], "tasks": ctl_tasks},
                    {"id": "ctl2", "after_step": "opt2-b0", "covers": ["m_own", "m_task"], "dirs": [], "tasks": ctl_tasks}]       # ctl2 never ran (the cap ended the run)
        rep = A.analyse(self.man, {"a1": [a1], "m_own": [m], "m_task": [late]}, B=300, controls=controls)
        c1, c2 = rep["controls"]
        self.assertEqual(c1["status"], "run")
        self.assertEqual(c1["tasks_paired"], 5)
        self.assertAlmostEqual(c1["bill_ratio_cold_primary"], 1.25, places=2)
        self.assertAlmostEqual(c1["share_429_of_attempts"]["control"], 1 / 6)
        self.assertEqual(c1["share_429_of_attempts"]["original_a1"], 0.0)
        self.assertEqual(c1["requests"], {"control": 5, "original_a1": 5})
        self.assertEqual(c2["status"], "not run")
        t = A.format_report(rep)
        self.assertIn("A1 drift control ctl1 (after primary-b0): 5 of 5 fixed tasks paired", t)
        self.assertIn("A1 drift control ctl2 (after opt2-b0): not run", t)
        # beside the contrasts: m_own/a1 sees both controls (ctl2 as not run), m_task/a1 only ctl2
        block_own = t.split("m_own/a1:")[1].split("\n\n")[0]
        self.assertIn("control ctl1", block_own)
        self.assertIn("1.250", block_own)
        block_task = t.split("m_task/a1:")[1].split("\n\n")[0]
        self.assertNotIn("A1 drift control ctl1 (after primary-b0, the same", block_task)
        self.assertIn("ctl2 (after opt2-b0): not run", block_task)
        # no correction: the arm's own ratio is untouched by the control
        self.assertAlmostEqual(next(c for c in rep["contrasts"] if c["contrast"] == "m_own/a1")["point"]["ratio_of_totals"], 0.8, places=6)

    def test_a_control_is_never_the_baseline(self):
        a1 = write_run(self.tmp, "a1", "a1", self.all)
        m = write_run(self.tmp, "m_own", "m_own", self.meas, 0.8)
        ctl = self.ctl("ctl1-001", 2.0, self.meas)                                             # a control that doubled the bill
        rep = A.analyse(self.man, {"a1": [a1], "m_own": [m]}, B=100, controls=[{"id": "ctl1", "covers": ["m_own"], "dirs": [ctl], "tasks": self.meas}])
        self.assertEqual([c["contrast"] for c in rep["contrasts"]], ["m_own/a1"])
        self.assertAlmostEqual(rep["contrasts"][0]["point"]["ratio_of_totals"], 0.8, places=6)
        self.assertAlmostEqual(rep["controls"][0]["bill_ratio_cold_primary"], 2.0, places=2)

    def test_a_directory_of_another_arm_is_refused_as_a_control(self):
        a1 = write_run(self.tmp, "a1", "a1", self.all)
        bad = write_run(self.tmp, "ctl1-001", "m_own", self.meas[:3])
        with self.assertRaises(A.AnalysisError):
            A.analyse(self.man, {"a1": [a1]}, B=50, controls=[{"id": "ctl1", "covers": [], "dirs": [bad], "tasks": self.meas[:3]}])

    def test_the_control_interval_is_over_tasks(self):
        a1 = write_run(self.tmp, "a1", "a1", self.all)
        ctl = self.ctl("ctl1-001", 1.1, self.meas)
        rep = A.analyse(self.man, {"a1": [a1]}, B=300, controls=[{"id": "ctl1", "covers": [], "dirs": [ctl], "tasks": self.meas}])
        iv = rep["controls"][0]["interval_tasks"]
        self.assertAlmostEqual(iv["lo"], 1.1, places=2)
        self.assertAlmostEqual(iv["hi"], 1.1, places=2)


if __name__ == "__main__":
    unittest.main()
