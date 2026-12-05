"""D6 round 3: lossless-for-our-purposes projection of the FreeInference Agentic Trace (public, CC-BY-4.0, no message text) into one compact JSONL per week.
Drops block_ids and tool-call arguments (large; not needed); keeps every field the accounting needs; nested subagent sessions are flattened into their own rows with a `parent` pointer.
No statistic is computed here. stdlib only; reads the .jsonl.zst files with the `zstd` command-line tool.
Run: python3 -I design/package-v5/tools/d6r3_fi_slim.py WEEK_DIRNAME     e.g. 2026-05-17_2026-05-23
Input:  design/package-v5/inputs/pilot/local/freeinference/release/WEEK/traces/*.jsonl.zst     Output: .../local/freeinference/slim/WEEK.jsonl"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent / "inputs/pilot/local/freeinference"


def slim_session(s, parent, week, day, out, depth=0):
    reqs = []
    subs = []
    for i, r in enumerate(s["requests"]):
        pt = r.get("provider_tokens") or {}
        tcs = []
        for j, t in enumerate(r.get("tool_calls") or []):
            tcs.append([t.get("name"), t.get("category"), t.get("outcome"), t.get("result_tokens"), t.get("latency_ms")])
            if t.get("subagent"):
                subs.append((i, j, t["subagent"]))
        reqs.append({"step": r.get("step"), "turn": r.get("turn_index"), "trig": r.get("step_trigger"), "link": r.get("link_reason"),
                     "s": r.get("start_ms"), "e": r.get("end_ms"), "ttft": r.get("ttft_ms"), "model": r.get("model"), "prov": r.get("provider"),
                     "p": pt.get("prompt"), "c": pt.get("completion"), "ca": pt.get("cached"), "rt": r.get("role_tokens"), "nm": r.get("n_messages"),
                     "defs": r.get("tool_definition_names") or [], "fin": r.get("finish_reason"), "mut": r.get("mutation"), "tc": tcs})
    sid = s.get("session_id") or (parent or ["", 0, 0])[0] + f".sub{depth}"
    out.write(json.dumps({"sid": s.get("session_id"), "uid": s.get("user_id"), "harness": s.get("harness"), "week": week, "day": day, "start": s.get("start_ms"),
                          "end": s.get("end_ms"), "parent": parent, "depth": depth, "reqs": reqs}, separators=(",", ":")) + "\n")
    for i, j, sub in subs:
        slim_session({**sub, "session_id": sub.get("session_id") or f"{s.get('session_id')}#{i}.{j}", "user_id": sub.get("user_id") or s.get("user_id"), "harness": sub.get("harness") or s.get("harness")},
                     [s.get("session_id"), i, j], week, day, out, depth + 1)


def main(week):
    d = ROOT / "release" / week / "traces"
    (ROOT / "slim").mkdir(exist_ok=True)
    n = 0
    with open(ROOT / "slim" / f"{week}.jsonl", "w") as out:
        for f in sorted(d.glob("*.jsonl.zst")):
            p = subprocess.Popen(["zstd", "-dc", str(f)], stdout=subprocess.PIPE)
            for line in p.stdout:
                s = json.loads(line)
                slim_session(s, None, week, s.get("day"), out)
                n += 1
            p.wait()
    print(week, "top-level sessions:", n)


if __name__ == "__main__":
    main(sys.argv[1])
