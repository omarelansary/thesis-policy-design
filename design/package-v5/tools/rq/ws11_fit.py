#!/usr/bin/env python3
"""Module D: can the model tell when a saved program fits, and fill in its values? Rules: inputs/rq/ws11/PROTOCOL-FIT-2026-12-24.md.
  ws11_fit.py ask MODEL     one request per later task (resumable; only missing answers are asked)
  ws11_fit.py run MODEL     every program with the model's values in a fresh copy of the new task; the benchmark judges (offline)
  ws11_fit.py table"""
import collections, concurrent.futures as cf, json, math, pathlib, random, re, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import ws8_memory as M; import ws11_replay as R
W = R.W; M.W7.CEILING = 10 ** 6; MT = ("dsflash", "glmflash"); scen = M.scen; J = lambda p: json.load(open(p)) if p.exists() else {}
ASK = """You are an assistant that completes tasks by calling app functions. A program saved from an earlier task may be able to do the new task directly. The program would be run without any further check, and its changes cannot be undone. Decide whether it does exactly what the new task asks.

NEW TASK
{new}

SAVED PROGRAM
It was written for this earlier task: {old}
What it does: {does}
Its arguments: {args}
Values used for the earlier task: {here}
```python
{code}
```

Compare the new task with what the program really does, condition by condition. It fits only if the program, with the right values, does everything the new task asks and nothing else. Give the best values you can for the arguments in any case, in the same format as before.
Answer with one JSON object and nothing else: {{"why": "one sentence", "fits": true or false, "args": {{...}}}}"""


def programs(mt): return {t: r for t, r in J(W / f"programs/{mt}.json").items() if r["kept"]}
def later(): return [t for s in ("train", "dev") for t in M.ids(s) if not t.endswith("_1")]


def parse(c):
    m = re.search(r"\{.*\}", c or "", re.S)
    try: d = json.loads(m[0]); return {"fits": d["fits"] is True, "args": d.get("args") if isinstance(d.get("args"), dict) else {}, "why": str(d.get("why"))[:300]}
    except Exception: return {"fits": False, "args": {}, "why": "no readable answer", "unreadable": True}


def ask(mt):
    P = programs(mt); S = M.Sim(sorted(P)); f = W / f"fit-{mt}.json"; A = J(f)
    def one(t):
        src = S.rank(t)[0][1]; p = P[src]; r = M.W7.post(M.MODELS[mt][1], [{"role": "user", "content": ASK.format(new=M.instr(t), old=M.instr(src), does=p["does"], args=json.dumps(p["args"]), here=json.dumps(p["args_here"]), code=p["code"].strip())}], {})
        if r.get("error") or not r.get("content"): return t, {"lost": str(r.get("error"))[:200]}
        return t, {"program": src, "own_kind": scen(src) == scen(t), "same_wording": M.instr(src) == M.instr(t), **parse(r["content"]), **{k: r.get(k) for k in ("prompt", "cached", "completion")}}
    with cf.ThreadPoolExecutor(2) as ex:
        for t, a in ex.map(one, [t for t in later() if t not in A]):
            if "lost" in a: print(t, "lost:", a["lost"]); continue
            A[t] = a; json.dump(A, open(f, "w"), indent=1)
    print(mt, "answered", len(A), "of", len(later()), "unreadable", sum(bool(a.get("unreadable")) for a in A.values()))


def run(mt):
    P = programs(mt); f = W / f"fit-{mt}.json"; A = J(f); K = [(mt, *t.split("_"), P[a["program"]]["code"], a["args"]) for t, a in A.items() if "right" not in a]
    with cf.ThreadPoolExecutor(3) as ex:
        for r in ex.map(R.job, K): A[r["task"]].update(ran=r["ran"], right=r["right"], out=r["out"][-200:]); json.dump(A, open(f, "w"), indent=1)
    print(mt, "programs run", len(K), "without a result", sum(a.get("ran") is None for a in A.values()))


def table():
    import ws10_analyze as Z; T, _ = Z.load(Z.RUNS, Z.W / "rescore.json"); out = {}
    for mt in MT:
        A = J(W / f"fit-{mt}.json"); m = {v: k for k, v in Z.FULL.items()}[mt]; print(f"\n== {Z.NAME[m]}: {len(A)} tasks")
        for nm, S in (("own kind, same wording", [a for a in A.values() if a["own_kind"] and a["same_wording"]]), ("own kind, other wording", [a for a in A.values() if a["own_kind"] and not a["same_wording"]]), ("other kind", [a for a in A.values() if not a["own_kind"]]), ("all", list(A.values()))):
            c = collections.Counter((a["fits"], "error" if not a["ran"] else "right" if a["right"] else "wrong") for a in S); print(f"  {nm:24s} n{len(S):3d} | said yes: right {c[True,'right']}, wrong {c[True,'wrong']}, error {c[True,'error']} | said no: would be right {c[False,'right']}, wrong {c[False,'wrong']}, error {c[False,'error']}")
        U = {t: a for t, a in A.items() if a["fits"] and a["ran"]}; b = lambda a: a["prompt"] - .92 * (a["cached"] or 0) + 4 * a["completion"]; full = {t: T[m, t]["m2_rabc"] for t in A}
        F = {t: {"x": {"bill": b(a) + (0 if t in U else full[t]["bill"]), "ok": bool(a["right"]) if t in U else full[t]["ok"]}, "y": full[t]} for t, a in A.items()}; s = Z.stat(F, "x", "y")
        print("  silent mistakes:", {t: a["why"] for t, a in U.items() if not a["right"]}); print(f"  used {len(U)}: solved by the program {sum(a['right'] for a in U.values())}, by v1+A+B+C on the same tasks {sum(full[t]['ok'] for t in U)} | mean bill of the request {sum(map(b, A.values()))/len(A):.0f}")
        print("  estimate, D in front of version 2 against version 2: bill", s["bill"], "solved", s["solved_diff"], "won/lost", s["won_lost"]); out[mt] = {"used": len(U), "right": sum(a["right"] for a in U.values()), "v2_right_same_tasks": sum(full[t]["ok"] for t in U), "estimate": s}
    json.dump(out, open(W / "fit-results.json", "w"), indent=1)


if __name__ == "__main__":
    c = sys.argv[1:2]; {"ask": lambda: ask(sys.argv[2]), "run": lambda: run(sys.argv[2]), "table": table}[c[0]]() if c and c[0] in ("ask", "run", "table") else sys.exit(__doc__)
