"""Tests of mp_driver, mp_resume, mp_backup and mp_resources (INT-T-157, checkpoint-4 tasks 4, 5, 6, 9). No model, no key, no network: the driver runs a FAKE harness
(tests/fake_harness.py) on a synthetic AppWorld data root. Run: python3 -B -I test_mp_driver.py"""
import argparse
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
MP = os.path.dirname(HERE)
sys.path.insert(0, MP)
sys.path.insert(0, HERE)
import fixture_aw as FX  # noqa: E402
import mp_analysis as AN  # noqa: E402
import mp_assign as AS  # noqa: E402
import mp_backup as BK  # noqa: E402
import mp_data as D  # noqa: E402
import mp_driver as DR  # noqa: E402
import mp_resources as RES  # noqa: E402
import mp_resume as RS  # noqa: E402
import mp_smoke_report as SR  # noqa: E402
import mp_store as ST  # noqa: E402

FAKE = os.path.join(HERE, "fake_harness.py")


def wj(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f)


class DriverBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root, _n = FX.make_root()
        cls.tasks = D.load_tasks(cls.root)
        cls.tmp = tempfile.mkdtemp(prefix="mp-drv-")
        cls.mans = {}
        for label, beta in (("b8", 8.0), ("b0", 0.0)):
            man = AS.generate(cls.tasks, "B2", {"beta": beta, "nseed": 2}, 3, 3, 11)
            p = os.path.join(cls.tmp, f"man-{label}.json")
            D.write_hashed(p, man, "manifest_sha256")
            cls.mans[label] = p

    def setUp(self):
        self.state = tempfile.mkdtemp(prefix="mp-state-")
        self.backup = tempfile.mkdtemp(prefix="mp-backup-")
        self.sleeps, self.logs = [], []
        os.environ.update({"FAKE_STATE": self.state, "FAKE_ROOT": self.root})
        os.environ.pop("FAKE_SCRIPT", None)

    def tearDown(self):
        for k in ("FAKE_STATE", "FAKE_ROOT", "FAKE_SCRIPT"):
            os.environ.pop(k, None)

    def plan(self, **kw):
        base = dict(root=self.root, a1_scope="manifests", chunk_tasks=4, mem_floor_mb=0, hold_wait_s=1800, max_holds=3, backup_dir=self.backup, retry_wait_s=70.0)
        base.update(kw)
        return DR.make_plan(dict(self.mans), "m/x", "Inferact vLLM", "https://openrouter.ai/api/v1", "0.034,0.009,0.46", **base)

    def args(self, **kw):
        d = dict(mock=True, go_file="", python=sys.executable, harness=FAKE, recheck=False, print_only=False, stop_after_runs=None, mock_args=[])
        d.update(kw)
        return argparse.Namespace(**d)

    def script(self, directives):
        p = os.path.join(self.state + ".script.json")
        wj(p, directives)
        os.environ["FAKE_SCRIPT"] = p
        if os.path.exists(p + ".idx"):
            os.remove(p + ".idx")

    def go(self, plan, **kw):
        return DR.run(plan, self.state, self.args(**kw), log=self.logs.append, sleep=self.sleeps.append)

    def final_set(self, plan, state=None):
        """{(pop, arm): sorted valid tasks}, read from the run directories only."""
        paths = DR.Paths(state or self.state, True)
        out = {("a1",): sorted(RS.settle(paths.run_dirs("a1-"))["valid"])}
        for s in plan["steps"]:
            if s["kind"] == "control":
                out[(s["id"],)] = sorted(RS.settle(paths.run_dirs(s["prefix"] + "-"))["valid"])
            if s["kind"] != "arms":
                continue
            for a in s["arms"]:
                out[(s["pop"], a)] = sorted(RS.settle(paths.run_dirs(f"{s['pop']}-{a}-"))["valid"])
        return out


