"""Check a hook-logger log for content leaks and permissions (lead, 2026-12-06; stdlib only; reads the log, never changes it; for the human's installation check, INT-T-118 item 7).
Usage: python3 -I design/package-v5/tools/d6r3_log_check.py [PATH]      (default PATH = ~/.claude-thesis-log/hooks.jsonl)
       python3 -I design/package-v5/tools/d6r3_log_check.py --selftest
It prints PASS or FAIL lines and exits 1 if any FAIL:
  - the log file is mode 0600 and its directory 0700 (owner only);
  - every line is JSON with ONLY the keys the logger writes (anything else is a FAIL);
  - every *_h value is a 16-hex-digit hash; 'tool' is a built-in name, 'mcp:<16 hex>' or 'other:<16 hex>';
  - no string value looks like a path, a command or text (contains '/', a space, a quote, or is longer than 40 characters), except the short enum values of the allowed fields;
  - sizes and times are integers or booleans.
It cannot prove that no content exists in an event the logger never saw; it checks the file against the logger's own whitelist."""
import json
import os
import pathlib
import re
import sys

KEYS = {"ts", "event", "session_h", "project_h", "prompt_h", "tool", "tool_use_h", "in_bytes", "out_bytes", "duration_ms", "failed", "source", "prompt_cache_likely_expired",
        "seconds_since_last_response", "context_tokens", "model", "memory_type", "load_reason", "path_h", "trigger", "reason"}
HASHKEYS = {"session_h", "project_h", "prompt_h", "tool_use_h", "path_h"}
ENUM = {"event", "source", "memory_type", "load_reason", "trigger", "reason", "model"}
BUILTIN = {"Bash", "Read", "Edit", "Write", "Grep", "Glob", "MultiEdit", "WebFetch", "WebSearch", "NotebookEdit", "Task", "Agent", "TodoWrite", "TaskCreate", "TaskUpdate", "TaskOutput", "ToolSearch", "Skill"}
HEX16 = re.compile(r"^[0-9a-f]{16}$")


def check_line(row):
    bad = []
    if not isinstance(row, dict):
        return ["not a JSON object"]
    for k, v in row.items():
        if k not in KEYS:
            bad.append(f"unknown key {k!r}")
        elif k in HASHKEYS:
            if v is not None and not (isinstance(v, str) and HEX16.match(v)):
                bad.append(f"{k} is not a 16-hex hash")
        elif k == "tool":
            if not (isinstance(v, str) and (v in BUILTIN or re.match(r"^(mcp|other):[0-9a-f]{16}$", v))):
                bad.append("tool is neither a built-in name nor a hashed one")
        elif isinstance(v, str):
            if k not in ENUM and k != "tool":
                bad.append(f"{k} is a string where a number or boolean is expected")
            elif len(v) > 40 or any(c in v for c in "/\\ \"'\n"):
                bad.append(f"{k} value looks like a path or text")
        elif v is not None and not isinstance(v, (int, float, bool)):
            bad.append(f"{k} has a non-scalar value")
    return bad


def check_file(path):
    fails = []
    p = pathlib.Path(path).expanduser()
    if not p.exists():
        return [f"FAIL {p}: no such file (the logger writes nothing until a session inside an allowed root runs)"], 0
    fm = p.stat().st_mode & 0o777
    dm = p.parent.stat().st_mode & 0o777
    fails.append(("PASS" if fm == 0o600 else "FAIL") + f" file mode {oct(fm)} (want 0o600)")
    fails.append(("PASS" if dm == 0o700 else "FAIL") + f" directory mode {oct(dm)} (want 0o700)")
    n = 0
    for i, ln in enumerate(p.read_text().splitlines(), 1):
        n += 1
        try:
            bad = check_line(json.loads(ln))
        except Exception:
            bad = ["not valid JSON"]
        for b in bad:
            fails.append(f"FAIL line {i}: {b}")
    fails.append(("PASS" if n else "INFO") + f" {n} line(s) read")
    return fails, n


def selftest():
    good = {"ts": 1, "event": "PostToolUse", "session_h": "0123456789abcdef", "project_h": "0123456789abcdef", "tool": "Read", "tool_use_h": "0123456789abcdef", "in_bytes": 5, "out_bytes": 7, "duration_ms": 3, "failed": False}
    assert check_line(good) == []
    assert check_line({**good, "tool": "mcp:0123456789abcdef"}) == []
    assert check_line({**good, "cwd": "/home/x"}), "unknown key must fail"
    assert check_line({**good, "session_h": "S1"}), "a raw id must fail"
    assert check_line({**good, "tool": "mcp__server__do"}), "a raw MCP name must fail"
    assert check_line({**good, "reason": "/home/omar/secret"}), "a path in an enum field must fail"
    assert check_line({**good, "in_bytes": "SECRET"}), "text where a number is expected must fail"
    assert check_line({**good, "tool_input": {"command": "x"}}), "unknown nested key must fail"
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        sys.exit(0)
    path = next((a for a in sys.argv[1:] if not a.startswith("--")), str(pathlib.Path.home() / ".claude-thesis-log" / "hooks.jsonl"))
    lines, n = check_file(path)
    for ln in lines:
        print(ln)
    sys.exit(1 if any(x.startswith("FAIL") for x in lines) else 0)
