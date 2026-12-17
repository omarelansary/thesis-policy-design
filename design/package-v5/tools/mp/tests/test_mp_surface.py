"""Tests of mp_surface (component 4). Synthetic definitions only; no model, no network. Run: python3 -I test_mp_surface.py"""
import json
import os
import sys
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import mp_surface as S  # noqa: E402
import fixed_surface as FS  # noqa: E402


def d(name, desc="does a thing.\nSecond line.", props=("x",)):
    return {"type": "function", "function": {"name": name, "description": desc,
            "parameters": {"type": "object", "properties": {p: {"type": "string", "description": f"the {p}"} for p in props}, "required": list(props)}}}


CORE = ["supervisor__show_profile", "supervisor__complete_task", "spotify__login", "venmo__login"]
NONCORE = ["spotify__show_playlist", "spotify__play_song", "venmo__send_money", "venmo__show_balance", "phone__send_text", "file_system__create_file"]
DEFS = [d(n) for n in CORE + NONCORE]
USER_TEXT = "============\n# Real Task Instruction\nPlay my favourite song.\n\nDisclaimer: this is a real task."


def msgs():
    return [{"role": "system", "content": "You are an agent. Persona: Jane."}, {"role": "user", "content": "demo"}, {"role": "assistant", "content": "ok"},
            {"role": "user", "content": USER_TEXT}]


