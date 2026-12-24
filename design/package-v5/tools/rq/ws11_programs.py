#!/usr/bin/env python3
"""Module D, programs for repeated tasks (WS11; INT-T-185, INT-T-187). Train and dev tasks only; the benchmark's grader is never used.
  ws11_programs.py build MODEL [SCENARIO ...]    one program per finished earlier session: the model writes it from that session's log, the program is run in a fresh copy of the same task, and it is kept only if it makes
                                                 the same changes and gives the same answer as the session did; one repair with the difference shown
  ws11_programs.py check FILE                    internal (AppWorld python): run one program in a fresh world and print its changes"""
import ast, collections, concurrent.futures as cf, glob, json, os, pathlib, re, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws11"; VENV = os.path.expanduser("~/r3-work/venv/bin/python"); READ = re.compile(r"__(show|search|get|login)")
changing = lambda n: not READ.search(n) and not n.startswith("supervisor__")
norm = lambda n, a: json.dumps([n, {k: v for k, v in a.items() if k != "access_token"}], sort_keys=True, default=str)


def session(d, t):
    """Every call of a session: (tool, arguments, result, failed)."""
    f = glob.glob(f"{d}/experiments/outputs/*/tasks/{t}/logs/environment_io.md")[0]; p = re.split(r"(?m)^### Environment Interaction \S+\s*\n", open(f, errors="replace").read())[1:]; out = []
    for b in p:
        m = re.search(r"print\((\w+__\w+)\(\*\*(\{.*?\})\)\)\s*\n```", b, re.S)
        if not m: continue
        try: a = ast.literal_eval(m[2])
        except Exception: continue
        r = b[m.end():].replace("```", "").strip(); out.append((m[1], a, r, "Execution failed" in r[:60]))
    return out


RULES = """Rules for the program
- Define exactly one function: def run(args). args is a dict with the values that can differ between tasks of this kind.
- Call the app functions directly by the names in the log, with keyword arguments, for example venmo__show_transactions(access_token=token, page_index=0, page_limit=20). They return Python dicts and lists and raise an exception on an error.
- Get logins inside the program: supervisor__show_profile(), supervisor__show_account_passwords(), then the app's login function (the phone app uses the phone number as the username, the other apps the email).
- Read every page of a list until a page is empty. Never copy ids, names, dates or passwords from the log: look them up. Get today's date from phone__get_current_date_and_time() if it is needed.
- Values stated in the task text belong in args. Rules that are the same for every task of this kind belong in the program.
- Do not call supervisor__complete_task. Return the answer if the task asks a question, otherwise None. Only the Python standard library."""


def prompt(text, S, defs):
    log = []; keep = collections.Counter()
    for n, a, r, bad in S:
        keep[n] += 1
        if keep[n] > 6 and not n.endswith("complete_task"): continue
        log.append(f"{n}({', '.join(f'{k}={v!r}' for k, v in a.items() if k != 'access_token')})\n-> {re.sub(r'eyJ[A-Za-z0-9._-]+', '<token>', r)[:700 if keep[n] < 3 else 250]}")
    more = [f"{n}: {c} calls in all" for n, c in keep.items() if c > 6]
    return ("An assistant finished the task below by calling app functions. The same kind of task will come again with other values. Write a Python program that does any task of this kind, so that it does not have to be worked out again.\n\n"
            f"TASK\n{text}\n\nFUNCTIONS USED\n" + "\n".join(json.dumps(d) for d in defs) + "\n\nLOG OF THE FINISHED SESSION (long results shortened)\n" + "\n".join(log) + ("\n" + "; ".join(more) if more else "") + f"\n\n{RULES}\n\n"
            'Answer with two blocks and nothing else. First ```json {"does": "one sentence: what the program does and for which kind of task", "args": {"name": "meaning and type of each value, with its unit or format"}, "args_here": {"name": value for the task above}} ``` and then ```python the program ```.')


def parse(c):
    j = re.search(r"```json\s*(.*?)```", c, re.S); p = re.search(r"```python\s*(.*?)```", c, re.S)
    if not j or not p: return None, "the two blocks were not found"
    try: d = json.loads(j[1]); ast.parse(p[1])
    except Exception as e: return None, f"{type(e).__name__}: {e}"
    return ({**d, "code": p[1]}, None) if "def run(" in p[1] and isinstance(d.get("args_here"), dict) else (None, "run or args_here is missing")


WRAP = '''
import json as _j
_log = []
def _w(n, f):
    def g(*a, **k):
        r = f(*a, **k); _log.append([n, k]); return r
    return g
for _n in NAMES:
    if _n in globals(): globals()[_n] = _w(_n, globals()[_n])
try:
    _out = {"answer": run(ARGS), "error": None}
except Exception as _e:
    import traceback as _t
    _out = {"answer": None, "error": (_t.format_exc()[-600:])}
print("##D" + _j.dumps({**_out, "log": _log}, default=str))
'''


def check(path):
    """In the AppWorld python. The program runs in the same sandbox as the agent's own calls."""
    q = json.load(open(path)); os.environ.setdefault("APPWORLD_ROOT", os.path.expanduser("~/r3-work/aw-root")); from appworld import AppWorld, update_root; update_root(os.environ["APPWORLD_ROOT"])
    with AppWorld(task_id=q["task"], experiment_name=q["exp"], random_seed=100, raise_on_extra_parameters=True, include_direct_functions=True, direct_function_separator="__") as w:
        out = w.execute(q["code"] + WRAP.replace("NAMES", repr(q["names"])).replace("ARGS", repr(q["args"])))
    print("##R" + json.dumps(out[out.index("##D") + 3:] if "##D" in out else json.dumps({"error": out[-600:], "answer": None, "log": []})))


