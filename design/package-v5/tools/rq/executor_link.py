#!/usr/bin/env python3
"""The real Executor (executor 1.6.13, released program, unchanged) as an agent in our test program (AUTH-122; inputs/rq/ws28/SETUP-2026-12-29.md).
  Bridge  offers the tools of ONE task world on 127.0.0.1 in the way of AppWorld's own MCP server: ten servers (one per app), AppWorld's published names, texts and input descriptions
  Copy    one Executor process with its own data folder and port; its environment holds no key of ours; its reports are off
  Client  what any MCP client does: read Executor's tools, pass the model's calls on, give back the text
  install puts the three into AppWorld's function-calling agent. The model sees Executor's own three tools and texts, nothing of ours.
executor_link.py setup N   prepares copies 1..N once (about 20 s each).   No request to any model here."""
import http.server, json, os, pathlib, re, signal, subprocess, sys, threading, time, urllib.request
PK = pathlib.Path(__file__).resolve().parents[2]; SLOTS = PK / "inputs/pilot/local/executor"; DOCS = pathlib.Path(os.path.expanduser("~/r3-work/aw-root/data/api_docs/mcp"))
BIN = os.path.expanduser("~/r3-work/executor-app/node_modules/executor-linux-x64/bin/executor"); VERSION = "1.6.13"; MARK = "# executor\n"; PRE = "executor__"
APPS = ("amazon", "file_system", "gmail", "phone", "simple_note", "splitwise", "spotify", "supervisor", "todoist", "venmo"); clock = lambda: os.times().elapsed      # AppWorld freezes the other clocks
ports = lambda i: (4900 + i, 4820 + i)      # bridge, Executor


def listing():
    return {a: [{"name": d["name"], "description": d["description"], "inputSchema": d["input_schema"], "outputSchema": {"type": "object", **d["output_schema"]}} for d in json.loads((DOCS / f"{a}.json").read_text())] for a in APPS}


