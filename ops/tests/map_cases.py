#!/usr/bin/env python3
"""Checks ops/RESEARCH-MAP.md (the canonical research map) and pulls one owner's blocks from another branch.

  python3 -I ops/tests/map_cases.py                      check the map; exit 1 on a FAIL
  python3 -I ops/tests/map_cases.py --pull OWNER BRANCH  replace OWNER's blocks by BRANCH's committed copy
  python3 -I ops/tests/map_cases.py --pull OWNER BRANCH --dry   show the difference only
  python3 -I ops/tests/map_cases.py --view [F1..F4|C1..C5]       what each objective or candidate contribution rests on (read from the node lines; nothing is copied)

Rules checked (see the map's header): owner blocks balanced and not nested; nothing outside a block after the first
block; <details> balanced inside each block; every node line has N:, S:, O: and an arrow; node names unique; no
conflict markers; every node declares the objectives it serves (Obj:), the candidate contributions it supports (+), challenges (-) or
informs (~) (Clm:), and why it exists (Why:), where "none" must be written, never left out (nodes of the memory block default to F4 and C5~ with a
warning until their owner tags them); each of F1-F4 and C1-C5 has exactly one dashboard row (a clickable line, <details><summary><b>F3 ..., and the fold under it) with an "[as of DATE]" or
"[as of DATE HH:MM]" and [[node name]] citations that resolve to one node; a node that supports or challenges a claim is cited in that claim's row; a WARN says when a node changed after the row it feeds
(git blame; a row is reviewed by editing it or by moving its [as of DATE HH:MM] stamp to the time of the review, never into the future); every backticked path after an arrow exists (mem: paths are looked up in the worktree of
branch v5-memory-phase; a missing mem: path is a WARN, because the other session commits on its own schedule).
Standard library only; no network; no model request.
"""
import datetime, difflib, os, re, subprocess, sys, time

ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip() or os.getcwd()
MAP = os.path.join(ROOT, "ops", "RESEARCH-MAP.md")
MEM_BRANCH = "v5-memory-phase"
OBJ_OK = {"F1", "F2", "F3", "F4", "ops", "wr", "—"}  # ops = operational or administrative, not research; wr = writing and communication
CLM = re.compile(r"^C[1-5][+\-−~]$")
ROW = re.compile(r"^<details><summary><b>(F[1-4]|C[1-5])\b")  # a row: one clickable line (the verdict) and the fold under it
CITE = re.compile(r"\[\[(.+?)\]\]")
MEM_DEFAULT = ("F4", "C5~", "owner has not tagged this node; default of block M")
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


def field(line, label):
    """Value of ' · LABEL: value' up to the next ' · ' (None if absent)."""
    m = re.search(r" · " + label + r": (.*?)(?= · |$)", line)
    return m.group(1).strip() if m else None


def tags(line, owner):
    """(objs, clms, why, defaulted) of a node line."""
    o, c, w = field(line, "Obj"), field(line, "Clm"), field(line, "Why")
    if o is None and c is None and w is None and owner == "memory":
        return [MEM_DEFAULT[0]], [MEM_DEFAULT[1]], MEM_DEFAULT[2], True
    return ([x.strip() for x in o.split(",")] if o else None, [x.strip() for x in c.split(",")] if c else None, w, False)


