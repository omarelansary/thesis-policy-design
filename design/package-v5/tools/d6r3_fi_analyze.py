"""D6 round 3, study S1: Layer-0 accounting on the FreeInference Agentic Trace (slim files from d6r3_fi_slim.py). stdlib only; content-free by construction (the trace has no message text; aggregates only are printed).
Run: python3 -I design/package-v5/tools/d6r3_fi_analyze.py SLIM1.jsonl [SLIM2.jsonl ...]   (prints; redirect to a file under inputs/d6-agent/round3/)
Bill proxy per request (DPR-0006 shape; the release has no cache-write counter, so the write ratio w is an accounting factor): fresh/uncached input w, cache read r, output x5; cached tokens = min(cached, prompt).
Tool definitions are rendered FIRST in the prefix (dataset card: tool definitions -> system -> messages), so a request with cached >= defs read its definitions from cache; definition cost = min(cached, defs)*r + (defs - min(cached, defs))*w.
Uncertainty: cluster bootstrap over users (2,000 resamples, seed 1), ratio of sums."""
import collections
import json
import random
import statistics
import sys

GRID = [(0.1, 1.25), (0.1, 1.0), (0.05, 1.25)]
LEN_BINS = [(1, 15), (16, 60), (61, 10 ** 9)]
GAP_BINS = [(0, 30), (30, 300), (300, 3600), (3600, 10 ** 12)]  # seconds
OUTW = 5.0


def rq_cost(p, c, ca, r, w):
    ca = min(ca or 0, p)
    return ca * r + (p - ca) * w + OUTW * (c or 0)


def defs_cost(p, ca, d, r, w):
    ca = min(ca or 0, p)
    dc = min(ca, d)
    return dc * r + (d - dc) * w


def load(files):
    for f in files:
        with open(f) as fh:
            for line in fh:
                yield json.loads(line)


def fmt_ci(x, lo, hi, pct=True):
    return f"{100 * x:.1f}% ({100 * lo:.1f} to {100 * hi:.1f})" if pct else f"{x:.3f} ({lo:.3f} to {hi:.3f})"


def boot_ratio(per_user, num, den, B=2000, seed=1):
    users = list(per_user)
    pt = sum(per_user[u][num] for u in users) / max(1e-9, sum(per_user[u][den] for u in users))
    rnd = random.Random(seed)
    vals = []
    for _ in range(B):
        s = [users[rnd.randrange(len(users))] for _ in users]
        d = sum(per_user[u][den] for u in s)
        if d > 0:
            vals.append(sum(per_user[u][num] for u in s) / d)
    vals.sort()
    return pt, vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals))]


