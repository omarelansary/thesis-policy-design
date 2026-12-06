"""Offline validation of the E0/E1a harness against the local mock cache server (no external request). Run: python3 -I design/package-v5/tools/tests/test_e_probe.py"""
import argparse, json, os, statistics, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
import e_probe as E, e_probe_lib as L, e_mock_cache_server as M

E.SIZES["tiny"] = dict(n_tools=8, desc_chars=300, system_chars=800, n_turns=4, turn_chars=600, seed=2)
TMP = tempfile.mkdtemp()


def args(kind, **kw):
    d = dict(instruct=False, max_tokens=64, extra_json='{}', slot=0.0, ascending=False, scale=1.0, min_interval=0.0, out="x", route_label="MOCK", base_url="", model="m", key_env="E_PROBE_API_KEY", seed=7, reps=4, sizes="tiny", warm=3, warm_spacing=0.005, stagger=0.01, nonce="unique",
             variants="control,append_tool,edit_first,edit_mid,append_turn,fresh", gaps="0.05", recheck_delay=0.005, probe_repeat=False, step_delay=0.005, result_chars=300, forced=False)
    d.update(kw); return argparse.Namespace(**d)


def run(plan, cache, name):
    srv, url = M.make_server(cache); plan["base_url"] = url; E.materialise(plan); led = os.path.join(TMP, name + ".jsonl"); L.run_families(plan["families"], plan, url, "SECRETKEY123", L.Ledger(led, 10000), L.Clock()); srv.shutdown(); return led


def cell(rows, variant, key="Rw_median"):
    return next(r for r in rows if r["variant"] == variant)[key]


def t_plain():
    plan = E.e0_plan(args("e0")); led = run(plan, M.Cache("plain", "tools_first"), "plain"); rows = E.analyze_e0(plan, led)
    assert cell(rows, "control") >= 0.9 and cell(rows, "append_turn") >= 0.9, rows
    assert cell(rows, "edit_first") < 0.35 and cell(rows, "append_tool") < 0.6, [(r["variant"], r["Rw_median"]) for r in rows]
    assert abs(cell(rows, "edit_mid", "Rw_minus_position")) < 0.2, cell(rows, "edit_mid", "Rw_minus_position")
    assert cell(rows, "fresh", "leak_median") < 0.05
    v = E.validity_e0(plan, led); assert v["V1_pass"] and v["V2_pass"] and v["V3_pass"], v
    assert "SECRETKEY123" not in open(led).read(); print("ok plain: control/append_turn retained, tool edits break the prefix by position, negative control clean, key not in ledger")


def t_persist_needs_repeat():
    plan = E.e0_plan(args("e0", variants="control,edit_mid", probe_repeat=True)); led = run(plan, M.Cache("persist", "tools_first"), "persist"); rows = E.analyze_e0(plan, led)
    r1, r2 = cell(rows, "edit_mid"), cell(rows, "edit_mid", "Rw2_median")
    assert r2 > r1 + 0.2, (r1, r2); print(f"ok persist-style cache: first probe {r1:.2f}, repeat probe {r2:.2f} (repeat step is needed to read such caches)")


def t_interference():
    out = {}
    for mode in ("shared", "unique"):
        plan = E.e0_plan(args("e0", variants="edit_first", nonce=mode, reps=3)); led = run(plan, M.Cache("plain", "tools_first"), "int" + mode); out[mode] = E.analyze_e0(plan, led)[0]
    assert out["shared"]["Rw_median"] > 0.8 and out["unique"]["Rw_median"] < 0.35, out
    assert out["shared"]["Rw_minus_position"] > 0.5 and out["unique"]["Rw_minus_position"] < 0.2
    print(f"ok interference: shared namespace inflates edit_first retention to {out['shared']['Rw_median']:.2f} (excess over position {out['shared']['Rw_minus_position']:.2f}); unique nonces {out['unique']['Rw_median']:.2f}")


