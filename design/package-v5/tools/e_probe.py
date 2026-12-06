"""E0 (cache retention under changes of the prompt) and E1a (mechanical discovery overhead) probes: plan builders, runner and analysis (lead, 2026-12-06; stdlib only).
Nothing here sends a request unless `run` is called with E_PROBE_AUTH_FILE (made by the human) matching the plan. `plan` and `analyze` are offline. See inputs/e0e1a/ for the protocols.
  python3 -I tools/e_probe.py e0-plan  --out PLAN.json [--route-label L --base-url U --model M --reps N --gaps 2,60,600 ...]
  python3 -I tools/e_probe.py e1a-plan --out PLAN.json [...]
  python3 -I tools/e_probe.py run PLAN.json --ledger LEDGER.jsonl           (needs the authorisation file; key from the env var named in the plan)
  python3 -I tools/e_probe.py analyze PLAN.json LEDGER.jsonl
"""
import argparse, json, math, os, random, secrets, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e_probe_lib as L

SIZES = {"s5k": dict(n_tools=20, desc_chars=420, system_chars=2000, n_turns=6, turn_chars=1500, seed=3),
         "s20k": dict(n_tools=80, desc_chars=480, system_chars=3000, n_turns=10, turn_chars=2500, seed=4),
         "s70k": dict(n_tools=300, desc_chars=520, system_chars=4000, n_turns=14, turn_chars=3500, seed=5)}  # chars/4 gives roughly the token class; the real class is read from prompt_tokens


def scale_of(spec, name):
    """--scale accepts one number (all sizes) or 's5k=1.1,s20k=0.9,s70k=0.8' (per size, as stage 0 may show different factors per size class)."""
    spec = str(spec)
    if "=" in spec: return float(dict(x.split("=") for x in spec.split(",")).get(name, 1.0))
    return float(spec)


def scaled(name, f):
    f = scale_of(f, name) if not isinstance(f, (int, float)) else f
    s = dict(SIZES[name]); 
    for k in ("desc_chars", "system_chars", "turn_chars"): s[k] = max(10, int(s[k] * f))
    return s


def new_nonce(mode, k):
    return "SHARED" if mode == "shared" else secrets.token_hex(6)


def body(plan, req, extra=None):
    b = {"model": plan["model"], "messages": req["messages"], "tools": req["tools"], "max_tokens": plan.get("max_tokens", 1), "temperature": 0}
    b.update(plan.get("extra_body") or {}); b.update(extra or {}); return b


def e0_plan(a):
    rng = random.Random(a.seed); fams = []; k = 0
    sizes = a.sizes.split(","); variants = a.variants.split(","); gaps = [float(x) for x in a.gaps.split(",")]
    for size in sizes:
        for v in variants:
            for g in gaps:
                for r in range(a.reps):
                    k += 1; fams.append({"id": f"e0-{size}-{v}-g{int(g)}-r{r}", "size": size, "variant": v, "gap_s": g, "rep": r, "nonce": new_nonce(a.nonce, k)})
    rng.shuffle(fams)
    if a.ascending: fams.sort(key=lambda f: list(SIZES).index(f["size"]))  # stage 0: smallest prompt first, so a context-limit error on the largest ends the plan with the smaller ones done
    for f in fams:
        spec = scaled(f["size"], a.scale); base, _ = L.variant(spec, f["nonce"], "control"); var, meta = L.variant(spec, f["nonce"], f["variant"]); f["meta"] = meta
        f["steps"] = [{"name": f"warm{i}", "delay_s": 0 if i == 0 else a.warm_spacing} for i in range(a.warm)] + [{"name": "probe", "delay_s": f["gap_s"]}] + \
            ([{"name": "probe2", "delay_s": a.recheck_delay}] if a.probe_repeat else []) + [{"name": "recheck", "delay_s": a.recheck_delay}]
    dur = pack(fams, a.slot, a.seed) if a.slot else None
    return {"kind": "e0", "planned_duration_s": dur, "slot_s": a.slot, "route_label": a.route_label, "base_url": a.base_url, "model": a.model, "key_env": a.key_env, "seed": a.seed, "stagger_s": a.stagger, "min_interval_s": a.min_interval, "max_tries": 1, "nonce_mode": a.nonce,
            "warm": a.warm, "families": fams, "n_requests_planned": sum(len(f["steps"]) for f in fams), "sizes": {s: scaled(s, a.scale) for s in sizes}, "max_tokens": 1, "scale": a.scale}