def blame_times(lines_n):
    """{1-based line: committer time} from git blame of the working tree (uncommitted lines get the time of the call)."""
    r = subprocess.run(["git", "-C", ROOT, "blame", "--line-porcelain", "--", "ops/RESEARCH-MAP.md"], capture_output=True, text=True)
    out, cur = {}, None
    for l in r.stdout.split("\n"):
        m = re.match(r"^[0-9a-f]{40} \d+ (\d+)", l)
        if m:
            cur = int(m.group(1))
        elif l.startswith("committer-time ") and cur:
            out[cur] = int(l.split()[1])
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
    owner_of = {}
    for o, st, en in bl:
        for k in range(st, en):
            owner_of[k] = o
    info, defaulted = [], 0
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
        objs, clms, why, dflt = tags(l, owner_of.get(i))
        if dflt:
            defaulted += 1
        else:
            if not objs or not clms or not why:
                fails.append(f"line {i+1}: node lacks Obj:, Clm: or Why: (write — if it serves nothing, and say why): {name[:50]}")
                objs, clms = objs or [], clms or []
            for x in objs:
                if x not in OBJ_OK:
                    fails.append(f"line {i+1}: Obj: must be F1 to F4, ops, wr or —, not {x}")
            for x in clms:
                if x != "—" and not CLM.match(x):
                    fails.append(f"line {i+1}: Clm: must be C1 to C5 followed by + (supports), − (challenges) or ~ (informs), or —, not {x}")
        info.append((i, name, objs or [], [c.replace("-", "−") for c in (clms or [])], why or "", l))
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
    if defaulted:
        warns.append(f"{defaulted} node(s) of the memory block carry no Obj/Clm/Why: treated as F4 and C5~ until their owner tags them")
    # dashboard rows: one per objective and per candidate contribution, dated, citing nodes that exist, and covering the nodes that support or challenge
    rows, rowend = {}, {}
    for i, l in enumerate(lines):
        m = ROW.match(l)
        if m:
            if m.group(1) in rows:
                fails.append(f"line {i+1}: second dashboard row for {m.group(1)}")
            rows[m.group(1)] = i
            e = next((j for j in range(i + 1, min(i + 60, len(lines))) if lines[j].strip() == "</details>"), None)
            if e is None:
                fails.append(f"line {i+1}: row {m.group(1)} is not closed by </details> within 60 lines")
                e = i
            rowend[m.group(1)] = e
    for key in ["F1", "F2", "F3", "F4", "C1", "C2", "C3", "C4", "C5"]:
        if key not in rows:
            fails.append(f"no dashboard row for {key} (a line <details><summary><b>{key} ... and its fold)")
    byname = {n: i for i, n, *_ in info}
    cited = {}
    for key, i in rows.items():
        l = "\n".join(lines[i:rowend[key] + 1])
        if not re.search(r"\[as of \d{4}-\d{2}-\d{2}( \d{2}:\d{2})?\]", l):
            fails.append(f"line {i+1}: row {key} has no [as of YYYY-MM-DD] or [as of YYYY-MM-DD HH:MM]")
        cs = CITE.findall(l)
        if not cs:
            fails.append(f"line {i+1}: row {key} cites no node ([[part of a node name]])")
        cited[key] = set()
        for c in cs:
            hit = [n for n in byname if c.lower() in n.lower()]
            if len(hit) != 1:
                fails.append(f"line {i+1}: row {key}: [[{c}]] matches {len(hit)} nodes, it must match exactly one")
            else:
                cited[key].add(hit[0])
    for i, l in enumerate(lines):  # every other [[citation]] in the dashboard text (story, needs, objective details) must resolve too
        if not any(rows[k] <= i <= rowend[k] for k in rows) and not NODE.match(l):
            for c in CITE.findall(l):
                hit = [n for n in byname if c.lower() in n.lower()]
                if len(hit) != 1:
                    fails.append(f"line {i+1}: [[{c}]] matches {len(hit)} nodes, it must match exactly one")
    for i, n, objs, clms, why, l in info:
        for c in clms:
            k = c[:2]
            if c[2:] in ("+", "−") and k in cited and n not in cited[k]:
                warns.append(f"row {k} does not cite [[{n[:40]}]], which {'supports' if c[2:] == '+' else 'challenges'} it (line {i+1})")
    # staleness: a node changed after the row it feeds (rows are reviewed by editing them; the date in the row says when)
    bt = blame_times(len(lines))
    for key, ri in rows.items():
        feeders = [(bt.get(j + 1, 0), n) for j, n, objs, clms, why, l in info if key in objs or any(c[:2] == key for c in clms)]
        rt = max(bt.get(j + 1, 0) for j in range(ri, rowend[key] + 1))
        for d, hm in re.findall(r"\[as of (\d{4}-\d{2}-\d{2})(?: (\d{2}:\d{2}))?\]", "\n".join(lines[ri:rowend[key] + 1])):
            try:  # a stamp with a time is the reviewer's sign-off: "I checked this row against its investigations at this time"
                t = datetime.datetime.strptime(d + " " + (hm or "00:00"), "%Y-%m-%d %H:%M").timestamp()
            except ValueError:
                fails.append(f"line {ri+1}: row {key} has an invalid [as of {d} {hm or ''}]")
                continue
            if t > time.time() + 120:
                fails.append(f"line {ri+1}: row {key} is stamped in the future ([as of {d} {hm or ''}])")
            elif hm:
                rt = max(rt, t)
        newer = sorted([(t, n) for t, n in feeders if t > rt], reverse=True)
        if newer:
            warns.append(f"row {key} was last edited before {len(newer)} of its investigations: review it, e.g. after [[{newer[0][1][:45]}]]")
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
    # what a reader sees without opening anything: the words of the first lead block outside folds and before the register (reported, not limited)
    vis = fold = 0
    depth = 0
    for l in lines:
        if NODE.match(l):
            break
        for _ in re.findall(r"<details>", l):
            depth += 1
        w = len(re.sub(r"<[^>]+>|\[\[.*?\]\]|<!--.*?-->", "", l).split())
        if depth and "</summary>" not in l and "<summary>" not in l:
            fold += w
        else:
            vis += w
        for _ in re.findall(r"</details>", l):
            depth -= 1
    check.visible = (vis, fold)
    check.info, check.rows, check.lines = info, rows, lines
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


