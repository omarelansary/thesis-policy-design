"""Pilot P: "a mock or test run leaves the live run folder unchanged" (smoke 1 audit S5, AUTH-086). The tests used to assert that ~/r3-work/mp-pilot does not exist, which is false
while a live run's folder is there (a smoke, the full run, or a folder waiting for the audit). `snapshot()` lists the folder with sizes and modification times (None when it is absent);
a test takes one before the mock run and one after and requires them to be equal. Read-only; no network."""
import os
import sys

sys.dont_write_bytecode = True
LIVE = os.path.expanduser("~/r3-work/mp-pilot")


def snapshot(path=LIVE):
    """None if `path` does not exist; else a sorted list of (relative path, kind, size in bytes, mtime in ns) for the folder itself and everything below it (links are not followed)."""
    if not os.path.lexists(path):
        return None
    out = []

    def one(p):
        st = os.lstat(p)
        kind = "d" if os.path.isdir(p) and not os.path.islink(p) else ("l" if os.path.islink(p) else "f")
        out.append((os.path.relpath(p, path), kind, st.st_size, st.st_mtime_ns))
    one(path)
    for root, dirs, files in os.walk(path, followlinks=False):
        for n in dirs + files:
            one(os.path.join(root, n))
    return sorted(out)


def changes(before, after):
    """A short description of what differs (for a failing assertion): [] if nothing."""
    if before == after:
        return []
    if before is None or after is None:
        return ["the live folder " + ("appeared" if before is None else "disappeared")]
    b, a = {r[0]: r[1:] for r in before}, {r[0]: r[1:] for r in after}
    return [f"added {k}" for k in sorted(set(a) - set(b))][:10] + [f"removed {k}" for k in sorted(set(b) - set(a))][:10] + [f"changed {k}" for k in sorted(k for k in set(a) & set(b) if a[k] != b[k])][:10]