def e1a_plan(a):
    rng = random.Random(a.seed); fams = []
    for size in a.sizes.split(","):
        for arm in ("X", "D_tools_append", "D_msg_append"):
            for r in range(a.reps):
                fams.append({"id": f"e1a-{size}-{arm}-r{r}", "size": size, "arm": arm, "rep": r, "nonce": new_nonce(a.nonce, 0)})
    rng.shuffle(fams)
    for f in fams:
        spec = scaled(f["size"], 1.0); f["steps"] = [{"name": f"warm{i}", "delay_s": 0 if i == 0 else a.warm_spacing} for i in range(a.warm)] + \
            [{"name": n, "delay_s": a.step_delay} for n in (["q1", "q2"] if f["arm"] == "X" else ["q1", "q2", "q3"])]
    dur = pack(fams, a.slot, a.seed) if a.slot else None
    return {"kind": "e1a", "planned_duration_s": dur, "slot_s": a.slot, "route_label": a.route_label, "base_url": a.base_url, "model": a.model, "key_env": a.key_env, "seed": a.seed, "stagger_s": a.stagger, "min_interval_s": a.min_interval, "max_tries": 1, "nonce_mode": a.nonce,
            "warm": a.warm, "families": fams, "n_requests_planned": sum(len(f["steps"]) for f in fams), "sizes": {s: scaled(s, a.scale) for s in a.sizes.split(",")}, "max_tokens": a.max_tokens, "extra_body": json.loads(a.extra_json), "scale": a.scale,
            "forced_tool_choice": a.forced, "instruct": a.instruct, "result_chars": a.result_chars}


def pack(fams, slot_s, seed):
    """Offline slot packing: every request of a family sits on a multiple of slot_s after the family's start; no two requests share a slot, so the planned gaps are met by construction (the reactive scheduler cannot meet
    short gaps when many families are active). Families are placed first-fit in the (random) order given. Sets f['t0_s']; returns the planned duration in seconds."""
    used = set(); last = 0
    for f in fams:
        offs = []; t = 0.0
        for st in f["steps"]: t += st["delay_s"]; offs.append(int(round(t / slot_s)))
        s = 0
        while any((s + o) in used for o in offs): s += 1
        for o in offs: used.add(s + o)
        f["t0_s"] = s * slot_s; last = max(last, s + offs[-1])
    return (last + 1) * slot_s


def materialise(plan):
    """Build the request bodies of every step (deterministic from the plan)."""
    for f in plan["families"]:
        spec = plan["sizes"][f["size"]]
        if plan["kind"] == "e0":
            base, _ = L.variant(spec, f["nonce"], "control"); var, _ = L.variant(spec, f["nonce"], f["variant"])
            for st in f["steps"]: st["body"] = body(plan, var if st["name"] in ("probe", "probe2") else base)
        else:
            b = L.base_request(spec, f["nonce"]); needed = L.make_tool(900, spec["seed"], spec["desc_chars"]); search = L.make_tool(901, spec["seed"], 200)
            search["function"]["name"] = "search_tools"; needed["function"]["name"] = "needed_tool"; invoke = L.make_tool(902, spec["seed"], 200); invoke["function"]["name"] = "invoke_tool"
            cont = {"role": "user", "content": L.words(spec["seed"] + 77, 80)}; res = {"role": "tool", "tool_call_id": "c2", "content": L.words(spec["seed"] + 78, plan["result_chars"])}
            call = lambda i, n: {"role": "assistant", "content": None, "tool_calls": [{"id": i, "type": "function", "function": {"name": n, "arguments": "{\"note\":\"x\"}"}}]}
            hist = b["messages"]; arm = f["arm"]; core = b["tools"]
            tc = (lambda n: {"tool_choice": {"type": "function", "function": {"name": n}}}) if plan["forced_tool_choice"] else (lambda n: {})
            ins = (lambda n: "") if (plan["forced_tool_choice"] and not plan.get("instruct")) else (lambda n: f" Now call the function {n}.")  # instruction-only fallback when forced choice is refused or ignored; the same text in every arm
            if arm == "X":
                tools = core + [search, needed]; contx = {"role": "user", "content": cont["content"] + ins("needed_tool")}; q = {"q1": (hist + [contx], tools, tc("needed_tool")), "q2": (hist + [contx, call("c2", "needed_tool"), res], tools, {})}
                warm = (hist, tools, {})
            else:
                tools0 = core + [search] + ([invoke] if arm == "D_msg_append" else []); tools1 = tools0 + [needed] if arm == "D_tools_append" else tools0; callee = "needed_tool" if arm == "D_tools_append" else "invoke_tool"
                defs = {"role": "tool", "tool_call_id": "c1", "content": ("DISCOVERED " + json.dumps(needed) if arm == "D_msg_append" else "Loaded 1 tool.") + ins(callee)}; contx = {"role": "user", "content": cont["content"] + ins("search_tools")}
                m2 = hist + [contx, call("c1", "search_tools"), defs]
                q = {"q1": (hist + [contx], tools0, tc("search_tools")), "q2": (m2, tools1, tc(callee)), "q3": (m2 + [call("c2", callee), res], tools1, {})}; warm = (hist, tools0, {})
            for st in f["steps"]:
                m, t, ex = warm if st["name"].startswith("warm") else q[st["name"]]; st["body"] = body(plan, {"messages": m, "tools": t}, dict(ex, max_tokens=1) if st["name"].startswith("warm") else ex)  # warm sends only prime the cache
    return plan