def view(key):
    f, w, n = check()
    info, rows, lines = check.info, check.rows, check.lines
    keys = [key] if key else ["F1", "F2", "F3", "F4", "C1", "C2", "C3", "C4", "C5"]
    for k in keys:
        feeds = [(i, nm, o, c, why, l) for i, nm, o, c, why, l in info if (k in o if k[0] == "F" else any(x[:2] == k for x in c))]
        done = sum(1 for x in feeds if f"- [x]" in x[5][:8])
        by = {}
        for x in feeds:
            nn = field(x[5], "N") or "?"
            by[nn] = by.get(nn, 0) + 1
        print(f"\n== {k}: {len(feeds)} investigations; operationally closed {done}, not closed {len(feeds) - done}; by need " + ", ".join(f"{a} {b}" for a, b in sorted(by.items())))
        print("   row (line %d): %s" % (rows[k] + 1, re.sub(r"<[^>]+>", "", lines[rows[k]])[:200].strip()))
        if key:
            for i, nm, o, c, why, l in feeds:
                rel = "".join(x[2:] for x in c if x[:2] == k) if k[0] == "C" else ""
                st = "x" if l.lstrip().startswith("- [x]") else " "
                print(f"   [{st}] {rel:1} {field(l, 'N') or '?':5} {nm[:60]}\n         why: {why[:150]}\n         S: {(field(l, 'S') or '')[:150]}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--view"]:
        sys.exit(view(a[1] if len(a) > 1 else None))
    if a[:1] == ["--pull"]:
        if len(a) < 3:
            sys.exit("usage: --pull OWNER BRANCH [--dry]")
        sys.exit(pull(a[1], a[2], "--dry" in a))
    f, w, n = check()
    import pathlib      # search gate, RESEARCH-PRINCIPLES rule 11: a test protocol from 2026-12-25 on names the prior art
    for p in sorted((pathlib.Path(__file__).resolve().parents[2] / "design/package-v5/inputs/rq").rglob("PROTOCOL*.md")):
        d = re.search(r"(\d{4}-\d\d-\d\d)", p.name)
        if d and d[1] >= "2026-12-25" and "\n## Prior art" not in p.read_text(errors="replace"):
            f.append(f"search gate: {p.name} in {p.parent.name} has no '## Prior art' section")
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import number_cases      # numbers and quotations, RESEARCH-PRINCIPLES rule 13
    nf, nn, nq = number_cases.check(); f += nf; print(f"INFO {nn} headline numbers computed again, {nq} quotations checked")
    for x in w:
        print("WARN", x)
    for x in f:
        print("FAIL", x)
    print(f"INFO first screen: {check.visible[0]} words visible, {check.visible[1]} folded under it (what a reader sees without opening anything; reported, not limited)")
    print(f"{'ALL OK' if not f else 'FAILED'}: {n} nodes, {len(f)} fail, {len(w)} warn")
    sys.exit(1 if f else 0)
