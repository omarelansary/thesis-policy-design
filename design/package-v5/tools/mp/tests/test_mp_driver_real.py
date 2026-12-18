"""The driver with the REAL harness copy in --mock mode on the real train/dev data (checkpoint 4, tasks 4 and 5): a forced stop in the middle of a wave, a restart, the same
final set, one harness process at a time, the RSS of that process. No model, no key, no network, no spend. One process at a time under `nice` (the driver starts the harness
itself, one run after the other). Needs the AppWorld install of ~/r3-work. Run: python3 -I test_mp_driver_real.py"""
import argparse
import json
import os
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
MP = os.path.dirname(HERE)
sys.path.insert(0, MP)
import mp_livecheck as LC  # noqa: E402
import mp_analysis as AN  # noqa: E402
import mp_assign as AS  # noqa: E402
import mp_data as D  # noqa: E402
import mp_driver as DR  # noqa: E402
import mp_resume as RS  # noqa: E402

VENV_PY = os.path.expanduser("~/r3-work/venv/bin/python")
AW_ROOT = os.path.expanduser("~/r3-work/aw-root")


@unittest.skipUnless(os.path.exists(VENV_PY) and os.path.isdir(AW_ROOT), "the AppWorld install of ~/r3-work is absent")
class RealHarnessUnderTheDriver(unittest.TestCase):
    def test_stop_in_the_middle_restart_and_the_final_set_is_complete_and_unduplicated(self):
        live_before = LC.snapshot()
        tmp = tempfile.mkdtemp()
        state = os.path.join(tmp, "state")
        tasks = D.load_tasks(AW_ROOT)
        man = AS.generate(tasks, "B2", {"beta": 8.0, "nseed": 2}, 2, 3, 5)
        mp = os.path.join(tmp, "man.json")
        D.write_hashed(mp, man, "manifest_sha256")
        with open(mp) as f:
            man = json.load(f)
        steps = [{"id": "a1", "kind": "a1"}, {"id": "two-arms", "kind": "arms", "pop": "p", "arms": ["m_own", "m_plc"]}]
        plan = DR.make_plan({"p": mp}, "mock/model", "Inferact vLLM", "https://openrouter.ai/api/v1", "0.034,0.009,0.46", root=AW_ROOT, a1_scope="manifests", chunk_tasks=2,
                            mem_floor_mb=0, steps=steps)
        args = argparse.Namespace(mock=True, go_file="", python=VENV_PY, harness=DR.HARNESS, recheck=False, print_only=False, stop_after_runs=3, mock_args=[])
        codes = []
        for _ in range(12):
            codes.append(DR.run(plan, state, args, log=lambda m: None, sleep=lambda s: None))
            if codes[-1] == 0:
                break
        self.assertEqual(codes[-1], 0, codes)
        self.assertGreater(len(codes), 1)                                                                          # it really was stopped in the middle and restarted
        paths = DR.Paths(state, True)
        st = DR.read_state(paths)
        self.assertTrue(all(v["status"] == "done" for v in st["steps"].values()))
        a1_want = sorted(s["task"] for u in man["users"] for s in u["sessions"])
        self.assertEqual(sorted(RS.settle(paths.run_dirs("a1-"))["valid"]), a1_want)
        meas = sorted(s["task"] for u in man["users"] for s in u["sessions"] if s["k"] >= 1)
        for arm in ("m_own", "m_plc"):
            s = RS.settle(paths.run_dirs(f"p-{arm}-"))
            self.assertEqual(sorted(s["valid"]), meas, arm)
            self.assertEqual(s["unused"], {}, arm)                                                                # no task has two valid records
        # one process at a time: the driver's attempts do not overlap in time, and every run directory has stats with RSS recorded
        att = st["attempts"]
        self.assertTrue(all(att[i]["finished"] <= att[i + 1]["started"] for i in range(len(att) - 1)))
        rss = [RS.read_stats(d)[0].get("peak_rss_mb") for d in paths.run_dirs("") if RS.read_stats(d)[0]]
        self.assertTrue(all(isinstance(x, int) and x > 50 for x in rss), rss)
        # the analysis accepts the merged directories (mock folders only in this pipeline test)
        rep = AN.analyse(man, {"a1": paths.run_dirs("a1-"), "m_own": paths.run_dirs("p-m_own-"), "m_plc": paths.run_dirs("p-m_plc-")}, B=50, allow_mock=True)
        self.assertTrue(rep["pipeline_test_only"])
        self.assertEqual(rep["arms"]["m_own"], len(meas))
        shas = set()
        for d in paths.run_dirs(""):
            with open(os.path.join(d, "trace", "calls.jsonl")) as f:
                shas |= {json.loads(l)["tools_sha"] for l in f if l.strip()}
        self.assertEqual(len(shas), 1)
        self.assertEqual(LC.changes(live_before, LC.snapshot()), [])      # AUTH-086 (audit S5)
        print(f"\nreal harness under the driver: {len(att)} harness runs, peak RSS per process {sorted(set(rss))} MB", file=sys.stderr)


if __name__ == "__main__":
    unittest.main()