def main(files):
    sessions = list(load(files))
    per_user = collections.defaultdict(lambda: collections.defaultdict(float))
    per_user_h = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(float)))
    lens, defs_tok, names_n, sess_defs_share, unused_frac = [], [], [], [], []
    mut_cause = collections.Counter()
    gap_stats = {g: [0.0, 0.0, 0] for g in GAP_BINS}
    harness = collections.Counter()
    models = collections.Counter()
    nreq = 0
    for s in sessions:
        reqs = s["reqs"]
        if not reqs:
            continue
        u = s["uid"]
        L = len(reqs)
        lens.append(L)
        harness[s["harness"]] += 1
        called = {t[0] for r in reqs for t in r["tc"] if t and t[0]}
        allnames = set()
        for r in reqs:
            allnames |= set(r["defs"])
        unused = len(allnames - called) / len(allnames) if allnames else None
        if unused is not None:
            unused_frac.append(unused)
        lb = next(i for i, (a, b) in enumerate(LEN_BINS) if a <= L <= b)
        sc_tot = {g: 0.0 for g in GRID}
        sc_def = {g: 0.0 for g in GRID}
        prev = None
        for r in reqs:
            nreq += 1
            models[r["model"]] += 1
            p, c, ca = r["p"] or 0, r["c"] or 0, r["ca"]
            rt = r["rt"] or {}
            d = rt.get("tool_definitions") or 0
            defs_tok.append(d)
            names_n.append(len(r["defs"]))
            pu = per_user[u]
            pu["req"] += 1
            pu["prompt"] += p
            pu["cached"] += min(ca or 0, p)
            for k in ("system", "user", "assistant", "tool", "tool_definitions"):
                pu["role_" + k] += rt.get(k) or 0
            for gi, (rr, ww) in enumerate(GRID):
                ct = rq_cost(p, c, ca, rr, ww)
                dc = defs_cost(p, ca, d, rr, ww)
                pu[f"cost{gi}"] += ct
                pu[f"defs{gi}"] += dc
                pu[f"unused{gi}"] += dc * (unused or 0.0)
                sc_tot[GRID[gi]] += ct
                sc_def[GRID[gi]] += dc
                ph = per_user_h[s["harness"]][u]
                ph[f"cost{gi}"] += ct
                ph[f"defs{gi}"] += dc
                ph[f"unused{gi}"] += dc * (unused or 0.0)
                ph["req"] += 1
                ph[f"lb{lb}_cost{gi}"] += ct
                ph[f"lb{lb}_defs{gi}"] += dc
                pu[f"lb{lb}_cost{gi}"] += ct
                pu[f"lb{lb}_defs{gi}"] += dc
            m = r["mut"]
            if m and m.get("transition") == "mutation":
                mut_cause[m.get("cause")] += 1
                pu["mut"] += 1
                if m.get("cause") == "tool_definitions" and prev is not None:
                    lost = max(0, (prev["ca"] or 0) - (ca or 0))
                    pu["toolmut_n"] += 1
                    pu["toolmut_lost_cost"] += lost * (GRID[0][1] - GRID[0][0])
                    pu["toolmut_prompt"] += p
            elif m and m.get("transition") == "switch":
                pu["switch"] += 1
            if prev is not None and r["s"] and prev["e"]:
                gap = (r["s"] - prev["e"]) / 1000.0
                for g in GAP_BINS:
                    if g[0] <= gap < g[1]:
                        gap_stats[g][0] += min(ca or 0, p) / p if p else 0.0
                        gap_stats[g][1] += 1 if (prev["ca"] is not None) else 0
                        gap_stats[g][2] += 1
                        break
            prev = r
        if sc_tot[GRID[0]] > 0:
            sess_defs_share.append(sc_def[GRID[0]] / sc_tot[GRID[0]])
    users = list(per_user)
    print(f"files {len(files)}; sessions (incl. nested) {len(sessions)}; users {len(users)}; requests {nreq}; harnesses {dict(harness)}")
    print("top models by requests:", models.most_common(5))
    print(f"requests per session: median {statistics.median(lens)}, mean {statistics.mean(lens):.1f}, p90 {sorted(lens)[int(0.9 * len(lens))]}; share of sessions by length bin: " + ", ".join(f"{a}-{b if b < 10 ** 8 else 'inf'}: {sum(1 for x in lens if a <= x <= b) / len(lens):.2f}" for a, b in LEN_BINS))
    print(f"tool-definition tokens per request: median {statistics.median(defs_tok):.0f}, mean {statistics.mean(defs_tok):.0f}, p90 {sorted(defs_tok)[int(0.9 * len(defs_tok))]}; exposed names per request: median {statistics.median(names_n)}, p90 {sorted(names_n)[int(0.9 * len(names_n))]}")
    print(f"share of requests with zero definition tokens: {sum(1 for d in defs_tok if d == 0) / len(defs_tok):.2f}")
    print("\n== Token shares of the prompt (pooled, ratio of sums, user-cluster bootstrap) ==")
    for k in ("system", "user", "assistant", "tool", "tool_definitions"):
        print(f"  role {k:17s}: {fmt_ci(*boot_ratio(per_user, 'role_' + k, 'prompt'))}   (tiktoken counts over provider prompt tokens; may not sum to 1)")
    print(f"  cached share of prompt tokens: {fmt_ci(*boot_ratio(per_user, 'cached', 'prompt'))}")
    print("\n== Bill shares at (r, w) = " + ", ".join(f"({a}, {b})" for a, b in GRID) + "; output weight 5 ==")
    for gi, g in enumerate(GRID):
        print(f"  (r={g[0]}, w={g[1]}): tool definitions share of the bill {fmt_ci(*boot_ratio(per_user, f'defs{gi}', f'cost{gi}'))}; definitions of tools never called in the session (upper bound of an oracle exposure saving, equal weight per name) {fmt_ci(*boot_ratio(per_user, f'unused{gi}', f'cost{gi}'))}")
    print("  by session length (requests): definitions share at (0.1, 1.25) [pooled over sessions of that length]")
    for lb, (a, b) in enumerate(LEN_BINS):
        sub = {u: v for u, v in per_user.items() if v.get(f"lb{lb}_cost0", 0) > 0}
        if sub:
            print(f"    {a}-{b if b < 10 ** 8 else 'inf'}: {fmt_ci(*boot_ratio(sub, f'lb{lb}_defs0', f'lb{lb}_cost0'))} ({len(sub)} users)")
    tot0 = sum(v["cost0"] for v in per_user.values())
    print("  share of the whole bill (0.1, 1.25) that sits in sessions of each length: " + ", ".join(f"{a}-{b if b < 10 ** 8 else 'inf'}: {sum(v.get(f'lb{lb}_cost0', 0) for v in per_user.values()) / tot0:.2f}" for lb, (a, b) in enumerate(LEN_BINS)))
    uds = sorted(v["defs0"] / v["cost0"] for v in per_user.values() if v["cost0"] > 0)
    print(f"  per-user definitions share of the bill (0.1, 1.25), each user equal weight: median {statistics.median(uds):.3f}, p25 {uds[len(uds) // 4]:.3f}, p75 {uds[3 * len(uds) // 4]:.3f} (users {len(uds)})")
    print("  session-level definitions share at (0.1, 1.25): median {:.3f}, p25 {:.3f}, p75 {:.3f}; share of sessions with share above 0.25: {:.2f}".format(
        statistics.median(sess_defs_share), sorted(sess_defs_share)[len(sess_defs_share) // 4], sorted(sess_defs_share)[3 * len(sess_defs_share) // 4], sum(1 for x in sess_defs_share if x > 0.25) / len(sess_defs_share)))
    print(f"  per-session unused fraction of exposed names: median {statistics.median(unused_frac):.2f}, mean {statistics.mean(unused_frac):.2f} (sessions with at least one name: {len(unused_frac)})")
    print("\n== By harness (definitions share of the bill at (0.1, 1.25); unused-defs upper bound) ==")
    for h, c in harness.most_common():
        ph = per_user_h[h]
        if sum(v["cost0"] for v in ph.values()) > 0:
            print(f"  {h:14s} sessions {c:5d} users {len(ph):4d}: defs {fmt_ci(*boot_ratio(ph, 'defs0', 'cost0'))}; unused {fmt_ci(*boot_ratio(ph, 'unused0', 'cost0'))}")
    print("\n== Mutations (the input changed other than by append) ==")
    print("  causes:", dict(mut_cause), "; requests with a switch:", int(sum(v.get("switch", 0) for v in per_user.values())))
    tm = sum(v.get("toolmut_n", 0) for v in per_user.values())
    print(f"  tool-definition mutations: {int(tm)}; cache tokens lost at those requests (previous cached minus cached, floor 0) valued at (w - r) = {sum(v.get('toolmut_lost_cost', 0) for v in per_user.values()):.0f} units; share of the total bill at (0.1, 1.25): {fmt_ci(*boot_ratio(per_user, 'toolmut_lost_cost', 'cost0'), True)}")
    print("\n== Idle gap before a request against the cached share of its prompt ==")
    for g, (sc, _, n) in gap_stats.items():
        if n:
            print(f"  gap {g[0]}-{g[1] if g[1] < 10 ** 11 else 'inf'} s: requests {n}, mean cached share {sc / n:.3f}")


if __name__ == "__main__":
    main(sys.argv[1:])
