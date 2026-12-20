#!/usr/bin/env python3
"""Checks ops/RESEARCH-MAP.md (the canonical research map) and pulls one owner's blocks from another branch.

  python3 -I ops/tests/map_cases.py                      check the map; exit 1 on a FAIL
  python3 -I ops/tests/map_cases.py --pull OWNER BRANCH  replace OWNER's blocks by BRANCH's committed copy
  python3 -I ops/tests/map_cases.py --pull OWNER BRANCH --dry   show the difference only

Rules checked (see the map's header): owner blocks balanced and not nested; nothing outside a block after the first
block; <details> balanced inside each block; every node line has N:, S:, O: and an arrow; node names unique; no
conflict markers; every backticked path after an arrow exists (mem: paths are looked up in the worktree of
branch v5-memory-phase; a missing mem: path is a WARN, because the other session commits on its own schedule).
Standard library only; no network; no model request.
"""
import difflib, os, re, subprocess, sys

ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip() or os.getcwd()
MAP = os.path.join(ROOT, "ops", "RESEARCH-MAP.md")
MEM_BRANCH = "v5-memory-phase"
BEGIN = re.compile(r"^<!-- BEGIN owner=(\w+) -->\s*$")
END = re.compile(r"^<!-- END owner=(\w+) -->\s*$")
NODE = re.compile(r"^\s*- \[( |x)\] \*\*(.+?)\*\*")
PATHLIKE = re.compile(r"\.(md|json|py|jsonl|txt|tsv|sh)$|/$")


def blocks(lines):
    """Return [(owner, start, end)] with end exclusive; raise ValueError on structure errors."""
    out, cur = [], None
    for i, l in enumerate(lines):
        b, e = BEGIN.match(l), END.match(l)
        if b:
            if cur:
                raise ValueError(f"line {i+1}: block of {cur[0]} not closed before a new BEGIN")
            cur = (b.group(1), i)
        elif e:
            if not cur or cur[0] != e.group(1):
                raise ValueError(f"line {i+1}: END owner={e.group(1)} without matching BEGIN")
            out.append((cur[0], cur[1], i + 1))
            cur = None
    if cur:
        raise ValueError(f"block of {cur[0]} starting at line {cur[1]+1} is never closed")
    return out


def mem_worktree():
    r = subprocess.run(["git", "-C", ROOT, "worktree", "list", "--porcelain"], capture_output=True, text=True).stdout
    path = None
    for line in r.splitlines():
        if line.startswith("worktree "):
            path = line[9:]
        elif line == f"branch refs/heads/{MEM_BRANCH}":
            return path
    return None