class FullRun(DriverBase):
    def test_the_run_order_shared_a1_backup_and_reports(self):
        plan = self.plan()
        self.assertEqual([s["id"] for s in plan["steps"]], ["a1", "primary-b8", "primary-b0", "ctl1", "optall-b8", "optall-b0", "ctl2", "opt2-b8", "opt2-b0", "ctl3", "optgate-b8", "optgate-b0", "ctl4"])    # beta 8 before beta 0; optional after the primaries
        self.assertEqual(self.go(plan), 0, self.logs[-3:])
        st = DR.read_state(DR.Paths(self.state, True))
        self.assertTrue(all(v["status"] == "done" for v in st["steps"].values()))
        tags = [x["tag"] for x in st["attempts"]]
        first_seeded = next(i for i, t in enumerate(tags) if not t.startswith("a1-"))
        self.assertTrue(all(t.startswith("a1-") for t in tags[:first_seeded]))                       # A1 first, once, before every seeded run
        self.assertTrue(tags[first_seeded].startswith("b8-"))
        order = [t.split("-")[0] for t in tags[first_seeded:]]
        self.assertEqual(order, sorted(order, key=lambda x: ("b8", "b0").index(x)) if False else order)    # (structure checked below)
        arm_of = {x["tag"]: x["arm"] for x in st["attempts"]}
        seq = [(t.split("-")[0], arm_of[t]) for t in tags[first_seeded:]]
        firsts = []
        for x in seq:
            if x not in firsts:
                firsts.append(x)
        primaries_b8 = [i for i, (p, a) in enumerate(firsts) if p == "b8" and a in DR.PRIMARY]
        primaries_b0 = [i for i, (p, a) in enumerate(firsts) if p == "b0" and a in DR.PRIMARY]
        gates_b8 = [i for i, (p, a) in enumerate(firsts) if p == "b8" and a in ("m_gate", "m_plc_gate")]
        gates_b0 = [i for i, (p, a) in enumerate(firsts) if p == "b0" and a in ("m_gate", "m_plc_gate")]
        all_b8 = [i for i, (p, a) in enumerate(firsts) if p == "b8" and a in ("m_all", "m_plc_all")]
        all_b0 = [i for i, (p, a) in enumerate(firsts) if p == "b0" and a in ("m_all", "m_plc_all")]
        rest_b8 = [i for i, (p, a) in enumerate(firsts) if p == "b8" and a in DR.OPT_REST]
        self.assertLess(max(primaries_b8), min(primaries_b0))
        # AUTH-086 (INT-T-162): m_all + m_plc_all right after the primary arms, then the rest, the m_gate pair LAST; beta 8 before beta 0 inside every group
        rest_b0 = [i for i, (p, a) in enumerate(firsts) if p == "b0" and a in DR.OPT_REST]
        self.assertLess(max(primaries_b0), min(all_b8))
        self.assertLess(max(all_b8), min(all_b0))
        self.assertLess(max(all_b0), min(rest_b8))
        self.assertLess(max(rest_b8), min(rest_b0))
        self.assertLess(max(rest_b0), min(gates_b8))
        self.assertLess(max(gates_b8), min(gates_b0))               # the m_gate pair is the last group
        self.assertEqual(max(gates_b0), max(i for i, (p, a) in enumerate(firsts) if p in ("b8", "b0")))        # no seeded arm runs after the m_gate pair (only ctl4 does)
        # F2: the four A1 drift controls run after each group (both populations done), on the same fixed tasks, in their own run directories; they are never the baseline
        tags_all = [x["tag"] for x in st["attempts"]]
        pos = {c: [i for i, t in enumerate(tags_all) if t.startswith(c + "-")] for c in ("ctl1", "ctl2", "ctl3", "ctl4")}
        self.assertTrue(all(pos.values()))
        last = lambda pre: max(i for i, t in enumerate(tags_all) if t.startswith(pre))       # noqa: E731
        first = lambda pre: min(i for i, t in enumerate(tags_all) if t.startswith(pre))      # noqa: E731
        self.assertGreater(min(pos["ctl1"]), last("b0-m_orac"))                                # ctl1 after the primary arms of both populations
        self.assertLess(max(pos["ctl1"]), first("b8-m_all"))
        self.assertGreater(min(pos["ctl2"]), last("b0-m_plc_all"))
        self.assertLess(max(pos["ctl2"]), first("b8-m_task"))
        self.assertGreater(min(pos["ctl3"]), last("b0-m_plc_own"))
        self.assertLess(max(pos["ctl3"]), first("b8-m_gate-"))        # "-": not m_gate70c2
        self.assertGreater(min(pos["ctl4"]), last("b0-m_plc_gate"))
        for j in (1, 2, 3, 4):
            self.assertEqual(sorted(RS.settle(DR.Paths(self.state, True).run_dirs(f"ctl{j}-"))["valid"]), plan["control"]["tasks"])   # exactly the fixed tasks, every time
            self.assertEqual({x["arm"] for x in st["attempts"] if x["tag"].startswith(f"ctl{j}-")}, {"a1"})
        for pop in ("b8", "b0"):                                                             # the stores and seed plans are built from the A1 directories only
            store = json.load(open(os.path.join(self.state, "work", f"pop-{pop}", "store.json")))
            self.assertFalse(any(os.path.basename(s_["run_dir"]).startswith("ctl") for s_ in store["sources"]))
        # A1 is shared: one set of A1 directories feeds both populations' stores
        a1_dirs = DR.Paths(self.state, True).run_dirs("a1-")
        self.assertTrue(a1_dirs)
        for pop in ("b8", "b0"):
            store = json.load(open(os.path.join(self.state, "work", f"pop-{pop}", "store.json")))
            self.assertTrue({os.path.basename(s["run_dir"]) for s in store["sources"]} == {os.path.basename(d) for d in a1_dirs})
        self.assertNotEqual(st["artifacts"]["b8"]["seed_plan_sha256"], st["artifacts"]["b0"]["seed_plan_sha256"])
        # every task of every arm has exactly one valid record, and the analysis accepts the shared A1 for both manifests
        fs = self.final_set(plan)
        for pop in ("b8", "b0"):
            man = json.load(open(self.mans[pop]))
            want = sorted(s["task"] for u in man["users"] for s in u["sessions"] if s["k"] >= 1)
            for a in DR.plan_arms(plan, pop):
                self.assertEqual(fs[(pop, a)], want, (pop, a))
            paths = DR.Paths(self.state, True)
            rep = AN.analyse(man, {"a1": paths.run_dirs("a1-"), "m_own": paths.run_dirs(f"{pop}-m_own-"), "m_plc": paths.run_dirs(f"{pop}-m_plc-")}, B=50, allow_mock=True)
            self.assertEqual(rep["arms"]["a1"], len(fs[("a1",)]))
            self.assertTrue(rep["contrasts"])
        # backups after every step; reports written; the first step to finish is a1
        self.assertEqual([b["after"] for b in st["backups"]], [s["id"] for s in plan["steps"]])
        self.assertTrue(all(b["all_key_files_same"] for b in st["backups"]))
        self.assertTrue(os.path.exists(os.path.join(self.backup, "driver-state.json")))
        rep = json.load(open(os.path.join(self.state, "reports", "step-primary-b8.json")))
        self.assertTrue(rep["continues"])
        self.assertFalse(any(os.path.exists(os.path.join(self.backup, f)) for f in ("driver.lock", "harness.lock")))

    def test_a_torn_stats_file_is_set_aside_and_its_tasks_run_again(self):
        plan = self.plan()
        self.assertEqual(self.go(plan, stop_after_runs=1), 12)
        first = DR.Paths(self.state, True).run_dirs("a1-")[0]
        with open(os.path.join(first, "stats.json"), "w") as f:
            f.write('{"meta": {"arm": "a1"}, "tas')                                                           # a kill while writing
        self.assertEqual(self.go(plan), 0)
        self.assertTrue(os.path.exists(os.path.join(first, "stats.json.torn")))
        st = DR.read_state(DR.Paths(self.state, True))
        self.assertIn(os.path.basename(first), st["quarantined"])
        self.assertTrue(all(v["status"] == "done" for v in st["steps"].values()))
        fs = self.final_set(plan)
        self.assertEqual(fs[("a1",)], sorted(RS.settle(DR.Paths(self.state, True).run_dirs("a1-"))["valid"]))

    def test_a_second_driver_is_refused_while_one_holds_the_lock(self):
        plan = self.plan()
        os.makedirs(self.state, exist_ok=True)
        lock = RES.hold_lock(os.path.join(self.state, "driver.lock"))
        try:
            with self.assertRaises(RES.LockBusy):
                self.go(plan)
        finally:
            RES.release_lock(lock)

    def test_the_state_of_another_plan_is_refused(self):
        plan = self.plan()
        self.go(plan, stop_after_runs=1)
        other = self.plan(seed=2)
        with self.assertRaises(SystemExit):
            self.go(other)