class SurfaceTests(unittest.TestCase):
    def mk(self, seeds, **kw):
        return S.SeededSurface(DEFS, CORE, seeds, k=3, search_name="tools__search", call_name="tools__call", **kw)

    def test_tools_array_equals_a1_for_every_seed_set(self):
        a1 = FS.FixedSurface(DEFS, CORE, k=3, search_name="tools__search", call_name="tools__call")
        for seeds in ([], NONCORE[:1], NONCORE[:3], NONCORE, [NONCORE[2], NONCORE[0]]):
            for mode in S.MODES:
                s = self.mk(seeds, mode=mode)
                self.assertEqual(s.tools_hash, a1.tools_hash)
                self.assertEqual(s.tools_json, a1.tools_json)
                self.assertEqual(s.a1_tools_hash, a1.tools_hash)
                s.assert_request_tools(a1.tools())          # the array a request carries is accepted by the seeded surface

    def test_seeds_must_be_noncore_catalogue_tools(self):
        for bad in (["no_such__tool"], [CORE[0]], [NONCORE[0], "zzz"]):
            with self.assertRaises(ValueError):
                self.mk(bad)
        with self.assertRaises(ValueError):
            self.mk([], mode="other")

    def test_seed_names_are_shown_so_a_call_is_not_undiscovered(self):
        s = self.mk(NONCORE[:2])
        p = s.plan("tools__call", {"name": NONCORE[0], "arguments": {"x": "1"}})
        self.assertEqual(p["kind"], "run")
        self.assertEqual(s.undiscovered_calls, [])
        q = s.plan("tools__call", {"name": NONCORE[5], "arguments": {}})          # not a seed, never shown: undiscovered, as in A1
        self.assertEqual(q["kind"], "run")
        self.assertEqual(s.undiscovered_calls, [NONCORE[5]])
        a1 = FS.FixedSurface(DEFS, CORE, k=3, search_name="tools__search", call_name="tools__call")
        a1.plan("tools__call", {"name": NONCORE[0], "arguments": {}})
        self.assertEqual(a1.undiscovered_calls, [NONCORE[0]])                      # the same call in A1 is undiscovered: this is what mark_shown changes

    def test_direct_call_of_a_seed_is_still_refused(self):
        s = self.mk(NONCORE[:1])
        p = s.plan(NONCORE[0], {})
        self.assertEqual(p["kind"], "text")                                       # a seed is not a direct tool; the error names tools__call
        self.assertIn("tools__call", p["text"])

    def test_block_defs_is_ordered_by_name_and_matches_search_json(self):
        s = self.mk([NONCORE[2], NONCORE[0], NONCORE[1]])
        b = s.block()
        head, body = b.split("\n", 1)
        self.assertEqual(head, S.HEADER_DEFS.format(call="tools__call"))
        self.assertEqual([x["function"]["name"] for x in json.loads(body)], sorted(NONCORE[:3]))
        self.assertEqual(body, json.dumps([json.loads(s._frozen[n]) for n in sorted(NONCORE[:3])], sort_keys=True))   # the text a search would return
        self.assertEqual(self.mk(list(reversed(NONCORE[:3]))).block(), b)          # input order does not matter

    def test_block_names_variant(self):
        s = self.mk(NONCORE[:2], mode="names")
        lines = s.block().split("\n")
        self.assertIn("tools__search", lines[0])
        self.assertEqual(lines[1], f"- {sorted(NONCORE[:2])[0]}: does a thing.")      # first description line only
        self.assertLess(len(s.block()), len(self.mk(NONCORE[:2]).block()))

    def test_no_seed_no_block_and_request_equals_a1(self):
        s = self.mk([])
        self.assertEqual(s.block(), "")
        m = msgs()
        self.assertIsNone(S.inject(m, s.block(), "Play my favourite song."))
        self.assertEqual(m, msgs())
        self.assertTrue(S.verify_messages(m, None))

    def test_inject_puts_the_block_first_in_the_last_user_message_and_nothing_else_changes(self):
        s = self.mk(NONCORE[:3])
        m, a1 = msgs(), msgs()
        rec = S.inject(m, s.block(), "Play my favourite song.")
        self.assertEqual(m[:-1], a1[:-1])                                          # system, demos untouched
        self.assertTrue(m[-1]["content"].startswith(s.block() + S.SEP))
        self.assertEqual(S.strip_block(m, rec), a1)                                # the messages minus the block are A1's
        self.assertEqual(json.dumps(m, sort_keys=True).replace(json.dumps(s.block())[1:-1] + json.dumps(S.SEP)[1:-1], "", 1), json.dumps(a1, sort_keys=True))
        self.assertTrue(S.verify_messages(m, rec))
        m.append({"role": "assistant", "content": "later turns may be added"})
        self.assertTrue(S.verify_messages(m, rec))                                  # later messages do not matter

    def test_verify_detects_every_kind_of_drift(self):
        s = self.mk(NONCORE[:2])
        base = msgs()
        rec = S.inject(base, s.block(), "Play my favourite song.")
        cases = {}
        c = json.loads(json.dumps(base)); c[0]["content"] += " "; cases["system changed"] = c
        c = json.loads(json.dumps(base)); c[1]["content"] = "demo2"; cases["demo changed"] = c
        c = json.loads(json.dumps(base)); c[-1]["content"] = c[-1]["content"].replace(s.block(), "x"); cases["block altered"] = c
        c = json.loads(json.dumps(base)); c[-1]["content"] += " extra"; cases["task text changed"] = c
        c = json.loads(json.dumps(base)); c[-1]["content"] = USER_TEXT; cases["block missing"] = c
        c = json.loads(json.dumps(base))[:-1]; cases["shrunk"] = c
        for name, c in cases.items():
            with self.assertRaises(AssertionError, msg=name):
                S.verify_messages(c, rec)

    def test_inject_refuses_a_message_it_cannot_place_safely(self):
        s = self.mk(NONCORE[:1])
        for bad in ([{"role": "assistant", "content": USER_TEXT}], [{"role": "user", "content": [{"type": "text", "text": USER_TEXT}]}], []):
            with self.assertRaises(ValueError):
                S.inject(bad, s.block(), "Play my favourite song.")
        with self.assertRaises(ValueError):
            S.inject(msgs(), s.block(), "an instruction that is not there")
        dup = msgs()
        dup[-1]["content"] += "\nPlay my favourite song."
        with self.assertRaises(ValueError):
            S.inject(dup, s.block(), "Play my favourite song.")

    def test_search_recall_excludes_seeds(self):
        s = self.mk(NONCORE[:1])
        s.plan("tools__search", {"query": "send money venmo"})
        needed = {NONCORE[0], NONCORE[2]}
        self.assertEqual(s.recall(needed)["shown"], 2)                          # base recall counts the seed block as shown
        r = s.recall_search(needed)
        self.assertEqual(r["shown_by_search"], 1)
        self.assertIn(NONCORE[2], s.searched_names)
        self.assertNotIn(NONCORE[0], s.searched_names)

    def test_seed_report(self):
        s = self.mk(NONCORE[:3])
        s.plan("tools__call", {"name": NONCORE[1], "arguments": {}})
        r = s.seed_report(s.called)
        self.assertEqual(r["seeds"], sorted(NONCORE[:3]))
        self.assertEqual(r["seeds_called"], [NONCORE[1]])
        self.assertEqual(r["n_seeds"], 3)
        self.assertEqual(r["block_chars"], len(s.block()))
        self.assertEqual(r["block_sha256"], S.sha(s.block()))
        self.assertIsNone(self.mk([]).seed_report([])["block_sha256"])

    def test_a_mutation_leaking_seeds_into_the_array_is_caught(self):
        class Leaky(S.SeededSurface):
            def __init__(self, definitions, core_names, seeds=(), **kw):
                super().__init__(definitions, list(core_names) + list(seeds), seeds=(), **kw)
        a1 = FS.FixedSurface(DEFS, CORE, k=3, search_name="tools__search", call_name="tools__call")
        leaky = Leaky(DEFS, CORE, NONCORE[:2], k=3, search_name="tools__search", call_name="tools__call")
        self.assertNotEqual(leaky.tools_hash, a1.tools_hash)                       # the check the harness makes (tools_sha equals A1's) would fail


if __name__ == "__main__":
    unittest.main(verbosity=1)