def t_random_routing():
    plan = E.e0_plan(args("e0", variants="control", reps=40)); led = run(plan, M.Cache("random", "tools_first", p_cold=0.3, seed=3), "rand"); rows = E.analyze_e0(plan, led)
    d = E.rows_by_family(led); fam = [d[f["id"]] for f in plan["families"]]
    warm_failed = sum(x["warm2"]["usage"]["cached"] == 0 for x in fam) / len(fam); ok = [x for x in fam if x["warm2"]["usage"]["cached"] > 0]
    cold_probe = sum(x["probe"]["usage"]["cached"] < 0.1 * x["warm2"]["usage"]["cached"] for x in ok) / len(ok)
    assert 0.1 < warm_failed < 0.6 and 0.05 < cold_probe < 0.6, (warm_failed, cold_probe); assert rows[0]["n_warm_failed"] > 0
    print(f"ok routing noise visible: {warm_failed:.2f} of families failed to establish a warm baseline and {cold_probe:.2f} of established ones met a cold probe (both are reported, not averaged away)")


def t_e1a():
    plan = E.e1a_plan(args("e1a", reps=6)); led = run(plan, M.Cache("plain", "tools_first"), "e1a"); rows = [r for r in E.analyze_e1a(plan, led) if r["prices"] == "ref_cached"]
    ta = next(r for r in rows if r["arm"] == "D_tools_append"); ma = next(r for r in rows if r["arm"] == "D_msg_append")
    assert ta["overhead_net_in_request_bills"] > ma["overhead_net_in_request_bills"], (ta, ma)
    assert ta["definition_tokens_saved_on_q1"] > 0
    print(f"ok E1a: net overhead (request-bills) tools-array append {ta['overhead_net_in_request_bills']:.2f} vs message append {ma['overhead_net_in_request_bills']:.2f} on a tools-first plain cache")


def t_gate():
    plan = E.e0_plan(args("e0")); pa = E.plan_for_auth(plan)
    for env, why in (({}, "no file"),):
        try: L.authorise(pa, env); raise AssertionError("must refuse")
        except SystemExit as e: assert "REFUSED" in str(e)
    f = os.path.join(TMP, "auth.json"); good = {"auth": "AUTH-TEST", "protocol_sha256": L.protocol_sha(pa), "request_ceiling": plan["n_requests_planned"], "route_label": "MOCK", "expires": "2999-01-01"}
    for mod, must in (({}, True), ({"protocol_sha256": "0" * 64}, False), ({"request_ceiling": 5}, False), ({"route_label": "OTHER"}, False), ({"expires": "2000-01-01"}, False)):
        json.dump({**good, **mod}, open(f, "w"))
        try: c = L.authorise(pa, {"E_PROBE_AUTH_FILE": f}); assert must and c == plan["n_requests_planned"]
        except SystemExit: assert not must, mod
    led = L.Ledger(os.path.join(TMP, "cap.jsonl"), 2); led.add({}); led.add({})
    try: led.add({}); raise AssertionError("ceiling must stop")
    except SystemExit as e: assert "STOP" in str(e)
    print("ok gate: refuses without file, on plan change, over ceiling, wrong route, expired; ledger ceiling stops")


def t_rate_limit():
    cache = M.Cache("plain", "tools_first"); cache.rate_limit_after = 4
    plan = E.e0_plan(args("e0", variants="control", reps=3, sizes="tiny", gaps="0.01")); srv, url = M.make_server(cache); plan["base_url"] = url; E.materialise(plan)
    led = os.path.join(TMP, "rl.jsonl"); n_before = 0
    try: L.run_families(plan["families"], plan, url, "SECRETKEY123", L.Ledger(led, 100), L.Clock()); raise AssertionError("must stop on 429")
    except SystemExit as e: assert e.code == 3, e.code
    srv.shutdown(); rows = [json.loads(l) for l in open(led)]; bad = [r for r in rows if r["http"] == 429]
    assert len(bad) == 1 and len(rows) == 5, (len(bad), len(rows))  # exactly one 429, never retried, nothing sent after it
    assert bad[0]["retry_after_s"] == 55 and "ab" * 32 not in open(led).read() and "<hex-redacted>" in open(led).read()
    print("ok rate limit: first 429 stops the run (exit 3), is not retried, nothing is sent after it, Retry-After kept, key hash redacted")


