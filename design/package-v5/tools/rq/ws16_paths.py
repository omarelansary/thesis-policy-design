#!/usr/bin/env python3
"""WS16 (INT-T-211): what happens between "the agent needs a tool" and "the tool runs"? Offline, stored runs only, no request.
  extract   one short record per run (real task only): per step the reasoning, text, calls, results; writes ws16/live/steps-*.jsonl (not committed)
Runs: WS14 practice (138 tasks), WS15 version 3 and the December runs of v0 and default on held-out part 1. Held-out parts 2 and 3 are never opened."""
import glob, json, multiprocessing, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[4]; IN = ROOT / "design/package-v5/inputs"; LOCAL = IN / "pilot/local"; OUT = IN / "rq/ws16/live"
nm = lambda z: (z.get("function") or z).get("name")


def one(job):
    src, m, arm, t, f, ok = job; steps = []; dec0 = None; prev = 0
    for l in open(f):
        if "Real Task Instruction" not in l: continue
        x = json.loads(l); ms = x["input"]["messages"]; dec = sorted(nm(z) for z in x["input"].get("tools") or [])
        if dec0 is None: dec0 = dec; prev = len(ms); task = next(str(q["content"]) for q in ms if q.get("role") == "user" and "Real Task Instruction" in str(q.get("content")))
        elif steps:
            for q in ms[prev:]:
                if q.get("role") == "tool":
                    c = str(q.get("content")); r = {"id": q.get("tool_call_id"), "t": c[:600], "n": len(c)}
                    if c.startswith("[{") and '"function"' in c[:4000]: r["shown"] = re.findall(r'"name": "([a-z_]+__[a-z_]+)"', c)
                    steps[-1]["res"].append(r)
                elif q.get("role") == "user": steps[-1]["user"] = str(q.get("content"))[:300]
            prev = len(ms)
        ch = ((x.get("output") or {}).get("choices") or [None])[0]
        if not ch: continue
        o = ch["message"]; steps.append({"why": o.get("reasoning_content") or o.get("reasoning") or "", "text": o.get("content") or "", "finish": ch.get("finish_reason"), "changed_tools": dec != dec0, "usage": {k: v for k, v in ((x["output"].get("usage") or {}).items()) if isinstance(v, int)},
                                         "calls": [[c.get("id"), c["function"]["name"], c["function"]["arguments"] or ""] for c in o.get("tool_calls") or []], "res": []})
    return json.dumps({"src": src, "m": m, "arm": arm, "t": t, "ok": ok, "dec": dec0, "task": task if dec0 is not None else None, "steps": steps})


def extract():
    P = json.load(open(IN / "rq/ws15/plans/heldout-part1.json"))["tasks"]; ST = json.load(open(IN / "rq/ws15/stored.json")); jobs = []
    log = lambda run, tag, t: glob.glob(f"{LOCAL}/{run}/{tag}/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl")
    for m in ("ds", "gl", "gp"):
        for t in P:
            for v, a in ST.get(f"{m}/{t}", {}).items():
                if v in ("a1", "v0"): jobs += [("held1", m, v, t, f, a["ok"]) for f in log("runs-rq-heldout", a["tag"], t)]
    for run, src in (("runs-ws14", "practice"), ("runs-ws15", "held1")):
        for d in sorted((LOCAL / run).glob("sc*")):
            if not (d / "evaluation.json").exists(): continue
            ev = json.load(open(d / "evaluation.json"))["individual"]; arm = d.name.split("-")[2]; arm = {"pol_nocon": "v0", "m2_rabc": "v2", "m3_rabk": "v3"}.get(arm, arm)
            for f in glob.glob(f"{d}/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"):
                t = f.split("/tasks/")[1].split("/")[0]; ok = ev.get(t, {}).get("success")
                if ok is not None: jobs.append((src, d.name[2:4], arm if arm in ("a1", "v0", "v2", "v3") else "v3" if run == "runs-ws15" else arm, t, f, bool(ok)))
    print(len(jobs), "runs"); jobs.sort(key=lambda j: -pathlib.Path(j[4]).stat().st_size)
    with multiprocessing.Pool(4) as p, open(OUT / "steps.jsonl", "w") as h:
        for r in p.imap_unordered(one, jobs, 4): h.write(r + "\n")


if __name__ == "__main__":
    f = {"extract": extract}.get(sys.argv[1] if len(sys.argv) > 1 else ""); f() if f else sys.exit(__doc__)
