"""D6 round 3b (B5): reconcile the Copilot segment shares of R3-R2 (they sum to 93.3% of the bill). Hypothesis: calls whose message_metadata has no usable segment (missing, or token_len None) are in the denominator (whole bill) but in no segment numerator, so the 6.7% missing is their PROMPT cost. This script prints, for one or more day dirs: the share of calls and of the bill (r=0.1, w=1.25, output x5) in calls with and without usable segments, how often segments are partial (some token_len None), the ratio of segment tokens to prompt tokens, and the segment shares RE-BASED on the calls that have segments (so that output + segments sum to 100%). Aggregates only.
Run: python3 -I design/package-v5/tools/d6r3b_cp_reconcile.py DAYDIR [DAYDIR ...]"""
import collections, glob, gzip, json, sys

R, W = 0.1, 1.25


def ty(t):
    return "Instructions" if t and "Instructions" in t else t


def main(dirs):
    A = collections.defaultdict(float)
    n = collections.Counter()
    for d in dirs:
        for fn in sorted(glob.glob(d + "/shard-*.jsonl.gz")):
            for line in gzip.open(fn, "rt"):
                s = json.loads(line)
                for t in s["turns"]:
                    for cc in t["llm_calls"]:
                        tk = cc["tokens"]
                        p, comp = tk.get("prompt") or 0, tk.get("completion") or 0
                        ca = min(tk.get("cached") or 0, p)
                        pc, oc = ca * R + (p - ca) * W, 5 * comp
                        md = cc.get("message_metadata")
                        allsegs = md or []
                        ok = [x for x in allsegs if x.get("token_len") is not None]
                        n["calls"] += 1
                        A["prompt_cost"] += pc
                        A["out_cost"] += oc
                        A["prompt_tokens"] += p
                        kind = "no_metadata" if not allsegs else ("partial" if len(ok) < len(allsegs) else ("empty_after_filter" if not ok else "full"))
                        n[kind] += 1
                        A[kind + "_prompt_cost"] += pc
                        A[kind + "_out_cost"] += oc
                        A[kind + "_prompt_tokens"] += p
                        if ok:
                            tot = sum(x["token_len"] for x in ok)
                            A["seg_tokens"] += tot
                            A["seg_prompt_tokens"] += p
                            if tot > 0:
                                scale = p / tot
                                left = ca
                                for sg in sorted(ok, key=lambda x: x["sequenceId"]):
                                    m = sg["token_len"] * scale
                                    cp = min(left, m)
                                    left -= cp
                                    A["seg_" + str(ty(sg["type"]))] += cp * R + (m - cp) * W
                        if p == 0:
                            n["prompt_zero"] += 1
    tot = A["prompt_cost"] + A["out_cost"]
    print(f"calls {n['calls']}; bill units {tot:.0f}; output share {A['out_cost'] / tot:.3f}; prompt share {A['prompt_cost'] / tot:.3f}")
    for k in ("full", "partial", "no_metadata", "empty_after_filter"):
        if n[k]:
            print(f"  {k}: calls {n[k] / n['calls']:.4f}; share of bill {(A[k + '_prompt_cost'] + A[k + '_out_cost']) / tot:.4f} (prompt part {A[k + '_prompt_cost'] / tot:.4f}); mean prompt tokens per call {A[k + '_prompt_tokens'] / n[k]:.0f}")
    print(f"segment tokens over prompt tokens (calls with usable segments): {A['seg_tokens'] / A['seg_prompt_tokens']:.4f}")
    segs = {k[4:]: v for k, v in A.items() if k.startswith("seg_") and k not in ("seg_tokens", "seg_prompt_tokens")}
    print("segment shares of the WHOLE bill (as in R3-R2): " + "; ".join(f"{k} {v / tot:.3f}" for k, v in sorted(segs.items(), key=lambda kv: -kv[1])) + f"; output {A['out_cost'] / tot:.3f}; sum {(sum(segs.values()) + A['out_cost']) / tot:.3f}")
    base = sum(segs.values()) + A["out_cost"]
    print("segment shares RE-BASED on segment-bearing prompt cost plus all output: " + "; ".join(f"{k} {v / base:.3f}" for k, v in sorted(segs.items(), key=lambda kv: -kv[1])) + f"; output {A['out_cost'] / base:.3f}")
    nb = n["no_metadata"] + n["empty_after_filter"]
    if nb:
        print(f"cost of calls with no usable segments: prompt {(A['no_metadata_prompt_cost'] + A['empty_after_filter_prompt_cost']) / tot:.4f} of the whole bill")


if __name__ == "__main__":
    main(sys.argv[1:])
