"""D6 agent, Phase C/D: tests of the limits of two public candidate sources, offline, no model.

Run:  python3 -I design/package-v5/tools/d6a_source_limits.py [--selftest]
Reads (git-ignored): design/package-v5/inputs/pilot/local/d6a/{usertoolbench,momento}/ (public HF files, downloaded 2026-11-29).

For each source it reports [F]:
  catalogue size per decision, gold tools per task, how many users/personas and tasks,
  recurrence: share of a task's gold tools that appeared as gold tools in the same user's EARLIER tasks (own),
  against the same share using an equal number of earlier tasks drawn from OTHER users (placebo, mean of 20 seeds),
  against chance inside the catalogue (offering as many tools as the own history holds).
"""
import glob
import json
import os
import random
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "inputs", "pilot", "local", "d6a")


def recurrence(users, seeds=20):
    """users: {uid: [ (gold_set, catalogue_set) in time order ]}. Returns dict of aggregate numbers."""
    own_cov, plc_cov, chance_cov, n = [], [], [], 0
    ctx_sizes = []
    pool = [(u, i) for u, tasks in users.items() for i in range(len(tasks))]
    for u, tasks in users.items():
        for i in range(1, len(tasks)):
            gold, cat = tasks[i]
            if not gold:
                continue
            hist = set().union(*[tasks[j][0] for j in range(i)])
            own_cov.append(len(gold & hist) / len(gold))
            ctx_sizes.append(len(hist))
            # placebo: same number of earlier-task slots from other users (any position), same count of tasks
            others = [(v, j) for (v, j) in pool if v != u]
            ps = []
            for s in range(seeds):
                rnd = random.Random(1000 * s + i)
                pick = rnd.sample(others, min(i, len(others)))
                h2 = set().union(*[users[v][j][0] for v, j in pick])
                ps.append(len(gold & h2) / len(gold))
            plc_cov.append(sum(ps) / len(ps))
            # chance: offer as many tools as the own history holds, random inside this task's catalogue
            k = min(len(hist), len(cat))
            chance_cov.append(k / len(cat) if cat else 0.0)
            n += 1
    m = lambda x: sum(x) / len(x) if x else float("nan")
    return dict(tasks_scored=n, own=m(own_cov), placebo_others=m(plc_cov), chance_in_catalogue=m(chance_cov), mean_history_tools=m(ctx_sizes))


def load_usertoolbench():
    users, cat_sizes, gold_sizes, dup = {}, [], [], 0
    for f in sorted(glob.glob(os.path.join(ROOT, "usertoolbench", "persona*.jsonl"))):
        uid = os.path.basename(f)
        rows = [json.loads(l) for l in open(f, encoding="utf-8")]
        seq = []
        for r in rows:
            cat = {t["function"]["name"] for t in r["tools"]}
            gold = set()
            for ans in r["answer_list"]:
                for step in ans:
                    nm = step["action"]["name"]
                    if nm != "prepare_to_answer":
                        gold.add(nm)
            cat_sizes.append(len(cat))
            gold_sizes.append(len(gold))
            seq.append((gold, cat))
        users[uid] = seq
    return users, cat_sizes, gold_sizes


def load_momento():
    users, cat, gold_sizes = {}, set(), []
    rows = [json.loads(l) for l in open(os.path.join(ROOT, "momento", "scenarios.jsonl"), encoding="utf-8")]
    rows.sort(key=lambda r: r["current_date"])
    for r in rows:
        dag = r["action_dags"][0]
        gold = {n["tool"] for n in dag}
        cat |= gold
        gold_sizes.append(len(gold))
        users.setdefault(r["user_id"], []).append((gold, None))
    for u in users:  # catalogue = all tools seen as gold (lower bound of the 26-tool catalogue)
        users[u] = [(g, cat) for g, _ in users[u]]
    return users, len(cat), gold_sizes, rows


def stats(x):
    x = sorted(x)
    return dict(min=x[0], median=x[len(x) // 2], mean=round(sum(x) / len(x), 2), max=x[-1])


def selftest():
    users = {"a": [({"x"}, {"x", "y", "z"}), ({"x"}, {"x", "y", "z"}), ({"y"}, {"x", "y", "z"})],
             "b": [({"z"}, {"x", "y", "z"}), ({"z"}, {"x", "y", "z"})]}
    r = recurrence(users, seeds=5)
    assert r["tasks_scored"] == 3, r
    assert abs(r["own"] - (1 + 0 + 1) / 3) < 1e-9, r
    print("selftest ok")


def main():
    if "--selftest" in sys.argv:
        selftest()
        return
    selftest()
    u, cs, gs = load_usertoolbench()
    print("UserToolBench [F]: personas", len(u), "scenario rows", sum(len(v) for v in u.values()))
    print("  catalogue per row:", stats(cs), "| gold tools per row (non-chat):", stats(gs), "| rows with zero gold tools:", sum(1 for g in gs if g == 0))
    print("  distinct tool names overall:", len({n for v in u.values() for g, c in v for n in c}))
    print("  recurrence:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in recurrence(u).items()})
    m, ncat, gm, rows = load_momento()
    print("Momento [F]: users", len(m), "tasks", sum(len(v) for v in m.values()), "tasks per user:", stats([len(v) for v in m.values()]))
    print("  distinct gold tools overall:", ncat, "| gold tools per task:", stats(gm))
    print("  past sessions per task:", stats([len(r["sessions"]) for r in rows]))
    print("  recurrence:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in recurrence(m).items()})


if __name__ == "__main__":
    main()
