"""D6 round 3: DESIGN of a content-free local receiver for Claude Code OpenTelemetry events (the human decides whether to run it; nothing here changes any setting or hook).
It listens on 127.0.0.1 only, accepts OTLP/HTTP JSON log records (POST /v1/logs), keeps ONLY a whitelist of event names and attributes, replaces identifiers with salted hashes (salt kept in a local file that is never exported), drops every other attribute (user id, account, organisation, email, terminal, resource attributes, prompt or response text, tool parameters), and appends one JSON line per event to a local file.
Run (human): python3 -I design/package-v5/tools/d6r3_telemetry_receiver.py --out PATH/telemetry.jsonl --salt-file PATH/salt.txt [--port 4318]
Self-test (no network): python3 -I design/package-v5/tools/d6r3_telemetry_receiver.py --selftest
Whitelist source: official Claude Code monitoring page (read by a sub-agent on 2026-12-05, [P], not re-read by me); attributes can change between versions, so unknown attributes are DROPPED, never kept. Content flags (OTEL_LOG_USER_PROMPTS, OTEL_LOG_TOOL_DETAILS, OTEL_LOG_TOOL_CONTENT, OTEL_LOG_RAW_API_BODIES) must stay unset."""
import argparse
import hashlib
import json
import os
import pathlib
import secrets
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

# event name -> attributes kept as they are (numbers, enums, booleans); anything not listed is dropped
KEEP = {
    "claude_code.api_request": ["model", "duration_ms", "cost_usd", "input_tokens", "output_tokens", "cache_read_tokens", "cache_creation_tokens", "cache_creation_5m_tokens", "cache_creation_1h_tokens", "speed", "query_source", "effort"],
    "claude_code.tool_result": ["tool_name", "success", "duration_ms", "error_type", "decision_type", "decision_source", "tool_input_size_bytes", "tool_result_size_bytes"],
    "claude_code.tool_decision": ["tool_name", "decision", "source", "tool_source"],
    "claude_code.compaction": ["trigger", "success", "duration_ms", "pre_tokens", "post_tokens"],
    "claude_code.mcp_server_connection": ["status", "transport_type", "server_scope", "duration_ms"],
    "claude_code.subagent_completed": ["is_built_in", "is_async", "total_tokens", "total_tool_uses", "duration_ms", "model"],
    "claude_code.skill_activated": ["invocation_trigger", "skill.kind"],
    "claude_code.user_prompt": ["prompt_length", "command_source"],
    "claude_code.assistant_response": ["response_length", "model", "query_source"],
}
# identifiers: kept only as salted hashes (they let us join events of one session or prompt, nothing else)
HASH = ["session.id", "prompt.id", "request_id", "tool_use_id"]
# tool names: built-in names are kept; the harness already masks MCP names as "mcp_tool" unless OTEL_LOG_TOOL_DETAILS=1 (which must stay unset). A name not in this set is replaced by "other".
BUILTIN = {"Bash", "Read", "Edit", "Write", "Grep", "Glob", "MultiEdit", "WebFetch", "WebSearch", "NotebookEdit", "Task", "Agent", "TodoWrite", "TaskCreate", "TaskUpdate", "TaskOutput", "ToolSearch", "mcp_tool", "Skill", "AskUserQuestion", "ExitPlanMode", "EnterPlanMode"}


def val(v):
    for k in ("stringValue", "intValue", "doubleValue", "boolValue"):
        if k in v:
            x = v[k]
            return int(x) if k == "intValue" else x
    return None


def scrub(payload, salt):
    out = []
    for rl in payload.get("resourceLogs", []):
        for sl in rl.get("scopeLogs", []):
            for rec in sl.get("logRecords", []):
                attrs = {a["key"]: val(a["value"]) for a in rec.get("attributes", []) if "key" in a}
                name = attrs.get("event.name") or val(rec.get("body", {})) if isinstance(rec.get("body"), dict) else attrs.get("event.name")
                if name not in KEEP:
                    continue
                row = {"ts": int(rec.get("timeUnixNano", 0)) // 1_000_000, "event": name}
                for k in KEEP[name]:
                    if k in attrs:
                        v = attrs[k]
                        row[k] = ("other" if (k == "tool_name" and v not in BUILTIN) else v)
                for k in HASH:
                    if k in attrs and attrs[k]:
                        row[k.replace(".", "_") + "_h"] = hashlib.sha256((salt + str(attrs[k])).encode()).hexdigest()[:16]
                out.append(row)
    return out


class H(BaseHTTPRequestHandler):
    out = None
    salt = None

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(n)
        try:
            rows = scrub(json.loads(body), self.salt) if self.path.endswith("/v1/logs") else []
        except Exception:
            rows = []
        fd = os.open(self.out, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)  # owner-only (2026-12-06 tightening)
        os.fchmod(fd, 0o600)  # also for a file that already existed (round 4 change)
        with os.fdopen(fd, "a") as f:
            for r in rows:
                f.write(json.dumps(r, separators=(",", ":")) + "\n")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b"{}")

    def log_message(self, *a):
        pass


def selftest():
    sample = {"resourceLogs": [{"resource": {"attributes": [{"key": "user.email", "value": {"stringValue": "x@example.org"}}]}, "scopeLogs": [{"logRecords": [
        {"timeUnixNano": "1790000000000000000", "attributes": [{"key": "event.name", "value": {"stringValue": "claude_code.api_request"}}, {"key": "model", "value": {"stringValue": "m"}},
         {"key": "input_tokens", "value": {"intValue": "12"}}, {"key": "cache_read_tokens", "value": {"intValue": "3000"}}, {"key": "user.email", "value": {"stringValue": "x@example.org"}},
         {"key": "session.id", "value": {"stringValue": "abc"}}, {"key": "mcp_tool.name", "value": {"stringValue": "secret-server"}}]},
        {"timeUnixNano": "1790000001000000000", "attributes": [{"key": "event.name", "value": {"stringValue": "claude_code.tool_result"}}, {"key": "tool_name", "value": {"stringValue": "my_private_tool"}},
         {"key": "tool_parameters", "value": {"stringValue": "{\"file\": \"/home/x/y\"}"}}, {"key": "duration_ms", "value": {"intValue": "40"}}]},
        {"timeUnixNano": "1790000002000000000", "attributes": [{"key": "event.name", "value": {"stringValue": "claude_code.user_prompt"}}, {"key": "prompt", "value": {"stringValue": "SECRET TEXT"}}, {"key": "prompt_length", "value": {"intValue": "11"}}]}]}]}]}
    rows = scrub(sample, "salt")
    s = json.dumps(rows)
    assert len(rows) == 3
    for banned in ("x@example.org", "secret-server", "my_private_tool", "/home/x", "SECRET TEXT", "abc"):
        assert banned not in s, banned
    assert rows[0]["input_tokens"] == 12 and rows[0]["cache_read_tokens"] == 3000 and "session_id_h" in rows[0]
    assert rows[1]["tool_name"] == "other" and rows[2]["prompt_length"] == 11 and "prompt" not in rows[2]
    print("selftest ok:", s[:300])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--salt-file")
    ap.add_argument("--port", type=int, default=4318)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        sys.exit(0)
    sf = pathlib.Path(a.salt_file)
    if not pathlib.Path(a.out).parent.exists():  # tighten only a directory this script creates (round 4 change)
        pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(pathlib.Path(a.out).parent, 0o700)
    if not sf.exists():
        fd = os.open(sf, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(secrets.token_hex(16))
    H.out, H.salt = a.out, sf.read_text().strip()
    HTTPServer(("127.0.0.1", a.port), H).serve_forever()
