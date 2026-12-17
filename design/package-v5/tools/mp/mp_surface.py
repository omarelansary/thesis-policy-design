"""Pilot P, component 4: SeededSurface(FixedSurface) (AUTH-082; spec inputs/mp/ref/m3-design.md section 4, plan component 4). Offline; no model request.

The tools array is A1's, byte for byte: the 15 core definitions (sorted), `tools__search`, `tools__call`. Seeds never enter it. They are rendered as ONE text
block and placed by the harness at the START of the final user message (before AppWorld's "# Real Task Instruction" header and the instruction), which
the cache probe (inputs/mp/evidence/probe/PROBE-RESULTS.md, TXTPRE) found cacheable for the same user's next task, whereas a block after the task text is
not. The placement is a pre-registered choice, not a performance claim (AppWorld's persona is in the system message of every task).
  - block (mode "defs", the primary): header line, then the seed definitions in the JSON text a search returns (json.dumps sort_keys), ordered by name.
  - block (mode "names", the optional m_names variant): header line, then one line per seed: name and the first line of its description (about 25 tokens).
  - no seed: no block; the request equals A1's.
  - the seed names are registered as shown (`mark_shown`), so `tools__call` on them is not counted as an undiscovered call. Search is unchanged and
    may still return a seed; `searched_names` and `recall_search()` count what search alone showed.
`inject()` / `verify_messages()` are the byte-stability tools of the plan: the messages with the block removed equal A1's messages, checked on every
request by the harness copy.
"""
import hashlib
import json
import os
import sys

sys.dont_write_bytecode = True
_HERE = os.path.dirname(os.path.abspath(__file__))
_FIXED = os.path.join(os.path.dirname(os.path.dirname(_HERE)), "tools", "fixed_surface")
if _FIXED not in sys.path:
    sys.path.insert(0, _FIXED)
import fixed_surface as FS  # noqa: E402

SEP = "\n\n"
HEADER_DEFS = "Tools you used in earlier sessions (definitions follow; run any of them with {call}(name=..., arguments=...)):"
HEADER_NAMES = "Tools you used in earlier sessions (names only; find a definition with {search}, then run it with {call}(name=..., arguments=...)):"
MODES = ("defs", "names")


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def one_line(description, limit=100):
    first = (description or "").strip().splitlines()[0] if (description or "").strip() else ""
    return first[:limit]


class ScoredBM25(FS.BM25):
    """The benchmark ranker of the fixed surface (same formula, same order, same ties) that also keeps the score of every match of the last query
    (`last_scored`: [(name, score)] in rank order). INT-T-157 add-on: the search log of the pilot keeps the scores for a later offline test of a user-preferring ranking.
    Nothing about the search changes; `test_mp_surface` checks the order equals the base class on many queries."""

    last_scored = ()

    def rank(self, query):
        q = FS._words(query)
        scores = []
        for i, t in enumerate(self.tf):
            s = 0.0
            for w in q:
                f = t.count(w)
                if f:
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(t) / self.avg))
            if s > 0:
                scores.append((s, i))
        scores.sort(key=lambda x: (-x[0], x[1]))
        self.last_scored = tuple((self.docs[i]["function"]["name"], s) for s, i in scores)
        return [n for n, _ in self.last_scored]