def rows_by_family(ledger):
    d = {}
    for ln in open(ledger):
        r = json.loads(ln)
        if r["http"] == 200: d.setdefault(r["family"], {})[r["step"]] = r
    return d


def boot(xs, f=statistics.median, n=2000, seed=1):
    xs = [x for x in xs if x is not None]
    if not xs: return None, None, None
    rng = random.Random(seed); bs = sorted(f([rng.choice(xs) for _ in xs]) for _ in range(n)); return f(xs), bs[int(.025 * n)], bs[int(.975 * n) - 1]


def analyze_e0(plan, ledger):
    d = rows_by_family(ledger); cells = {}
    for f in plan["families"]:
        r = d.get(f["id"], {}); w = r.get(f"warm{plan['warm'] - 1}"); p = r.get("probe"); c = r.get("recheck")
        if not (w and p and w["usage"]["cached"] is not None and p["usage"]["cached"] is not None): continue
        cw, cp = w["usage"]["cached"], p["usage"]["cached"]; gap = (p["t"] - p["latency_s"]) - w["t"]
        p2 = r.get("probe2"); row = {"Rw2": (p2["usage"]["cached"] / cw) if (p2 and cw) else None, "Rw": cp / cw if cw else None, "leak": cp / p["usage"]["prompt"], "Rback": (c["usage"]["cached"] / cw) if (c and cw) else None, "gap": gap, "cw": cw, "pos": f["meta"]["pos"], "prompt": p["usage"]["prompt"]}
        cells.setdefault((f["size"], f["variant"], f["gap_s"]), []).append(row)
    out = []
    for (size, v, g), rows in sorted(cells.items()):
        medcw = statistics.median(x["cw"] for x in rows); n_all = len(rows); rows = [x for x in rows if x["cw"] >= 0.5 * medcw and x["cw"] > 0]  # families whose warm-up did not establish the baseline are counted, not analysed
        if not rows: continue
        ctrl = [x["Rw"] for x in cells.get((size, "control", g), []) if x["Rw"] is not None and x["cw"] > 0]; cm = statistics.median(ctrl) if ctrl else None
        m, lo, hi = boot([x["Rw"] for x in rows]); mb = boot([x["Rback"] for x in rows])[0]; ml = statistics.median(x["leak"] for x in rows)
        out.append({"size": size, "variant": v, "gap_s": g, "n_families": len(rows), "n_warm_failed": n_all - len(rows), "Rw_median": m, "Rw_lo": lo, "Rw_hi": hi, "Rw_vs_control": (m / cm if (m is not None and cm) else None), "Rw2_median": boot([x["Rw2"] for x in rows])[0],
                    "Rw_minus_position": statistics.median((x["Rw"] if x["Rw"] is not None else 0) - min(1.0, x["pos"]["tools_first"] * x["prompt"] / x["cw"]) for x in rows if x["cw"]),
                    "Rback_median": mb, "leak_median": ml, "realised_gap_median": statistics.median(x["gap"] for x in rows), "prompt_tokens_median": statistics.median(x["prompt"] for x in rows),
                    "cached_warm_median": statistics.median(x["cw"] for x in rows), "pos_tools_first": rows[0]["pos"]["tools_first"], "pos_system_first": rows[0]["pos"]["system_first"]})
    return out