def trial(task, prog, names, tag):
    f = W / f"programs/tmp-{tag}.json"; f.write_text(json.dumps({"task": task, "code": prog["code"], "args": prog["args_here"], "names": names, "exp": f"ws11-{tag}"})); tmp = W / f"programs/root-{tag}"; tmp.mkdir(exist_ok=True)
    for x in os.listdir(os.path.expanduser("~/r3-work/aw-root")):      # own root with links, as in the harness: results are written here, the installation is only read
        if x != "experiments" and not (tmp / x).exists(): os.symlink(os.path.expanduser(f"~/r3-work/aw-root/{x}"), tmp / x)
    p = subprocess.run([VENV, "-I", str(HERE / "ws11_programs.py"), "check", str(f)], capture_output=True, text=True, timeout=300, env={"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], "APPWORLD_ROOT": str(tmp)}, cwd=str(tmp)); f.unlink(); shutil.rmtree(tmp, ignore_errors=True)      # removes the links and the trial output only, never the installation
    L = [l for l in p.stdout.splitlines() if l.startswith("##R")]; return json.loads(json.loads(L[-1][3:])) if L else {"error": p.stderr[-600:], "answer": None, "log": []}


def compare(got, want, answer):
    g = collections.Counter(norm(n, a) for n, a in got["log"]); w = collections.Counter(want); a, b = str(got["answer"] if got["answer"] is not None else "").strip().lower(), str(answer if answer is not None else "").strip().lower(); D = []
    if got["error"]: D.append("it stopped with an error:\n" + got["error"])
    if w - g: D.append(f"{sum((w - g).values())} changes of the session are missing, for example " + "; ".join(list((w - g))[:3]))
    if g - w: D.append(f"{sum((g - w).values())} changes were made that the session did not make, for example " + "; ".join(list((g - w))[:3]))
    if a != b: D.append(f"the answer was {a[:200]!r}, the session gave {b[:200]!r}")
    return "\n".join(D)


def one(mt, t, d, defs):
    import ws8_memory as M; S = session(d, t); names = sorted({n for n in defs if changing(n)}); done = [a for n, a, r, bad in S if n == "supervisor__complete_task" and not bad]; answer = done[-1].get("answer") if done else None
    want = [norm(n, a) for n, a, r, bad in S if changing(n) and not bad]; used = [defs[n] for n in dict.fromkeys(x[0] for x in S) if n in defs and not n.startswith("supervisor__complete")]; msgs = [{"role": "user", "content": prompt(M.instr(t), S, used)}]; rec = {"source": t, "session_changes": len(want), "rounds": []}
    for k in (1, 2):
        r = M.W7.post(M.MODELS[mt][1], msgs, {}); u = {x: r.get(x) for x in ("prompt", "cached", "completion")}; prog, err = parse(r.get("content") or "")
        if prog: got = trial(t, prog, names, f"{mt}-{t}-{k}"); err = compare(got, want, answer)
        rec["rounds"].append({**u, "difference": err or None})
        if prog: rec.update(does=prog.get("does"), args=prog.get("args"), args_here=prog["args_here"], code=prog["code"])
        if not err: rec["kept"] = True; return rec
        msgs += [{"role": "assistant", "content": r.get("content") or ""}, {"role": "user", "content": "The program was run on a fresh copy of the same task. Difference to the finished session:\n" + err[:3000] + "\n\nCorrect it and answer with both blocks again. If the session itself did something unnecessary, still follow it."}]
    rec["kept"] = False; return rec


def build(mt, only):
    sys.path.insert(0, str(HERE)); import ws8_memory as M; M.W7.CEILING = 10 ** 6      # request limit removed by the human (INT-T-187)
    defs = {}
    for f in glob.glob(os.path.expanduser("~/r3-work/aw-root/data/api_docs/function_calling/*.json")): defs.update({x["function"]["name"]: x["function"] for x in json.load(open(f))})
    runs = {t: v for t, v in M.source_runs(mt).items() if v[1]["terminated"] == "completed_called" and (not only or t.split("_")[0] in only)}; out = W / f"programs/{mt}.json"; res = json.load(open(out)) if out.exists() else {}
    todo = [t for t in sorted(runs) if t not in res]; print(mt, "sessions", len(runs), "to build", len(todo), flush=True)
    with cf.ThreadPoolExecutor(2) as ex:
        F = {ex.submit(one, mt, t, runs[t][0], defs): t for t in todo}
        for f in cf.as_completed(F):
            try: r = f.result()
            except Exception as e: print(F[f], "not built:", type(e).__name__, str(e)[:200], flush=True); continue
            res[F[f]] = r; json.dump(res, open(out, "w"), indent=1); print(F[f], "KEPT" if r["kept"] else "rejected", "rounds", len(r["rounds"]), "changes", r["session_changes"], "|", str(r["rounds"][-1]["difference"])[:230].replace("\n", " "), flush=True)
    b = [sum(x["prompt"] - .92 * (x["cached"] or 0) + 4 * x["completion"] for x in r["rounds"]) for r in res.values()]
    if b: print(mt, "kept", sum(r["kept"] for r in res.values()), "of", len(res), "| at first try", sum(r["kept"] and len(r["rounds"]) == 1 for r in res.values()), "| mean building bill", round(sum(b) / len(b)))


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""; build(sys.argv[2], sys.argv[3:]) if c == "build" else check(sys.argv[2]) if c == "check" else sys.exit(__doc__)
