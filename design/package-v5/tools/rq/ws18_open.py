"""INT-T-226: what is still wrong in version 4. (1) every failed run: needed tools never used and where they were, end of the run, failed checks; (2) repeats refused: what came before; (3) incomplete start lists on repeated tasks although a fresh prediction was joined. Offline."""
import collections, contextlib, glob, io, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq")
with contextlib.redirect_stdout(io.StringIO()): import ws18_reach as Z
R, W = Z.R, Z.W; RES = {(o["m"], o["arm"], o["t"]): o for o in json.load(open(R.Q + "live-result.json"))}
MISS = collections.defaultdict(list); [MISS[c[:3]].append((c[3].replace("__", "."), c[4], c[5])) for c in Z.CASE]
EV = {}
for f in glob.glob(f"{W.L}sc*-m18*/evaluation.json"):
    tag = f.split("runs-ws18/")[1]; k = (tag[2:4], re.search(r"m\d_rabk", tag)[0])
    for t, e in json.load(open(f))["individual"].items(): EV[(*k, t)] = e
def chk(e): return " || ".join(re.sub(r"\s+", " ", x["requirement"])[:95] for x in e.get("failures", [])[:3])
if __name__ == "__main__":
    arm = "m4_rabk"
    if "runs" in sys.argv:
        for (m, a, t), o in sorted(RES.items()):
            if a != arm or o["ok"]: continue
            names, ev = R.H[m, a, t]; last = ev[-1] if ev else ("-", {}, "", "", False); done = last[0] == "supervisor__complete_task"
            print(m, t, "steps", o["steps"], "|", ("said done" if done and (last[1].get("status") or "success") == "success" else "gave up" if done else "no end"), "| errors", sum(e[4] for e in ev), "| not used:", "; ".join(f"{n} [{w}; {u}]" for n, w, u in MISS[m, a, t]) or "-", "| checks:", chk(EV[m, a, t]))
    if "repeat" in sys.argv:
        for m in ("ds", "gl", "gp"):
            for a in ("m4_rabk", "m3_rabk"):
                c = collections.Counter(); runs = collections.defaultdict(list)
                for (x, b, t), (names, ev) in R.H.items():
                    if (x, b) != (m, a): continue
                    for i, e in enumerate(ev):
                        if e[3].startswith("Not run: "): c[e[0]] += 1; runs[t].append(e[0].split("__")[1])
                print(m, a, "refused repeats", sum(c.values()), "in", len(runs), "runs", c.most_common(6)); 
                if m == "gl": [print("     ", t, "ok" if RES[m, a, t]["ok"] else "failed", v[:12]) for t, v in runs.items()]
    if "lists" in sys.argv:
        for m in ("ds", "gl", "gp"):
            c = collections.Counter(); n = 0
            for (x, b, t), (names, ev) in R.H.items():
                if (x, b) != (m, arm) or t not in R.need: continue
                mis = R.need[t] - names; n += bool(mis); c.update(mis)
            print(m, "tasks with an incomplete start list", n, "of", sum(1 for k in R.H if k[:2] == (m, arm) and k[2] in R.need), c.most_common(12))