class Bridge:
    def __init__(self, port):
        self.tools, self.world, self.calls, self.lock = listing(), None, [], threading.Lock(); me = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def out(self, code, o=None):
                b = b"" if o is None else json.dumps(o).encode(); self.send_response(code)
                if o is not None: self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)

            def do_GET(self): self.out(405)
            do_DELETE = do_GET

            def do_POST(self):
                r = json.loads(self.rfile.read(int(self.headers["content-length"]))); app, m, p = self.path.strip("/"), r.get("method"), r.get("params") or {}
                if "id" not in r: return self.out(202)
                if m == "initialize": x = {"protocolVersion": p["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "AppWorld: " + app.replace("_", " ").title(), "version": "1"}}
                elif m == "tools/list" and app in me.tools: x = {"tools": me.tools[app]}
                elif m == "tools/call" and app in me.tools: x = me.call(app, p.get("name"), p.get("arguments") or {})
                elif m == "ping": x = {}
                else: return self.out(200, {"jsonrpc": "2.0", "id": r["id"], "error": {"code": -32601, "message": "Method not found"}})
                self.out(200, {"jsonrpc": "2.0", "id": r["id"], "result": x})

            def log_message(self, *a): pass
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", port), H); self.server.daemon_threads = True; threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def call(self, app, name, args):
        """The same function of the same task world that every other agent calls; one at a time. Answers and errors as AppWorld's MCP server gives them; the text part stays empty (its option both_but_empty_text)."""
        with self.lock:
            if self.world is None: return {"content": [{"type": "text", "text": "no task is running"}], "isError": True}
            if name not in {t["name"] for t in self.tools[app]}: answer = {"message": f"Tool '{name}' not found.", "is_error": True}
            else:
                try: answer = self.world.apis[app][name.split("__", 1)[1]](raise_on_failure=False, **args)
                except Exception as e: self.calls.append([name, "raised"]); return {"content": [{"type": "text", "text": str(e)}], "isError": True}
            self.calls.append([name, "ok"]); return {"content": [], "structuredContent": json.loads(json.dumps({"response": answer}, default=str))}


class Copy:
    def __init__(self, i):
        self.i, self.dir = i, SLOTS / f"copy-{i}"; self.url = f"http://127.0.0.1:{ports(i)[1]}"; self.p = None
        self.env = {"PATH": "/usr/bin:/bin", "HOME": os.path.expanduser("~"), "DO_NOT_TRACK": "1", "EXECUTOR_DISABLE_ANALYTICS": "1", "EXECUTOR_DISABLE_UPDATE_CHECK": "1", "EXECUTOR_DATA_DIR": str(self.dir / "data"), "EXECUTOR_SCOPE_DIR": str(self.dir / "scope")}

    def start(self):
        for d in ("data", "scope"): (self.dir / d).mkdir(parents=True, exist_ok=True)
        v = subprocess.run([BIN, "--version"], env=self.env, capture_output=True, text=True).stdout
        if VERSION not in v: raise RuntimeError(f"Executor is {v.strip()}, not {VERSION}")
        self.log = open(self.dir / "daemon.log", "a"); self.p = subprocess.Popen([BIN, "daemon", "run", "--foreground", "--port", str(ports(self.i)[1])], env=self.env, cwd=self.dir / "scope", stdout=self.log, stderr=self.log, start_new_session=True); t = clock()
        while clock() - t < 60:
            if self.p.poll() is not None: raise RuntimeError("Executor ended while starting; see its daemon.log")
            try: urllib.request.urlopen(self.url + "/", timeout=2).close(); return self
            except Exception: threading.Event().wait(0.3)
        self.stop(); raise RuntimeError("Executor did not start within a minute")

    def token(self):
        def f(o): return next((x for k, v in o.items() for x in [v if "token" in k.lower() and isinstance(v, str) else f(v) if isinstance(v, dict) else None] if x), None)
        return f(json.loads((self.dir / "data/server-control/server.json").read_text()))

    def cli(self, *a):
        """Its own command line; the pause before adding a source is answered with accept (setting up, not a task)."""
        o = subprocess.run([BIN, "call", *a], env=self.env, cwd=self.dir / "scope", capture_output=True, text=True, timeout=90); o = o.stdout + o.stderr; m = re.search(r"exec_[0-9a-f-]+", o)
        if "Execution paused" in o: o = subprocess.run([BIN, "resume", "--execution-id", m[0], "--base-url", f"http://localhost:{ports(self.i)[1]}", "--action", "accept", "--content", "{}"], env=self.env, cwd=self.dir / "scope", capture_output=True, text=True, timeout=90).stdout
        if '"ok": true' not in o or "tool_sync_failed" in o: raise RuntimeError(o[:600])

    def stop(self):
        if self.p and self.p.poll() is None:
            self.p.send_signal(signal.SIGTERM)
            try: self.p.wait(20)
            except subprocess.TimeoutExpired: self.p.kill(); self.p.wait(5)
        self.p = None


class Client:
    def __init__(self, copy):
        self.u, self.t, self.sid, self.n = copy.url + "/mcp?artifacts=false", copy.token(), None, 0
        self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "client", "version": "1"}}); self.rpc("notifications/initialized", None, True); self.tools = self.rpc("tools/list", {})["result"]["tools"]

    def rpc(self, method, params, note=False):
        self.n += 1; b = {"jsonrpc": "2.0", "method": method, **({} if params is None else {"params": params}), **({} if note else {"id": self.n})}
        h = {"content-type": "application/json", "accept": "application/json, text/event-stream", "authorization": "Bearer " + self.t, **({"mcp-session-id": self.sid, "mcp-protocol-version": "2025-06-18"} if self.sid else {})}
        with urllib.request.urlopen(urllib.request.Request(self.u, json.dumps(b).encode(), h), timeout=900) as r: self.sid = r.headers.get("mcp-session-id") or self.sid; t = r.read().decode()
        if note: return None
        for x in ([t] if t.lstrip().startswith("{") else [l[5:] for l in t.splitlines() if l.startswith("data:")]):
            j = json.loads(x)
            if j.get("id") == self.n: return j
        raise RuntimeError("Executor gave no answer")

    def functions(self): return [{"type": "function", "function": {"name": PRE + t["name"], "description": t["description"], "parameters": {k: v for k, v in t["inputSchema"].items() if k != "$schema"}}} for t in self.tools]

    def call(self, name, args):
        j = self.rpc("tools/call", {"name": name, "arguments": args})
        if "error" in j: return "error: " + str(j["error"].get("message"))
        return "\n".join(c["text"] for c in j["result"].get("content") or [] if c.get("type") == "text")


S = {}


def take():
    """One free copy for this process, held by a lock until the process ends."""
    import atexit, fcntl
    for d in sorted(SLOTS.glob("copy-*")):
        if not (d / "ready").exists(): continue
        f = open(d / "lock", "w")
        try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: f.close(); continue
        i = int(d.name[5:]); S.update(lock=f, bridge=Bridge(ports(i)[0]), copy=Copy(i).start()); atexit.register(S["copy"].stop); signal.signal(signal.SIGTERM, lambda *a: sys.exit(143)); return
    raise RuntimeError("no free copy of Executor")


def tutorial(messages):
    """AppWorld's three worked examples call its tools directly, which Executor does not list. Each step is written as the program that makes the same calls, each answer in the form Executor gives it. Nothing is added or left out."""
    path = lambda n: "tools.{0}.org.main.{0}_{1}".format(*n.split("__", 1)); out, i = [], 0
    while i < len(messages):
        m = messages[i]; i += 1; T = m.get("tool_calls")
        if not T: out.append(m); continue
        L = [f"await {path(t['function']['name'])}({json.dumps(json.loads(t['function']['arguments'] or '{}'), ensure_ascii=False)})" for t in T]; R = []
        for t in T:
            r = messages[i]; i += 1
            if r["role"] != "tool" or r["tool_call_id"] != t["id"]: raise RuntimeError("the worked examples are not as expected")
            R.append({"ok": True, "data": {"content": [], "structuredContent": {"response": json.loads(r["content"])}}})
        code = f"return {L[0]};" if len(L) == 1 else "\n".join([f"const r{k + 1} = {c};" for k, c in enumerate(L)] + ["return [" + ", ".join(f"r{k + 1}" for k in range(len(L))) + "];"])
        out.append({**m, "tool_calls": [{**T[0], "function": {**T[0]["function"], "name": PRE + "execute", "arguments": json.dumps({"code": code}, ensure_ascii=False)}}]})
        out.append({"role": "tool", "tool_call_id": T[0]["id"], "name": PRE + "execute", "content": json.dumps(R[0] if len(R) == 1 else R, indent=2, ensure_ascii=False) + "\n"})
    return out