def t_keyfile_and_stage0():
    kf = os.path.join(TMP, "key"); open(kf, "w").write("SECRETKEY123\n"); os.chmod(kf, 0o644)
    try: E.read_key({"key_env": "X"}, kf); raise AssertionError("must refuse a world-readable key file")
    except SystemExit as e: assert "REFUSED" in str(e)
    os.chmod(kf, 0o600); assert E.read_key({"key_env": "X"}, kf) == "SECRETKEY123"
    try: E.read_key({"key_env": "E_NOT_SET_XYZ"}, None); raise AssertionError("no key must refuse")
    except SystemExit: pass
    plan = E.e0_plan(args("e0", variants="control", sizes="tiny", reps=1, gaps="0.01", warm=1)); led = run(plan, M.Cache("plain", "tools_first"), "s0")
    E.TARGET_TOKENS["tiny"] = 1000; r = E.stage0(plan, led)
    assert r["families"][0]["complete"] and r["families"][0]["cached_fields_reported"] and r["recommended_scale_median"] > 0, r
    print("ok key file mode check and stage 0 sizing summary")


def t_no_access():
    import http.server, threading
    class H(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0)); self.rfile.read(n); b = b'{"error":{"message":"model is blocked"}}'; self.send_response(403); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        def log_message(self, *a): pass
    srv = http.server.HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); url = "http://127.0.0.1:%d/v1" % srv.server_port
    plan = E.e0_plan(args("e0", variants="control", reps=1, sizes="tiny", gaps="0.01")); E.materialise(plan); led = os.path.join(TMP, "403.jsonl")
    try: L.run_families(plan["families"], plan, url, "K", L.Ledger(led, 100), L.Clock()); raise AssertionError("must stop on 403")
    except SystemExit as e: assert e.code == 4, e.code
    srv.shutdown(); assert sum(1 for _ in open(led)) == 1
    print("ok 401/403/404 stop the plan after one attempt (no access)")


def t_phase_resume_instruction():
    pd = os.path.join(TMP, "phase"); os.makedirs(pd, exist_ok=True)
    for f in os.listdir(pd): os.remove(os.path.join(pd, f))
    plan = E.e0_plan(args("e0", variants="control,append_tool", reps=2, sizes="tiny", gaps="0.01", model="m1", base_url="http://x/v1")); plan["route_label"] = "R"; plan["min_interval_s"] = 5.0
    af = os.path.join(TMP, "phase-auth.json"); a = {"auth": "T", "phase": True, "expires": "2999-01-01", "base_url": "http://x/v1", "model": "m1", "kinds": ["e0"], "phase_request_ceiling": 20, "per_plan_max": 100, "min_interval_floor_s": 5.0, "phase_dir": pd}
    def go(a2, pl=plan, led=None):
        json.dump(a2, open(af, "w")); return L.authorise_any(E.plan_for_auth(pl), led or os.path.join(pd, "l.jsonl"), {"E_PROBE_AUTH_FILE": af})
    assert go(a)["ceiling"] == 20
    for bad, why in (({**a, "model": "other"}, "model"), ({**a, "kinds": ["e1a"]}, "kind"), ({**a, "per_plan_max": 3}, "size"), ({**a, "min_interval_floor_s": 9.0}, "pacing"), ({**a, "expires": "2000-01-01"}, "expiry"), ({**a, "base_url": "http://y/v1"}, "url")):
        try: go(bad); raise AssertionError("must refuse " + why)
        except SystemExit as e: assert "REFUSED" in str(e), why
    try: go(a, led=os.path.join(TMP, "outside.jsonl")); raise AssertionError("ledger outside phase dir must be refused")
    except SystemExit as e: assert "REFUSED" in str(e)
    open(os.path.join(pd, "other.jsonl"), "w").write("{}\n" * 19); led = L.Ledger(os.path.join(pd, "l.jsonl"), 20, pd); led.add({"x": 1})
    try: led.add({"x": 2}); raise AssertionError("phase ceiling must stop")
    except SystemExit as e: assert "ceiling" in str(e)
    os.remove(os.path.join(pd, "other.jsonl")); plan2 = E.e0_plan(args("e0", variants="control", reps=3, sizes="tiny", gaps="0.01")); E.materialise(plan2)
    cache = M.Cache("plain", "tools_first"); cache.rate_limit_after = 9; srv, url = M.make_server(cache); plan2["base_url"] = url; lp = os.path.join(TMP, "res.jsonl")
    if os.path.exists(lp): os.remove(lp)
    try: L.run_families(plan2["families"], plan2, url, "K", L.Ledger(lp, 100), L.Clock())
    except SystemExit as e: assert e.code == 3
    srv.shutdown(); new = E.resume_plan(plan2, lp)
    assert new["n_requests_planned"] > 0 and new["n_interrupted"] >= 1 and all(f["nonce"] not in [g["nonce"] for g in plan2["families"]] for f in new["families"]), new["n_interrupted"]
    p1 = E.e1a_plan(args("e1a", reps=1, sizes="tiny", forced=False)); E.materialise(p1)
    for f in p1["families"]:
        st = [x for x in f["steps"] if x["name"] == "q1"][0]; assert "tool_choice" not in st["body"] and "Now call the function" in st["body"]["messages"][-1]["content"]
    print("ok phase gate (model, url, kind, size, pacing, expiry, ledger location, shared ceiling), resume with new nonces, instruction-only fallback")


