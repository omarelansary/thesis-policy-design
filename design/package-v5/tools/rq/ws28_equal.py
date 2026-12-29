#!/usr/bin/env python3
"""WS28 check without a model: the calls of AppWorld's own solution of a PRACTICE task, once directly and once through the real Executor. Every answer and the grading must be the same.   ws28_equal.py TASK...   (AppWorld's Python)"""
import json, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import executor_link as EL
os.environ.setdefault("APPWORLD_ROOT", os.path.expanduser("~/r3-work/aw-root"))
from appworld import AppWorld, update_root
update_root(os.environ["APPWORLD_ROOT"]); K = dict(random_seed=100, raise_on_extra_parameters=True, include_direct_functions=True, direct_function_separator="__", raise_on_unsafe_execution=False, raise_on_unsafe_syntax=False)
plain = lambda o: json.loads(json.dumps(o, default=str))


def same(o):      # 4.0 in Python is written 4 in JavaScript: the same number
    return {k: same(v) for k, v in o.items()} if isinstance(o, dict) else [same(v) for v in o] if isinstance(o, list) else int(o) if isinstance(o, float) and o.is_integer() else o


def grade(w): r = w.evaluate(); return r.success, r.pass_count, r.num_tests


def direct(t):
    with AppWorld(task_id=t, experiment_name="ws28-equal-direct", load_ground_truth=True, ground_truth_mode="full", **K) as w:
        L = []; req = w.requester; old = req.request

        def request(_app_name, _api_name, **k):
            n = len(L); L.append([_app_name, _api_name, plain({x: v for x, v in k.items() if x not in ("raise_on_failure", "track", "show", "client")}), None])
            out = old(_app_name, _api_name, **k); L[n][3] = plain(out); return out
        req.request = request; code = w.task.ground_truth.compiled_solution_code; out = w.execute(code + "\nsolution(apis, requester)" if "def solution" in code else code); req.request = old
        return L, grade(w), out[:300]


def through(t, L):
    with AppWorld(task_id=t, experiment_name="ws28-equal-executor", **K) as w:
        B, C = EL.S["bridge"], EL.Client(EL.S["copy"]); B.world, swap, bad = w, {}, []; sub = lambda o: {k: swap.get(v, v) if isinstance(v, str) else v for k, v in o.items()}
        for i in range(0, len(L), 200):
            part = [[a, n, sub(k)] for a, n, k, _ in L[i:i + 200]]; step = 1 if any(n == "login" for _, n, _ in part) else len(part)
            for j in range(0, len(part), step):
                p = [[a, n, sub(k)] for a, n, k in part[j:j + step]]; w.requester.reset_request_count(); r = C.call("execute", {"code": "const L=%s; const o=[]; for (const [a,n,k] of L){const r=await tools[a].org.main[a+'_'+n](k); const s=JSON.stringify(r.ok? r.data.structuredContent?.response ?? r.data : r); o.push(s.length>140000/L.length ? [s.length,s.slice(0,Math.floor(20000/L.length))] : [s.length,s.slice(0,Math.floor(20000/L.length))])} return JSON.stringify(o);" % json.dumps(p)})
                for (a, n, k, want), (size, head) in zip(L[i + j:i + j + step], json.loads(r)):
                    if n == "login": tok = B.last["response"]["access_token"]; swap[want["access_token"]] = tok; continue
                    s = json.dumps(same(want), separators=(",", ":"), ensure_ascii=False)
                    if size != len(s.encode("utf-16-le")) // 2 or s[:len(head)] != head: bad.append([a, n, s[:120], head[:120]])
        w.execute("pass"); return bad, grade(w)


EL.take(); call = EL.S["bridge"].call


def keep(app, name, args): x = call(app, name, args); EL.S["bridge"].last = x.get("structuredContent"); return x


EL.S["bridge"].call = keep
for t in sys.argv[1:]:
    L, g, out = direct(t); bad, g2 = through(t, L); print(t, len(L), "calls; direct", g, "through Executor", g2, "; different answers", len(bad), bad[:2] if bad else "", "" if g[0] else out, flush=True)