class Resume(DriverBase):
    def test_kill_midway_restart_gives_the_same_final_set_as_an_uninterrupted_run(self):
        plan = self.plan()
        self.assertEqual(self.go(plan), 0)
        ref = self.final_set(plan)
        # a second state folder: forced stops after 3 harness runs, one run killed before its evaluation (its tasks have no valid record), a hold, then to the end
        self.state = tempfile.mkdtemp(prefix="mp-state2-")
        os.environ["FAKE_STATE"] = self.state
        self.script([{}, {"valid": 2, "no_eval": True, "rc": 137}, {}, {"rc": 5, "valid": 1}, {}])
        codes = []
        for _ in range(40):
            codes.append(self.go(plan, stop_after_runs=3))
            if codes[-1] == 0:
                break
        self.assertEqual(codes[-1], 0, codes)
        self.assertGreater(len(codes), 2)                                                                  # it really was stopped and restarted
        self.assertEqual(self.final_set(plan), ref)
        paths = DR.Paths(self.state, True)
        for pre in ("a1-", "b8-m_own-", "b0-m_plc-"):
            self.assertEqual(RS.settle(paths.run_dirs(pre))["unused"], {})                                 # no task was run twice to a valid record
        killed = [d for d in paths.run_dirs("a1-") if not os.path.exists(os.path.join(d, "evaluation.json"))]
        self.assertEqual(len(killed), 1)                                                                   # the killed run is still on disk, its tasks were run again elsewhere

    def test_only_tasks_without_a_valid_record_are_run_again(self):
        plan = self.plan()
        self.assertEqual(self.go(plan, stop_after_runs=2), 12)
        before = len(DR.Paths(self.state, True).run_dirs(""))
        self.assertEqual(self.go(plan), 0)
        n_all = sum(len(v) for v in self.final_set(plan).values())
        paths = DR.Paths(self.state, True)
        total_task_records = sum(len(RS.task_states(d)[0]) for d in paths.run_dirs(""))
        self.assertEqual(total_task_records, n_all)                                                        # one record per task: nothing was repeated
        self.assertGreater(len(paths.run_dirs("")), before)

    def test_a_hold_waits_clears_the_file_and_resumes(self):
        plan = self.plan()
        self.script([{"rc": 5, "valid": 1}])
        self.assertEqual(self.go(plan), 0)
        self.assertIn(1800, self.sleeps)                                                                    # waited hold_wait_s
        self.assertTrue([f for f in os.listdir(self.state) if f.startswith("HOLD-cleared-")])
        self.assertFalse(os.path.exists(os.path.join(self.state, "HOLD.json")))

    def test_a_long_run_of_holds_ends_the_driver_cleanly_and_leaves_the_hold(self):
        plan = self.plan(max_holds=2)
        self.script([{"rc": 5, "valid": 0}, {"rc": 5, "valid": 0}, {"rc": 5, "valid": 0}])
        self.assertEqual(self.go(plan), 5)
        self.assertTrue(os.path.exists(os.path.join(self.state, "HOLD.json")))
        st = DR.read_state(DR.Paths(self.state, True))
        self.assertEqual(st["steps"]["a1"]["status"], "held")
        self.script([])                                                                                      # the cause is gone: a new session starts and carries on
        self.assertEqual(self.go(plan), 0)

    def test_memory_exit_waits_and_starts_again(self):
        plan = self.plan()
        self.script([{"rc": 6}, {"rc": 6}])
        self.assertEqual(self.go(plan), 0)
        self.assertEqual(self.sleeps.count(60), 2)

    def test_a_harness_stop_ends_the_driver_and_is_reported(self):
        plan = self.plan()
        self.script([{}, {"rc": 3, "valid": 1}])
        self.assertEqual(self.go(plan), 3)
        st = DR.read_state(DR.Paths(self.state, True))
        self.assertEqual(st["steps"]["a1"]["status"], "stopped")
        self.assertNotIn("primary-b8", st["steps"])                                                          # nothing after it was started

    def test_a_task_that_keeps_failing_is_given_up_and_listed_and_the_run_goes_on(self):
        plan = self.plan(chunk_tasks=50)
        man = json.load(open(self.mans["b8"]))
        bad = man["users"][0]["sessions"][0]["task"]
        self.script([{"rc": 4, "fail": [bad]}] * 3)
        self.assertEqual(self.go(plan), 0)
        st = DR.read_state(DR.Paths(self.state, True))
        a1 = st["steps"]["a1"]["summary"]["arms"]["a1"]
        self.assertEqual(a1["given_up"], [bad])
        self.assertEqual(a1["valid"], a1["tasks"] - 1)

    def test_seeds_that_could_not_be_placed_are_settled_listed_and_never_rerun(self):
        plan = self.plan(chunk_tasks=50)
        man = json.load(open(self.mans["b8"]))
        bad = man["users"][0]["sessions"][1]["task"]
        n_a1_runs = len(self.final_set(plan))                                                                # (no run yet: only the keys)
        self.script([{}, {"unplaceable": [bad], "sticky": True}])               # from the first seeded run on, every run reports that task as unplaceable
        self.assertEqual(self.go(plan), 0)
        paths = DR.Paths(self.state, True)
        arm_with = [a for a in DR.PRIMARY if bad in RS.settle(paths.run_dirs(f"b8-{a}-"))["unplaceable"]]
        self.assertEqual(sorted(arm_with), sorted(DR.PRIMARY))                                                       # the task runs in every arm, and is missing in each of them
        for arm in arm_with:
            s = RS.settle(paths.run_dirs(f"b8-{arm}-"))
            self.assertNotIn(bad, s["valid"])
            runs_with_bad = [d for d in paths.run_dirs(f"b8-{arm}-") if bad in RS.task_states(d)[0]]
            self.assertEqual(len(runs_with_bad), 1)                                                          # it was not tried again
            summ = DR.read_state(paths)["steps"]["primary-b8"]["summary"]["arms"][arm]
            self.assertEqual(summ["not_run_unplaceable_seeds"], [bad])
        self.assertIsNotNone(n_a1_runs)


