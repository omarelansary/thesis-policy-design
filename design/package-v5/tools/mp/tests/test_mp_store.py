"""Component 2 acceptance tests (AUTH-082 plan): rebuilding from the same logs gives identical stores; record and gate rules.
Fixtures only (synthetic run directories); no real run data. Run: python3 -I design/package-v5/tools/mp/tests/test_mp_store.py"""
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fixture_aw as FX  # noqa: E402
import mp_data as D  # noqa: E402
import mp_store as S  # noqa: E402

MAN = {"manifest_sha256": "f" * 64, "n": 3, "users": [
    {"user": "u00", "sessions": [{"k": 0, "task": "s01a_1", "scenario": "s01a"}, {"k": 1, "task": "s02b_1", "scenario": "s02b"}, {"k": 2, "task": "s03c_1", "scenario": "s03c"}]},
    {"user": "u01", "sessions": [{"k": 0, "task": "s04d_2", "scenario": "s04d"}, {"k": 1, "task": "s05e_2", "scenario": "s05e"}, {"k": 2, "task": "s06f_3", "scenario": "s06f"}]}]}


def call(task, inner, route="run", step=1):
    e = {"task": task, "type": "call", "step": step, "name": "tools__call", "route": route}
    if inner:
        e["inner"] = inner
    return e


