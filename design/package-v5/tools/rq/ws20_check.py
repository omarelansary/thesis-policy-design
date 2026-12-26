"""WS20: fault check and first counts, offline. python3 -I ws20_check.py [t20 | m20] [show]
Looks for: exceptions; real login codes or helper code in a request; lists that broke; what followed each list, stop and refused id; solved, steps, bill."""
import collections, glob, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws19_states as S
L = S.C.L + "runs-ws20/"; lab = (sys.argv + ["m20"])[1]; show = "show" in sys.argv; T = collections.defaultdict(collections.Counter); F = []; W = []
for d in sorted(glob.glob(f"{L}sc*-{lab}?-*")):
    arm = "v5" if "m5_rabk" in d else "v3"; m = re.search(r"/sc(\w\w)", d)[1]; ok = {}
    try: ok = {t: e["success"] for t, e in json.load(open(d + "/evaluation.json"))["individual"].items()}
    except (OSError, KeyError, ValueError): pass
    for f in sorted(glob.glob(d + "/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")):
        t = f.split("/tasks/")[1].split("/")[0]; R = [json.loads(l) for l in open(f)]; R = [(r["input"], r["output"]["choices"][0]["message"], r["output"].get("usage") or {}) for r in R if r.get("output") and r["input"].get("tools")]
        if not R or t not in ok: continue
        k = T[m, arm]; k["runs"] += 1; k["solved"] += bool(ok[t]); k["steps"] += len(R); k["at the limit"] += len(R) >= 48; res = {q["tool_call_id"]: str(q["content"]) for q in R[-1][0]["messages"] if q.get("role") == "tool"}
        txt = json.dumps(R[-1][0]["messages"][-2 * len(R):]); real = txt.split("Real Task Instruction")[-1]
        if re.search(r"_v[245]_(first|list|gather)|##V[25]", txt): F.append((m, arm, t, "helper code visible"))
        if len({json.dumps(r[0]["tools"], sort_keys=True) for r in R}) > 1: F.append((m, arm, t, "tool list changed"))
        eq = collections.Counter(); lists = 0
        for i, (x, a, u) in enumerate(R):
            for c in a.get("tool_calls") or []:
                n, b = S.inner(c); raw = S.obj(c["function"]["arguments"]); q = res.get(c["id"], "")
                if re.match(r"eyJ[\w-]{20,}\.", str(raw.get("arguments", raw).get("access_token", "")) if isinstance(raw.get("arguments", raw), dict) else ""): F.append((m, arm, t, "real login code"))
                if raw.get("for_each") and c["function"]["name"] == "tools__call":
                    lists += 1; z = len(raw["for_each"]) if isinstance(raw["for_each"], list) else 0; g = re.match(r"(\d+) of (\d+) items done", q); k["lists"] += 1; k["list items"] += z; k["list items done"] += int(g[1]) if g else 0; eq[n] += int(g[1]) if g else 0
                    if not g and not S.READ(n) and not q.startswith("error"): F.append((m, arm, t, "list without a readable answer", q[:160]))
                    if show or (not S.READ(n) and (not g or g[1] != g[2])): W.append((m, t, f"step {i + 1}/{len(R)}", n, f"{z} items", q[:330].replace("\n", " / ")))
                elif not S.READ(n) and not S.bad(q): eq[n] += 1
                if q.startswith("Not run yet;"): k["stops"] += 1; k["stops with foreign items"] += "Not added by you" in q; nx = [S.inner(y) for y in (R[i + 1][1].get("tool_calls") or [])] if i + 1 < len(R) else []; W.append((m, t, "STOP", n, re.sub(r".*(Not added by you|Everything in it|If this is what)", r"\1", q)[:200], "next:", [(p, str(v)[:60]) for p, v in nx][:3], "solved" if ok[t] else "failed"))
                if "must come from an earlier answer" in q: k["refused id, tool named"] += 1
                if q.startswith("Not run: "): k["repeats refused"] += 1
                if "Traceback" in q[:200] and "Response status code" not in q: F.append((m, arm, t, "odd error", n, q[-220:].replace("\n", " ")))
        big = eq and max(eq.values()) >= 5; k["runs with 5 or more equal changes"] += bool(big); k["of these with a list"] += bool(big and lists)
        if not ok[t]: W.append((m, arm, t, "FAILED", len(R), "steps"))
for q in sorted(T): print(*q, dict(T[q]))
print("faults:", *(F or ["none"]), sep="\n  ")
if show: print("read:", *W, sep="\n  ")