def validity_e0(plan, ledger):
    """Pre-declared validity checks V1 to V5 of the E0 protocol (a cell is interpreted only if they pass)."""
    d = rows_by_family(ledger); fam = []
    for f in plan["families"]:
        r = d.get(f["id"], {}); w = r.get(f"warm{plan['warm'] - 1}"); p = r.get("probe")
        if w and p and w["usage"]["cached"] is not None and p["usage"]["cached"] is not None: fam.append((p["t"], f, w["usage"]["cached"], p["usage"]["cached"], p["usage"]["prompt"], (p["t"] - p["latency_s"]) - w["t"]))
    fam.sort(key=lambda x: x[0]); out = {"n_families_complete": len(fam), "n_planned": len(plan["families"])}
    leak = [x[3] / x[4] for x in fam if x[1]["variant"] == "fresh"]; out["V1_leak_median"] = statistics.median(leak) if leak else None; out["V1_pass"] = bool(leak) and statistics.median(leak) < 0.05
    ctrl = [x for x in fam if x[1]["variant"] == "control" and x[1]["gap_s"] <= 60 and x[2] > 0]; out["V2_control_Rw_median"] = statistics.median(x[3] / x[2] for x in ctrl) if ctrl else None; out["V2_pass"] = bool(ctrl) and out["V2_control_Rw_median"] >= 0.9
    out["V3_warm_failure_rate"] = sum(x[2] == 0 for x in fam) / len(fam) if fam else None; out["V3_pass"] = bool(fam) and out["V3_warm_failure_rate"] < 0.3
    ok = [x for x in fam if x[1]["gap_s"] > 0 and x[5] > 0]; out["V4_share_gap_within_25pct"] = sum(abs(x[5] / x[1]["gap_s"] - 1) <= 0.25 for x in ok) / len(ok) if ok else None; out["V4_pass"] = bool(ok) and out["V4_share_gap_within_25pct"] >= 0.9
    c = [x for x in fam if x[1]["variant"] == "control" and x[2] > 0]; n3 = len(c) // 3
    out["V5_control_Rw_first_third"] = statistics.median(x[3] / x[2] for x in c[:n3]) if n3 else None; out["V5_control_Rw_last_third"] = statistics.median(x[3] / x[2] for x in c[-n3:]) if n3 else None
    out["V5_pass"] = bool(n3) and abs(out["V5_control_Rw_first_third"] - out["V5_control_Rw_last_third"]) <= 0.1
    return out


def validity_e1a(plan, ledger):
    rows = [json.loads(l) for l in open(ledger)]; forced = plan.get("forced_tool_choice")
    ok = [r for r in rows if r["http"] == 200]; out = {"n_requests": len(rows), "n_http_failures": len(rows) - len(ok)}
    exp = {"q1": None}
    q1 = [r for r in ok if r["step"] == "q1"]; out["share_q1_called_a_tool"] = sum(r["called"] is not None for r in q1) / len(q1) if q1 else None
    warm = [r for r in ok if r["step"].startswith("warm") and r["step"].endswith(str(plan["warm"] - 1)) and r["usage"]["cached"] is not None]; out["warm_failure_rate"] = sum(r["usage"]["cached"] == 0 for r in warm) / len(warm) if warm else None
    out["forced_choice_requested"] = bool(forced); out["pass"] = (out["n_http_failures"] == 0 or len(rows) and out["n_http_failures"] / len(rows) < 0.05) and (out["warm_failure_rate"] or 0) < 0.3
    return out


PRICES = {"ref_cached": dict(fresh=1.25, read=0.1, write=1.25, out=5.0), "ref_uncached": dict(fresh=1.25, read=1.25, write=1.25, out=5.0)}


def cost(u, pv):
    c, cr = (u["cached"] or 0), (u["created"] or 0)
    return (u["prompt"] - c - cr) * pv["fresh"] + c * pv["read"] + cr * pv["write"] + (u["completion"] or 0) * pv["out"]


