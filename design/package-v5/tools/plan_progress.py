"""Progress and path check for design/package-v5/inputs/main/CANONICAL-PLAN.md.
Item line format: `- [ ] ID | text | w=N | scope=core|cond | who=L|A|H | done-when: ...`   ([x] = done).
Weights are effort points fixed when the item is written; items are never removed or re-weighted to raise the percentage (changes go in the change log of the plan).
Run: python3 -I design/package-v5/tools/plan_progress.py [--write] [--check]
 --write  rewrites the block between <!--PROGRESS--> and <!--/PROGRESS--> in the plan
 --check  lists backticked file paths of the plan that do not exist (paths followed by "(to create)" are skipped)"""
import collections
import os
import re
import sys

PLAN = "design/package-v5/inputs/main/CANONICAL-PLAN.md"
text = open(PLAN).read()
items = []
for line in text.splitlines():
    m = re.match(r"- \[([ x])\] (\S+) \| (.*?) \| w=(\d+) \| scope=(core|cond) \| who=(\w)", line)
    if m:
        items.append(dict(done=m.group(1) == "x", id=m.group(2), text=m.group(3), w=int(m.group(4)), scope=m.group(5), who=m.group(6)))
ids = [i["id"] for i in items]
dups = [k for k, v in collections.Counter(ids).items() if v > 1]
assert not dups, f"duplicate ids: {dups}"


def pct(sel):
    tot, got = sum(i["w"] for i in sel), sum(i["w"] for i in sel if i["done"])
    return got, tot, (100.0 * got / tot if tot else 0.0), sum(i["done"] for i in sel), len(sel)


core = [i for i in items if i["scope"] == "core"]
allx = items
g, t, p, d, n = pct(core)
g2, t2, p2, d2, n2 = pct(allx)
lines = [f"**Progress (core scope): {p:.1f}%** ({g} of {t} effort points; {d} of {n} items). **With the conditional items: {p2:.1f}%** ({g2} of {t2} points; {d2} of {n2} items).", ""]
lines.append("| Phase (all items, core and conditional) | Done / items | Points done / total |")
lines.append("|---|---|---|")
by = collections.defaultdict(list)
for i in items:
    by[i["id"].split(".")[0]].append(i)
for ph in sorted(by):
    a, b, pp, dd, nn = pct(by[ph])
    lines.append(f"| {ph} | {dd} / {nn} | {a} / {b} ({pp:.0f}%) |")
block = "\n".join(lines)
if "--write" in sys.argv:
    s = re.sub(r"<!--PROGRESS-->.*?<!--/PROGRESS-->", lambda m: "<!--PROGRESS-->\n" + block + "\n<!--/PROGRESS-->", text, flags=re.S)
    open(PLAN, "w").write(s)
print(block)
if "--check" in sys.argv:
    bad = []
    for m in re.finditer(r"`([^`\s]+/[^`\s]*\.[a-zA-Z0-9]+)`(?! \(to create\))", text):
        pth = m.group(1)
        if pth.startswith(("runs/", "main-done/", "~", "/", "$")) or "<" in pth or "*" in pth:
            continue
        if not os.path.exists(pth) and not os.path.exists(os.path.join("design/package-v5/inputs/main", pth)):
            bad.append(pth)
    print("missing paths:", sorted(set(bad)) or "none")
