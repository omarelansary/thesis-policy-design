"""Tests of the run-driver copy v5_pilot_mp.py and its generator (components 4 to 6 together). No model request, no key, no network.
Static and refusal tests run anywhere. The mock run (class MockRunTests) needs the AppWorld install of ~/r3-work (train/dev only), runs ONE process at a
time under `nice`, and is skipped when the install is absent. Run: python3 -I test_mp_harness.py"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
MP = os.path.dirname(HERE)
sys.path.insert(0, MP)
import mp_livecheck as LC  # noqa: E402
import make_harness as MH  # noqa: E402
import mp_assign as A  # noqa: E402
import mp_data as D  # noqa: E402
import mp_seed_rules as R  # noqa: E402
import mp_store as S  # noqa: E402
import mp_tasks as T  # noqa: E402

HARNESS = os.path.join(MP, "v5_pilot_mp.py")
VENV_PY = os.path.expanduser("~/r3-work/venv/bin/python")
AW_ROOT = os.path.expanduser("~/r3-work/aw-root")


def rj(path):
    with open(path) as f:
        return json.load(f)


def run(args, py=sys.executable, env=None, timeout=900, cwd=None):
    e = {k: v for k, v in os.environ.items() if k not in ("OPENROUTER_API_KEY", "SCADS_API_KEY", "OPENAI_API_KEY")}
    e.update(env or {})
    r = subprocess.run(["nice", "-n", "19", py, "-B", HARNESS] + args, capture_output=True, text=True, timeout=timeout, env=e, cwd=cwd or tempfile.mkdtemp())
    return r.returncode, r.stdout + r.stderr


class StaticTests(unittest.TestCase):
    def test_the_file_is_what_its_generator_makes(self):
        out, srcsha = MH.build()
        with open(HARNESS) as f:
            self.assertEqual(f.read(), out)
        self.assertIn(srcsha, out.split("\n", 2)[1])
        self.assertEqual(hashlib.sha256(open(MH.SRC, "rb").read()).hexdigest(), srcsha)

    def test_every_hunk_applies_exactly_once_and_a_changed_source_is_refused(self):
        with open(MH.SRC) as f:
            src = f.read()
        hs = MH.hunks(src)
        self.assertGreaterEqual(len(hs), 20)
        text = src
        for name, old, new in hs:
            self.assertEqual(text.count(old), 1, name)
            text = text.replace(old, new)
        broken = src.replace("ap.add_argument(\"--provider\", default=\"GMICloud\")", "ap.add_argument(\"--provider\", default=\"Other\")")
        with self.assertRaises(AssertionError):
            t2 = broken
            for name, old, new in MH.hunks(broken):
                assert t2.count(old) == 1, name
                t2 = t2.replace(old, new)

    def test_the_frozen_files_are_untouched(self):
        """Every file of the freeze manifest has its frozen hash, and the files the plan forbids editing are unchanged against HEAD (git must succeed)."""
        repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(MP))))
        man = rj(os.path.join(repo, "design/package-v5/inputs/rq/freeze/MANIFEST.json"))
        checked = 0
        for path, want in man["frozen_files"].items():
            full = os.path.join(repo, path)
            if os.path.exists(full):
                with open(full, "rb") as f:
                    self.assertEqual(hashlib.sha256(f.read()).hexdigest(), want, path)
                checked += 1
        self.assertGreaterEqual(checked, 10)
        paths = ["design/package-v5/tools/v5_policy.py", "design/package-v5/tools/v5_pilot_gb.py", "design/package-v5/tools/fixed_surface", "design/package-v5/tools/rq",
                 "design/package-v5/inputs/rq/freeze", "config"]
        r = subprocess.run(["git", "diff", "--quiet", "HEAD", "--"] + paths, capture_output=True, text=True, cwd=repo)
        self.assertEqual(r.returncode, 0, msg=r.stderr)                 # 0 = no difference; 1 = differs; anything else = git failed

    def test_the_offline_guards_are_wired_in_the_generated_source(self):
        with open(HARNESS) as f:
            code = f.read()
        self.assertIn("args = ap.parse_args()\nif args.mock or args.dry_run:\n    MPN.block_network()", code)
        self.assertLess(code.index("MPN.block_network()"), code.index("import appworld_agents"))      # before AppWorld and the HTTP client are imported
        self.assertIn("MPS.verify_messages(ckw.get(\"messages\") or [], CUR[\"inj\"])", code)
        self.assertIn("MPB.guard(total, max(args.reserve, _est_guard), args.hard_cap, n_done, args.max_requests_total)", code)

    def test_the_source_never_names_held_out_data_or_prints_the_key(self):
        with open(HARNESS) as f:
            code = f.read()
        body = "\n".join(l for l in code.split("\n") if not l.lstrip().startswith("#"))
        self.assertNotIn("aw-root-tn", body)
        self.assertNotIn("test_normal.txt", body)
        self.assertNotIn("test_challenge.txt", body)
        for m in re.finditer(r"_KEY", body):
            line = body[body.rfind("\n", 0, m.start()) + 1: body.find("\n", m.start())]
            self.assertNotRegex(line, r"print\(|log\(|f\"|f'|\.write\(|json\.dump", msg=line)       # the key is only read, popped and handed to the client
        self.assertIn('os.environ.pop(args.key_env, None)', body)

    def test_arms(self):
        rc, out = run(["--help"])
        for a in ("a1", "m_own", "m_plc", "m_rand", "m_orac", "m_gate"):
            self.assertIn(a, out)
        self.assertNotIn("a1m,", out)                                       # the old seed-in-array arm cannot be selected
        flat = out.replace("\n", " ")
        for a in set(R.ARMS) | set(R.OPTIONAL_ARMS):
            self.assertIn(a, flat)


class RefusalTests(unittest.TestCase):
    """Every refusal happens before a run folder or a ledger is created (nothing was run)."""

    def tf(self, tasks=("82e2fac_1",), extra=None):
        p = os.path.join(tempfile.mkdtemp(), "tasks.json")
        with open(p, "w") as f:
            json.dump({"tasks": list(tasks), **(extra or {})}, f)
        return p

    def refuse(self, args, expect, env=None):
        rc, out = run(args, env=env)
        self.assertNotEqual(rc, 0, msg=out)
        self.assertIn(expect, out)
        self.assertNotIn("run ", out.split("nothing was run")[-1])
        return out

    def test_live_needs_a_go_file(self):
        self.refuse(["--tag", "t", "--arm", "a1", "--model", "m", "--task-file", self.tf(), "--price", "1,1,1"], "--go-file", env={"OPENROUTER_API_KEY": "sk-test-not-real"})

    def test_a_go_of_the_build_row_is_refused(self):
        go = os.path.join(tempfile.mkdtemp(), "go.json")
        tf = self.tf()
        with open(go, "w") as f:
            json.dump({"phase": True, "auth": "AUTH-082", "model": "m", "provider": "Inferact vLLM", "base_url": "https://openrouter.ai/api/v1", "arms": ["a1"],
                       "report_at": 20.0, "hard_cap": 35.0, "expires": "2099-01-01", "task_file_sha256": hashlib.sha256(open(tf, "rb").read()).hexdigest()}, f)
        out = self.refuse(["--tag", "t", "--arm", "a1", "--model", "m", "--task-file", tf, "--go-file", go, "--price", "1,1,1"], "REFUSED by the live gate", env={"OPENROUTER_API_KEY": "sk-test-not-real"})
        self.assertIn("never admits a live run", out)
        self.assertNotIn("sk-test-not-real", out)

    def test_a_go_for_a_row_nobody_wrote_and_the_live_only_options(self):
        go = os.path.join(tempfile.mkdtemp(), "go.json")
        tf = self.tf()
        with open(go, "w") as f:
            json.dump({"phase": True, "auth": "AUTH-999", "model": "m", "provider": "Inferact vLLM", "base_url": "https://openrouter.ai/api/v1", "arms": ["a1"],
                       "report_at": 20.0, "hard_cap": 35.0, "expires": "2099-01-01"}, f)
        out = self.refuse(["--tag", "t", "--arm", "a1", "--model", "m", "--task-file", tf, "--go-file", go, "--price", "1,1,1", "--runs-root", "/tmp/x",
                           "--dump-requests"], "REFUSED by the live gate", env={"OPENROUTER_API_KEY": "sk-test-not-real"})
        for expect in ("not a row of ops/AUTHORIZATIONS.md", "--runs-root", "--dump-requests", "max_requests_total", "harness_sha256", "price"):
            self.assertIn(expect, out)

    def test_helper_modes_need_a_go_too(self):
        for flag in ("--init-ledger", "--credit", "--funds"):
            self.refuse([flag], "--go-file", env={"OPENROUTER_API_KEY": "sk-test-not-real"})

    def test_caps(self):
        self.refuse(["--tag", "t", "--arm", "a1", "--model", "m", "--mock", "--task-file", self.tf(), "--hard-cap", "36"], "hard cap")
        self.refuse(["--tag", "t", "--arm", "a1", "--model", "m", "--mock", "--task-file", self.tf(), "--hard-cap", "0"], "positive")
        self.refuse(["--tag", "t", "--arm", "a1", "--model", "m", "--mock", "--task-file", self.tf(), "--report-at", "36"], "hard cap")
        self.refuse(["--tag", "t", "--arm", "a1", "--model", "m", "--mock", "--task-file", self.tf(), "--hard-cap", "10", "--report-at", "11"], "report level")

    def test_seed_plan_rules(self):
        self.refuse(["--tag", "t", "--arm", "m_own", "--model", "m", "--mock", "--task-file", self.tf()], "--seed-plan and --seed-plan-sha256 are required")
        self.refuse(["--tag", "t", "--arm", "a1", "--model", "m", "--mock", "--task-file", self.tf(), "--seed-plan", "x.json", "--seed-plan-sha256", "00"], "a1 takes no seed plan")
        self.refuse(["--tag", "t", "--arm", "m_own", "--model", "m", "--mock", "--task-file", self.tf(), "--seed-plan", "/nonexistent.json", "--seed-plan-sha256", "00"], "REFUSED: task file or seed plan")

    def test_surface_note_and_missing_task_file(self):
        self.refuse(["--tag", "t", "--arm", "a1", "--model", "m", "--mock", "--task-file", self.tf(), "--surface-note"], "--surface-note is not used")
        self.refuse(["--tag", "t", "--arm", "a1", "--model", "m", "--mock"], "--task-file is required")

    @unittest.skipUnless(os.path.isdir(AW_ROOT), "no AppWorld install")
    def test_a_task_outside_train_and_dev_is_refused(self):
        rc, out = run(["--tag", "t", "--arm", "a1", "--model", "m", "--mock", "--task-file", self.tf(["not_a_task_1"]), "--runs-root", tempfile.mkdtemp(),
                       "--ledger", os.path.join(tempfile.mkdtemp(), "l.jsonl")])
        self.assertNotEqual(rc, 0)
        self.assertIn("train or dev tasks", out)


@unittest.skipUnless(os.path.exists(VENV_PY) and os.path.isdir(AW_ROOT), "the AppWorld install of ~/r3-work is absent")
class MockRunTests(unittest.TestCase):
    """The mock agent on the real train/dev environment: no key, no network, no request. One process at a time."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.tasks = D.load_tasks(AW_ROOT)
        man = A.generate(cls.tasks, "B2", {"beta": 4.0}, 4, 3, 7)
        man["manifest_sha256"] = D.sha256_bytes(D.canonical(man))
        cls.man = man
        # a SYNTHETIC store (gold needs of each user's earlier sessions) only to give the seed rules something to offer; nothing about real runs
        users = {}
        for u in man["users"]:
            users[u["user"]] = [{"k": s["k"], "task": s["task"], "scenario": s["scenario"], "included": True, "tools": sorted(cls.tasks[s["task"]]["need"], key=D.api_key)} for s in u["sessions"]]
        stores = {"gate": "any", "store_sha256": "s" * 64, "users": users}
        cat = sorted({a for v in cls.tasks.values() for a in v["need"]}, key=D.api_key)
        plan = R.plan_seeds(man, stores, cls.tasks, cat, m=3, arms={**R.ARMS, "m_gate": R.OPTIONAL_ARMS["m_gate"]}, seed=1)
        cls.plan_path = os.path.join(cls.tmp, "plan.json")
        cls.plan_sha = D.write_hashed(cls.plan_path, plan, "seeds_sha256")
        # two sessions of k = 1 that really get a block under m_own (a user whose first task needs non-core tools)
        cls.pick = []
        for r in plan["sessions"]:
            if r["k"] == 1 and r["offers"]["m_own"] and len(cls.pick) < 2:
                cls.pick.append(r)
        assert len(cls.pick) == 2, "the fixture needs two seeded sessions"
        cls.tf = os.path.join(cls.tmp, "tasks.json")
        with open(cls.tf, "w") as f:
            json.dump({"kind": "pilot-P task file", "manifest_sha256": man["manifest_sha256"], "tasks": [r["task"] for r in cls.pick], "k": {r["task"]: 1 for r in cls.pick}}, f)
        cls.runs = os.path.join(cls.tmp, "runs")

    def go(self, tag, arm, extra=(), expect_rc=0):
        d = os.path.join(self.runs, tag)
        if os.path.isdir(d):                                                  # each mock run is made once per class (a tag is never reused)
            return d
        args = ["--tag", tag, "--arm", arm, "--model", "mock/model", "--mock", "--task-file", self.tf, "--runs-root", self.runs, "--dump-requests",
                "--ledger", os.path.join(self.tmp, "ledger.jsonl")] + list(extra)
        if arm != "a1":
            args += ["--seed-plan", self.plan_path, "--seed-plan-sha256", self.plan_sha]
        rc, out = run(args, py=VENV_PY, timeout=1800)
        self.assertEqual(rc, expect_rc, msg=out[-3000:])
        return os.path.join(self.runs, tag)

    def lines(self, path):
        with open(path) as f:
            return [json.loads(l) for l in f if l.strip()]

    def test_mock_runs_are_byte_stable_against_a1(self):
        a1 = self.go("mock-a1", "a1")
        mo = self.go("mock-own", "m_own")
        ra, rs = self.lines(os.path.join(a1, "trace", "requests.jsonl")), self.lines(os.path.join(mo, "trace", "requests.jsonl"))
        ca, cs = self.lines(os.path.join(a1, "trace", "calls.jsonl")), self.lines(os.path.join(mo, "trace", "calls.jsonl"))
        self.assertEqual(len(ra), len(rs))
        by_task = {}
        for x in ra:
            by_task.setdefault(x["task"], []).append(x)
        seen_block = 0
        for task, reqs in by_task.items():
            seeded = [x for x in rs if x["task"] == task]
            self.assertEqual(len(reqs), len(seeded), task)
            offers = next(r["offers"]["m_own"] for r in self.pick if r["task"] == task)
            for x, y in zip(reqs, seeded):                                   # every request, not only the first
                self.assertEqual(x["n_tools"], 17)
                self.assertEqual(y["n_tools"], 17)
                self.assertEqual(len(x["messages"]), len(y["messages"]))
                head = len(x["messages"]) - 1 if x is reqs[0] else None
                # request 1: the seeded body equals A1's with the block removed
                if x is reqs[0]:
                    last_a, last_s = x["messages"][-1]["content"], y["messages"][-1]["content"]
                    self.assertEqual(x["messages"][:-1], y["messages"][:-1])
                    self.assertTrue(last_s.endswith(last_a))
                    block = last_s[: len(last_s) - len(last_a) - len("\n\n")]
                    self.assertEqual(last_s, block + "\n\n" + last_a)
                    self.assertTrue(block.startswith("Tools you used in earlier sessions"))
                    for name in offers:
                        self.assertIn(f'"name": "{name}"', block)
                    seen_block += 1
            ta = [c["tools_sha"] for c in ca if c["task"] == task]
            ts = [c["tools_sha"] for c in cs if c["task"] == task]
            self.assertEqual(ta, ts)                                         # the tools array is A1's on every request
            self.assertEqual({c["prefix_sha"] for c in ca if c["task"] == task}, {c["prefix_sha"] for c in cs if c["task"] == task})
        self.assertEqual(seen_block, 2)
        self.assertTrue(all(c["n_seeds"] == 0 for c in ca))
        self.assertTrue(any(c["n_seeds"] > 0 and c["seed_chars"] > 0 for c in cs))

    def test_every_arm_keeps_a1s_array_and_messages(self):
        """Plan component 4/5 acceptance: tools_sha equals A1's for every arm and task; the messages equal A1's except for the block."""
        a1 = self.go("mock-a1", "a1")
        ra, ca = self.lines(os.path.join(a1, "trace", "requests.jsonl")), self.lines(os.path.join(a1, "trace", "calls.jsonl"))
        blocks = 0
        for arm in ("m_own", "m_gate", "m_plc", "m_rand", "m_orac"):
            d = self.go("mock-" + arm, arm)
            rs, cs = self.lines(os.path.join(d, "trace", "requests.jsonl")), self.lines(os.path.join(d, "trace", "calls.jsonl"))
            self.assertEqual(len(ra), len(rs), arm)
            self.assertEqual([c["tools_sha"] for c in ca], [c["tools_sha"] for c in cs], arm)
            for x, y in zip(ra, rs):
                offers = next(r["offers"][arm] for r in self.pick if r["task"] == x["task"])
                diff = [i for i, (m1, m2) in enumerate(zip(x["messages"], y["messages"])) if m1 != m2]
                self.assertEqual(len(x["messages"]), len(y["messages"]), arm)
                if not offers:
                    self.assertEqual(diff, [], arm)                                # no seed: the request is A1's, byte for byte
                    continue
                first = x is next(q for q in ra if q["task"] == x["task"])
                if first:
                    self.assertEqual(len(diff), 1, (arm, diff))                    # request 1: exactly one message differs, and it is the task message
                else:                                                              # later requests: the mock's scripted calls differ with the seeds (by design); the head does not
                    self.assertEqual(diff[0], next(i for i, (m1, m2) in enumerate(zip(ra[0]["messages"], rs[0]["messages"])) if m1 != m2))
                la, ls = x["messages"][diff[0]]["content"], y["messages"][diff[0]]["content"]
                self.assertTrue(ls.endswith("\n\n" + la) and ls.startswith("Tools you used in earlier sessions"), arm)
                self.assertEqual(x["messages"][diff[0]]["role"], "user")
                blocks += 1
        self.assertGreater(blocks, 0)

    def test_l1_every_ok_request_carries_the_providers_usage_object_verbatim(self):
        for tag, arm in (("mock-a1", "a1"), ("mock-own", "m_own")):
            rows = self.lines(os.path.join(self.go(tag, arm), "trace", "calls.jsonl"))
            ok = [r for r in rows if r.get("status") == "ok"]
            self.assertTrue(ok)
            for r in ok:
                self.assertIsInstance(r.get("usage"), dict, r)
                self.assertEqual(r["usage"].get("prompt_tokens"), r["prompt"])         # the extracted fields come from this object
                self.assertEqual(r["usage"].get("completion_tokens"), r["completion"])

    def test_logs_carry_the_seed_fields_and_the_store_reads_the_a1_run(self):
        a1 = self.go("mock-a1", "a1")
        mo = self.go("mock-own", "m_own")
        st = rj(os.path.join(mo, "stats.json"))
        self.assertEqual(st["meta"]["arm"], "m_own")
        self.assertEqual(st["meta"]["seed_plan_sha256"], self.plan_sha)
        self.assertTrue(st["meta"]["mock"])
        for r in self.pick:
            rec = st["tasks"][r["task"]]
            self.assertEqual(rec["seeds"], sorted(r["offers"]["m_own"]))
            self.assertEqual(rec["n_seeds"], len(r["offers"]["m_own"]))
            self.assertEqual(rec["seed_k"], 1)
            self.assertGreater(rec["block_chars"], 0)
            self.assertIn("recall_search", rec)
            self.assertEqual(rec["seeds_dropped"], [])
            # audit B1: the mock runs the first seed once through tools__call (counted) and once by its own name (refused, not counted)
            self.assertEqual(rec["seeds_called"], [rec["seeds"][0]])
            self.assertEqual(rec["surface"]["direct_attempts"], 1)
            ev = [e for e in self.lines(os.path.join(mo, "events.jsonl")) if e["task"] == r["task"] and e.get("route") == "run"]
            self.assertIn(rec["seeds"][0], [e["inner"] for e in ev])           # the store builder's source agrees: events.jsonl names the inner tool
            self.assertEqual(rec["surface"]["undiscovered_calls"], 0)
        sa = rj(os.path.join(a1, "stats.json"))
        for t in sa["tasks"].values():
            self.assertEqual(t["seeds"], [])
            self.assertIsNone(t["block_sha256"])
        # component 2 reads this harness's A1 run directory (arm a1) and refuses the seeded one
        self.assertTrue(S.read_run_dir(a1, "a1"))
        with self.assertRaises(S.StoreError):
            S.read_run_dir(mo, "a1")

    def stopped(self, d):
        return rj(os.path.join(d, "stats.json")).get("stopped", "")

    def test_the_hard_cap_stops_the_run(self):
        led = os.path.join(tempfile.mkdtemp(), "ledger.jsonl")                          # a ledger of its own: the others hold the spend of the other mock runs
        d = self.go("mock-cap", "a1", ["--hard-cap", "0.105", "--report-at", "0.1", "--ledger", led], expect_rc=3)       # 0.105 - reserve 0.10 leaves half a cent of spend
        self.assertIn("HARD CAP", self.stopped(d))
        n = len(self.lines(os.path.join(d, "trace", "calls.jsonl")))
        self.assertTrue(1 <= n <= 4, n)                                                # the run was cut short, after at least one request
        import mp_budget as B
        self.assertLessEqual(B.ledger_total(os.path.join(os.path.dirname(led), "ledger-mock.jsonl")), 0.105)

    def test_the_request_counter_stops_the_run(self):
        led = os.path.join(tempfile.mkdtemp(), "ledger.jsonl")
        d = self.go("mock-count", "a1", ["--max-requests-total", "2", "--ledger", led], expect_rc=3)
        self.assertIn("request counter reached 2 of 2", self.stopped(d))
        self.assertEqual(len(self.lines(os.path.join(d, "trace", "calls.jsonl"))), 2)

    def test_a_spend_anomaly_stops_the_run(self):
        d = self.go("mock-anomaly", "a1", ["--mock-fault", "cost_zero"], expect_rc=3)
        self.assertIn("spend anomaly", self.stopped(d))

    def test_a_mutant_that_changes_the_head_after_the_block_is_stopped_by_the_request_check(self):
        """The in-harness check fires: a scratch copy of the harness (the repository is not touched) edits the system message after the block is placed."""
        import shutil
        scr = tempfile.mkdtemp()
        top = os.path.join(scr, "a", "b", "c")
        os.makedirs(top)
        shutil.copytree(MP, os.path.join(top, "mp"), ignore=shutil.ignore_patterns("__pycache__", "tests"))
        os.symlink(os.path.dirname(os.path.dirname(os.path.dirname(MP))), os.path.join(scr, "design"))      # WS = scr; WS/design/package-v5/tools/fixed_surface resolves
        h = os.path.join(top, "mp", "v5_pilot_mp.py")
        with open(h) as f:
            code = f.read()
        key = "seed_chars=len(self.surface.block()))\n"
        self.assertEqual(code.count(key), 1)
        with open(h, "w") as f:
            f.write(code.replace(key, key + "            self.messages[0]['content'] += ' MUTANT'\n"))
        args = ["--tag", "mut", "--arm", "m_own", "--model", "mock/model", "--mock", "--task-file", self.tf, "--runs-root", os.path.join(scr, "runs"),
                "--ledger", os.path.join(scr, "ledger.jsonl"), "--seed-plan", self.plan_path, "--seed-plan-sha256", self.plan_sha]
        e = {k: v for k, v in os.environ.items() if k not in ("OPENROUTER_API_KEY", "SCADS_API_KEY", "OPENAI_API_KEY")}
        r = subprocess.run(["nice", "-n", "19", VENV_PY, "-B", h] + args, capture_output=True, text=True, timeout=900, env=e, cwd=scr)
        self.assertEqual(r.returncode, 3, msg=(r.stdout + r.stderr)[-2000:])
        self.assertIn("the request differs from A1's outside the seed block", r.stdout + r.stderr)

    def test_fixed_script_gives_full_request_by_request_equality_modulo_the_block(self):
        """Audit S9: with the same scripted model in both arms every request of a task is A1's but for the block, which occurs once."""
        a1 = self.go("fix-a1", "a1", ["--mock-script", "fixed"])
        mo = self.go("fix-own", "m_own", ["--mock-script", "fixed"])
        ra, rs = self.lines(os.path.join(a1, "trace", "requests.jsonl")), self.lines(os.path.join(mo, "trace", "requests.jsonl"))
        self.assertEqual(len(ra), len(rs))
        self.assertGreater(len(ra), 8)
        per_task = {}
        for x, y in zip(ra, rs):
            self.assertEqual((x["task"], x["n_tools"]), (y["task"], y["n_tools"]))
            self.assertEqual(len(x["messages"]), len(y["messages"]))
            diff = [i for i, (m1, m2) in enumerate(zip(x["messages"], y["messages"])) if m1 != m2]
            self.assertEqual(len(diff), 1, diff)
            la, ls = x["messages"][diff[0]]["content"], y["messages"][diff[0]]["content"]
            offers = next(r["offers"]["m_own"] for r in self.pick if r["task"] == x["task"])
            self.assertEqual(ls.count("Tools you used in earlier sessions"), 1)    # the block occurs exactly once; it does not accumulate
            self.assertTrue(ls.endswith("\n\n" + la))
            for name in offers:
                self.assertIn(f'"name": "{name}"', ls)
            per_task.setdefault(x["task"], set()).add(ls[: len(ls) - len(la)])
        self.assertTrue(all(len(v) == 1 for v in per_task.values()))               # one block per task, identical on every request of that task

    def test_preflight_every_train_dev_task_takes_the_block(self):
        """Audit S5: AppWorld's own prompt rendering for all 147 train+dev tasks leaves the instruction exactly once in the final user message."""
        r = subprocess.run(["nice", "-n", "19", VENV_PY, "-B", os.path.join(MP, "mp_preflight.py")], capture_output=True, text=True, timeout=900, cwd=tempfile.mkdtemp())
        self.assertEqual(r.returncode, 0, msg=r.stdout + r.stderr)
        self.assertIn("147 train+dev tasks checked", r.stdout)
        self.assertIn("0 cannot take the block", r.stdout)

    def test_dry_run_sends_nothing_and_makes_no_call(self):
        rc, out = run(["--tag", "dry-own", "--arm", "m_own", "--model", "mock/model", "--dry-run", "--task-file", self.tf, "--runs-root", self.runs,
                       "--ledger", os.path.join(self.tmp, "ledger.jsonl"), "--seed-plan", self.plan_path, "--seed-plan-sha256", self.plan_sha], py=VENV_PY)
        self.assertEqual(rc, 0, msg=out[-2000:])
        self.assertIn("no call made", out)
        self.assertFalse(os.path.exists(os.path.join(self.runs, "dry-own", "trace", "calls.jsonl")))
        self.assertTrue(rj(os.path.join(self.runs, "dry-own", "run-meta.json"))["dry_run"])

    def test_mock_run_sends_nothing_and_leaves_no_trace_outside_its_folders(self):
        live_before = LC.snapshot()                                           # AUTH-086 (audit S5): the live folder may exist; the mock run must leave it unchanged
        self.go("mock-a1", "a1")
        self.go("mock-own", "m_own")
        self.assertEqual(LC.changes(live_before, LC.snapshot()), [])
        for name in ("mock-a1", "mock-own"):
            self.assertTrue(rj(os.path.join(self.runs, name, "run-meta.json"))["mock"])
        led = os.path.join(self.tmp, "ledger-mock.jsonl")
        with open(led) as f:
            kinds = [json.loads(l).get("kind") for l in f]
        self.assertTrue(set(kinds) <= {"init", "pending", "done"})
        self.assertEqual(kinds.count("pending"), kinds.count("done"))              # every mock request was ledgered and settled


if __name__ == "__main__":
    unittest.main(verbosity=1)
