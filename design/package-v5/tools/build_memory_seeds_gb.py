"""Seeds for the A1M arm in group B (AUTH-047, part c; GROUPB-PROTOCOL.md). A copy of build_memory_seeds.py for the main study: the source runs are the same model's A1 PASS-1 runs of the main study (tags m1-<model>-a1-c*, reruns included) on the 57 dev tasks; only the sibling variant exists. Offline; no model request; run: python3 -I design/package-v5/tools/build_memory_seeds_gb.py mm|glm
[original text follows]

With `cross` (the low-recurrence end, written before the cross-scenario runs): the seeds of a task are the non-core tools the same model executed in its A1 runs of tasks of EARLIER SCENARIOS only
(scenarios in the fixed pilot order; no sibling tasks; the first scenario has no history and is not run), ordered by the number of earlier tasks they appeared in, then first use, at most 12.
Output: memory-seeds-cross-<model>.json.

For each sibling task 2 and 3 of a scenario, the seeds are the non-core tools that the same model EXECUTED in the earlier sibling tasks of its own A1 pilot run
(`route == "run"` events; any task outcome), ordered by the number of earlier tasks they appeared in, then first use, at most 12. Not gold. Tasks cut by a harness stop
(exception "Stop") are not used. Writes design/package-v5/inputs/pilot/local/memory-seeds-<model>.json (task ids and tool names: local, git-excluded) and prints counts only.
"""
import glob
import json
import os
import re
import sys

model = sys.argv[1]
assert model in ("mm", "glm")
CROSS = False
R = "design/package-v5/inputs/pilot/local/runs/"
TASKS = json.load(open("design/package-v5/inputs/main/MAIN-TASKS.json"))["tasks"]
DATA = os.environ.get("APPWORLD_ROOT", os.path.expanduser("~/r3-work/aw-root")) + "/data"


def is_core(n):
    app, name = re.split(r"__", n, maxsplit=1)
    return app == "supervisor" or name == "login"


used = {}                                  # task -> ordered unique executed non-core tool names
for d in sorted(glob.glob(R + f"m1-{model}-a1-c*")):
    if not os.path.exists(d + "/stats.json"):
        continue
    stopped = {t for t, r in json.load(open(d + "/stats.json"))["tasks"].items() if r.get("exception") not in (None, "TaskCap")}     # tasks cut by a stop or crash were rerun; their events are not used
    for line in open(d + "/events.jsonl"):
        e = json.loads(line)
        if e.get("type") == "call" and e.get("route") == "run" and e.get("task") not in stopped and e.get("inner") and not is_core(e["inner"]):
            used.setdefault(e["task"], [])
            if e["inner"] not in used[e["task"]]:
                used[e["task"]].append(e["inner"])
out, rows = {}, []
scens = sorted({t.split("_")[0] for t in TASKS}, key=lambda x: min(TASKS.index(t) for t in TASKS if t.startswith(x + "_")))
for si, scen in enumerate(scens):
    sibs = sorted(t for t in TASKS if t.startswith(scen + "_"))
    for k, t in enumerate(sibs):
        if CROSS:
            if si == 0:
                continue
            earlier = [e for sc in scens[:si] for e in sorted(x for x in TASKS if x.startswith(sc + "_"))]
        else:
            if k == 0:
                continue
            earlier = sibs[:k]
        count, first = {}, {}
        for e_ in earlier:
            for i, n in enumerate(used.get(e_, [])):
                count[n] = count.get(n, 0) + 1
                first.setdefault(n, (earlier.index(e_), i))
        seeds = sorted(count, key=lambda n: (-count[n], first[n]))[:12]
        need = {a.replace(".", "__") for a in json.load(open(f"{DATA}/tasks/{t}/ground_truth/required_apis.json")) if not is_core(a.replace(".", "__"))}
        out[t] = seeds
        rows.append((t, len(seeds), len(set(seeds) & need), len(need)))
json.dump(out, open(f"design/package-v5/inputs/pilot/local/memory-seeds-gb-{model}.json", "w"), indent=1)
print(f"model {model}: {len(out)} tasks with seeds; seeds per task min/mean/max {min(r[1] for r in rows)}/{sum(r[1] for r in rows)/len(rows):.1f}/{max(r[1] for r in rows)}")
print(f"seeds that are needed by the task (gold, reporting only): {sum(r[2] for r in rows)} of {sum(r[1] for r in rows)} seeds; needed APIs covered by seeds: {sum(r[2] for r in rows)} of {sum(r[3] for r in rows)}")
for r in rows:
    print(f"  {r[0]}: seeds {r[1]}, seeds needed {r[2]}, needed {r[3]}")
