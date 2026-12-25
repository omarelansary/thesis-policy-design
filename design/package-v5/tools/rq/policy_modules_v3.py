#!/usr/bin/env python3
"""Two repairs for version 2, as candidates (WS13; INT-T-199). Version 2 (policy_modules_v2.py) is frozen and not edited. Pure Python, no request, no grader.
  V  login value   as A, but the agent sees a short value that looks like a login code and cannot be guessed (eyJ1f0c.gmail.9a2e) instead of the name gmail_token.
  K  refusing stop as C, and in addition a reading call or login that repeats an earlier successful one exactly, with no change made in between, is not run; the answer says so and points to what the agent already has.
python3 -I tools/rq/policy_modules_v3.py   runs the offline tests (version 2's own tests too)."""
import hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import policy_modules_v2 as M2
NOT_RUN = "Not run: "


class Modules3(M2.Modules):
    def __init__(self, on, params=None):
        on = set(on) | ({"A"} if "V" in on else set()) | ({"C"} if "K" in on else set()); super().__init__(on, params)

    def reset(self):
        super().reset(); self.have, self.pending, self.at, self.refused = {}, [], 1, 0

    def _hide(self, name, text):
        if "V" not in self.on: return super()._hide(name, text)
        if name.endswith("__login"):
            m = re.search(r'"access_token":\s*"([^"]{20,})"', text)
            if m and m[1] not in self.tok.values(): h = hashlib.sha256(m[1].encode()).hexdigest(); self.tok[f"eyJ{h[:4]}.{name.split('__')[0]}.{h[4:8]}"] = m[1]
        for k, v in self.tok.items():
            if v in text: self.n["A_tokens_hidden"] += text.count(v); text = text.replace(v, k)
        return text

    def repeat(self, name, args):
        """The answer to an exact repeat, or None (then the call runs and is remembered once its result is known). args as the agent wrote them."""
        if "K" not in self.on or not (M2.READS.search(name) or name.endswith("__login") or name == M2.GATHER): return None
        key = (name, json.dumps(args, sort_keys=True, default=str)); inner = str(args.get("name")) if name == M2.GATHER and isinstance(args, dict) else name
        if key not in self.have: self.pending.append((key, inner)); return None
        self.refused += 1; self.n["K_refused"] += 1; app = name.split("__")[0]; k = f" (repeat number {self.refused})"
        if name.endswith("__login"):
            t = [x for x in self.tok if x.startswith(app + "_") or f".{app}." in x]; use = f'access_token "{t[-1]}"' if t else "the access_token you received"
            return f"{NOT_RUN}you are already logged in to {app} since step {self.have[key]}{k}. Use {use} and go on with the next part of the task."
        return f"{NOT_RUN}you made exactly this call in step {self.have[key]} and nothing has been changed since{k}. Its result is above. Go on with the next part of the task, or ask for something different."

    def gather(self, a, definition):
        no = self.repeat(M2.GATHER, a); return (None, no) if no else super().gather(a, definition)

    def step(self, results, cut=False):
        bad = {inner for _, inner, _, text, error in results if error or text.startswith(NOT_RUN)}
        if any(not error and not text.startswith(NOT_RUN) and not (M2.READS.search(inner) or inner.endswith("__login") or name.endswith(("__search", "__gather"))) for name, inner, _, text, error in results): self.have = {}
        else: self.have.update({key: self.at for key, inner in self.pending if inner not in bad})
        fail = {inner.split("__")[0] for _, inner, _, text, error in results if error and not text.startswith(NOT_RUN)}      # an error in an app (an expired login, for example) allows a new login there
        self.have = {k: v for k, v in self.have.items() if not (k[0].endswith("__login") and k[0].split("__")[0] in fail)}
        self.pending = []; self.at += 1
        return super().step([(n, i, a, t, e or t.startswith(NOT_RUN)) for n, i, a, t, e in results], cut)


def test():
    M2.test(); tok, tok2 = "eyJ" + "x" * 150, "eyJ" + "y" * 150; login = lambda t: json.dumps({"access_token": t, "token_type": "Bearer"})
    m = Modules3("VBK"); t, _ = m.result("gmail__login", login(tok)); s = json.loads(t)["access_token"]
    assert re.fullmatch(r"eyJ[0-9a-f]{4}\.gmail\.[0-9a-f]{4}", s) and m.real({"access_token": s}) == {"access_token": tok} and m.real("gmail_token") == "gmail_token" and s in m.result("x__show_y", f"Traceback {tok}")[0]
    assert json.loads(m.result("gmail__login", login(tok))[0])["access_token"] == s != json.loads(m.result("gmail__login", login(tok2))[0])["access_token"] and len(m.tok) == 2
    R = lambda *x: [(n, n, "", t, e) for n, t, e in x]; m = Modules3("ABK"); a = {"username": "u", "password": "p"}; m.result("gmail__login", login(tok))
    assert m.repeat("gmail__login", a) is None and m.step(R(("gmail__login", "ok", False))) == 0
    r = m.repeat("gmail__login", a); assert r.startswith(NOT_RUN) and '"gmail_token"' in r and "since step 1 (repeat number 1)" in r and m.step(R(("gmail__login", r, False))) == 1
    r2 = m.repeat("gmail__login", a); assert r2 != r and m.step(R(("gmail__login", r2, False))) == 2 and m.step(R(("gmail__login", m.repeat("gmail__login", a), False))) == 3 and m.before_request()[0]
    assert m.repeat("a__show_x", {"i": 1}) is None and m.step(R(("a__show_x", "[1]", False))) == 0 and m.repeat("a__show_x", {"i": 2}) is None and "step 5" in m.repeat("a__show_x", {"i": 1})
    assert m.repeat("a__like_x", {"i": 1}) is None and m.step(R(("a__like_x", "done", False))) == 0 and m.repeat("a__show_x", {"i": 1}) is None      # after a change everything may be read again
    m = Modules3("ABK"); m.repeat("a__login", a); m.step(R(("a__login", "ok", False))); m.repeat("a__show_x", {}); m.step(R(("a__show_x", "Traceback 401", True))); assert m.repeat("a__login", a) is None      # an expired login may be renewed
    m = Modules3("ABK"); assert m.repeat("a__show_x", {}) is None and m.step(R(("a__show_x", "Traceback", True))) == 1 and m.repeat("a__show_x", {}) is None      # a failed call may be tried again
    m = Modules3("ABK"); assert m.repeat("a__show_x", {}) is None and m.repeat("a__show_x", {}) is None      # twice in one step: both run
    m = Modules3("ABK"); d = {"function": {"parameters": {"properties": {}}}}; g = {"name": "a__show_x", "arguments": {}, "fields": []}; assert m.gather(g, d)[0]; m.step([(M2.GATHER, "a__show_x", "", "[1]", False)]); p, e = m.gather(g, d); assert p is None and e.startswith(NOT_RUN)
    m = Modules3("ABC"); assert m.repeat("a__show_x", {}) is None and m.step(R(("a__show_x", "[1]", False))) == 0 and m.repeat("a__show_x", {}) is None      # K off: exactly version 2
    print("repair tests ok")


if __name__ == "__main__": test()
