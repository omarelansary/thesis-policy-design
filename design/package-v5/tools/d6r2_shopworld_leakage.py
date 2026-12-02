"""D6 agent, round 2: leakage and baseline checks of ShopWorld (offline, no model). Run: python3 -I design/package-v5/tools/d6r2_shopworld_leakage.py > inputs/d6-agent/d6r2-shopworld-leakage-output.txt
Checks what a reader could get right WITHOUT the memory (position, price, rating, option popularity), and what a programmatic reader gets right from each memory file (the information content of each write rule)."""
import collections
import json
import os
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
w = json.load(open(HERE.parent / "inputs/pilot/local/d6a/r2pd/units3.json", encoding="utf-8"))
decs = [(u, d) for u in w["C"] for d in u["decisions"]]
n = len(decs)
print(f"C: {n} decisions of {len(w['C'])} users (chance 1/6 = 0.167)")
pos = collections.Counter(int(d["target"].rsplit("-", 1)[1]) for u, d in decs)
print("target position counts 0..5:", [pos[i] for i in range(6)], "(uniform would be", n / 6, ")")


def rank_hit(key, rev):
    return sum(sorted(d["options"], key=lambda o: (o[key], o["id"]), reverse=rev)[0]["id"] == d["target"] for u, d in decs) / n


print(f"memory-free heuristics: cheapest option {rank_hit('price', False):.3f}, highest rated {rank_hit('rating', True):.3f}, first listed {sum(d['options'][0]['id'] == d['target'] for u, d in decs) / n:.3f}")


def popular_attr(d):
    c = {a: collections.Counter(o[a] for o in d["options"]) for a in ("brand", "eco", "size")}
    return max(d["options"], key=lambda o: (sum(c[a][o[a]] for a in c), o["id"]))["id"]


print(f"most-common-attribute option: {sum(popular_attr(d) == d['target'] for u, d in decs) / n:.3f}")
pop = w["meta"]["pop"]


def match(o, p):
    return sum(o[a] == p[a] for a in ("brand", "eco", "size"))


print(f"crowd-popular preference reader (POP file): {sum(max(d['options'], key=lambda o: (match(o, pop), o['id']))['id'] == d['target'] for u, d in decs) / n:.3f}")


def parse_file(lines):
    """programmatic reader: per attribute the value with the most evidence (APP/EXP: picks and statements counted once per line; OVR: lines as stated, weight 5)"""
    c = {a: collections.Counter() for a in ("brand", "eco", "size")}
    for l in lines:
        m = re.search(r"brand (\w+), eco (yes|no), size (\w+)", l)
        if m:
            c["brand"][m.group(1)] += 1
            c["eco"][m.group(2) == "yes"] += 1
            c["size"][m.group(3)] += 1
            continue
        m = re.match(r"(brand|eco|size): (\w+)", l)
        if m:
            a, v = m.group(1), m.group(2)
            c[a][(v == "yes") if a == "eco" else v] += 5
            continue
        if "said" in l:
            if "eco" in l and "not" not in l:
                c["eco"][True] += 1
            elif "eco" in l:
                c["eco"][False] += 1
            elif "brand" in l:
                c["brand"][l.split("brand ")[1].strip('"')] += 1
            else:
                for z in ("small", "medium", "large"):
                    if z in l:
                        c["size"][z] += 1
    return {a: (c[a].most_common(1)[0][0] if c[a] else None) for a in c}


for arm in ("APP", "OVR", "EXP", "FOR"):
    acc = []
    for u, d in decs:
        p = parse_file(u["mem"][arm])
        acc.append(max(d["options"], key=lambda o: (sum(o[a] == p[a] for a in p if p[a] is not None), o["id"]))["id"] == d["target"])
    dr = [a for a, (u, d) in zip(acc, decs) if u["drift"]]
    st = [a for a, (u, d) in zip(acc, decs) if not u["drift"]]
    print(f"programmatic reader of file {arm}: {sum(acc) / n:.3f}   drifting users {sum(dr) / len(dr):.3f}, stable users {sum(st) / len(st):.3f}")
same = sum(w["C"][j]["pref1"] == w["C"][(j + 7) % len(w["C"])]["pref1"] for j in range(len(w["C"])))
print(f"foreign placebo: users whose foreign user has the identical final preference: {same} of {len(w['C'])}; mean file lines: APP {sum(len(u['mem']['APP']) for u in w['C']) / len(w['C']):.1f}, EXP {sum(len(u['mem']['EXP']) for u in w['C']) / len(w['C']):.1f}, OVR 3")
print("drifting users:", sum(u["drift"] for u in w["C"]), "drift sessions:", sorted(u["drift_session"] for u in w["C"] if u["drift"]))
A, B = w["A"], w["B"]
print("\nA (resume):", len(A), "scenarios; drift rate by gap:", {g: round(sum(s["drift"] for s in A if s["gap"] == g) / sum(1 for s in A if s["gap"] == g), 2) for g in (1, 3, 8)})
print("   always-ask baseline (correct only when drifted):", round(sum(s["drift"] for s in A) / len(A), 3), "; always-order baseline (correct only when not drifted):", round(1 - sum(s["drift"] for s in A) / len(A), 3))
nd, nn = max(1, sum(s["drift"] for s in A)), max(1, sum(not s["drift"] for s in A))
print("   drift type:", dict(collections.Counter(s["dtype"] for s in A if s["drift"])), "; mean budget, drifted minus not drifted:", round(sum(s["budget"] for s in A if s["drift"]) / nd - sum(s["budget"] for s in A if not s["drift"]) / nn, 2))
print("B (repeated lookup):", len(B), "lookups; drift rate by gap:", {g: round(sum(s["drift"] for s in B if s["gap"] == g) / sum(1 for s in B if s["gap"] == g), 2) for g in (1, 3, 8)}, "; always-trust baseline correct:", round(1 - sum(s["drift"] for s in B) / len(B), 3))