class StoreBuild(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="mp-store-")
        r1, r2 = os.path.join(self.tmp, "run-c1"), os.path.join(self.tmp, "run-c2")
        FX.write_run(r1, {
            "s01a_1": {"exception": None, "terminated": "completed_called"},
            "s02b_1": {"exception": None, "terminated": "ended_without_complete"},
            "s03c_1": {"exception": "Stop", "terminated": "exception"},              # cut by a harness stop: rerun in run-c2
            "s04d_2": {"exception": "TaskCap", "terminated": "task_cap"},           # runaway: valid record, gated out
        }, events=[
            call("s01a_1", "alpha__f2"), call("s01a_1", "supervisor__show_profile"), call("s01a_1", "alpha__login"),
            call("s01a_1", "alpha__f1"), call("s01a_1", "alpha__f2"), call("s01a_1", None, route="search"),
            call("s01a_1", "beta__f9", route="text"), {"task": "s01a_1", "type": "result", "step": 2, "name": "tools__call", "chars": 3, "error": False},
            call("s02b_1", "beta__f1"), call("s03c_1", "gamma__f1"), call("s04d_2", "delta__f1"),
        ], evaluation={"s01a_1": {"success": True}, "s02b_1": {"success": False}, "s04d_2": {"success": False}})
        FX.write_run(r2, {
            "s03c_1": {"exception": None, "terminated": "completed_called"},
            "s05e_2": {"exception": None, "terminated": "step_cap"},
            "s06f_3": {"exception": None, "terminated": "completed_called"},
        }, events=[call("s03c_1", "gamma__f2"), call("s05e_2", "delta__f3"), call("s06f_3", "alpha__f3")],
            evaluation={"s03c_1": {"success": True}, "s05e_2": {"success": False}, "s06f_3": {"success": True}})
        self.runs = [r1, r2]

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_rebuild_is_byte_identical(self):
        a = S.build(MAN, self.runs, "any")
        b = S.build(MAN, list(reversed(self.runs)), "any")
        pa, pb = os.path.join(self.tmp, "a.json"), os.path.join(self.tmp, "b.json")
        self.assertEqual(S.write(pa, a), S.write(pb, b))
        with open(pa, "rb") as fa, open(pb, "rb") as fb:
            self.assertEqual(fa.read(), fb.read())
        self.assertEqual(a["store_sha256"], b["store_sha256"])
        with open(pa) as f:
            self.assertTrue(D.check_hashed(json.load(f), "store_sha256"))

    def test_record_rule(self):
        st = S.build(MAN, self.runs, "any")
        u0 = {e["task"]: e for e in st["users"]["u00"]}
        self.assertEqual(u0["s01a_1"]["tools"], ["alpha__f2", "alpha__f1"])     # non-core, route run only, first-execution order, unique
        self.assertEqual(u0["s03c_1"]["tools"], ["gamma__f2"])                  # the stopped record is dropped; the rerun is used

    def test_gates(self):
        any_ = S.build(MAN, self.runs, "any")
        suc = S.build(MAN, self.runs, "success")
        inc = lambda st: {e["task"]: e["included"] for es in st["users"].values() for e in es}
        self.assertEqual(inc(any_), {"s01a_1": True, "s02b_1": True, "s03c_1": True, "s04d_2": False, "s05e_2": False, "s06f_3": True})
        self.assertEqual(inc(suc), {"s01a_1": True, "s02b_1": False, "s03c_1": True, "s04d_2": False, "s05e_2": False, "s06f_3": True})
        self.assertEqual([e["tools"] for e in any_["users"]["u01"]], [[], [], ["alpha__f3"]])   # gated-out entries carry no tools

    def test_history_is_strictly_earlier(self):
        st = S.build(MAN, self.runs, "any")
        self.assertEqual([e["k"] for e in S.history(st, "u00", 2)], [0, 1])
        self.assertEqual([e["k"] for e in S.history(st, "u01", 2)], [])           # both earlier sessions gated out
        self.assertTrue(all(e["k"] < 1 for _, e in S.pool_history(st, 1)))

    def test_duplicate_valid_record_the_first_complete_one_counts_and_the_other_is_listed(self):
        """INT-T-157: reruns happen in their own directories; run-c3 repeats a task that run-c2 already holds. The first (by name here: no start time) counts."""
        FX.write_run(os.path.join(self.tmp, "run-c3"), {"s06f_3": {"exception": None, "terminated": "step_cap"}}, events=[])
        st = S.build(MAN, self.runs + [os.path.join(self.tmp, "run-c3")], "any")
        ent = {e["task"]: e for es in st["users"].values() for e in es}["s06f_3"]
        self.assertNotEqual(ent["a1_terminated"], "step_cap")                    # run-c2's record (earlier in order) was used, not run-c3's
        self.assertEqual(st["unused_valid_records"], {"s06f_3": ["run-c3"]})
        st2 = S.build(MAN, [os.path.join(self.tmp, "run-c3")] + self.runs[::-1], "any")      # the order of the arguments does not matter
        self.assertEqual(st["users"], st2["users"])

    def test_missing_record(self):
        with self.assertRaises(S.StoreError):
            S.build(MAN, self.runs[:1], "any")
        st = S.build(MAN, self.runs[:1], "any", allow_missing=True)
        self.assertEqual({e["task"]: e["reason"] for es in st["users"].values() for e in es}["s06f_3"], "missing")

    def test_refuses_non_a1_runs(self):
        FX.write_run(os.path.join(self.tmp, "run-m"), {"s06f_3": {"exception": None, "terminated": "completed_called"}}, events=[], arm="a1m")
        with self.assertRaises(S.StoreError):
            S.build(MAN, self.runs + [os.path.join(self.tmp, "run-m")], "any")
        st = S.build(MAN, self.runs, "any")
        self.assertEqual([s["arm"] for s in st["sources"]], ["a1", "a1"])

    def test_catalogue_schema_hash(self):
        cat = {"alpha__f1": {"name": "alpha__f1", "parameters": {}}, "alpha__f2": {"name": "alpha__f2", "parameters": {"x": 1}}}
        st = S.build(MAN, self.runs, "any", catalogue=cat)
        e = st["users"]["u00"][0]
        self.assertEqual(e["schema_sha256"]["alpha__f1"], D.sha256_bytes(D.canonical(cat["alpha__f1"])))


if __name__ == "__main__":
    unittest.main(verbosity=2)
