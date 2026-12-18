"""Checkpoint 3: the end-to-end MOCK pipeline (mp_e2e_mock.py) on real train/dev tasks with the mock model, a small population. Offline: no key, no network, no spend.
One process at a time under `nice`; takes about a minute and a half; skipped when the AppWorld install is absent. Run: python3 -B -I design/package-v5/tools/mp/tests/test_mp_e2e.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, MP)
import mp_livecheck as LC  # noqa: E402
VENV_PY = os.path.expanduser("~/r3-work/venv/bin/python")
AW_ROOT = os.path.expanduser("~/r3-work/aw-root")


@unittest.skipUnless(os.path.exists(VENV_PY) and os.path.isdir(AW_ROOT), "the AppWorld install is not present")
class EndToEndMock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scratch = os.path.join(tempfile.mkdtemp(prefix="mp-e2e-"), "s")
        cls.live_before = LC.snapshot()                       # AUTH-086 (audit S5): the live folder may exist; the mock run must leave it as it was
        env = {k: v for k, v in os.environ.items() if k not in ("OPENROUTER_API_KEY", "SCADS_API_KEY", "OPENAI_API_KEY")}
        cls.r = subprocess.run(["nice", "-n", "19", VENV_PY, "-B", os.path.join(MP, "mp_e2e_mock.py"), "--scratch", cls.scratch, "--root", AW_ROOT, "--users", "2", "--n", "2"],
                               capture_output=True, text=True, env=env, timeout=1800, cwd=tempfile.mkdtemp())

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(os.path.dirname(cls.scratch), ignore_errors=True)

    def test_the_pipeline_completes_and_says_so(self):
        self.assertEqual(self.r.returncode, 0, (self.r.stdout + self.r.stderr)[-3000:])
        self.assertIn("E2E MOCK OK", self.r.stdout)
        self.assertIn("PIPELINE TEST ONLY", self.r.stdout)

    def test_every_stage_wrote_its_record_and_the_hashes_agree(self):
        with open(os.path.join(self.scratch, "e2e-summary.json")) as f:
            s = json.load(f)
        self.assertEqual(len(s["distinct_tools_sha"]), 1)
        self.assertGreater(s["seeded_task_records_with_seeds"], 0)
        self.assertEqual(s["contrasts"], ["m_orac/a1", "m_own/a1", "m_plc/a1", "m_rand/a1", "m_own/m_plc"])
        self.assertEqual(s["genlookup_fake"]["not_ok"], 0)
        with open(os.path.join(self.scratch, "manifest.json")) as f:
            man = json.load(f)
        for name, key in (("schedule.json", "manifest_sha256"), ("seed-plan.json", "manifest_sha256"), ("tautology.json", "manifest_sha256"), ("analysis.json", "manifest_sha256")):
            with open(os.path.join(self.scratch, name)) as f:
                self.assertEqual(json.load(f)[key], man["manifest_sha256"], name)

    def test_the_mock_run_left_nothing_outside_its_folder(self):
        self.assertEqual(LC.changes(self.live_before, LC.snapshot()), [])
        out = subprocess.run(["git", "-C", os.path.dirname(MP), "status", "--porcelain", "--", "inputs"], capture_output=True, text=True).stdout
        self.assertNotIn("local/runs", out)

    def test_the_script_refuses_the_live_run_folder_and_a_used_scratch(self):
        env = {k: v for k, v in os.environ.items() if k != "OPENROUTER_API_KEY"}
        before = LC.snapshot()
        r = subprocess.run([VENV_PY, "-B", os.path.join(MP, "mp_e2e_mock.py"), "--scratch", os.path.expanduser("~/r3-work/mp-pilot/x")], capture_output=True, text=True, env=env, cwd=tempfile.mkdtemp())
        self.assertIn("live run folder", r.stdout + r.stderr)
        self.assertEqual(LC.changes(before, LC.snapshot()), [])
        r = subprocess.run([VENV_PY, "-B", os.path.join(MP, "mp_e2e_mock.py"), "--scratch", self.scratch], capture_output=True, text=True, env=env, cwd=tempfile.mkdtemp())
        self.assertIn("new or empty", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
