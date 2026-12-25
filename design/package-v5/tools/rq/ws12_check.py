#!/usr/bin/env python3
"""WS12: a slim refuting check before the first change, tried on stored runs. Rules: inputs/rq/ws12/PROTOCOL-2026-12-25.md.
  ws12_check.py select             the runs of the test (no request); writes ws12/selection.json
  ws12_check.py dry MODEL [N]      reopen the stored runs and compare every earlier output (no request)
  ws12_check.py run MODEL [N]      both arms for every selected run (resumable); writes ws12/result-MODEL.json
  ws12_check.py world              internal (AppWorld python)"""
import concurrent.futures as cf, glob, hashlib, json, os, pathlib, re, shutil, subprocess, sys, threading, time, urllib.error, urllib.request
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws12"; VENV = os.path.expanduser("~/r3-work/venv/bin/python"); ROOT = os.path.expanduser("~/r3-work/aw-root")
READ = ("show", "search", "get", "list", "login"); ROUNDS = 6; CAP = 50; FULL = {"ds": "dsflash", "gl": "glmflash", "gp": "gptoss"}
TOK = re.compile(r"eyJ[\w-]+\.[\w-]+\.[\w-]+")
SUSPECT = """That has not run: it is held for a check, and nothing in it has had any effect. Do not call a tool in this answer.
First say what it would accomplish for the task: which objects, which values, which part of the request.
Then argue against yourself. What could make that false? List the specific ways it could turn out wrong, not generic caution. Look for failures of these kinds:
1. The wrong thing: the objects are not the ones the task asks for; a name or a source that merely looks right.
2. Not all of them: the task names a set or an amount that this does not cover.
3. The wrong value or operation: an argument, a quantity or the tool itself is not what the request means.
4. Hidden state: something already there changes the outcome.
5. The task's words: a condition, an amount or a second action in the request that is left out, or a tool whose description matches those words more closely.
Each entry is one way it could fail that a look at the data could settle. Give every doubt you actually have, up to 5; an empty list if you have none.
Answer with one JSON object only: {"expectation": "...", "doubts": ["..."]}"""
TEST = """Now test each doubt. Investigate seriously in either direction: do not defend the held action, and do not assume a doubt is true. Plausibility is not evidence. Use tools that only read (search for one if you need it); anything that changes data is refused. You have at most %d rounds of look-ups; do not repeat what you have already seen.
When you can judge, answer without a tool call, with one JSON object only: {"verdicts": [{"doubt": 1, "verdict": "confirmed" | "dismissed" | "deferred", "grounds": "the concrete evidence"}]}
"confirmed" needs evidence you can quote. A doubt that only reads the request another way, or that no look can settle, is "deferred".""" % ROUNDS
LAST = "No look-ups are left. Answer now with the JSON object of verdicts, without a tool call."
GO = "The check is over: no doubt was confirmed. Carry out the held action now and finish the task."
FIX = "The check is over. Confirmed, so the held action must not run as it was:\n%s\nCorrect it and finish the task."


def world():
    from appworld import AppWorld, update_root; update_root(os.environ["APPWORLD_ROOT"]); q = json.loads(sys.stdin.readline())
    with AppWorld(task_id=q["task"], experiment_name=q["exp"], random_seed=100, raise_on_extra_parameters=True, include_direct_functions=True, direct_function_separator="__") as w:
        print("##" + json.dumps("up"), flush=True)
        for line in sys.stdin:
            q = json.loads(line)
            if q == "eval": print("##" + json.dumps(bool(w.evaluate().success)), flush=True); return
            try: o = w.execute(q)
            except Exception as e: o = f"Execution failed: {type(e).__name__}"
            print("##" + json.dumps(o), flush=True)