def analyze_e1a(plan, ledger):
    d = rows_by_family(ledger); acc = {}
    for f in plan["families"]:
        r = d.get(f["id"], {}); need = ["q1", "q2"] if f["arm"] == "X" else ["q1", "q2", "q3"]
        if not all(k in r and r[k]["usage"] for k in need): continue
        acc.setdefault((f["size"], f["arm"]), []).append({k: r[k]["usage"] for k in need})
    out = []
    for size in sorted({k[0] for k in acc}):
        X = acc.get((size, "X"), [])
        for arm in ("D_tools_append", "D_msg_append"):
            D = acc.get((size, arm), [])
            if not (X and D): continue
            for pn, pv in PRICES.items():
                cx = [sum(cost(u, pv) for u in fam.values()) for fam in X]; cd = [sum(cost(u, pv) for u in fam.values()) for fam in D]; b = [cost(fam["q1"], pv) for fam in X]; g = [cost(fam["q1"], pv) for fam in D]
                rng = random.Random(1); ov = []
                for _ in range(2000):
                    xs = [rng.choice(cx) for _ in cx]; ds = [rng.choice(cd) for _ in cd]; bs = [rng.choice(b) for _ in b]; ov.append((statistics.mean(ds) - statistics.mean(xs)) / statistics.mean(bs))
                ov.sort(); m = (statistics.mean(cd) - statistics.mean(cx)) / statistics.mean(b)
                out.append({"size": size, "arm": arm, "prices": pn, "n_X": len(X), "n_D": len(D), "overhead_net_in_request_bills": m, "lo": ov[50], "hi": ov[1949],
                            "search_request_gross_in_request_bills": statistics.mean(g) / statistics.mean(b), "definition_tokens_saved_on_q1": statistics.mean(f_["q1"]["prompt"] for f_ in X) - statistics.mean(f_["q1"]["prompt"] for f_ in D)})
    return out


TARGET_TOKENS = {"s5k": 5000, "s20k": 20000, "s70k": 70000}
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, os.pardir, os.pardir))


def read_key(plan, key_file):
    """Key from a file made by the human (mode 0600 or 0400, owner only, outside the repository) or from the environment variable named in the plan. Never printed."""
    if key_file:
        p = os.path.abspath(os.path.expanduser(key_file)); st = os.stat(p)
        if st.st_mode & 0o077: raise SystemExit("REFUSED: key file is readable by others (chmod 600).")
        if p.startswith(REPO + os.sep): raise SystemExit("REFUSED: key file lies inside the repository.")
        k = open(p).read().strip()
    else: k = os.environ.get(plan["key_env"], "")
    if not k: raise SystemExit("REFUSED: no key (file empty or environment variable not set)")
    return k


