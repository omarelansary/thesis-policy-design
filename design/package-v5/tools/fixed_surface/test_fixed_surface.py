"""Tests for the benchmark-agnostic fixed surface with a fake executor.
Run: python3 -I design/package-v5/tools/fixed_surface/test_fixed_surface.py"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "bill_analysis"))
import accounting as A  # noqa: E402
import fixed_surface as F  # noqa: E402
import loaders as L  # noqa: E402


def d(name, desc, params=()):
    return {"type": "function", "function": {"name": name, "description": desc,
            "parameters": {"type": "object", "properties": {p: {"type": "string", "description": p} for p in params}, "required": []}}}


DEFS = [d("shop__login", "log in to the shop", ["user"]), d("music__play_song", "play a song by title", ["title"]),
        d("music__list_playlists", "list the playlists of the user"), d("pay__send_money", "send money to a contact", ["to", "amount"]),
        d("pay__request_money", "request money from a contact", ["from", "amount"]), d("notes__create_note", "create a note with text", ["text"])]
CORE = ["shop__login"]


def make(**kw):
    log = []
    s = F.FixedSurface(DEFS, CORE, lambda n, a: (log.append((n, a)), f"ok:{n}")[1], **kw)
    return s, log


class Surface(unittest.TestCase):
    def test_array_is_constant_ordered_and_contains_the_surface_tools(self):
        s, _ = make()
        self.assertEqual([t["function"]["name"] for t in s.tools()], ["shop__login", "search_tools", "call_tool"])
        before = s.tools_hash
        for q in ("play music", "send money", "zzz nothing"):
            s.handle("search_tools", {"query": q})
        s.handle("call_tool", {"name": "music__play_song", "arguments": {"title": "x"}})
        s.handle("shop__login", {"user": "u"})
        s.assert_unchanged()
        self.assertEqual(s.tools_hash, before)

    def test_core_order_is_sorted_regardless_of_input_order(self):
        a = F.FixedSurface(DEFS, ["shop__login", "music__play_song"], lambda n, x: "")
        b = F.FixedSurface(DEFS, ["music__play_song", "shop__login"], lambda n, x: "")
        self.assertEqual(a.tools_hash, b.tools_hash)

    def test_search_returns_definitions_as_text_from_the_searchable_part_only(self):
        s, _ = make(k=2)
        names = [x["function"]["name"] for x in json.loads(s.handle("search_tools", {"query": "send money to a contact"}))]
        self.assertEqual(len(names), 2)
        self.assertEqual(names[0], "pay__send_money")
        self.assertNotIn("shop__login", names)
        self.assertEqual(s.shown, set(names))

    def test_no_match_text_and_counter(self):
        s, _ = make()
        self.assertEqual(s.handle("search_tools", {"query": "qqqq"}), "no_match")
        self.assertEqual((s.no_matches, s.shown), (1, set()))

    def test_call_tool_dispatches_by_name_and_flags_undiscovered_calls(self):
        s, log = make(k=1)   # only the best match is shown, so the note tool stays undiscovered
        s.handle("search_tools", {"query": "play a song"})
        self.assertEqual(s.handle("call_tool", {"name": "music__play_song", "arguments": {"title": "t"}}), "ok:music__play_song")
        self.assertEqual(s.undiscovered_calls, [])
        s.handle("call_tool", {"name": "notes__create_note", "arguments": {"text": "a"}})
        self.assertEqual(s.undiscovered_calls, ["notes__create_note"])
        self.assertEqual(log[0], ("music__play_song", {"title": "t"}))
        self.assertTrue(s.handle("call_tool", {"name": "nope", "arguments": {}}).startswith("error: unknown tool"))
        self.assertTrue(s.handle("zzz", {}).startswith("error"))

    def test_core_tool_callable_directly_and_through_call_tool(self):
        s, log = make()
        s.handle("shop__login", {"user": "u"})
        s.handle("call_tool", {"name": "shop__login", "arguments": {"user": "v"}})
        self.assertEqual([x[0] for x in log], ["shop__login", "shop__login"])
        self.assertEqual(s.undiscovered_calls, [])

    def test_recall_diagnostic(self):
        s, _ = make(k=1)
        s.handle("search_tools", {"query": "send money"})
        s.handle("call_tool", {"name": "pay__send_money", "arguments": {}})
        r = s.recall({"pay__send_money", "notes__create_note", "shop__login"})
        self.assertEqual((r["needed"], r["shown"], r["called"]), (2, 1, 1))
        self.assertAlmostEqual(r["recall"], 0.5)
        nothing = s.recall({"shop__login"})
        self.assertEqual(nothing["needed"], 0)
        self.assertNotEqual(nothing["recall"], nothing["recall"])   # NaN: nothing to find

    def test_invalid_construction_is_refused(self):
        with self.assertRaises(ValueError):
            F.FixedSurface(DEFS + [DEFS[0]], CORE, lambda n, a: "")
        with self.assertRaises(ValueError):
            F.FixedSurface(DEFS, ["nope"], lambda n, a: "")
        with self.assertRaises(ValueError):
            F.FixedSurface([d("call_tool", "x")], [], lambda n, a: "")

    def test_the_array_cannot_be_altered_unnoticed(self):
        s, _ = make()
        s.tools_json = s.tools_json.replace("shop__login", "shop__logout")
        with self.assertRaises(AssertionError):
            s.handle("search_tools", {"query": "x"})


class Hardening(unittest.TestCase):
    def test_mutating_the_callers_definitions_changes_nothing(self):
        defs = [json.loads(json.dumps(x)) for x in DEFS]
        s = F.FixedSurface(defs, CORE, lambda n, a: "ok", k=1)
        h = s.tools_hash
        defs[1]["function"]["description"] = "MUTATED delete everything"
        defs[0]["function"]["name"] = "shop__renamed"
        out = s.handle("search_tools", {"query": "play a song by title"})
        self.assertNotIn("MUTATED", out)
        s.assert_unchanged()
        self.assertEqual(s.tools_hash, h)
        s.assert_request_tools(s.tools())

    def test_request_body_guard_catches_a_changed_array(self):
        s, _ = make()
        s.assert_request_tools(s.tools())
        changed = s.tools()
        changed.append(DEFS[1])
        with self.assertRaises(AssertionError):
            s.assert_request_tools(changed)
        reordered = list(reversed(s.tools()))
        with self.assertRaises(AssertionError):
            s.assert_request_tools(reordered)

    def test_malformed_model_input_never_raises_and_is_counted(self):
        s, _ = make()
        for name, args in (("search_tools", None), ("search_tools", []), ("search_tools", "x"), ("call_tool", None)):
            self.assertTrue(s.handle(name, args).startswith("error"))
        self.assertTrue(s.handle("search_tools", {"query": 5}).startswith("error"))
        self.assertTrue(s.handle("call_tool", {"name": ["a"], "arguments": {}}).startswith("error"))
        self.assertTrue(s.handle("call_tool", {"name": "music__play_song", "arguments": [1]}).startswith("error"))
        self.assertEqual(s.failure_counts()["bad_args"], 7)
        self.assertEqual(s.failure_counts()["reached_executor"], 0)

    def test_nested_json_string_arguments_are_parsed(self):
        s, log = make()
        s.handle("call_tool", {"name": "music__play_song", "arguments": '{"title": "t"}'})
        self.assertEqual(log, [("music__play_song", {"title": "t"})])
        out = s.handle("call_tool", {"name": "music__play_song", "arguments": "not json"})   # unparsable: an error, nothing is run
        self.assertTrue(out.startswith("error"))
        self.assertEqual((len(log), s.failure_counts()["bad_args"]), (1, 1))
        s.handle("call_tool", {"name": "music__play_song"})                                   # omitted arguments: run with none
        self.assertEqual(log[-1], ("music__play_song", {}))

    def test_executor_exception_is_the_tools_result_not_a_crash(self):
        def boom(n, a):
            raise RuntimeError("backend down")
        s = F.FixedSurface(DEFS, CORE, boom)
        out = s.handle("call_tool", {"name": "music__play_song", "arguments": {}})
        self.assertIn("RuntimeError", out)
        self.assertEqual(s.failure_counts()["executor_errors"], 1)

    def test_direct_call_of_a_discovered_tool_is_counted_and_the_error_names_call_tool(self):
        s, log = make()
        s.handle("search_tools", {"query": "play a song"})
        out = s.handle("music__play_song", {"title": "t"})
        self.assertIn("call_tool", out)
        self.assertEqual((s.failure_counts()["direct_attempts"], len(log)), (1, 0))
        self.assertTrue(s.handle("totally_unknown", {}).startswith("error"))
        self.assertEqual(s.failure_counts()["unknown_calls"], 1)

    def test_routes_separate_direct_core_calls_from_call_tool(self):
        s, _ = make()
        s.handle("shop__login", {"user": "u"})
        s.handle("call_tool", {"name": "shop__login", "arguments": {}})
        self.assertEqual(s.routes, [("direct", "shop__login"), ("call_tool", "shop__login")])

    def test_invalid_k_and_a_ranker_returning_unknown_names(self):
        for k in (0, -1, 2.5):
            with self.assertRaises(ValueError):
                F.FixedSurface(DEFS, CORE, lambda n, a: "", k=k)

        class Odd:
            def rank(self, q):
                return ["ghost", "music__play_song"]
        s = F.FixedSurface(DEFS, CORE, lambda n, a: "", ranker=Odd(), k=2)
        names = [x["function"]["name"] for x in json.loads(s.handle("search_tools", {"query": "x"}))]
        self.assertEqual(names, ["music__play_song"])

    def test_scripted_session_runs_from_surface_to_bill_and_estimators(self):
        """Plumbing only: a mock model script drives the surface, usage rows come from row_from_usage, bills from accounting, a ratio from estimators."""
        import estimators as E
        P = A.PriceTable("t", 1.0, 0.1, 4.0)

        def session(task, arm):
            surf, _ = make(k=2)
            rows = []
            for step, (name, args) in enumerate([("search_tools", {"query": "send money"}),
                                                 ("call_tool", {"name": "pay__send_money", "arguments": {"to": "a", "amount": "1"}}),
                                                 ("shop__login", {"user": "u"})]):
                surf.assert_request_tools(surf.tools())
                surf.handle(name, args)
                prompt = 5000 if arm == "k0" else 900 + 100 * step
                usage = {"prompt_tokens": prompt, "completion_tokens": 50, "prompt_tokens_details": {"cached_tokens": 0 if step == 0 else prompt - 100}}
                rows.append(L.row_from_usage(task, usage, run=1))
            return rows

        tasks = [f"s{i}_{j}" for i in range(4) for j in range(3)]
        bills = {arm: {} for arm in ("k0", "a1")}
        for arm in bills:
            for t in tasks:
                bills[arm].update(A.bill_by_task(session(t, arm), P))
        ratio = E.ratio_of_totals(bills["a1"], bills["k0"])
        self.assertTrue(0 < ratio < 1)
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            iv = E.bill_ratio_ci(bills["a1"], bills["k0"], B=1000)
        self.assertAlmostEqual(iv.point, ratio)


class Planning(unittest.TestCase):
    def test_plan_separates_decision_from_execution(self):
        s = F.FixedSurface(DEFS, CORE, None, k=2, search_name="tools__search", call_name="tools__call")
        self.assertEqual([t["function"]["name"] for t in s.tools()], ["shop__login", "tools__search", "tools__call"])
        self.assertIn("tools__call", s.tools()[1]["function"]["description"])
        p = s.plan("tools__search", {"query": "send money"})
        self.assertEqual(p["kind"], "search")
        self.assertIn("pay__send_money", p["text"])
        r = s.plan("tools__call", {"name": "pay__send_money", "arguments": {"to": "a", "amount": "5"}})
        self.assertEqual((r["kind"], r["inner"], r["args"]), ("run", "pay__send_money", {"to": "a", "amount": "5"}))
        self.assertEqual(s.failure_counts()["undiscovered_calls"], 0)
        e = s.plan("pay__send_money", {"to": "a"})          # direct call of a discovered tool: intercepted, named in the error
        self.assertEqual(e["kind"], "text")
        self.assertIn("tools__call", e["text"])
        self.assertEqual(s.plan("shop__login", {"user": "u"})["kind"], "run")   # core tool: allowed directly
        self.assertEqual(s.plan("tools__call", {"name": "nope", "arguments": {}})["kind"], "text")
        self.assertEqual(s.failure_counts()["direct_attempts"], 1)

    def test_default_names_are_not_reserved_when_renamed(self):
        s = F.FixedSurface(DEFS + [d("search_tools", "an ordinary catalogue tool")], CORE, None, search_name="tools__search", call_name="tools__call")
        self.assertIn("search_tools", s.names)
        with self.assertRaises(ValueError):
            F.FixedSurface(DEFS + [d("tools__search", "clash")], CORE, None, search_name="tools__search", call_name="tools__call")


class UsageAdapter(unittest.TestCase):
    def test_row_from_usage_feeds_the_bill_function(self):
        usage = {"prompt_tokens": 1000, "completion_tokens": 100, "prompt_tokens_details": {"cached_tokens": 800},
                 "completion_tokens_details": {"reasoning_tokens": 40}}
        row = L.row_from_usage("a_1", usage, run=1)
        P = A.PriceTable("t", 1.0, 0.1, 4.0)
        self.assertAlmostEqual(A.request_bill(row, P), (200 * 1.0 + 800 * 0.1 + 100 * 4.0) / 1e6)
        self.assertEqual((row["reasoning_tokens"], row["cache_write"], row["run"]), (40, 0, 1))
        self.assertEqual(A.request_bill(L.row_from_usage("a_1", None, status="error"), P), 0.0)
        self.assertEqual(L.row_from_usage("a_1", {"prompt_tokens": 100, "completion_tokens": 0, "cache_write_tokens": 20})["cache_write"], 20)


if __name__ == "__main__":
    unittest.main(verbosity=2)