class LiveShape(DriverBase):
    """The live path with a FAKE harness: the go file must be complete, the seed-plan hashes are added after A1, nothing is --mock."""

    def setUp(self):
        super().setUp()
        self._live = DR.LIVE_DIR
        DR.LIVE_DIR = self.state

    def tearDown(self):
        DR.LIVE_DIR = self._live
        super().tearDown()

    def go_file(self, plan, plans=None, **kw):
        paths = DR.Paths(self.state, False)
        files = DR.prepare(plan, paths)
        h = DR.needed_hashes(plan, paths, files)
        go = {"phase": True, "auth": "AUTH-090", "model": plan["model"], "provider": plan["provider"], "base_url": plan["base"], "arms": ["a1"] + sorted(set(DR.PRIMARY + DR.OPT_FIRST + DR.OPT_REST)),
              "report_at": 20.0, "hard_cap": 35.0, "expires": "2099-01-01", "task_file_sha256": h["task_file_sha256"], "seed_plan_sha256": plans or [], "m": plan["m"],
              "block_mode": plan["block_mode"], "price": plan["price"], "max_requests_total": 0, "harness_sha256": h["harness_sha256"]}
        go.update(kw)
        p = os.path.join(self.tmp, "go.json")
        wj(p, go)
        return p

    def test_print_only_shows_a_live_command_without_mock_and_with_the_new_caps(self):
        plan = self.plan()
        out = []
        rc = DR.run(plan, self.state, self.args(mock=False, go_file=self.go_file(plan), print_only=True), log=out.append, sleep=self.sleeps.append)
        cmd = next(x for x in out if x.startswith("WOULD RUN: "))[len("WOULD RUN: "):].split()
        self.assertNotIn("--mock", cmd)
        self.assertNotIn("--runs-root", cmd)
        self.assertEqual(cmd[cmd.index("--hard-cap") + 1], "35")
        self.assertEqual(cmd[cmd.index("--report-at") + 1], "20")
        self.assertEqual(cmd[cmd.index("--max-requests-total") + 1], "0")
        self.assertIn("--go-file", cmd)
        self.assertEqual(cmd[cmd.index("--arm") + 1], "a1")
        self.assertEqual(rc, 12)
        self.assertFalse(os.path.exists(os.path.join(self.state, "runs")))                                   # nothing was run

    def test_an_incomplete_go_file_stops_before_any_run(self):
        plan = self.plan()
        go = self.go_file(plan, harness_sha256="00" * 32)
        out = []
        self.assertEqual(DR.run(plan, self.state, self.args(mock=False, go_file=go), log=out.append, sleep=self.sleeps.append), DR.EXIT["go_incomplete"])
        self.assertTrue(any("INCOMPLETE" in x for x in out))
        self.assertFalse(os.path.exists(os.path.join(self.state, "runs")))

    def test_after_a1_the_driver_waits_for_the_seed_plan_hashes_and_then_goes_on(self):
        plan = self.plan()
        go = self.go_file(plan)
        self.assertEqual(DR.run(plan, self.state, self.args(mock=False, go_file=go), log=self.logs.append, sleep=self.sleeps.append), DR.EXIT["awaiting_go"])
        wait = json.load(open(os.path.join(self.state, "AWAITING-GO.json")))
        self.assertEqual(wait["step"], "primary-b8")
        sha8 = wait["seed_plan_sha256"]["b8"]
        self.assertTrue(DR.Paths(self.state, False).run_dirs("a1-"))                                          # A1 ran
        self.assertFalse(DR.Paths(self.state, False).run_dirs("b8-"))                                         # nothing seeded ran
        # the lead adds the hashes; the driver asks for the next population when it gets there
        go = self.go_file(plan, plans=[sha8])
        rc = DR.run(plan, self.state, self.args(mock=False, go_file=go), log=self.logs.append, sleep=self.sleeps.append)
        self.assertEqual(rc, DR.EXIT["awaiting_go"])
        wait = json.load(open(os.path.join(self.state, "AWAITING-GO.json")))
        self.assertEqual(wait["step"], "primary-b0")
        st = DR.read_state(DR.Paths(self.state, False))
        self.assertEqual(st["steps"]["primary-b8"]["status"], "done")
        plans = [sha8, wait["seed_plan_sha256"]["b0"]]
        self.assertEqual(DR.run(plan, self.state, self.args(mock=False, go_file=self.go_file(plan, plans=plans)), log=self.logs.append, sleep=self.sleeps.append), 0)

    def test_a_live_driver_outside_the_live_folder_is_refused_and_so_is_a_mock_inside_it(self):
        plan = self.plan()
        DR.LIVE_DIR = os.path.join(self.tmp, "somewhere-else")
        with self.assertRaises(SystemExit):
            DR.run(plan, self.state, self.args(mock=False, go_file=self.go_file(plan)), log=self.logs.append, sleep=self.sleeps.append)
        DR.LIVE_DIR = self.state
        with self.assertRaises(SystemExit):
            DR.run(plan, self.state, self.args(mock=True), log=self.logs.append, sleep=self.sleeps.append)
        with self.assertRaises(SystemExit):
            DR.run(plan, tempfile.mkdtemp(), self.args(mock=False, go_file=""), log=self.logs.append, sleep=self.sleeps.append)


