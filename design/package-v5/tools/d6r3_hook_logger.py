"""D6 round 3: DESIGN of a content-free hook logger for the human's own Claude Code sessions (the human decides whether to install it; this file changes no setting).
A command hook (PostToolUse, SessionStart, InstructionsLoaded, PreCompact, SessionEnd; run async) pipes the hook's JSON on stdin to this script. It reads the payload in memory, writes ONE whitelisted line and discards the rest:
 - session id, tool_use_id, project (cwd) and any file path: salted hashes only (salt in a local file, never exported); the project hash lets recurrence be counted per project without any name;
 - tool name: built-in names kept; MCP tools recorded as "mcp:<salted hash of server and tool>" so that RECURRENCE of MCP tools can be measured without revealing which tool it is (the OpenTelemetry route masks them as "mcp_tool" and cannot do this);
 - sizes only: bytes of tool_input and tool_response (never the content), duration_ms;
 - for InstructionsLoaded: memory_type, load_reason, hashed path; for SessionStart: source and prompt_cache_likely_expired, seconds_since_last_response.
Hook payload field names are from the official hooks page as read by a sub-agent on 2026-12-05 [P, not re-read by me]; unknown fields are never written.
Install sketch for the HUMAN (not done by me; ~/.claude/settings.json 'hooks' key, async command hooks): {"hooks":{"PostToolUse":[{"matcher":"*","hooks":[{"type":"command","command":"python3 -I /ABS/PATH/d6r3_hook_logger.py","async":true}]}]}} and the same for the other events.
Env: D6R3_LOG (output JSONL, default ~/.claude-thesis-log/hooks.jsonl), D6R3_SALT (salt file, default next to it), D6R3_ROOTS (REQUIRED for any logging: os.pathsep-separated directory roots; an event whose working directory is not inside one of them is dropped BEFORE any hashing and nothing is written; unset or empty means log nothing).
Privacy tightenings of 2026-12-06 (INT-T-117): the allowlist above; the log directory is created 0700 and the log and salt files 0600 (created with those modes, not changed afterwards). Self-test: python3 -I design/package-v5/tools/d6r3_hook_logger.py --selftest"""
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


def in_roots(cwd, roots):
    """True only if cwd is inside one of the allowed roots (paths resolved, so symlinks and parent references cannot escape). No roots: nothing is allowed."""
    if not cwd or not roots:
        return False
    try:
        c = pathlib.Path(cwd).resolve()
        return any(c == r or r in c.parents for r in (pathlib.Path(x).resolve() for x in roots if x))
    except Exception:
        return False


def roots_from_env(env=None):
    v = (env if env is not None else os.environ).get("D6R3_ROOTS", "")
    return [x for x in v.split(os.pathsep) if x.strip()]


def write_row(out, sf, payload, roots):
    """Drop the event unless its working directory is inside an allowed root (before any hashing); otherwise write one whitelisted line with owner-only permissions."""
    if not in_roots(payload.get("cwd"), roots):
        return False
    if not out.parent.exists():  # tighten only a directory this script creates; never chmod a directory the human already had (round 4 change)
        out.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(out.parent, 0o700)  # mkdir mode is masked by the umask
    if not sf.exists():
        fd = os.open(sf, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(secrets.token_hex(16))
    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    os.fchmod(fd, 0o600)  # also tightens a log file that already existed with wider modes (round 4 change)
    with os.fdopen(fd, "a") as f:
        f.write(json.dumps(line(payload, sf.read_text().strip()), separators=(",", ":")) + "\n")
    return True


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
    # privacy tightenings: allowlist and permissions
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        root = pathlib.Path(td) / "thesis"
        (root / "sub").mkdir(parents=True)
        other = pathlib.Path(td) / "other"
        other.mkdir()
        assert in_roots(str(root / "sub"), [str(root)]) and in_roots(str(root), [str(root)])
        assert not in_roots(str(other), [str(root)])
        assert not in_roots(str(root / os.pardir / "other"), [str(root)]), "a parent-directory path must not escape the root"
        assert not in_roots(str(root), []) and not in_roots(None, [str(root)]), "an empty allowlist must allow nothing"
        (root / "link").symlink_to(other)
        assert not in_roots(str(root / "link"), [str(root)]), "a symlink out of the root must not count"
        out = pathlib.Path(td) / "logdir" / "hooks.jsonl"
        salt = out.parent / "salt.txt"
        assert write_row(out, salt, {"hook_event_name": "SessionEnd", "session_id": "S1", "cwd": str(root)}, [str(root)])
        assert (out.stat().st_mode & 0o777) == 0o600 and (out.parent.stat().st_mode & 0o777) == 0o700 and (salt.stat().st_mode & 0o777) == 0o600, "log 0600 in a 0700 directory, salt 0600"
        n = len(out.read_text().splitlines())
        assert not write_row(out, salt, {"hook_event_name": "SessionEnd", "session_id": "S2", "cwd": str(other)}, [str(root)])
        assert len(out.read_text().splitlines()) == n, "an event outside the roots must write nothing"
        assert "S1" not in out.read_text() and str(root) not in out.read_text()
        # round 4: a pre-existing directory keeps its mode; a pre-existing wide log file is tightened
        pre = pathlib.Path(td) / "existing"
        pre.mkdir()
        os.chmod(pre, 0o755)
        out2 = pre / "hooks.jsonl"
        out2.write_text("")
        os.chmod(out2, 0o644)
        assert write_row(out2, pre / "salt.txt", {"hook_event_name": "SessionEnd", "session_id": "S3", "cwd": str(root)}, [str(root)])
        assert (pre.stat().st_mode & 0o777) == 0o755, "an existing directory must not be chmod-ed"
        assert (out2.stat().st_mode & 0o777) == 0o600, "an existing log file must be tightened to 0600"
    print("selftest ok:", s)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        sys.exit(0)
    out = pathlib.Path(os.environ.get("D6R3_LOG", str(pathlib.Path.home() / ".claude-thesis-log" / "hooks.jsonl")))
    sf = pathlib.Path(os.environ.get("D6R3_SALT", str(out.parent / "salt.txt")))
    try:
        write_row(out, sf, json.load(sys.stdin), roots_from_env())
    except Exception:
        pass
    sys.exit(0)