def check():
    fails, warns = [], []
    lines = open(MAP, encoding="utf-8").read().split("\n")
    for i, l in enumerate(lines):
        if re.match(r"^(<<<<<<<|>>>>>>>|=======$)", l):
            fails.append(f"line {i+1}: merge conflict marker")
    try:
        bl = blocks(lines)
    except ValueError as e:
        return [str(e)], warns, 0
    if not bl:
        return ["no owner blocks"], warns, 0
    inside = set()
    for o, s, e in bl:
        inside.update(range(s, e))
        body = "\n".join(lines[s:e])
        if body.count("<details") != body.count("</details>"):
            fails.append(f"block owner={o} at line {s+1}: <details> and </details> are not balanced")
    for i in range(bl[0][1], len(lines)):
        if i not in inside and lines[i].strip():
            fails.append(f"line {i+1}: content outside an owner block")
    names, mem = {}, mem_worktree()
    nodes = 0
    for i, l in enumerate(lines):
        m = NODE.match(l)
        if not m:
            continue
        nodes += 1
        name = m.group(2)
        if name in names:
            fails.append(f"line {i+1}: duplicate node name (also line {names[name]}): {name[:50]}")
        names[name] = i + 1
        for field in (" · N: ", " · S: ", " · O: ", " · → "):
            if field not in l:
                fails.append(f"line {i+1}: node lacks '{field.strip()}': {name[:50]}")
        n = re.search(r" · N: (\w+)", l)
        if n and n.group(1) not in ("core", "opt", "scope", "cond", "defer"):
            fails.append(f"line {i+1}: N: must be core, opt, scope, cond or defer, not {n.group(1)}")
        if " · → " in l:
            for tok in re.findall(r"`([^`]+)`", l.split(" · → ", 1)[1]):
                if tok.startswith("mem:"):
                    p = tok[4:]
                    ok = bool(mem) and os.path.exists(os.path.join(mem, p))
                    if not ok:
                        ok = subprocess.run(["git", "-C", ROOT, "cat-file", "-e", f"{MEM_BRANCH}:{p}"], capture_output=True).returncode == 0
                    if not ok:
                        warns.append(f"line {i+1}: mem: path not found (worktree or branch): {p}")
                elif PATHLIKE.search(tok) and "/" in tok or PATHLIKE.search(tok):
                    if not any(os.path.exists(os.path.join(ROOT, b, tok)) for b in ("", "design/package-v5")):
                        fails.append(f"line {i+1}: pointer does not exist: {tok}")
    # staleness of the other owner's blocks: the committed copy on their branch against ours (a view of what `--pull` would change)
    src = subprocess.run(["git", "-C", ROOT, "show", f"{MEM_BRANCH}:ops/RESEARCH-MAP.md"], capture_output=True, text=True)
    if src.returncode == 0:
        try:
            mine = [b for b in blocks(lines) if b[0] == "memory"]
            theirs_l = src.stdout.split("\n")
            theirs = [b for b in blocks(theirs_l) if b[0] == "memory"]
            a = ["\n".join(lines[s:e]) for _, s, e in mine]
            b = ["\n".join(theirs_l[s:e]) for _, s, e in theirs]
            if a != b:
                warns.append(f"memory block differs from the committed copy on {MEM_BRANCH}: run --pull memory {MEM_BRANCH} --dry, then without --dry")
        except ValueError:
            pass
    return fails, warns, nodes


def pull(owner, branch, dry):
    src = subprocess.run(["git", "-C", ROOT, "show", f"{branch}:ops/RESEARCH-MAP.md"], capture_output=True, text=True)
    if src.returncode:
        print(f"FAIL cannot read ops/RESEARCH-MAP.md on {branch}: {src.stderr.strip()[:200]}")
        return 1
    ours = open(MAP, encoding="utf-8").read().split("\n")
    theirs = src.stdout.split("\n")
    try:
        bo = [b for b in blocks(ours) if b[0] == owner]
        bt = [b for b in blocks(theirs) if b[0] == owner]
    except ValueError as e:
        print("FAIL", e)
        return 1
    if len(bo) != len(bt) or not bo:
        print(f"FAIL owner={owner}: {len(bo)} block(s) here, {len(bt)} on {branch}; add or remove blocks by hand, then pull")
        return 1
    new = list(ours)
    for (_, s, e), (_, ts, te) in reversed(list(zip(bo, bt))):
        new[s:e] = theirs[ts:te]
    diff = list(difflib.unified_diff(ours, new, "here", f"{branch}", lineterm="", n=0))
    if not diff:
        print(f"owner={owner}: already identical to {branch}")
        return 0
    print("\n".join(diff[:80]))
    if dry:
        print(f"(dry run: {len(diff)} diff lines, nothing written)")
        return 0
    open(MAP, "w", encoding="utf-8").write("\n".join(new))
    print(f"owner={owner}: blocks replaced from {branch}; now run the check and commit")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--pull"]:
        if len(a) < 3:
            sys.exit("usage: --pull OWNER BRANCH [--dry]")
        sys.exit(pull(a[1], a[2], "--dry" in a))
    f, w, n = check()
    for x in w:
        print("WARN", x)
    for x in f:
        print("FAIL", x)
    print(f"{'ALL OK' if not f else 'FAILED'}: {n} nodes, {len(f)} fail, {len(w)} warn")
    sys.exit(1 if f else 0)