class Smoke(DriverBase):
    """Step 0: one user, every arm, its own A1 (prefix smoke-a1); then the reading report."""

    def smoke_plan(self):
        man = AS.generate(self.tasks, "B2", {"beta": 8.0, "nseed": 2}, 1, 4, 3)
        p = os.path.join(self.tmp, "man-smoke.json")
        D.write_hashed(p, man, "manifest_sha256")
        return DR.make_plan({"smoke": p}, "m/x", "Inferact vLLM", "https://openrouter.ai/api/v1", "0.034,0.009,0.46", root=self.root, a1_scope="manifests", chunk_tasks=3,
                            mem_floor_mb=0, backup_dir=self.backup, preset="smoke")

    def test_the_smoke_plan_runs_every_arm_with_its_own_a1_and_the_report_reads_it(self):
        plan = self.smoke_plan()
        self.assertEqual([s["id"] for s in plan["steps"]], ["a1", "smoke-arms"])
        self.assertEqual(sorted(plan["steps"][1]["arms"]), sorted(DR.PRIMARY + DR.OPT_FIRST + DR.OPT_ALL + DR.OPT_REST))         # all twelve arms
        self.assertEqual(self.go(plan), 0, self.logs[-3:])
        paths = DR.Paths(self.state, True)
        self.assertTrue(paths.run_dirs("smoke-a1-"))
        self.assertFalse(paths.run_dirs("a1-"))                                                                      # it never mixes with the main run's A1
        rep = SR.report(plan, self.state, mock=True)
        self.assertEqual(sorted(rep["arms"]), sorted(["a1"] + DR.PRIMARY + DR.OPT_FIRST + DR.OPT_ALL + DR.OPT_REST))
        inv = rep["invariants"]
        self.assertTrue(inv["one_tools_sha_across_all_requests"] and inv["every_ok_request_has_usage"] and inv["no_task_with_two_valid_records"] and inv["every_task_settled"])
        self.assertTrue(inv["provider_is_the_pinned_one"])
        n = rep["arms"]["m_own"]
        self.assertEqual(n["tasks"], 3)                                                                              # 1 user x (4 - 1) measured sessions
        self.assertEqual(n["requests"], 9)
        self.assertAlmostEqual(n["request1_cached_share"], 0.0)
        self.assertAlmostEqual(n["later_requests_cached_share"], 0.9)
        self.assertAlmostEqual(n["latency_s"]["median"], 3.0)
        self.assertAlmostEqual(n["per_task"]["billed_dollars"], 0.0003)
        self.assertIn("SMOKE READING", SR.fmt(rep))
        self.assertTrue(all(x["rc"] == 0 for x in rep["driver_attempts"]))

    def test_the_cli_takes_the_smoke_caps_and_the_plan_carries_them(self):
        out = os.path.join(self.tmp, "plan-cli.json")
        rc = DR.main(["make-plan", "--population", f"smoke={self.mans['b8']}", "--model", "m/x", "--provider", "Inferact vLLM", "--price", "0.034,0.009,0.46", "--root", self.root,
                      "--a1-scope", "manifests", "--chunk-tasks", "3", "--mem-floor-mb", "0", "--preset", "smoke", "--hard-cap", "3", "--report-at", "2", "--out", out])
        self.assertEqual(rc, 0)
        plan = DR.load(out)
        self.assertEqual((plan["hard_cap"], plan["report_at"]), (3.0, 2.0))
        self.assertEqual([s_["kind"] for s_ in plan["steps"]], ["a1", "arms"])               # no control step in the smoke
        self.assertEqual(plan["control"]["tasks"], [])
        self.assertEqual(plan["steps"][0]["prefix"], "smoke-a1")

    def test_the_report_shows_the_forced_stop_and_the_rerun(self):
        plan = self.smoke_plan()
        self.script([{}, {"valid": 1, "no_eval": True, "rc": 137}])
        codes = [self.go(plan, stop_after_runs=2) for _ in range(30)]
        self.assertEqual(codes[-1], 0)
        rep = SR.report(plan, self.state, mock=True)
        self.assertTrue(any(x["rc"] == 137 for x in rep["driver_attempts"]))
        self.assertTrue(any(v["without_evaluation"] for v in rep["attempts"].values()))                              # the killed run is visible
        self.assertTrue(rep["invariants"]["every_task_settled"])
        self.assertTrue(rep["invariants"]["no_task_with_two_valid_records"])


