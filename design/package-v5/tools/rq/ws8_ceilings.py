#!/usr/bin/env python3
"""WS8 step 0: where could ANY memory act on the policy that was run? Offline; reads stored held-out runs only (already unblinded, aggregate use); no model request.
  python3 -I tools/rq/ws8_ceilings.py
Every billed request of a policy task-pass is put in exactly ONE class (first match in the order below); the share of the arm's bill in a class is the most a memory aimed at that class could remove
if it were free, exact and changed nothing else. It is a room with behaviour held fixed, not an effect.
  predictor   the exposure predictor's request (n_tools 0)                -> memory that replaces the prediction
  facts       every call is supervisor__show_* (who the user is)          -> memory of user facts
  login       every call is a login (or a login plus supervisor__show_*)  -> memory of credentials/tokens
  search      at least one call is tools__search                          -> memory of tool names, search history
  error       at least one call, and every result of the request is an error -> memory of lessons
  repeat      all calls repeat an (inner) tool already used in this task  -> memory of procedures (loops, pages) could at most compress these
  newwork     first use of at least one tool
  text        no tool call
Bill unit: (prompt-cached) + 0.08*cached + 4*completion."""
import collections, glob, json, os, pathlib, random, re
PK = pathlib.Path(__file__).resolve().parents[2]
ROOT = PK / "inputs/pilot/local/runs-rq-heldout"
OUT = PK / "inputs/rq/ws8/offline/ceilings.json"
ARMS = {"deepseek": "scds-c1-pol_nocon-p1", "gptoss": "scgp-c1-pol-p1", "glm": "scgl-c1-pol-p1"}
CLASSES = ["predictor", "facts", "login", "search", "error", "repeat", "newwork", "text"]


def classify(call, evs, used):
    if call["n_tools"] == 0:
        return "predictor"
    names = [e.get("inner") or e["name"] for e in evs if e["type"] == "call"]
    res = [e for e in evs if e["type"] == "result"]
    if not call["tool_calls"]:
        return "text"
    if any(n == "tools__search" for n in call["tool_calls"]):
        c = "search"
    elif names and all(n.startswith("supervisor__show") for n in names):
        c = "facts"
    elif names and all(n.endswith("__login") or n.startswith("supervisor__show") for n in names):
        c = "login"
    elif res and all(e.get("error") for e in res):
        c = "error"
    elif names and all(n in used for n in names):
        c = "repeat"
    else:
        c = "newwork"
    used.update(names)
    return c


def main():
    out = {}
    for m, pre in ARMS.items():
        per = collections.defaultdict(collections.Counter); cnt = collections.Counter(); seen = set()
        for d in sorted(glob.glob(str(ROOT / (pre + "-c*")))):
            if not re.fullmatch(re.escape(pre) + r"-c\d+(-r\d+)?", os.path.basename(d)) or not os.path.exists(d + "/stats.json") or not os.path.exists(d + "/events.jsonl"):
                continue
            st = json.load(open(d + "/stats.json"))["tasks"]
            ok = {t for t, r in st.items() if r.get("exception") != "Stop"} - seen
            calls = collections.defaultdict(list); evs = collections.defaultdict(lambda: collections.defaultdict(list))
            for l in open(d + "/trace/calls.jsonl"):
                r = json.loads(l)
                if r["task"] in ok and r["status"] == "ok": calls[r["task"]].append(r)
            for l in open(d + "/events.jsonl"):
                e = json.loads(l)
                if e.get("task") in ok and e["type"] in ("call", "result"): evs[e["task"]][e["step"]].append(e)
            for t in ok:
                seen.add(t); used = set(); steps = sorted(s for s in evs[t] if any(e["type"] == "call" for e in evs[t][s])); k = 0
                for c in calls[t]:
                    ev = []
                    if c["n_tools"] and c["tool_calls"] and k < len(steps):
                        ev = evs[t][steps[k]]; k += 1
                    b = (c["prompt"] - c["cached"]) + .08 * c["cached"] + 4 * c["completion"]
                    z = classify(c, ev, used); per[t][z] += b; cnt[z] += 1
        g = collections.defaultdict(list)
        for t in per: g[t.rsplit("_", 1)[0]].append(per[t])
        L = list(g.values()); rng = random.Random(20261222)
        share = lambda rows: {z: sum(r[z] for r in rows) / sum(sum(r.values()) for r in rows) for z in CLASSES}
        bs = [share(sum(rng.choices(L, k=len(L)), [])) for _ in range(1000)]
        p = share(sum(L, []))
        out[m] = {"tasks": len(per), "scenarios": len(L), "requests": dict(cnt), "bill_share": {z: [round(p[z], 4)] + [round(sorted(b[z] for b in bs)[i], 4) for i in (25, 974)] for z in CLASSES}}
        print(m, len(per), {z: out[m]["bill_share"][z] for z in CLASSES}, dict(cnt))
    OUT.write_text(json.dumps(out, indent=1))


main()
