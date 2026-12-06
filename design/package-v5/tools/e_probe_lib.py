"""Shared library of the E0 (cache retention) and E1a (discovery overhead) probes (lead, 2026-12-06; stdlib only).
Preparation code: it makes NO request unless run with an authorisation file made by the human (see authorise()); the self-tests use a local mock server only.
Design: synthetic, deterministic prompts; every FAMILY (one sequence of requests) lives in its own cache namespace (a random nonce at the start of the first system message AND at the start of the first tool
description, because templates differ in whether tools or system text come first); families are scheduled serially in randomised order; every attempted request (including failures) is written to a ledger and
counted against a ceiling; the key is read from an environment variable and never written anywhere."""
import hashlib, json, math, os, random, time, urllib.request, urllib.error, secrets, sys, heapq

SYL = ["ka", "to", "mi", "ra", "ne", "lo", "pu", "se", "vi", "da", "ho", "gu", "fe", "bo", "ta", "ri", "no", "ma", "zi", "le"]


def words(seed, n_chars):
    r = random.Random(seed); out = []; n = 0
    while n < n_chars:
        w = "".join(r.choice(SYL) for _ in range(r.randint(1, 4))); out.append(w); n += len(w) + 1
    return " ".join(out)[:n_chars]


def make_tool(i, seed, desc_chars):
    return {"type": "function", "function": {"name": f"tool_{i:03d}", "description": words(seed * 1000 + i, desc_chars),
            "parameters": {"type": "object", "properties": {"note": {"type": "string", "description": "free text"}}, "required": ["note"]}}}


def base_request(spec, nonce):
    """spec: n_tools, desc_chars, system_chars, n_turns, turn_chars, seed. The nonce opens the first system message and the first tool description."""
    s = spec["seed"]
    tools = [make_tool(i, s, spec["desc_chars"]) for i in range(spec["n_tools"])]
    tools[0]["function"]["description"] = f"[ns:{nonce}] " + tools[0]["function"]["description"]
    msgs = [{"role": "system", "content": f"[ns:{nonce}] " + words(s + 1, spec["system_chars"])}]
    for t in range(spec["n_turns"]):
        msgs.append({"role": "user" if t % 2 == 0 else "assistant", "content": words(s * 7 + t + 10, spec["turn_chars"])})
    if msgs[-1]["role"] == "assistant":
        msgs.append({"role": "user", "content": words(s + 99, 60)})
    return {"tools": tools, "messages": msgs}


VARIANTS = ["control", "append_tool", "edit_first", "edit_mid", "edit_last", "remove_last", "reorder", "append_turn", "append_defs_msg", "edit_last_msg", "fresh"]


