"""INT-T-157 add-on tests: the arms m_all (every earlier tool of the user, no cap) and m_plc_all (its matched placebo), the search log, the block sizes.
Rules and sizes on the synthetic data root; the harness copy runs with the MOCK model (no key, no network, no request), one process at a time under `nice`.
Run: python3 -B -I test_mp_manyseeds.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
MP = os.path.dirname(HERE)
sys.path.insert(0, MP)
sys.path.insert(0, HERE)
import fixture_aw as FX  # noqa: E402
import mp_assign as A  # noqa: E402
import mp_blocks as B  # noqa: E402
import mp_data as D  # noqa: E402
import mp_seed_rules as R  # noqa: E402
import mp_surface as S  # noqa: E402
import mp_tautology as TT  # noqa: E402

HARNESS = os.path.join(MP, "v5_pilot_mp.py")
VENV_PY = os.path.expanduser("~/r3-work/venv/bin/python")
AW_ROOT = os.path.expanduser("~/r3-work/aw-root")
FAST = ["--retry-wait-s", "0", "--retry-wait-cap-s", "0"]


def lines(p):
    with open(p) as f:
        return [json.loads(x) for x in f if x.strip()]


class Rules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root, _ = FX.make_root()
        cls.tasks = D.load_tasks(root)
        man = A.generate(cls.tasks, "B2", {"beta": 8.0}, 4, 5, 3)
        man["manifest_sha256"] = D.sha256_bytes(D.canonical({k: v for k, v in man.items() if k != "manifest_sha256"}))
        cls.man = man
        cls.stores = TT.gold_stores(man, cls.tasks)
        cls.cat = sorted({a for v in cls.tasks.values() for a in v["need"]}, key=D.api_key)
        spec = {a: (R.ARMS.get(a) or R.OPTIONAL_ARMS[a]) for a in ("m_own", "m_all", "m_plc_all", "m_plc")}
        cls.plan = R.plan_seeds(man, cls.stores, cls.tasks, cls.cat, 3, spec, seed=1)

    def test_the_new_arms_are_optional_uncapped_arms(self):
        self.assertIn("m_all", R.OPTIONAL_ARMS)
        self.assertIn("m_plc_all", R.OPTIONAL_ARMS)
        self.assertEqual(sorted(R.UNCAPPED_ARMS), ["m_all", "m_plc_all"])
        self.assertNotIn("m_all", R.ARMS)                              # not a primary arm

    def test_m_all_is_every_tool_of_the_users_earlier_sessions_in_own_naive_order(self):
        seen_more_than_m = 0
        for r in self.plan["sessions"]:
            store = [e for e in self.stores["users"][r["user"]] if e["k"] < r["k"]]
            every = {a for e in store for a in e["tools"]}
            self.assertEqual(set(r["offers"]["m_all"]), every)
            self.assertEqual(len(r["offers"]["m_all"]), len(every))        # no duplicates
            self.assertEqual(r["offers"]["m_all"][:len(r["offers"]["m_own"])], r["offers"]["m_own"])       # own_naive's order; m_own is its first m
            seen_more_than_m += len(every) > 3
        self.assertGreater(seen_more_than_m, 0)

    def test_the_placebo_has_the_same_count_from_other_users_tools_when_the_pool_allows(self):
        short = 0
        for r in self.plan["sessions"]:
            n_all, plc = len(r["offers"]["m_all"]), r["offers"]["m_plc_all"]
            self.assertLessEqual(len(plc), n_all)
            short += len(plc) < n_all
            own = {a for e in self.stores["users"][r["user"]] if e["k"] < r["k"] for a in e["tools"]}
            donors = {a for u, es in self.stores["users"].items() if u != r["user"] for e in es if e["k"] < r["k"] and e["scenario"] != r["scenario"] for a in e["tools"]}
            self.assertTrue(set(plc) <= donors)                           # only tools of other users' earlier sessions outside the target scenario
        print(f"\n  m_plc_all shorter than m_all in {short} of {len(self.plan['sessions'])} sessions (the pool had fewer distinct tools)", file=sys.stderr)

    def test_the_uncapped_arms_do_not_change_the_old_arms_offers(self):
        base = R.plan_seeds(self.man, self.stores, self.tasks, self.cat, 3, {a: R.ARMS[a] for a in ("m_own", "m_plc")}, seed=1)
        for x, y in zip(base["sessions"], self.plan["sessions"]):
            self.assertEqual(x["offers"]["m_own"], y["offers"]["m_own"])
            self.assertEqual(x["offers"]["m_plc"], y["offers"]["m_plc"])

    def test_a_matched_placebo_of_m_gate_is_still_capped_at_m(self):
        spec = {a: R.OPTIONAL_ARMS[a] for a in ("m_gate", "m_plc_gate")}
        p = R.plan_seeds(self.man, self.stores, self.tasks, self.cat, 3, spec, seed=1)
        self.assertTrue(all(len(r["offers"]["m_plc_gate"]) <= 3 for r in p["sessions"]))


class Blocks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root, _ = FX.make_root()
        cls.tasks = D.load_tasks(root)
        cls.man = A.generate(cls.tasks, "B2", {"beta": 8.0}, 4, 5, 3)
        cls.man["manifest_sha256"] = D.sha256_bytes(D.canonical({k: v for k, v in cls.man.items() if k != "manifest_sha256"}))
        cls.stores = TT.gold_stores(cls.man, cls.tasks)
        names = sorted({a for v in cls.tasks.values() for a in v["need"]}, key=D.api_key) + ["supervisor__show_profile", "supervisor__complete_task"]
        cls.defs = [{"type": "function", "function": {"name": n, "description": f"Does {n.replace('__', ' ')}.", "parameters": {"type": "object", "properties": {"x": {"type": "string", "description": "an input"}}, "required": []}}} for n in names]

    def test_the_rendered_block_equals_the_surface_block(self):
        core = [d["function"]["name"] for d in self.defs if D.is_core(d["function"]["name"])]
        frozen = {d["function"]["name"]: json.dumps(d, sort_keys=True) for d in self.defs}
        seeds = [d["function"]["name"] for d in self.defs if not D.is_core(d["function"]["name"])][:5]
        surf = S.SeededSurface(self.defs, core, seeds, mode="defs", k=3, search_name=B.SEARCH, call_name=B.CALL)
        self.assertEqual(B.render_defs_block(frozen, seeds), surf.block())
        self.assertEqual(B.render_defs_block(frozen, []), "")

    def test_the_report_has_sizes_and_the_largest_block(self):
        rep, blocks = B.block_report(self.man, self.stores, self.tasks, self.defs, return_blocks=True)
        self.assertEqual(sorted(rep), ["m_all", "m_plc_all"])
        a = rep["m_all"]
        self.assertGreater(a["tools_max"], 3)
        self.assertGreaterEqual(a["chars_max"], a["chars_mean"])
        self.assertAlmostEqual(a["tokens_max_est"], a["chars_max"] / B.CHARS_PER_TOKEN)
        self.assertEqual(len(blocks["m_all"]), a["chars_max"])
        self.assertTrue(blocks["m_all"].startswith(S.HEADER_DEFS.split("{")[0]))
        self.assertEqual(a["unknown_in_catalogue"], 0)
        self.assertIn("m_all", B.fmt({"b8": rep}))


class SearchLog(unittest.TestCase):
    def test_the_scored_ranker_orders_like_the_benchmark_ranker_and_keeps_scores(self):
        defs = [{"type": "function", "function": {"name": f"app{i % 4}__{w}_{i}", "description": f"{w} the {w2} of an item number {i}", "parameters": {"type": "object", "properties": {}, "required": []}}}
                for i, (w, w2) in enumerate([("show", "profile"), ("list", "songs"), ("add", "song"), ("delete", "playlist"), ("show", "playlist"), ("search", "venmo"), ("send", "payment"), ("list", "payments")] * 3)]
        docs = defs
        base, scored = S.FS.BM25(docs), S.ScoredBM25(docs)
        for q in ["show profile", "list songs", "payment", "playlist show", "nothing matches zzz", "", "send payment venmo list"]:
            self.assertEqual(scored.rank(q), base.rank(q), q)
            sc = [s for _, s in scored.last_scored]
            self.assertEqual(sc, sorted(sc, reverse=True))
            self.assertEqual([n for n, _ in scored.last_scored], base.rank(q))

    def test_the_surface_logs_the_query_the_results_and_the_scores_and_changes_nothing_else(self):
        defs = [{"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": {}, "required": []}}} for n, d in
                [("supervisor__show_profile", "show the profile"), ("spotify__show_playlist", "show a playlist"), ("spotify__list_songs", "list songs of a playlist"), ("venmo__send_payment", "send a payment")]]
        core = ["supervisor__show_profile"]
        a = S.FS.FixedSurface(defs, core, k=3)
        b = S.SeededSurface(defs, core, [], mode="defs", k=3)
        self.assertEqual(a.tools_hash, b.tools_hash)
        for q in ["list songs playlist", "send a payment", "xyzzy"]:
            ta, tb = a._search({"query": q}), b._search({"query": q})
            self.assertEqual(ta, tb)                                           # the model sees the same text
        recs = b.search_records
        self.assertEqual([r["query"] for r in recs], ["list songs playlist", "send a payment", "xyzzy"])
        self.assertEqual([x["name"] for x in recs[0]["results"]], list(b.searches[0][1]))     # exactly the ranked list returned
        self.assertTrue(all(isinstance(x["score"], float) and x["score"] > 0 for x in recs[0]["results"]))
        self.assertEqual(recs[2]["results"], [])
        self.assertEqual(recs[2]["n_matches"], 0)
        self.assertEqual(a.searches, b.searches)
        self.assertEqual((a.no_matches, a.bad_args), (b.no_matches, b.bad_args))


@unittest.skipUnless(os.path.exists(VENV_PY) and os.path.isdir(AW_ROOT), "the AppWorld install of ~/r3-work is absent")
class Mock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.tasks = D.load_tasks(AW_ROOT)
        man = A.generate(cls.tasks, "B2", {"beta": 8.0}, 4, 4, 7)
        man["manifest_sha256"] = D.sha256_bytes(D.canonical({k: v for k, v in man.items() if k != "manifest_sha256"}))
        stores = TT.gold_stores(man, cls.tasks)
        cat = sorted({a for v in cls.tasks.values() for a in v["need"]}, key=D.api_key)
        spec = {a: (R.ARMS.get(a) or R.OPTIONAL_ARMS[a]) for a in ("m_own", "m_all", "m_plc_all")}
        plan = R.plan_seeds(man, stores, cls.tasks, cat, 3, spec, seed=1)
        cls.pick = [r for r in plan["sessions"] if len(r["offers"]["m_all"]) > 3 and r["offers"]["m_plc_all"]][:2]
        assert len(cls.pick) == 2, "no session with more than 3 earlier tools"
        cls.plan_path = os.path.join(cls.tmp, "plan.json")
        cls.plan_sha = D.write_hashed(cls.plan_path, plan, "seeds_sha256")
        cls.tf = os.path.join(cls.tmp, "tasks.json")
        with open(cls.tf, "w") as f:
            json.dump({"kind": "pilot-P task file", "manifest_sha256": man["manifest_sha256"], "tasks": [r["task"] for r in cls.pick], "k": {r["task"]: r["k"] for r in cls.pick}}, f)

    def go(self, arm, script):
        scratch = tempfile.mkdtemp()
        runs = os.path.join(scratch, "runs")
        args = ["--tag", "t", "--arm", arm, "--model", "mock/model", "--mock", "--task-file", self.tf, "--runs-root", runs, "--ledger", os.path.join(scratch, "ledger.jsonl"),
                "--mock-script", script] + FAST
        if arm != "a1":
            args += ["--seed-plan", self.plan_path, "--seed-plan-sha256", self.plan_sha]
        e = {k: v for k, v in os.environ.items() if k not in ("OPENROUTER_API_KEY", "SCADS_API_KEY", "OPENAI_API_KEY")}
        r = subprocess.run(["nice", "-n", "19", VENV_PY, "-B", HARNESS] + args, capture_output=True, text=True, timeout=1800, env=e, cwd=tempfile.mkdtemp())
        self.assertEqual(r.returncode, 0, msg=(r.stdout + r.stderr)[-3000:])
        return os.path.join(runs, "t")

    def test_m_all_offers_every_seed_without_the_cap_and_the_search_is_logged(self):
        d = self.go("m_all", "discover")
        with open(os.path.join(d, "stats.json")) as f:
            st = json.load(f)
        for r in self.pick:
            rec = st["tasks"][r["task"]]
            self.assertIsNone(rec["exception"])
            self.assertEqual(sorted(rec["seeds"]), sorted(r["offers"]["m_all"]))          # all of them, not the first 3
            self.assertEqual(rec["seeds_offered"], len(r["offers"]["m_all"]))
            self.assertGreater(rec["seeds_offered"], 3)
        sl = lines(os.path.join(d, "trace", "searches.jsonl"))
        self.assertEqual({x["task"] for x in sl}, {r["task"] for r in self.pick})
        for x in sl:
            self.assertEqual(x["arm"], "m_all")
            self.assertIsInstance(x["request"], int)
            self.assertGreaterEqual(x["request"], 1)
            self.assertTrue(x["query"])
            self.assertTrue(x["results"])
            self.assertTrue(all(set(y) == {"name", "score"} for y in x["results"]))
            self.assertEqual(len(x["result_sha256"]), 64)
        # the log agrees with the event log: the same number of searches, and the returned names are the logged names
        ev = [e for e in lines(os.path.join(d, "events.jsonl")) if e.get("route") == "search"]
        self.assertEqual(len(ev), len(sl))
        self.assertEqual([e["returned"] for e in ev], [len(x["results"]) for x in sl])

    def test_the_placebo_arm_offers_its_matched_count_and_a1_logs_searches_too(self):
        d = self.go("m_plc_all", "arm")
        with open(os.path.join(d, "stats.json")) as f:
            st = json.load(f)
        for r in self.pick:
            rec = st["tasks"][r["task"]]
            self.assertEqual(sorted(rec["seeds"]), sorted(r["offers"]["m_plc_all"]))
            self.assertIsNone(rec["exception"])
        d1 = self.go("a1", "discover")
        sl = lines(os.path.join(d1, "trace", "searches.jsonl"))
        self.assertTrue(sl)
        self.assertTrue(all(x["arm"] == "a1" for x in sl))                                     # the baseline arm is logged too: the L2 replay needs it


if __name__ == "__main__":
    unittest.main()