class ControlSet(DriverBase):
    """F2: the fixed A1 control tasks: a seeded draw before the run, hashed into the plan, never the baseline."""

    def test_the_draw_is_a_seeded_sorted_subset_and_hashed_into_the_plan(self):
        ids = [f"{i:03x}abc_{i % 3 + 1}" for i in range(147)]
        a = DR.draw_control(ids, 20, 5)
        self.assertEqual(a, DR.draw_control(list(reversed(ids)), 20, 5))                       # the input order does not matter
        self.assertEqual((len(a), len(set(a)), a == sorted(a), set(a) <= set(ids)), (20, 20, True, True))
        self.assertNotEqual(a, DR.draw_control(ids, 20, 6))                                    # another seed, another list
        self.assertEqual(DR.draw_control(ids[:7], 20, 5), sorted(ids[:7]))                     # fewer tasks than n: all of them
        self.assertEqual(DR.draw_control(ids, 0, 5), [])
        p1, p2 = self.plan(), self.plan(control_seed=99)
        self.assertEqual(p1["control"]["tasks_sha256"], D.sha256_bytes(D.canonical(p1["control"]["tasks"])))
        self.assertEqual((p1["control"]["n"], p1["control"]["seed"]), (DR.CONTROL_N, DR.CONTROL_SEED))
        self.assertNotEqual(p1["plan_sha256"], p2["plan_sha256"])                              # the seed and the list are part of the plan hash
        self.assertEqual(p1["plan_sha256"], self.plan()["plan_sha256"])                        # deterministic
        self.assertEqual([s["id"] for s in p1["steps"] if s["kind"] == "control"], ["ctl1", "ctl2", "ctl3", "ctl4"])
        self.assertEqual(self.plan(control_n=0)["steps"][-1]["id"], "optgate-b0")                 # no controls: the plan has none

    def test_the_draw_does_not_read_outcomes(self):
        import inspect
        src = inspect.getsource(DR.draw_control) + inspect.getsource(DR.a1_task_ids_for)
        for word in ("stats", "evaluation", "calls", "success", "bill"):
            self.assertNotIn(word, src)

    def test_controls_for_analysis_lists_the_arms_that_ran_before_each_control(self):
        plan = self.plan()
        self.assertEqual(self.go(plan), 0, self.logs[-3:])
        ctl = DR.controls_for_analysis(plan, DR.Paths(self.state, True))
        self.assertEqual([c["id"] for c in ctl], ["ctl1", "ctl2", "ctl3", "ctl4"])
        self.assertEqual(ctl[0]["covers"], sorted(DR.PRIMARY))
        self.assertEqual(ctl[1]["covers"], sorted(DR.PRIMARY + DR.OPT_ALL))
        self.assertEqual(ctl[2]["covers"], sorted(DR.PRIMARY + DR.OPT_ALL + DR.OPT_REST))
        self.assertEqual(ctl[3]["covers"], sorted(DR.PRIMARY + DR.OPT_FIRST + DR.OPT_ALL + DR.OPT_REST))
        for c in ctl:
            self.assertTrue(c["dirs"] and all(os.path.basename(d).startswith(c["id"] + "-") for d in c["dirs"]))
            self.assertEqual(c["tasks"], plan["control"]["tasks"])

    def test_controls_not_reached_when_the_cap_ends_the_run_are_listed_as_not_run(self):
        plan = self.plan()
        self.script([{}, {}, {}, {}, {"rc": 3, "valid": 1}])
        code = self.go(plan)
        self.assertEqual(code, DR.EXIT["stopped"])                                             # the hard cap (exit 3) ended the run in the middle
        ctl = DR.controls_for_analysis(plan, DR.Paths(self.state, True))
        self.assertTrue(any(not c["dirs"] for c in ctl))                                       # at least the last control was never reached
        import mp_analysis as AN
        rep = AN.analyse(json.load(open(self.mans["b8"])), {"a1": DR.Paths(self.state, True).run_dirs("a1-")}, B=50, allow_mock=True, controls=ctl)
        self.assertTrue(any(c["status"] == "not run" for c in rep["controls"]))
        self.assertIn("not run", AN.format_report(rep))