def variant(spec, nonce, name):
    """Return (request, meta). meta['pos'] = fraction (of serialised characters) before the first changed character, in tools-first and system-first orders."""
    b = base_request(spec, nonce); r = json.loads(json.dumps(b)); s = spec["seed"]
    if name == "control": pass
    elif name == "append_tool": r["tools"].append(make_tool(spec["n_tools"], s, spec["desc_chars"]))
    elif name == "edit_first": r["tools"][0]["function"]["description"] += " edited"
    elif name == "edit_mid": r["tools"][len(r["tools"]) // 2]["function"]["description"] += " edited"
    elif name == "edit_last": r["tools"][-1]["function"]["description"] += " edited"
    elif name == "remove_last": r["tools"] = r["tools"][:-1]
    elif name == "reorder": r["tools"][-1], r["tools"][-2] = r["tools"][-2], r["tools"][-1]
    elif name == "append_turn": r["messages"].append({"role": "user", "content": words(s + 5, 200)})
    elif name == "append_defs_msg": r["messages"].append({"role": "user", "content": "DISCOVERED " + json.dumps(make_tool(spec["n_tools"], s, spec["desc_chars"]))})
    elif name == "edit_last_msg": r["messages"][-1]["content"] += " edited"
    elif name == "fresh": return variant(spec, secrets.token_hex(6), "control")[0], {"pos": {"tools_first": 0.0, "system_first": 0.0}}
    else: raise ValueError(name)
    return r, {"pos": {"tools_first": _pos(b, r, ("tools", "messages")), "system_first": _pos(b, r, ("system", "tools", "rest"))}}


def _ser(req, order):
    sysm = [m for m in req["messages"][:1] if m["role"] == "system"]; rest = [m for m in req["messages"] if m not in sysm]
    parts = {"tools": req["tools"], "messages": req["messages"], "system": sysm, "rest": rest}
    return "".join(json.dumps(e, sort_keys=True) for k in order for e in parts[k])


def _pos(a, b, order):
    x, y = _ser(a, order), _ser(b, order); n = 0
    for c, d in zip(x, y):
        if c != d: break
        n += 1
    return n / max(1, len(y))


def normalise_usage(u):
    """Map the usage object of the common shapes to prompt, cached, created, completion tokens (None when the route does not report a field)."""
    u = u or {}
    d = u.get("prompt_tokens_details") or u.get("input_tokens_details") or {}
    prompt = u.get("prompt_tokens", u.get("input_tokens"))
    cached = d.get("cached_tokens", u.get("prompt_cache_hit_tokens", u.get("cache_read_input_tokens")))
    created = d.get("created_cache_tokens", d.get("cache_write_tokens", u.get("cache_creation_input_tokens")))
    if "prompt_cache_hit_tokens" in u and prompt is None: prompt = u["prompt_cache_hit_tokens"] + u.get("prompt_cache_miss_tokens", 0)
    comp = u.get("completion_tokens", u.get("output_tokens"))
    reas = (u.get("completion_tokens_details") or u.get("output_tokens_details") or {}).get("reasoning_tokens")
    return {"prompt": prompt, "cached": cached, "created": created, "completion": comp, "reasoning": reas}


class Clock:
    def __init__(self, fake=False): self.fake = fake; self.t = 0.0
    def now(self): return self.t if self.fake else time.time()
    def sleep(self, s):
        if self.fake: self.t += s
        else: time.sleep(max(0, s))


def protocol_sha(plan):
    return hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()


def authorise(plan, env=os.environ):
    """The human's gate. Refuses unless E_PROBE_AUTH_FILE names a JSON file {auth, protocol_sha256, request_ceiling, route_label, expires} that matches this plan. Returns the ceiling."""
    p = env.get("E_PROBE_AUTH_FILE")
    if not p or not os.path.exists(p): raise SystemExit("REFUSED: no authorisation file (E_PROBE_AUTH_FILE). Model execution is not authorised by default.")
    a = json.load(open(p))
    if a.get("protocol_sha256") != protocol_sha(plan): raise SystemExit("REFUSED: the plan differs from the one authorised (hash mismatch).")
    if a.get("route_label") != plan["route_label"]: raise SystemExit("REFUSED: route label differs from the authorised one.")
    if time.strftime("%Y-%m-%d") > a.get("expires", "0000-00-00"): raise SystemExit("REFUSED: authorisation expired.")
    if plan["n_requests_planned"] > a["request_ceiling"]: raise SystemExit("REFUSED: planned requests exceed the authorised ceiling.")
    return int(a["request_ceiling"])


def authorise_any(plan, ledger_path, env=os.environ):
    """Gate for both kinds of human-made authorisation file. Returns {"ceiling", "phase_dir"}.
    Per-plan file: as authorise(). PHASE file ({"phase": true, auth, expires, base_url, model, kinds, phase_request_ceiling, per_plan_max, min_interval_floor_s, phase_dir}): any plan that matches its model, base URL, kind,
    size cap and pacing floor may run; the ceiling counts EVERY attempt in every ledger inside phase_dir (all plans together, failures included); the ledger must lie inside phase_dir."""
    p = env.get("E_PROBE_AUTH_FILE")
    if not p or not os.path.exists(p): raise SystemExit("REFUSED: no authorisation file (E_PROBE_AUTH_FILE). Model execution is not authorised by default.")
    a = json.load(open(p))
    if not a.get("phase"): return {"ceiling": authorise(plan, env), "phase_dir": None}
    if time.strftime("%Y-%m-%d") > a.get("expires", "0000-00-00"): raise SystemExit("REFUSED: authorisation expired.")
    for k, want in (("base_url", plan.get("base_url")), ("model", plan.get("model"))):
        if a.get(k) != want: raise SystemExit(f"REFUSED: {k} differs from the phase authorisation.")
    if plan.get("kind") not in a.get("kinds", []): raise SystemExit("REFUSED: plan kind is not covered by the phase authorisation.")
    if plan["n_requests_planned"] > a["per_plan_max"]: raise SystemExit("REFUSED: plan larger than the per-plan maximum of the phase authorisation.")
    if plan.get("min_interval_s", 0) < a["min_interval_floor_s"]: raise SystemExit("REFUSED: pacing faster than the floor of the phase authorisation.")
    if plan.get("max_tries", 1) > a.get("max_tries", 1): raise SystemExit("REFUSED: retries not covered by the phase authorisation.")
    d = os.path.realpath(a["phase_dir"]); lp = os.path.realpath(ledger_path)
    if os.path.dirname(lp) != d: raise SystemExit("REFUSED: the ledger must lie directly in the phase directory.")
    return {"ceiling": int(a["phase_request_ceiling"]), "phase_dir": d}


class Ledger:
    def __init__(self, path, ceiling, phase_dir=None):
        self.path = path; self.ceiling = ceiling; self.phase_dir = phase_dir; self.n = self._count()
    def _count(self):
        if self.phase_dir:
            import glob
            return sum(sum(1 for _ in open(f)) for f in glob.glob(os.path.join(self.phase_dir, "*.jsonl")))
        return sum(1 for _ in open(self.path)) if os.path.exists(self.path) else 0
    def add(self, row):
        self.n = self._count()  # phase mode: other processes (the other model) write to their own phase directories; this counts all ledgers of this phase directory
        if self.n >= self.ceiling: raise SystemExit(f"STOP: request ceiling {self.ceiling} reached (every attempt, retries included, counts).")
        self.n += 1
        with open(self.path, "a") as f: f.write(json.dumps(row, separators=(",", ":")) + "\n")


import re
_HEX = re.compile(r"[0-9a-fA-F]{32,}")


def redact(txt):
    """Remove long hex strings (a proxy may echo a hash of the key in an error message) before anything is written."""
    return _HEX.sub("<hex-redacted>", txt or "")


def send(base_url, key, body, timeout=300):
    """Returns (http_code, json_or_error_dict, seconds, retry_after_seconds_or_None). Error text is redacted and truncated."""
    req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: j = json.loads(r.read()); return 200, j, time.time() - t0, None
    except urllib.error.HTTPError as e:
        ra = e.headers.get("Retry-After") if e.headers else None
        try: ra = float(ra) if ra is not None else None
        except ValueError: ra = None
        return e.code, {"error": redact(e.read()[:300].decode("utf8", "replace"))}, time.time() - t0, ra
    except Exception as e:
        return 0, {"error": redact(str(e)[:200])}, time.time() - t0, None


def _called(j):
    try: tc = j["choices"][0]["message"].get("tool_calls") or []; return tc[0]["function"]["name"] if tc else None
    except Exception: return None


def _out_chars(j):
    """Lengths only (never the text): visible content and reasoning content, to tell a reasoning model that ran out of tokens from one that wrote text."""
    try:
        m = j["choices"][0]["message"]; return [len(m.get("content") or ""), len(m.get("reasoning_content") or m.get("reasoning") or "")]
    except Exception: return None


def _finish(j):
    try: return j["choices"][0].get("finish_reason")
    except Exception: return None


def stop(code, msg):
    print(msg, file=sys.stderr); raise SystemExit(code)


def run_families(families, plan, base_url, key, ledger, clock, sleeper=None, max_consec_fail=3):
    """families: list of dicts {id, steps:[{name, delay_s, body}]}. Serial sends; each family's next step is due delay_s after its previous send. Earliest due first.
    Failure policy (fixed before any request): max_tries per step defaults to 1 (no retry unless the plan says so); HTTP 429 is NEVER retried: the run stops at once with exit code 3 and the ledger row
    carries the redacted message and Retry-After if sent; HTTP 400 on a forced tool choice is recorded and the run stops for the lead's decision; three consecutive failures stop the run."""
    rng = random.Random(plan["seed"]); q = []; t0 = clock.now(); consec = 0; last = -1e18; gapmin = plan.get("min_interval_s", 0); max_tries = plan.get("max_tries", 1)
    anchor = {}  # packed families: every step is due at its planned absolute time (start + cumulative delays), not at completion of the previous step plus the delay (WD-149)
    for i, f in enumerate(families):
        a = t0 + (f["t0_s"] if "t0_s" in f else i * plan.get('stagger_s', 2.0) + rng.random()); anchor[i] = a if "t0_s" in f else None; heapq.heappush(q, (a, i, 0))
    while q:
        due, i, k = heapq.heappop(q); now = clock.now()
        if due > now: clock.sleep(due - now)
        f = families[i]; st = f["steps"][k]; tries = 0
        while True:
            if clock.now() - last < gapmin: clock.sleep(gapmin - (clock.now() - last))  # route pacing
            last = clock.now(); code, j, lat, ra = send(base_url, key, st["body"]); tries += 1
            row = {"t": clock.now(), "family": f["id"], "step": st["name"], "http": code, "latency_s": round(lat, 3), "usage": normalise_usage(j.get("usage")) if code == 200 else None, "try": tries,
                   "called": _called(j) if code == 200 else None, "finish": _finish(j) if code == 200 else None, "out_chars": _out_chars(j) if code == 200 else None}
            if code != 200: row["error"] = (j.get("error") or "")[:200]; row["retry_after_s"] = ra
            ledger.add(row)
            if code == 200: consec = 0; break
            consec += 1
            if code == 429: stop(3, f"STOP (exit 3): HTTP 429 rate limit on family {f['id']} step {st['name']}; not retried; Retry-After {ra}; the plan is incomplete and is not resumed in this run.")
            if code in (401, 403, 404): stop(4, f"STOP (exit 4): HTTP {code} on family {f['id']} step {st['name']}: the key has no access to this model or the model name is wrong; nothing further is sent to it.")
            if code == 400: raise SystemExit(f"STOP: HTTP 400 on family {f['id']} step {st['name']} (for example forced tool choice or a size limit); the lead decides before any further request.")
            if consec >= max_consec_fail: raise SystemExit("STOP: consecutive failures; run halted (drift or limit or outage); nothing is retried silently.")
            if tries >= max_tries or code not in (0, 500, 502, 503, 504): break
            clock.sleep(20 * tries)
        if k + 1 < len(f["steps"]):
            if anchor[i] is not None: anchor[i] += f["steps"][k + 1]["delay_s"]; heapq.heappush(q, (anchor[i], i, k + 1))
            else: heapq.heappush(q, (clock.now() + f["steps"][k + 1]["delay_s"], i, k + 1))
