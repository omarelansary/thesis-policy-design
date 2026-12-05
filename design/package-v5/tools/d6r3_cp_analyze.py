"""D6 round 3, study S2: Layer-0 accounting on the GitHub Copilot coding-agent traces (Azure Public Dataset release `ghcp-coding-agent-2026`; CC-BY; metadata only, no text, no user ids). stdlib only; aggregates only.
Run: python3 -I design/package-v5/tools/d6r3_cp_analyze.py DAYDIR [DAYDIR ...]   where DAYDIR holds shard-*.jsonl.gz (e.g. .../local/copilot/x6/date=2026-06-06)
Bill proxy per call (DPR-0006 shape): cached tokens c* = min(cached, prompt) cost r; the rest of the prompt costs w; completion x5. The prompt is a prefix-cached sequence of segments ordered by sequenceId: the first c* tokens are the cached ones, so each segment's cost is allocated in order
(segment tokens are scaled so that they sum to the provider's prompt tokens). The release has NO tool-definition segment (unknown whether definitions sit inside System), so System is an UPPER BOUND on any definitions share.
Uncertainty: no user ids exist, so the bootstrap resamples shards (random partitions of uniformly sampled sessions) as clusters: 2,000 resamples, seed 1, ratio of sums."""
import collections
import datetime
import glob
import gzip
import json
import random
import statistics
import sys

GRID = [(0.1, 1.25), (0.1, 1.0), (0.05, 1.25)]
LEN_BINS = [(1, 15), (16, 60), (61, 10 ** 9)]
GAP_BINS = [(0, 30), (30, 300), (300, 3600), (3600, 10 ** 12)]
TYPES = ["System", "UserMessage", "History", "FunctionCalls", "Context", "IdeState", "Instructions"]


def tparse(ts):
    return datetime.datetime.fromisoformat(ts.replace("Z", "")[:26]).timestamp()


def seg_type(t):
    return "Instructions" if t and "Instructions" in t else t


def boot(clusters, num, den, B=2000, seed=1):
    ks = list(clusters)
    d0 = sum(clusters[k][den] for k in ks)
    pt = sum(clusters[k][num] for k in ks) / d0 if d0 else float("nan")
    rnd = random.Random(seed)
    vals = []
    for _ in range(B):
        s = [ks[rnd.randrange(len(ks))] for _ in ks]
        d = sum(clusters[k][den] for k in s)
        if d > 0:
            vals.append(sum(clusters[k][num] for k in s) / d)
    vals.sort()
    return pt, vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals))]


def f(x):
    return f"{100 * x[0]:.1f}% ({100 * x[1]:.1f} to {100 * x[2]:.1f})"