def install(agent, world, H):
    """At the start of every task: a new connection to Executor, and the task world behind the bridge."""
    if "copy" not in S: take()
    S["bridge"].world, S["client"] = world, Client(S["copy"]); execute = world.execute; agent.messages = tutorial(agent.messages)

    def run(code):
        if not code.startswith(MARK): return execute(code)
        name, args = json.loads(code[len(MARK):]); B = S["bridge"]; B.calls = []; world.requester.reset_request_count(); t = clock(); text = S["client"].call(name, args)
        H["event"]({"type": "executor", "tool": name, "calls": list(B.calls), "chars": len(text), "seconds": round(clock() - t, 2), "paused": "Execution paused" in text or "executionId" in text, "error": text.startswith("Error")}); H["CUR"]["called"].extend(n for n, how in B.calls)
        return execute(f"print({text!r})")      # the step itself: counted, saved and logged like every other agent's step
    world.execute = run


def functions(): return S["client"].functions()


def code_for(name, raw):
    if name[len(PRE):] not in {t["name"] for t in S["client"].tools} or not name.startswith(PRE): return f"print({chr(34)}error: {name!r} is not an offered tool{chr(34)})"      # the words of normal search
    """Arguments read as leniently as for v5 + programs (a stray closing mark after a complete object); unreadable ones reach Executor empty and get its own error."""
    import policy_modules_code as MC
    try: a = MC.arguments(raw)
    except Exception: a = {}
    return MARK + json.dumps([name[len(PRE):], a if isinstance(a, dict) else {}])


def mock():
    """--mock only: the manual, a search, a login, reading, a write, a refused call, a broken program, a long output, a loop, unreadable arguments, the end."""
    X = lambda c: (PRE + "execute", {"code": c}); A = "const S=tools.supervisor.org.main, N=tools.simple_note.org.main; const pw=(await S.supervisor_show_account_passwords({})).data.structuredContent.response; const me=(await S.supervisor_show_profile({})).data.structuredContent.response; const tk=(await N.simple_note_login({username:me.email,password:pw.find(x=>x.account_name=='simple_note').password})).data.structuredContent.response.access_token; "
    return [(PRE + "skills", {"name": "execute"}), X("return await tools.search({query:'create a note'})"), X(A + "return (await N.simple_note_search_notes({access_token:tk,page_limit:3})).data"), X(A + "return await N.simple_note_create_note({access_token:tk,title:'t',content:'c'})"),
            X("return await tools.simple_note.org.main.simple_note_show_note({note_id:1,access_token:'wrong'})"), X("return nothing.here"), X("return 'x'.repeat(50000)"), X(A + "let n=0; for(let i=0;i<30;i++){n+=(await N.simple_note_search_notes({access_token:tk,page_index:i})).data.structuredContent.response.length} return n"),
            (PRE + "execute", "not json"), ("supervisor__complete_task", {"status": "fail"}), X("return await tools.supervisor.org.main.supervisor_complete_task({status:'fail'})")]


def setup(n):
    for i in range(1, n + 1):
        c = Copy(i)
        if (c.dir / "ready").exists(): print("copy", i, "is ready already"); continue
        b = Bridge(ports(i)[0]); c.start()
        try:
            for a in APPS:
                c.cli("executor", "mcp", "addServer", json.dumps({"transport": "remote", "name": a, "slug": a, "endpoint": f"http://127.0.0.1:{ports(i)[0]}/{a}", "auth": {"kind": "none"}}))
                c.cli("executor", "coreTools", "connections", "create", json.dumps({"owner": "org", "name": "main", "integration": a, "template": "none"}))
            k = Client(c); r = k.call("execute", {"code": "const o={}; for (const a of %s){const r=await tools.search({namespace:a,query:'',limit:1}); o[a]=r.total;} return o;" % json.dumps(APPS)}); got = json.loads(r)
            if got != {a: len(b.tools[a]) for a in APPS}: raise RuntimeError(f"tools listed: {got}")
            (c.dir / "ready").write_text(VERSION); print("copy", i, "ready:", sum(got.values()), "tools", flush=True)
        finally: c.stop(); b.server.shutdown()


if __name__ == "__main__":
    if sys.argv[1:2] == ["setup"]: setup(int(sys.argv[2]))
    else: sys.exit(__doc__)