def stage0(plan, ledger):
    """Sizing and live-check summary of a stage 0 run: observed prompt tokens against the nominal class and the scale that would bring each class to its target (nominal tokens are chars/4)."""
    d = rows_by_family(ledger); rows = [json.loads(l) for l in open(ledger)]; out = {"requests_in_ledger": len(rows), "http_codes": sorted({r["http"] for r in rows}), "families": []}
    materialise(plan)
    for f in plan["families"]:
        r = d.get(f["id"], {}); w = r.get("warm0"); p = r.get("probe"); c = r.get("recheck")
        if not (w and w["usage"]): out["families"].append({"id": f["id"], "complete": False}); continue
        chars = len(json.dumps({"t": f["steps"][0]["body"]["tools"], "m": f["steps"][0]["body"]["messages"]})); tok = w["usage"]["prompt"]
        out["families"].append({"id": f["id"], "size": f["size"], "complete": bool(p and c), "chars": chars, "prompt_tokens": tok, "chars_per_token": round(chars / tok, 3) if tok else None,
                                "recommended_scale": round(TARGET_TOKENS[f["size"]] / tok, 3) if tok else None, "cached_fields_reported": w["usage"]["cached"] is not None, "created_reported": w["usage"]["created"] is not None,
                                "cached_warm0": w["usage"]["cached"], "cached_probe": p["usage"]["cached"] if p and p["usage"] else None, "cached_recheck": c["usage"]["cached"] if c and c["usage"] else None,
                                "probe_over_prompt": round(p["usage"]["cached"] / p["usage"]["prompt"], 3) if p and p["usage"] and p["usage"]["cached"] is not None and p["usage"]["prompt"] else None})
    sc = [x["recommended_scale"] for x in out["families"] if x.get("recommended_scale")]
    out["recommended_scale_median"] = statistics.median(sc) if sc else None; out["scale_spread"] = [min(sc), max(sc)] if sc else None
    return out


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    for name in ("e0-plan", "e1a-plan"):
        p = sp.add_parser(name); p.add_argument("--out", required=True); p.add_argument("--route-label", default="UNSET"); p.add_argument("--base-url", default="UNSET"); p.add_argument("--model", default="UNSET")
        p.add_argument("--key-env", default="E_PROBE_API_KEY"); p.add_argument("--seed", type=int, default=20261206); p.add_argument("--reps", type=int, default=5); p.add_argument("--sizes", default="s5k,s20k,s70k")
        p.add_argument("--warm", type=int, default=3); p.add_argument("--warm-spacing", type=float, default=2.0); p.add_argument("--stagger", type=float, default=2.0); p.add_argument("--min-interval", type=float, default=0.0); p.add_argument("--scale", default="1.0"); p.add_argument("--slot", type=float, default=0.0, help="seconds per request slot; packs the plan offline (all delays should be multiples of it)"); p.add_argument("--nonce", choices=["unique", "shared"], default="unique")
        if name == "e0-plan": p.add_argument("--variants", default=",".join(L.VARIANTS)); p.add_argument("--gaps", default="2,60,600"); p.add_argument("--recheck-delay", type=float, default=2.0); p.add_argument("--probe-repeat", action="store_true"); p.add_argument("--ascending", action="store_true")
        else: p.add_argument("--max-tokens", type=int, default=64); p.add_argument("--extra-json", default="{}", help="model-specific extra request fields, for example reasoning effort"); p.add_argument("--step-delay", type=float, default=2.0); p.add_argument("--result-chars", type=int, default=800); p.add_argument("--forced", action="store_true"); p.add_argument("--instruct", action="store_true", help="add the instruction text even when forced choice is requested")
    r = sp.add_parser("run"); r.add_argument("plan"); r.add_argument("--ledger", required=True); r.add_argument("--key-file")
    ck = sp.add_parser("check"); ck.add_argument("plan"); ck.add_argument("--key-file"); ck.add_argument("--ledger")
    s0 = sp.add_parser("stage0"); s0.add_argument("plan"); s0.add_argument("ledger")
    ah = sp.add_parser("authhash"); ah.add_argument("plan")
    rs = sp.add_parser("resume"); rs.add_argument("plan"); rs.add_argument("ledger"); rs.add_argument("--out", required=True); rs.add_argument("--min-interval", type=float)
    an = sp.add_parser("analyze"); an.add_argument("plan"); an.add_argument("ledger"); an.add_argument("--more", nargs="*", default=[], help="further PLAN:LEDGER pairs (resumed or extension plans) merged into the analysis")
    a = ap.parse_args()
    if a.cmd in ("e0-plan", "e1a-plan"):
        plan = e0_plan(a) if a.cmd == "e0-plan" else e1a_plan(a); json.dump(plan, open(a.out, "w")); print(f"plan written: {plan['n_requests_planned']} requests planned in {len(plan['families'])} families; authorisation hash (protocol_sha256) {L.protocol_sha(plan_for_auth(plan))}")
    elif a.cmd == "run":
        plan = json.load(open(a.plan)); g = L.authorise_any(plan_for_auth(plan), a.ledger); key = read_key(plan, a.key_file)
        materialise(plan); led = L.Ledger(a.ledger, g["ceiling"], g["phase_dir"]); L.run_families(plan["families"], plan, plan["base_url"], key, led, L.Clock()); print("done; requests attempted:", led.n)
    elif a.cmd == "check":  # sends nothing: verifies the authorisation file, the key and the plan
        plan = json.load(open(a.plan)); g = L.authorise_any(plan_for_auth(plan), a.ledger or os.path.join(os.environ.get("E_PROBE_PHASE_DIR", "."), "x.jsonl")); read_key(plan, a.key_file)
        print(f"CHECK OK (no request sent): route {plan['route_label']}, model {plan['model']}, kind {plan['kind']}, planned {plan['n_requests_planned']}, ceiling {g['ceiling']}{' (phase, counts all ledgers in ' + g['phase_dir'] + ')' if g['phase_dir'] else ''}, pacing {plan.get('min_interval_s', 0)} s")
    elif a.cmd == "stage0":
        plan = json.load(open(a.plan)); print(json.dumps(stage0(plan, a.ledger), indent=1))
    elif a.cmd == "resume":
        plan = json.load(open(a.plan)); new = resume_plan(plan, a.ledger, a.min_interval); json.dump(new, open(a.out, "w")); print(f"resume plan written: {len(new['families'])} families, {new['n_requests_planned']} requests; interrupted families re-planned with new nonces: {new['n_interrupted']}; hash {L.protocol_sha(plan_for_auth(new))}")
    elif a.cmd == "authhash":
        plan = json.load(open(a.plan)); print(json.dumps({"auth": "AUTH-<id>", "protocol_sha256": L.protocol_sha(plan_for_auth(plan)), "request_ceiling": int(plan["n_requests_planned"] * 1.1) + 5, "route_label": plan["route_label"], "expires": "YYYY-MM-DD"}, indent=1))
    else:
        plan = json.load(open(a.plan))
        if a.more: plan, a.ledger = merge_runs(plan, a.ledger, a.more)
        print("VALIDITY", json.dumps(validity_e0(plan, a.ledger) if plan["kind"] == "e0" else validity_e1a(plan, a.ledger)))
        for row in (analyze_e0(plan, a.ledger) if plan["kind"] == "e0" else analyze_e1a(plan, a.ledger)): print(json.dumps(row))