def main(dirs):
    cl = collections.defaultdict(lambda: collections.defaultdict(float))
    lens, tcounts, tdistinct, syst, first_prompt = [], [], [], [], []
    names = collections.Counter()
    gap = {g: [0.0, 0] for g in GAP_BINS}
    gap_cached0 = {g: [0, 0] for g in GAP_BINS}
    nsess = ncalls = 0
    failed = 0
    initiators = collections.Counter()
    for d in dirs:
        for fn in sorted(glob.glob(d + "/shard-*.jsonl.gz")):
            c = cl[fn]
            for line in gzip.open(fn, "rt"):
                s = json.loads(line)
                calls = sorted((cc for t in s["turns"] for cc in t["llm_calls"]), key=lambda x: x["timestamp"])
                if not calls:
                    continue
                nsess += 1
                L = len(calls)
                lens.append(L)
                lb = next(i for i, (a, b) in enumerate(LEN_BINS) if a <= L <= b)
                fcalls = [fc for t in s["turns"] for tb in t.get("tool_batches", []) for fc in tb.get("function_calls", [])]
                tcounts.append(len(fcalls))
                tdistinct.append(len({fc["name"] for fc in fcalls}))
                for fc in fcalls:
                    names[fc["name"]] += 1
                prev = None
                for cc in calls:
                    ncalls += 1
                    initiators[cc.get("initiator_type")] += 1
                    tk = cc["tokens"]
                    p, comp = tk.get("prompt") or 0, tk.get("completion") or 0
                    if cc.get("result") != "Success":
                        failed += 1
                    ca = min(tk.get("cached") or 0, p)
                    segs = sorted((x for x in (cc.get("message_metadata") or []) if x.get("token_len") is not None), key=lambda x: x["sequenceId"])
                    tot = sum(x["token_len"] for x in segs)
                    for gi, (r, w) in enumerate(GRID):
                        cost = ca * r + (p - ca) * w + 5 * comp
                        c[f"cost{gi}"] += cost
                        c[f"lb{lb}_cost{gi}"] += cost
                        c[f"out{gi}"] += 5 * comp
                        if segs and tot > 0:
                            scale = p / tot
                            left = ca
                            for sg in segs:
                                n = sg["token_len"] * scale
                                cached_part = min(left, n)
                                left -= cached_part
                                ty = seg_type(sg["type"])
                                v = cached_part * r + (n - cached_part) * w
                                c[f"{ty}{gi}"] += v
                                c[f"lb{lb}_{ty}{gi}"] += v
                            c[f"seg_cost{gi}"] += ca * r + (p - ca) * w
                    c["prompt"] += p
                    c["cached"] += ca
                    if segs:
                        sysn = [sg["token_len"] for sg in segs if sg["type"] == "System"]
                        if sysn:
                            syst.append(sysn[0])
                    if prev is not None:
                        gs = tparse(cc["timestamp"]) - (tparse(prev["timestamp"]) + (prev.get("duration_ms") or 0) / 1000.0)
                        gs = max(0.0, gs)
                        for g in GAP_BINS:
                            if g[0] <= gs < g[1]:
                                share = ca / p if p else 0.0
                                gap[g][0] += share
                                gap[g][1] += 1
                                gap_cached0[g][0] += 1 if ca == 0 else 0
                                gap_cached0[g][1] += 1
                                break
                    else:
                        first_prompt.append(p)
                    prev = cc
    print(f"day dirs {len(dirs)}; shards {len(cl)}; sessions {nsess}; llm calls {ncalls}; calls with result not Success: {failed}; initiators {dict(initiators)}")
    print(f"calls per session: median {statistics.median(lens)}, mean {statistics.mean(lens):.1f}, p90 {sorted(lens)[int(0.9 * len(lens))]}, p99 {sorted(lens)[int(0.99 * len(lens))]}; share of sessions by length bin: " + ", ".join(f"{a}-{b if b < 10 ** 8 else 'inf'}: {sum(1 for x in lens if a <= x <= b) / len(lens):.2f}" for a, b in LEN_BINS))
    print(f"tool calls per session: median {statistics.median(tcounts)}, mean {statistics.mean(tcounts):.1f}; sessions with no tool call: {sum(1 for x in tcounts if x == 0) / len(tcounts):.2f}; distinct tool names per session: median {statistics.median(tdistinct)}, p90 {sorted(tdistinct)[int(0.9 * len(tdistinct))]}; distinct names overall {len(names)}; top-5 names share of calls {sum(v for _, v in names.most_common(5)) / sum(names.values()):.2f}")
    print(f"System segment tokens (first call and later): median {statistics.median(syst):.0f}, p90 {sorted(syst)[int(0.9 * len(syst))]}; first-call prompt tokens: median {statistics.median(first_prompt):.0f}, p90 {sorted(first_prompt)[int(0.9 * len(first_prompt))]}")
    print(f"cached share of prompt tokens (pooled): {f(boot(cl, 'cached', 'prompt'))}")
    print("\n== Bill shares by segment type (pooled; prefix-order allocation of cached tokens; output weight 5) ==")
    for gi, (r, w) in enumerate(GRID):
        print(f"  (r={r}, w={w}): output {f(boot(cl, f'out{gi}', f'cost{gi}'))}; " + "; ".join(f"{ty} {f(boot(cl, f'{ty}{gi}', f'cost{gi}'))}" for ty in TYPES))
    tot0 = sum(c["cost0"] for c in cl.values())
    print("  share of the whole bill (0.1, 1.25) in sessions of each length: " + ", ".join(f"{a}-{b if b < 10 ** 8 else 'inf'}: {sum(c.get(f'lb{lb}_cost0', 0) for c in cl.values()) / tot0:.2f}" for lb, (a, b) in enumerate(LEN_BINS)))
    print("  by session length at (0.1, 1.25): share of the bill in System (upper bound for any tool-definition share) | FunctionCalls (tool results) | History")
    for lb, (a, b) in enumerate(LEN_BINS):
        num = lambda ty: boot({k: {"n": c.get(f"lb{lb}_{ty}0", 0), "d": c.get(f"lb{lb}_cost0", 0)} for k, c in cl.items()}, "n", "d")
        print(f"    {a}-{b if b < 10 ** 8 else 'inf'}: System {f(num('System'))} | FunctionCalls {f(num('FunctionCalls'))} | History {f(num('History'))}")
    print("\n== Gap between consecutive calls of a session (previous call's end to this call's start; includes tool time) ==")
    for g in GAP_BINS:
        n = gap[g][1]
        if n:
            print(f"  gap {g[0]}-{g[1] if g[1] < 10 ** 11 else 'inf'} s: calls {n} ({n / sum(v[1] for v in gap.values()):.3f} of calls with a predecessor), mean cached share {gap[g][0] / n:.3f}, share with zero cached tokens {gap_cached0[g][0] / gap_cached0[g][1]:.3f}")


if __name__ == "__main__":
    main(sys.argv[1:])