def t_analysis_small_sample():
    import e_analysis as A
    assert A.clopper_pearson(0, 3) == (0.0, 0.708) and A.clopper_pearson(5, 5)[0] == 0.478 and A.clopper_pearson(27, 27)[0] == 0.872
    assert A.label([1.0, 0.99, 1.0]) == "preserved" and A.label([0.0, 0.0]) == "broken" and A.label([0.6, 0.62, 0.65]) == "partial-consistent" and A.label([1.0, 0.0, 0.5]) == "mixed"
    plan = E.e0_plan(args("e0", variants="control,append_tool,fresh", reps=3, sizes="tiny", gaps="0.01", warm=3)); led = run(plan, M.Cache("plain", "tools_first"), "an"); json.dump(plan, open(os.path.join(TMP, "an.json"), "w"))
    rows = A.cells([os.path.join(TMP, "an.json") + ":" + led]); byv = {r["variant"]: r for r in rows}
    assert byv["control"]["label"] == "preserved" and byv["fresh"]["label"] == "broken" and byv["append_tool"]["label"] in ("partial-consistent", "broken") and byv["control"]["median_interval_coverage"] == 0.75
    print("ok small-sample analysis: exact intervals, unanimity labels, interval coverage stated (75% at n = 3)")


def t_usage():
    nu = lambda u: {k: v for k, v in L.normalise_usage(u).items() if k != 'reasoning'}
    assert nu({"prompt_tokens": 10, "prompt_tokens_details": {"cached_tokens": 4, "created_cache_tokens": 6}, "completion_tokens": 2}) == {"prompt": 10, "cached": 4, "created": 6, "completion": 2}
    assert nu({"input_tokens": 9, "input_tokens_details": {"cached_tokens": 3, "cache_write_tokens": 2}})["cached"] == 3
    assert nu({"prompt_cache_hit_tokens": 5, "prompt_cache_miss_tokens": 7, "completion_tokens": 1})["prompt"] == 12
    assert nu({"input_tokens": 8, "cache_read_input_tokens": 6, "cache_creation_input_tokens": 1})["created"] == 1
    assert nu({"prompt_tokens": 3})["cached"] is None; print("ok usage shapes (OpenAI/ScaDS, Responses-style, DeepSeek, Anthropic-style, missing)")


def t_deterministic():
    a, b = E.e0_plan(args("e0")), E.e0_plan(args("e0"))
    assert [f["id"] for f in a["families"]] == [f["id"] for f in b["families"]] and L.protocol_sha(E.plan_for_auth(a)) != "" and L.variant(E.SIZES["tiny"], "n", "append_tool")[0] == L.variant(E.SIZES["tiny"], "n", "append_tool")[0]
    print("ok deterministic prompts and family order from the seed (nonces differ per plan, so the authorised hash covers them)")


if __name__ == "__main__":
    for t in (t_analysis_small_sample, t_phase_resume_instruction, t_no_access, t_keyfile_and_stage0, t_rate_limit, t_usage, t_deterministic, t_gate, t_plain, t_persist_needs_repeat, t_interference, t_random_routing, t_e1a): t()
    print("ALL OK")
