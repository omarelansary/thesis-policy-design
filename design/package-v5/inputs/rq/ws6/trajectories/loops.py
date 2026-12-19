"""Perseveration loops: runs of >= K consecutive turns that issue the identical call(s). Context of the run start, what is looped, outcome. Offline, stdlib only.
Writes loops.json, loops.md. Run: python3 -I loops.py"""
import json, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); WS6 = os.path.dirname(HERE); PKG = os.path.dirname(os.path.dirname(os.path.dirname(WS6)))
K = 4
BLK = re.compile(r"### Environment Interaction (\d+)(?:\.(\d+))?\n-+\n```python\n(.*?)\n```\n\n```\n(.*?)\n```", re.S)
tp = [json.loads(l) for l in open(os.path.join(WS6, "data", "taskpasses.jsonl"))]
beh = {(r["model"], r["arm"], r["task"]): r for r in (json.loads(l) for l in open(os.path.join(HERE, "behaviour.jsonl")))}
def cls(code):
    m = re.match(r"print\((\w+)\(", code)
    if m:
        n = m.group(1)
        return "login" if n.endswith("__login") else ("supervisor" if n.startswith("supervisor__") else "api")
    if code.startswith("print('[{\"function\"") or code.startswith("print('no_match'"): return "search"
    if code.strip() == "": return "empty"
    return "other"
res = []
for r in tp:
    folder = r["folder"]; env = os.path.join(PKG, folder, "experiments", "outputs", os.path.basename(folder), "tasks", r["task"], "logs", "environment_io.md")
    t = open(env, errors="replace").read()
    turns = collections.OrderedDict()
    for m in BLK.finditer(t):
        turns.setdefault(int(m.group(1)), []).append((m.group(3), m.group(4)))
    seq = [(k, tuple(c for c, _ in v), tuple(o.startswith(("Execution failed", "error:")) for _, o in v)) for k, v in turns.items()]
    runs = []; i = 0
    while i < len(seq):
        j = i
        while j + 1 < len(seq) and seq[j + 1][1] == seq[i][1] and seq[i][1] != ("",): j += 1
        if j - i + 1 >= K: runs.append((i, j))
        i = j + 1
    d = {"model": r["model"], "arm": r["arm"], "task": r["task"], "scen": r["scen"], "success": bool(r["success"]), "klass": r["klass"], "bill": r["bill"], "runs": []}
    for i, j in runs:
        code = seq[i][1][0]; c = cls(code)
        prev = seq[i - 1][1] if i > 0 else ()
        prevc = cls(prev[0]) if prev else "start"
        err = all(seq[i][2])
        d["runs"].append({"start_turn": seq[i][0], "len": j - i + 1, "class": c, "name": (re.match(r"print\((\w+)\(", code) or [None, code[:30]])[1], "prev_class": prevc, "all_error": err})
    res.append(d)
json.dump(res, open(os.path.join(HERE, "loops.json"), "w"))
md = ["| model | arm | n | tasks with a run >= %d | share | login runs | api runs (error) | api runs (success) | search runs | other | mean turns in run (tasks with a run) | success when run present | success when none |" % K, "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for model in ("deepseek", "gptoss", "glm"):
    for arm in ("a1", "pol_nocon", "pol", "pol_noexp", "pol_forcectl"):
        S = [d for d in res if d["model"] == model and d["arm"] == arm]
        if not S: continue
        W = [d for d in S if d["runs"]]
        cnt = collections.Counter()
        for d in W:
            for ru in d["runs"]:
                k = ru["class"] if ru["class"] != "api" else ("api_err" if ru["all_error"] else "api_ok")
                cnt[k] += 1
        tl = [sum(ru["len"] for ru in d["runs"]) for d in W]
        sw = [d["success"] for d in W]; sn = [d["success"] for d in S if not d["runs"]]
        md.append(f"| {model} | {arm} | {len(S)} | {len(W)} | {len(W)/len(S):.3f} | {cnt['login']} | {cnt['api_err']} | {cnt['api_ok']} | {cnt['search']} | {cnt['supervisor']+cnt['other']+cnt['empty']} | {sum(tl)/max(1,len(tl)):.1f} | {sum(sw)}/{len(sw)} | {sum(sn)}/{len(sn)} |")
md.append("\nPrevious-turn class at the start of login runs (turn type just before the loop begins):\n")
for model in ("glm", "gptoss", "deepseek"):
    for arm in ("a1", "pol"):
        c = collections.Counter(ru["prev_class"] for d in res if d["model"] == model and d["arm"] == arm for ru in d["runs"] if ru["class"] == "login")
        if c: md.append(f"- {model} {arm}: {dict(c)}")
md.append("\nLooped call names (top, all arms): ")
for model in ("glm", "gptoss", "deepseek"):
    for arm in ("a1", "pol"):
        c = collections.Counter(ru["name"] for d in res if d["model"] == model and d["arm"] == arm for ru in d["runs"])
        md.append(f"- {model} {arm}: {c.most_common(6)}")
open(os.path.join(HERE, "loops.md"), "w").write("\n".join(md) + "\n"); print("\n".join(md))
