"""D6 round 3: DESIGN of a content-free hook logger for the human's own Claude Code sessions (the human decides whether to install it; this file changes no setting).
A command hook (PostToolUse, SessionStart, InstructionsLoaded, PreCompact, SessionEnd; run async) pipes the hook's JSON on stdin to this script. It reads the payload in memory, writes ONE whitelisted line and discards the rest:
 - session id, tool_use_id, project (cwd) and any file path: salted hashes only (salt in a local file, never exported); the project hash lets recurrence be counted per project without any name;
 - tool name: built-in names kept; MCP tools recorded as "mcp:<salted hash of server and tool>" so that RECURRENCE of MCP tools can be measured without revealing which tool it is (the OpenTelemetry route masks them as "mcp_tool" and cannot do this);
 - sizes only: bytes of tool_input and tool_response (never the content), duration_ms;
 - for InstructionsLoaded: memory_type, load_reason, hashed path; for SessionStart: source and prompt_cache_likely_expired, seconds_since_last_response.
Hook payload field names are from the official hooks page as read by a sub-agent on 2026-12-05 [P, not re-read by me]; unknown fields are never written.
Install sketch for the HUMAN (not done by me; ~/.claude/settings.json 'hooks' key, async command hooks): {"hooks":{"PostToolUse":[{"matcher":"*","hooks":[{"type":"command","command":"python3 -I /ABS/PATH/d6r3_hook_logger.py","async":true}]}]}} and the same for the other events.
Env: D6R3_LOG (output JSONL, default ~/.claude-thesis-log/hooks.jsonl), D6R3_SALT (salt file, default next to it). Self-test: python3 -I design/package-v5/tools/d6r3_hook_logger.py --selftest"""
import hashlib
import json
import os
import pathlib
import secrets
import sys
import time

BUILTIN = {"Bash", "Read", "Edit", "Write", "Grep", "Glob", "MultiEdit", "WebFetch", "WebSearch", "NotebookEdit", "Task", "Agent", "TodoWrite", "TaskCreate", "TaskUpdate", "TaskOutput", "ToolSearch", "Skill", "AskUserQuestion", "ExitPlanMode", "EnterPlanMode"}


def h(salt, x):
    return hashlib.sha256((salt + str(x)).encode()).hexdigest()[:16]


def size(x):
    try:
        return len(json.dumps(x, separators=(",", ":")).encode())
    except Exception:
        return None


def line(p, salt, now=None):
    ev = p.get("hook_event_name")
    row = {"ts": int((now or time.time()) * 1000), "event": ev, "session_h": h(salt, p.get("session_id")), "project_h": h(salt, p.get("cwd")) if p.get("cwd") else None}
    if p.get("prompt_id"):
        row["prompt_h"] = h(salt, p["prompt_id"])
    if ev in ("PostToolUse", "PostToolUseFailure", "PreToolUse"):
        n = p.get("tool_name") or ""
        mcp = p.get("mcp_server")
        row["tool"] = n if (n in BUILTIN and not mcp) else "mcp:" + h(salt, f"{(mcp or {}).get('name') if isinstance(mcp, dict) else mcp}|{n}") if (mcp or n.startswith("mcp__")) else "other:" + h(salt, n)
        row["tool_use_h"] = h(salt, p.get("tool_use_id"))
        row["in_bytes"] = size(p.get("tool_input"))
        row["out_bytes"] = size(p.get("tool_response"))
        row["duration_ms"] = p.get("duration_ms")
        row["failed"] = ev == "PostToolUseFailure"
    elif ev == "SessionStart":
        for k in ("source", "prompt_cache_likely_expired", "seconds_since_last_response", "context_tokens", "model"):
            if k in p:
                row[k] = p[k]
    elif ev == "InstructionsLoaded":
        row.update({"memory_type": p.get("memory_type"), "load_reason": p.get("load_reason"), "path_h": h(salt, p.get("file_path"))})
    elif ev == "PreCompact":
        row["trigger"] = p.get("trigger")
    elif ev == "SessionEnd":
        row["reason"] = p.get("reason")
    return row


def selftest():
    p = {"hook_event_name": "PostToolUse", "session_id": "S1", "cwd": "/home/x/secret-project", "tool_name": "mcp__srv__do", "mcp_server": {"name": "srv"}, "tool_use_id": "t1",
         "tool_input": {"command": "SECRET"}, "tool_response": {"stdout": "SECRET OUTPUT"}, "duration_ms": 12}
    r = line(p, "salt", 1.0)
    s = json.dumps(r)
    for banned in ("SECRET", "secret-project", "srv", "mcp__", "S1", "/home"):
        assert banned not in s, banned
    assert r["tool"].startswith("mcp:") and r["out_bytes"] > 0 and r["in_bytes"] > 0
    r2 = line({"hook_event_name": "PostToolUse", "session_id": "S1", "tool_name": "Read", "tool_input": {"file_path": "/a/b"}, "tool_response": "x" * 10}, "salt", 1.0)
    assert r2["tool"] == "Read" and "/a/b" not in json.dumps(r2)
    print("selftest ok:", s)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        sys.exit(0)
    out = pathlib.Path(os.environ.get("D6R3_LOG", str(pathlib.Path.home() / ".claude-thesis-log" / "hooks.jsonl")))
    out.parent.mkdir(parents=True, exist_ok=True)
    sf = pathlib.Path(os.environ.get("D6R3_SALT", str(out.parent / "salt.txt")))
    if not sf.exists():
        sf.write_text(secrets.token_hex(16))
        os.chmod(sf, 0o600)
    try:
        payload = json.load(sys.stdin)
        with open(out, "a") as f:
            f.write(json.dumps(line(payload, sf.read_text().strip()), separators=(",", ":")) + "\n")
    except Exception:
        pass
    sys.exit(0)
