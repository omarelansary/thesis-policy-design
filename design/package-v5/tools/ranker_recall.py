"""Offline ranker-recall study (AUTH-037 Stage 0; no model request). Prints counts only; task text and queries stay local.

Question: how well does P1's BM25 (names + descriptions + parameter descriptions, top 3) find the APIs a task needs, and how much of
that is flattered by the part of the catalogue that no train or dev task uses (four apps, 244 definitions)?
Study 1 (instruction as one query, k = 3, 10, 20): a rough upper bound on what one query can do; the agent composes its own queries.
Study 2 (the model's own queries recorded in P1's no-memory runs): discovery of needed APIs, replication of P1's search to
validate it, and the same queries re-run over the catalogue restricted to the apps some task needs (the counterfactual).
'Needed' = the non-core APIs of the task's ground-truth required_apis.json (a reference list, not a necessity set).
Run: python3 -I design/package-v5/tools/ranker_recall.py
"""
import glob
import json
import math
import os
import re

DATA = os.path.expanduser("~/r3-work/aw-root/data")
RUNS = "design/package-v5/inputs/p1/local/runs"
SEARCH = "tools__search"


def words(s):
    return [w for w in re.split(r"[^a-z0-9]+", s.lower().replace("__", " ").replace("_", " ")) if w]


def doc_text(d):
    fn = d["function"]
    props = fn.get("parameters", {}).get("properties", {})
    return " ".join([fn["name"], fn.get("description", "")] + list(props) + [str(v.get("description", "")) for v in props.values()])


class BM25:  # same scoring as p1_memory.py / p3_two_need.py (k1 = 1.2, b = 0.75), copied so no AppWorld import is needed
    def __init__(self, docs, k1=1.2, b=0.75):
        self.docs = docs
        self.tf = [words(doc_text(d)) for d in docs]
        self.avg = sum(map(len, self.tf)) / max(len(self.tf), 1)
        df = {}
        for t in self.tf:
            for w in set(t):
                df[w] = df.get(w, 0) + 1
        n = len(docs)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}
        self.k1, self.b = k1, b

    def rank(self, query):
        q = words(query)
        scores = []
        for i, t in enumerate(self.tf):
            s = 0.0
            for w in q:
                f = t.count(w)
                if f:
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(t) / self.avg))
            if s > 0:
                scores.append((s, i))
        scores.sort(key=lambda x: (-x[0], x[1]))
        return [self.docs[i]["function"]["name"] for _, i in scores]


def is_core(name):
    app, rest = name.split("__", 1)
    return app == "supervisor" or rest == "login"


defs = []
for f in sorted(glob.glob(f"{DATA}/api_docs/function_calling/*.json")):
    defs += json.load(open(f))
app_of = lambda n: n.split("__", 1)[0]
full = [d for d in defs if not is_core(d["function"]["name"])]          # 458 searchable, api_docs included, as in P1
ids = []
for sp in ("train", "dev"):
    ids += [l.strip() for l in open(f"{DATA}/datasets/{sp}.txt") if l.strip()]
need = {}
for t in ids:
    need[t] = {r.replace(".", "__") for r in json.load(open(f"{DATA}/tasks/{t}/ground_truth/required_apis.json"))}
    need[t] = {n for n in need[t] if not is_core(n)}
used_apps = {app_of(n) for s in need.values() for n in s}
used = [d for d in full if app_of(d["function"]["name"]) in used_apps]
unused_names = {d["function"]["name"] for d in full if app_of(d["function"]["name"]) not in used_apps}
print(f"catalogue: {len(full)} searchable definitions; apps some task needs: {sorted(used_apps)} -> {len(used)} definitions; "
      f"never-needed apps hold {len(unused_names)} (api_docs included)")
bm_full, bm_used = BM25(full), BM25(used)