def resume_plan(plan, ledger, min_interval=None):
    """After a stop (429, outage): families whose every step has an HTTP 200 row are done; every other family (never started or interrupted) is re-planned whole with a NEW nonce and a new id (an interrupted family has a broken gap
    and may have written cache entries under its old nonce, so it is not continued). The interrupted ones are counted and reported."""
    done = rows_by_family(ledger); rem = []; n_int = 0; started = set(json.loads(l)["family"] for l in open(ledger))
    for f in plan["families"]:
        if all(st["name"] in done.get(f["id"], {}) for st in f["steps"]): continue
        g = json.loads(json.dumps(f)); g.pop("steps", None)
        if f["id"] in started: n_int += 1; g["id"] = f["id"] + "-x" + secrets.token_hex(2)
        if plan.get("nonce_mode") != "shared": g["nonce"] = secrets.token_hex(6)
        spec = plan["sizes"][f["size"]]
        if plan["kind"] == "e0":
            base, _ = L.variant(spec, g["nonce"], "control"); var, meta = L.variant(spec, g["nonce"], f["variant"]); g["meta"] = meta
        g["steps"] = [{"name": st["name"], "delay_s": st["delay_s"]} for st in f["steps"]]; rem.append(g)
    new = {k: v for k, v in plan.items() if k != "families"}; new["families"] = rem; new["n_requests_planned"] = sum(len(f["steps"]) for f in rem); new["n_interrupted"] = n_int
    new["resumes"] = L.protocol_sha(plan_for_auth(plan))
    if min_interval: new["min_interval_s"] = max(min_interval, plan.get("min_interval_s", 0))
    return new


def merge_runs(plan, ledger, more):
    """Merge an original plan and its resumed or extension plans (same kind, model, sizes) into one plan and one temporary ledger for analysis. Families with the same id are not duplicated."""
    import tempfile
    fams = {f["id"]: f for f in plan["families"]}; tmp = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False); tmp.write(open(ledger).read())
    for pair in more:
        pp, ll = pair.split(":"); q = json.load(open(pp)); assert q["kind"] == plan["kind"] and q["model"] == plan["model"]
        for f in q["families"]: fams.setdefault(f["id"], f)
        tmp.write(open(ll).read())
    tmp.close(); m = dict(plan); m["families"] = list(fams.values()); m["n_requests_planned"] = sum(len(f["steps"]) for f in m["families"]); return m, tmp.name


def plan_for_auth(plan):
    """The authorised hash covers the plan without request bodies (they are derived from it deterministically)."""
    p = {k: v for k, v in plan.items() if k != "families"}; p["fams"] = [(f["id"], f["nonce"]) for f in plan["families"]]; p["route_label"] = plan["route_label"]; p["n_requests_planned"] = plan["n_requests_planned"]; return p


if __name__ == "__main__":
    main()