class ScoredFixedSurface(FS.FixedSurface):
    """A1's FixedSurface with a search log: for every `tools__search` call the query as sent, the ranked list exactly as returned to the model (names in order with the
    score the ranker computed), the number of matches and the hash of the result text. The tools array, the search results and every counter are A1's (INT-T-157 add-on)."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        if type(self.ranker) is FS.BM25:
            self.ranker = ScoredBM25(self.ranker.docs)
        self.search_records = []

    def _search(self, arguments):
        text = super()._search(arguments)
        q = arguments.get("query", "")
        if isinstance(q, str):
            scored = dict(getattr(self.ranker, "last_scored", ()))
            names = self.searches[-1][1] if self.searches else ()
            self.search_records.append({"query": q, "results": [{"name": n, "score": scored.get(n)} for n in names], "n_matches": len(scored), "result_sha256": sha(text)})
        return text


class SeededSurface(ScoredFixedSurface):
    """A1's FixedSurface plus a seed block. `seeds` must be non-core tools of the catalogue; anything else is an error here (the harness
    drops unknown names beforehand and records them)."""

    def __init__(self, definitions, core_names, seeds=(), mode="defs", **kw):
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        super().__init__(definitions, core_names, **kw)
        a1 = FS.FixedSurface(definitions, core_names, k=self.k, search_name=self.search_name, call_name=self.call_name)
        if a1.tools_hash != self.tools_hash:                       # the array of an arm is A1's; the seeds must not leak into it
            raise AssertionError("the tools array differs from A1's")
        seeds = list(dict.fromkeys(seeds))
        bad = [s for s in seeds if s not in self.names or s in self.core]
        if bad:
            raise ValueError(f"seeds must be non-core tools of the catalogue: {bad[:3]}")
        self.mode = mode
        self.seed_names = tuple(sorted(seeds))
        self.a1_tools_hash = a1.tools_hash
        self.mark_shown(self.seed_names)

    def mark_shown(self, names):
        """Register names as shown so that tools__call on them is not an undiscovered call (m3 section 4)."""
        unknown = [n for n in names if n not in self.names]
        if unknown:
            raise ValueError(f"unknown names: {unknown[:3]}")
        self.shown.update(names)

    @property
    def searched_names(self):
        return {n for _, names in self.searches for n in names}

    def recall_search(self, needed):
        """Share of the needed non-core tools that SEARCH showed (seeds not counted); the base recall() counts the seed block as shown."""
        needed = set(needed) - set(self.core)
        if not needed:
            return dict(needed=0, shown_by_search=0, recall=float("nan"))
        hit = needed & self.searched_names
        return dict(needed=len(needed), shown_by_search=len(hit), recall=len(hit) / len(needed))

    def block(self):
        """The seed block text ('' when there is no seed)."""
        if not self.seed_names:
            return ""
        if self.mode == "defs":
            head = HEADER_DEFS.format(call=self.call_name)
            return head + "\n" + json.dumps([json.loads(self._frozen[n]) for n in self.seed_names], sort_keys=True)
        head = HEADER_NAMES.format(search=self.search_name, call=self.call_name)
        lines = []
        for n in self.seed_names:
            d = json.loads(self._frozen[n])["function"]
            lines.append(f"- {n}: {one_line(d.get('description'))}")
        return head + "\n" + "\n".join(lines)

    def discovery_report(self):
        """INT-T-157 (the seeds offered are NOT a limit on the tools a task may use): what the session found and used beyond the seeds. Saved for analysis.
        `found_beyond_seeds`: non-core tools a search showed that were not seeds; `used_beyond_seeds`: non-core tools that reached the executor and were
        not seeds; `distinct_noncore_used`: all distinct non-core tools that reached the executor (seeds included)."""
        seeds, core = set(self.seed_names), set(self.core)
        used = {n for n in self.called if n not in core}
        return dict(found_beyond_seeds=sorted(self.searched_names - seeds - core), used_beyond_seeds=sorted(used - seeds),
                    distinct_noncore_used=len(used), seeds_offered=len(seeds))

    def seed_report(self, called):
        """Per-task bookkeeping: what was offered, what was run, how big the block was."""
        b = self.block()
        called = set(called)
        return dict(seeds=list(self.seed_names), seeds_called=sorted(set(self.seed_names) & called), n_seeds=len(self.seed_names),
                    block_chars=len(b), block_sha256=sha(b) if b else None, block_mode=self.mode)


def inject(messages, block, instruction):
    """Put `block` at the start of the final user message. Returns the record used by verify_messages (None when there is no block).
    The final message must be a user message of string content that contains the task instruction exactly once."""
    if not block:
        return None
    if not messages or messages[-1].get("role") != "user" or not isinstance(messages[-1].get("content"), str):
        raise ValueError("the final message is not a user message of string content")
    orig = messages[-1]["content"]
    if orig.count(instruction) != 1:
        raise ValueError("the task instruction does not occur exactly once in the final user message")
    messages[-1]["content"] = block + SEP + orig
    return {"idx": len(messages) - 1, "block": block, "block_sha": sha(block), "orig_sha": sha(orig),
            "head_sha": sha(json.dumps(messages[:-1], sort_keys=True)), "n_messages": len(messages)}


def _content_text(m):
    c = m.get("content")
    return c if isinstance(c, str) else None


def verify_messages(messages, rec):
    """Request-time check (V5-R12 style): everything before the final user message is unchanged, and that message is the block, the
    separator and the original text. Raises AssertionError otherwise. rec None (no block): nothing to check."""
    if rec is None:
        return True
    if len(messages) < rec["n_messages"]:
        raise AssertionError("the message list shrank after the seed block was placed")
    idx = rec["idx"]
    if sha(json.dumps(messages[:idx], sort_keys=True)) != rec["head_sha"]:
        raise AssertionError("a message before the seed block changed")
    t = _content_text(messages[idx])
    if t is None or not t.startswith(rec["block"] + SEP):
        raise AssertionError("the seed block is missing or moved in the request")
    if sha(t[len(rec["block"]) + len(SEP):]) != rec["orig_sha"]:
        raise AssertionError("the task message differs from A1's after the seed block")
    return True


def strip_block(messages, rec):
    """The messages as A1 would send them (a copy)."""
    out = json.loads(json.dumps(messages))
    if rec is not None:
        t = out[rec["idx"]]["content"]
        out[rec["idx"]]["content"] = t[len(rec["block"]) + len(SEP):]
    return out