class World:
    def __init__(s, t, tag):
        s.tmp = W / f"live/root-{tag}"; shutil.rmtree(s.tmp, ignore_errors=True); s.tmp.mkdir(parents=True)
        for x in os.listdir(ROOT):
            if x != "experiments": os.symlink(f"{ROOT}/{x}", s.tmp / x)
        s.p = subprocess.Popen([VENV, "-I", str(HERE / "ws12_check.py"), "world"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, cwd=str(s.tmp), env={"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], "APPWORLD_ROOT": str(s.tmp)}); s.say({"task": t, "exp": tag})
    def say(s, x):
        s.p.stdin.write(json.dumps(x) + "\n"); s.p.stdin.flush()
        while True:
            l = s.p.stdout.readline()
            if not l: raise RuntimeError("world ended")
            if l.startswith("##"): return json.loads(l[2:])
    def close(s): s.p.kill(); s.p.wait(); shutil.rmtree(s.tmp, ignore_errors=True)


def lib():
    sys.path[:0] = [str(HERE), str(PK / "tools")]; import v3_tool_stages as V; from fixed_surface import fixed_surface as FS; return V, FS
def read_only(n): return n.startswith("supervisor__show") or (not n.startswith("supervisor__") and n.split("__")[-1].split("_")[0] in READ)
def inner(c):
    n = c["function"]["name"]; a = c["function"]["arguments"]
    try: a = json.loads(a) if isinstance(a, str) else a
    except ValueError: a = None
    return (a.get("name") or "", a) if n == "tools__call" and isinstance(a, dict) else (n, a)
def changes(m): return any(not read_only(inner(c)[0]) and inner(c)[0] not in ("tools__search", "supervisor__complete_task") for c in m.get("tool_calls") or [])
def ends(m): return any(inner(c)[0] == "supervisor__complete_task" for c in m.get("tool_calls") or [])
def clean(m): return {k: v for k, v in m.items() if k in ("role", "content", "tool_calls", "tool_call_id", "name", "reasoning_content") and v is not None}


def stored(r, V):
    f = glob.glob(f"{V.LOCAL}/{r['runs']}/{r['tag']}/experiments/outputs/*/tasks/{r['t']}/logs/lm_calls.jsonl")[0]; L = [json.loads(x) for x in open(f)]; L = [x for x in L if x["input"].get("tools")]
    last = L[-1]; ms = [clean(m) for m in last["input"]["messages"]] + [clean(last["output"]["choices"][0]["message"])]; st = next(i for i, m in enumerate(ms) if i >= len(L[0]["input"]["messages"]) and m["role"] == "assistant")
    A = [i for i, m in enumerate(ms) if i >= st and m["role"] == "assistant"]; h = next((i for i in A if changes(ms[i])), None); h = h if h is not None else next((i for i in A if ends(ms[i])), None)
    return ms, st, h, last["input"]["tools"], last["input"]["model"]


def select():
    V, _ = lib(); R = [r for r in V.rows() if r["arm"] == "pol_nocon" and r["runs"] in ("runs-ws8", "runs-ws10")]; out = {}
    for m in FULL:
        S = sorted((r for r in R if r["m"] == m), key=lambda r: (r["runs"], r["tag"])); sil = [r for r in S if not r["ok"] and r["end"] == "completed_called"]; X = {}
        for r in sil: X.setdefault(r["t"], (r, "failed"))
        for half in (True, False):
            T = sorted({r["t"] for r in S if r["ok"] and r["t"] not in X and (V.sc(r["t"]) in V.DISC) == half}, key=lambda t: hashlib.sha256(("ws12" + t).encode()).hexdigest())[:20]
            for t in T: X[t] = (next(r for r in S if r["t"] == t and r["ok"]), "solved")
        out[m] = {"share_silent": len(sil) / len(S), "share_solved": sum(r["ok"] for r in S) / len(S), "runs": [{"t": t, "runs": r["runs"], "tag": r["tag"], "was": w, "half": "D" if V.sc(t) in V.DISC else "C"} for t, (r, w) in sorted(X.items())]}
        c = lambda w, h: sum(x["was"] == w and x["half"] == h for x in out[m]["runs"]); print(m, f"v0 runs {len(S)}: silent {out[m]['share_silent']:.3f}, solved {out[m]['share_solved']:.3f} | chosen failed D/C {c('failed','D')}/{c('failed','C')}, solved {c('solved','D')}/{c('solved','C')}")
    json.dump(out, open(W / "selection.json", "w"), indent=1)


class Run:
    """One stored run, reopened at its hold point in a fresh world."""
    def __init__(s, r, V, FS, docs, arm):
        s.ms, st, h, s.tools, s.model = stored(r, V); s.arm = arm; s.map = {}; s.diff = []; s.use = []; s.t = r["t"]
        if h is None: raise ValueError("no hold point")
        core = [n for n in (d["function"]["name"] for d in docs) if V.M.core(n)]; dec = [d["function"]["name"] for d in s.tools if not d["function"]["name"].startswith("tools__")]
        s.sf = FS.FixedSurface(docs, list(dict.fromkeys(core + dec)), None, k=3, search_name="tools__search", call_name="tools__call"); s.held = s.ms[h]; s.n = sum(m["role"] == "assistant" for m in s.ms[st:h]); s.ended = False
        s.w = World(r["t"], f"ws12-{r['m']}-{r['t']}-{arm}"); old = s.ms; s.ms = old[:st]; i = st
        while i < h:
            m = old[i]; s.ms.append(m); i += 1
            for c in m.get("tool_calls") or []:
                new = s.do(c); was = old[i]["content"] if i < h and old[i]["role"] == "tool" else None
                for a, b in zip(TOK.findall(was or ""), TOK.findall(new)): s.map[a] = b
                if was is not None and TOK.sub("T", was).split() != TOK.sub("T", new).split(): s.diff.append(inner(c)[0])
                if was is not None: s.ms.append(old[i]); i += 1
            while i < h and old[i]["role"] != "assistant": s.ms.append(old[i]); i += 1
    def do(s, c, only_read=False):
        n, a = c["function"]["name"], c["function"]["arguments"]
        try: a = json.loads(a) if isinstance(a, str) else a
        except ValueError: a = None
        if only_read and n != "tools__search" and not read_only(inner(c)[0]): return "refused: this would change data; during the check only reading is allowed"
        p = s.sf.plan(n, a)
        if p["kind"] != "run": return p["text"]
        if not re.fullmatch(r"\w+__\w+", p["inner"]): return "error: invalid tool name"
        x = repr(p["args"])
        for k, v in s.map.items(): x = x.replace(k, v)
        o = s.w.say(f"print({p['inner']}(**{x}))"); s.ended |= p["inner"] == "supervisor__complete_task" and "Traceback" not in o and "failed" not in o[:30]; return o
    def ask(s, phase):
        body = {"model": s.model, "messages": s.ms, "tools": s.tools, "tool_choice": "auto", "parallel_tool_calls": True, "temperature": 0.0, "seed": 100, "max_tokens": 16384}; r = post(body); m = r["choices"][0]["message"]; u = r["usage"]
        s.use.append({"phase": phase, "prompt": u["prompt_tokens"], "out": u["completion_tokens"], "cached": (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0})
        m = clean({**m, "role": "assistant", "content": m.get("content") or "", "reasoning_content": m.get("reasoning_content") or m.get("reasoning"), "tool_calls": m.get("tool_calls") or None}); s.ms.append(m); s.n += 1; return m
    def answer(s, m, only_read=False, text=None):
        for c in m.get("tool_calls") or []: s.ms.append({"role": "tool", "tool_call_id": c["id"], "name": c["function"]["name"], "content": text or s.do(c, only_read)})
    def user(s, t): s.ms.append({"role": "user", "content": t})
    def check(s):
        s.ms.append(s.held); s.answer(s.held, text="not executed: held for a check"); s.user(SUSPECT); d = []
        for _ in range(2):
            m = s.ask("check"); j = js(m.get("content"))
            if j is not None and not m.get("tool_calls"): d = [str(x)[:1000] for x in j.get("doubts") or []][:5]; break
            s.answer(m, text="not executed: answer with the JSON object first"); s.user("Answer with the JSON object only, without a tool call.")
        s.info = {"doubts": d, "verdicts": []}
        if d:
            s.user("Your doubts:\n" + "\n".join(f"{i}. {x}" for i, x in enumerate(d, 1)) + "\n\n" + TEST)
            for k in range(ROUNDS + 2):
                m = s.ask("check"); s.answer(m, only_read=True, text="not executed: no look-ups are left" if k >= ROUNDS else None)
                if not m.get("tool_calls"):
                    j = js(m.get("content"))
                    if j is not None and isinstance(j.get("verdicts"), list): s.info["verdicts"] = [v for v in j["verdicts"] if isinstance(v, dict)]; break
                    s.user("Answer with the JSON object of verdicts only.")
                elif k >= ROUNDS - 1: s.user(LAST)
        c = [v for v in s.info["verdicts"] if v.get("verdict") == "confirmed"]; s.info["confirmed"] = len(c); s.user(FIX % "\n".join(f"- {str(v.get('doubt'))}: {str(v.get('grounds'))[:600]}" for v in c) if c else GO)
    def finish(s):
        s.info = {}
        if s.arm == "K": s.check()
        else: s.ms.append(s.held); s.answer(s.held)
        idle = 0
        while not s.ended and s.n < CAP and idle < 3:
            m = s.ask("go"); s.answer(m); idle = 0 if m.get("tool_calls") else idle + 1
            if not m.get("tool_calls"): s.user("Continue with a function call, or call supervisor__complete_task if the task is done.")
        return {"ok": s.w.say("eval"), "ended": s.ended, "requests": s.n, "use": s.use, **s.info}


def js(c):
    m = re.search(r"\{.*\}", c or "", re.S)
    try: d = json.loads(m[0]); return d if isinstance(d, dict) else None
    except Exception: return None


def post(body):
    import ws7_predictor_screen as W7
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(W7.BASE + "/chat/completions", data=json.dumps(body).encode(), headers={"Authorization": "Bearer " + W7.key(), "Content-Type": "application/json"}), timeout=400) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            t = e.read().decode(errors="replace")[:300]
            if e.code not in (429, 500, 502, 503, 504) or a == 3: raise RuntimeError(f"HTTP {e.code} {t}")
            time.sleep(60 if e.code == 429 else 15)
        except Exception as e:
            if a == 3: raise RuntimeError(type(e).__name__)
            time.sleep(15)


def go(m, n, dry):
    V, FS = lib(); docs = [{k: v for k, v in d.items() if k != "canary_string"} for d in V.W7.catalogue()]; f = W / f"result-{m}.json"; res = json.load(open(f)) if f.exists() else {}; lock = threading.Lock(); sel = json.load(open(W / "selection.json"))[m]["runs"]; sel = sorted(sel, key=lambda r: hashlib.sha256(("o" + r["t"]).encode()).hexdigest())[:n]
    def one(k):
        r, arm = k; x = None
        try: x = Run({**r, "m": m}, V, FS, docs, arm); o = {"diff": x.diff} if dry or x.diff else x.finish(); return r, arm, {**o, "held": [inner(c)[0] for c in x.held["tool_calls"]]}
        except Exception as e: return r, arm, {"lost": f"{type(e).__name__}: {str(e)[:200]}"}
        finally:
            if x is not None: x.w.close()
    K = [(r, a) for r in sel for a in (("N",) if dry else ("N", "K")) if dry or f"{r['t']}/{a}" not in res]; bad = 0
    with cf.ThreadPoolExecutor(int(os.environ.get('POOL', 2))) as ex:
        for r, arm, o in ex.map(one, K):
            if dry:
                if o.get("diff") or o.get("lost"): bad += 1; print(m, r["t"], r["was"], str(o)[:260])
                continue
            if "lost" in o: print(m, r["t"], arm, o["lost"], flush=True); continue
            with lock: res[f"{r['t']}/{arm}"] = {**r, **o}; json.dump(res, open(f, "w"), indent=1)
    print(m, "reopened" if dry else "done", len(K), "differences or errors", bad) if dry else print(m, "results", len(res), "of", 2 * len(sel))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["world"]: world()
    elif a == ["select"]: select()
    elif a[:1] in (["dry"], ["run"]): go(a[1], int(a[2]) if len(a) > 2 else 10 ** 6, a[0] == "dry")
    else: sys.exit(__doc__)
