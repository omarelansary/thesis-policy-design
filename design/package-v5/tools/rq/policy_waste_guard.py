#!/usr/bin/env python3
"""Waste guard (WS8, draft, not yet wired into the harness): notices a request whose large batch of calls brought nothing new, and says so once per event.
Same call contract as policy_control.Controller (state["calls"]: name, args_sha, error, output_chars, search). Deterministic, no model request, no evaluator.
Wasted batch = one tool called at least `batch` times in one request, and at least `share` of those calls returned an empty page (<= `empty_chars` characters) or repeat a call already made in this task.
On a wasted batch: one message appended after the results (the cached prefix is untouched) and, from then on, a lower output cap. Nothing is stopped.
  python3 -I tools/rq/policy_waste_guard.py replay      where it would have fired in the stored WS8 runs (offline)"""
import collections, glob, json, os, pathlib, sys

MSG = ("Most of the calls in your last step returned nothing new: the list has ended or you already have those results. Do not ask for these pages again. "
       "The tools you started with may not be the right ones for this task: use tools__search to find what is still missing, then continue.")
DEFAULT = {"batch": 10, "share": 0.8, "empty_chars": 5, "cap_after": 4096, "max_messages": 3}


class WasteGuard:
    def __init__(self, params=None):
        self.p = dict(DEFAULT, **(params or {})); self._reset()

    def _reset(self):
        self.seen, self.last, self.known, self.fired = 0, 0, set(), 0

    def before_request(self, state):
        step = int(state.get("step", 0) or 0); calls = state.get("calls") or []
        if step == 0 or step < self.last: self._reset()
        new, self.seen, self.last = calls[self.seen:], len(calls), step; wasted = None
        if new:
            top, n = collections.Counter(c["name"] for c in new).most_common(1)[0]
            if n >= self.p["batch"] and not top.endswith("tools__search"):
                bad = sum((not c["error"] and c["output_chars"] <= self.p["empty_chars"]) or (c["name"], c["args_sha"]) in self.known for c in new if c["name"] == top)
                if bad >= self.p["share"] * n: wasted = f"wasted batch: {bad} of {n} {top} calls empty or repeated"
            self.known |= {(c["name"], c["args_sha"]) for c in new}
        if wasted: self.fired += 1
        cap = self.p["cap_after"] if self.fired else None
        if wasted and self.fired <= self.p["max_messages"]: return {"action": "inject", "message": MSG, "max_tokens": cap, "reason": wasted}
        return {"action": "continue", "message": None, "max_tokens": cap, "reason": wasted or "nothing wasted"}


def replay():
    import re, hashlib
    PK = pathlib.Path(__file__).resolve().parents[2]; R = PK / "inputs/pilot/local/runs-ws8"; OUT = {}; b = lambda r: r["prompt"] - .92 * (r["cached"] or 0) + 4 * r["completion"]
    def load(m, arm, lab="t"):
        T = {}
        for d in sorted(glob.glob(str(R / f"sc{m}-m8{lab}?-{arm}-p1-c*"))):
            if not (os.path.exists(d + "/stats.json") and os.path.exists(d + "/evaluation.json") and os.path.exists(d + "/events.jsonl")): continue
            st = json.load(open(d + "/stats.json"))["tasks"]; ev = json.load(open(d + "/evaluation.json"))["individual"]
            for t, r in st.items():
                if r.get("exception") == "Stop" or t in T or t not in ev: continue
                T[t] = (d, bool(ev[t].get("success")), [x for x in map(json.loads, open(d + "/trace/calls.jsonl")) if x["task"] == t and x["status"] == "ok"])
        return T
    def steps(d, t):
        f = glob.glob(f"{d}/experiments/outputs/*/tasks/{t}/logs/environment_io.md")
        if not f: return []
        parts = re.split(r"(?m)^### Environment Interaction (\d+)\.?(\d*)\s*\n", open(f[0], errors="replace").read()); S = collections.OrderedDict()
        for i in range(1, len(parts), 3):
            body = parts[i + 2]; m = re.search(r"print\((\w+__\w+)\(\*\*(\{.*?\})\)\)\s*\n```", body, re.S)
            if not m: continue
            res = body[m.end():]; r = re.sub(r"```|\s", "", res); empty = r.endswith("[]") and len(r) < 12
            S.setdefault(int(parts[i]), []).append({"name": m.group(1), "args_sha": hashlib.sha256(re.sub(r"'access_token': '[^']*'", "", m.group(2)).encode()).hexdigest()[:12], "error": "Traceback" in res or "Execution failed" in res, "output_chars": 3 if empty else 100, "search": False})
        return list(S.values())
    for m, name in (("gl", "GLM"), ("ds", "DeepSeek"), ("gp", "gpt-oss")):
        base = load(m, "pol_nocon")
        for arm in ("pol_nocon", "pol_mtool", "pol_mproc", "pol_mwrong"):
            A = load(m, arm); T = [t for t in A if t in base]; bb = sum(b(r) for t in T for r in base[t][2]); tot = fix = 0; hit = []; rest = []
            for t in T:
                d, ok, L = A[t]; B = sum(map(b, L)); tot += B; g = WasteGuard(); calls = []; f = None
                for s, C in enumerate(steps(d, t), 1):
                    calls += C
                    if g.before_request({"step": s, "calls": calls})["action"] == "inject": f = s; break
                if f is None: fix += B; rest.append((round(B / max(1, sum(map(b, base[t][2]))), 1), t))
                else: hit.append((t, ok)); fix += sum(map(b, L[:f + 2])) + sum(map(b, base[t][2]))
            OUT[f"{name}/{arm}"] = {"tasks": len(T), "fires": len(hit), "solved_anyway": sum(o for _, o in hit), "ratio": round(tot / bb, 3), "ratio_if_then_restarted": round(fix / bb, 3)}
            print(name, arm, OUT[f"{name}/{arm}"], "| largest left:", sorted(rest)[-4:] if arm == "pol_mwrong" else "")
    json.dump(OUT, open(PK / "inputs/rq/ws8/offline/waste-guard-replay.json", "w"), indent=1)


def test():
    e = lambda n, k, c=3: [{"name": n, "args_sha": str(i), "error": False, "output_chars": c, "search": False} for i in k]; g = WasteGuard()
    a = e("x__list", range(40), 900); assert g.before_request({"step": 1, "calls": a})["action"] == "continue"                 # a large batch that brings data is left alone
    a = a + e("x__list", range(40), 900); r = g.before_request({"step": 2, "calls": a}); assert r["action"] == "inject" and r["max_tokens"] == 4096      # the same batch again
    g = WasteGuard(); assert g.before_request({"step": 1, "calls": e("x__list", range(40))})["action"] == "inject"            # empty pages
    g = WasteGuard(); assert g.before_request({"step": 1, "calls": e("x__list", range(9))})["action"] == "continue"           # small batches never fire
    print("tests ok")


if __name__ == "__main__": test(); sys.argv[1:] == ["replay"] and replay()