print("\nSTUDY 1: instruction as a single query (rough bound; one query cannot do what an agent's several can)")
for k in (3, 10, 20):
    rec_f, rec_u, all_f, all_u, n = 0.0, 0.0, 0, 0, 0
    for t in ids:
        if not need[t]:
            continue
        q = json.load(open(f"{DATA}/tasks/{t}/specs.json"))["instruction"]
        rf, ru = set(bm_full.rank(q)[:k]), set(bm_used.rank(q)[:k])
        rec_f += len(need[t] & rf) / len(need[t]); rec_u += len(need[t] & ru) / len(need[t])
        all_f += need[t] <= rf; all_u += need[t] <= ru; n += 1
    print(f"  k={k:2d}: mean recall of needed APIs full {rec_f / n:.3f} vs used-app catalogue {rec_u / n:.3f}; "
          f"all needed in top-k full {all_f / n:.3f} vs {all_u / n:.3f} ({n} tasks)")

print("\nSTUDY 2: the model's own queries in P1's no-memory runs (GLM-5.3, GMICloud, appended discovery)")
tot = dict(sessions=0, needed=0, found=0, all_found=0, queries=0, hit_full=0, hit_used=0, slots=0, slots_unused=0, same_top3=0,
           repl_ok=0, repl_total=0, discovered=0, discovered_needed=0)
for run in ("p1-main-glm-5.3-none-r1", "p1-main-glm-5.3-none-r2"):
    stats = json.load(open(f"{RUNS}/{run}/stats.json"))["tasks"]
    for t, st in stats.items():
        if st.get("exception") or t not in need or not need[t]:
            continue
        path = f"{RUNS}/{run}/experiments/outputs/{run}/tasks/{t}/logs/lm_calls.jsonl"
        if not os.path.exists(path):
            continue
        calls = [json.loads(l) for l in open(path)]
        start = {x["function"]["name"] for x in calls[0]["input"]["tools"]}
        final = {x["function"]["name"] for x in calls[-1]["input"]["tools"]}
        discovered = final - start
        queries = []
        for m in calls[-1]["input"]["messages"]:
            if m.get("role") == "assistant":
                for c in m.get("tool_calls") or []:
                    if c["function"]["name"] == SEARCH:
                        try:
                            queries.append(json.loads(c["function"]["arguments"]).get("query", ""))
                        except Exception:
                            pass
        tot["sessions"] += 1
        tot["needed"] += len(need[t])
        tot["found"] += len(need[t] & discovered)
        tot["all_found"] += need[t] <= discovered
        tot["discovered"] += len(discovered)
        tot["discovered_needed"] += len(need[t] & discovered)
        replay = set()
        for q in queries:
            rf, ru = bm_full.rank(q)[:3], bm_used.rank(q)[:3]
            tot["queries"] += 1
            tot["hit_full"] += bool(need[t] & set(rf))
            tot["hit_used"] += bool(need[t] & set(ru))
            tot["slots"] += len(rf)
            tot["slots_unused"] += sum(1 for n in rf if n in unused_names)
            tot["same_top3"] += set(rf) == set(ru)
            replay |= set(rf)
        tot["repl_total"] += 1
        tot["repl_ok"] += (replay - start) == discovered
T = tot
print(f"  sessions {T['sessions']} (needed non-core APIs {T['needed']}); needed APIs discovered by search {T['found']} "
      f"= {T['found'] / T['needed']:.3f}; sessions with every needed API discovered {T['all_found']} = {T['all_found'] / T['sessions']:.3f}")
print(f"  replication of P1's search from the recorded queries reproduces the discovered set in {T['repl_ok']} of {T['repl_total']} sessions")
print(f"  queries {T['queries']} ({T['queries'] / T['sessions']:.2f} per session); top-3 contains a needed API: full catalogue {T['hit_full'] / T['queries']:.3f}, "
      f"used-app catalogue {T['hit_used'] / T['queries']:.3f}; identical top-3 in both {T['same_top3'] / T['queries']:.3f}")
print(f"  result slots filled by never-needed apps: {T['slots_unused']} of {T['slots']} = {T['slots_unused'] / T['slots']:.3f}")
print(f"  discovered APIs that the reference list needs: {T['discovered_needed']} of {T['discovered']} = {T['discovered_needed'] / T['discovered']:.3f}")