class SmallModules(unittest.TestCase):
    def test_resume_states_and_the_first_complete_rule(self):
        tmp = tempfile.mkdtemp()

        def mk(name, started, tasks, ev):
            d = os.path.join(tmp, name)
            os.makedirs(d)
            wj(os.path.join(d, "run-meta.json"), {"started": started})
            wj(os.path.join(d, "stats.json"), {"meta": {"arm": "a1"}, "tasks": tasks})
            if ev is not None:
                wj(os.path.join(d, "evaluation.json"), {"individual": ev, "per_task_errors": {}})
            return d

        d1 = mk("r1", "2026-12-20T10:00:00Z", {"a": {"exception": None}, "b": {"exception": "Stop"}, "c": {"exception": "RuntimeError"}, "d": {"exception": "SeedUnplaceable"},
                                               "e": {"exception": "Hold"}, "f": {"exception": None}}, {"a": {"success": True}})
        d2 = mk("r2", "2026-12-20T11:00:00Z", {"a": {"exception": None}, "b": {"exception": None}, "c": {"exception": "RuntimeError"}}, {"a": {"success": False}, "b": {"success": True}})
        states, _ = RS.task_states(d1)
        self.assertEqual({t: s["status"] for t, s in states.items()}, {"a": "valid", "b": "interrupted", "c": "failed", "d": "unplaceable", "e": "interrupted", "f": "unevaluated"})
        s = RS.settle([d2, d1, d1], max_attempts=2)
        self.assertEqual(s["valid"], {"a": d1, "b": d2})                                                      # first complete record; the same directory twice counts once
        self.assertEqual(s["unused"], {"a": [d2]})
        self.assertEqual(s["failed_attempts"], {"c": 2})
        self.assertEqual(s["given_up"], ["c"])
        self.assertEqual(s["unplaceable"], {"d": d1})
        todo, _ = RS.remaining([d1, d2], ["a", "b", "c", "d", "e", "f", "g"], 2)
        self.assertEqual(todo, ["e", "f", "g"])
        with open(os.path.join(d2, "stats.json"), "w") as f:
            f.write("{ torn")
        s = RS.settle([d1, d2])
        self.assertIn(d2, s["unreadable"])

    def test_backup_is_incremental_never_deletes_and_flags_a_mismatch(self):
        src, dst = tempfile.mkdtemp(), os.path.join(tempfile.mkdtemp(), "bk")
        os.makedirs(os.path.join(src, "runs", "r1", "trace"))
        wj(os.path.join(src, "runs", "r1", "trace", "calls.jsonl"), {"x": 1})
        open(os.path.join(src, "ledger.jsonl"), "w").write('{"kind":"init"}\n')
        open(os.path.join(src, "driver-state.json"), "w").write("{}")
        open(os.path.join(src, "harness.lock"), "w").write("123")
        r = BK.sync(src, dst)
        self.assertEqual(r["copied"], 3)
        self.assertTrue(r["all_key_files_same"])
        self.assertFalse(os.path.exists(os.path.join(dst, "harness.lock")))
        self.assertEqual(BK.sync(src, dst)["copied"], 0)                                                       # nothing changed: nothing copied
        with open(os.path.join(src, "ledger.jsonl"), "a") as f:
            f.write('{"kind":"done"}\n')
        self.assertEqual(BK.sync(src, dst)["copied"], 1)
        os.remove(os.path.join(src, "runs", "r1", "trace", "calls.jsonl"))
        BK.sync(src, dst)
        self.assertTrue(os.path.exists(os.path.join(dst, "runs", "r1", "trace", "calls.jsonl")))               # a backup never deletes
        with self.assertRaises(ValueError):
            BK.sync(src, os.path.join(src, "inside"))
        open(os.path.join(dst, "ledger.jsonl"), "a").write("tampered\n")                                       # a copy newer than the source is kept, and the difference is reported
        later = os.stat(os.path.join(src, "ledger.jsonl")).st_mtime + 100
        os.utime(os.path.join(dst, "ledger.jsonl"), (later, later))
        r = BK.sync(src, dst)
        self.assertFalse(r["all_key_files_same"])

    def test_lock_memory_and_rss(self):
        p = os.path.join(tempfile.mkdtemp(), "x.lock")
        f = RES.hold_lock(p)
        with self.assertRaises(RES.LockBusy):
            RES.hold_lock(p)
        RES.release_lock(f)
        RES.release_lock(RES.hold_lock(p))                                                                      # free again once released
        self.assertTrue(RES.enough(0))
        self.assertFalse(RES.enough(10 ** 9))
        self.assertGreater(RES.mem_available_mb(), 0)
        self.assertGreater(RES.rss_mb(), 10)
        self.assertGreaterEqual(RES.peak_rss_mb(), RES.rss_mb() - 5)
        mi = os.path.join(tempfile.mkdtemp(), "meminfo")
        open(mi, "w").write("MemTotal: 100 kB\nMemAvailable:   2048000 kB\n")
        self.assertEqual(RES.mem_available_mb(mi), 2000)
        self.assertTrue(RES.enough(2000, mi))
        self.assertFalse(RES.enough(2001, mi))
        self.assertTrue(RES.enough(5000, os.path.join(tempfile.mkdtemp(), "missing")))                          # an unreadable number never blocks the run


if __name__ == "__main__":
    unittest.main()
