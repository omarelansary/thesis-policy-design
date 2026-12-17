"""Pilot P: resource rules of the run (INT-T-157, "donot eat alot of ram"; checkpoint-4 task 5). Offline; no model request; no network.
- hold_lock(path): exactly ONE harness process at a time. An exclusive, non-blocking flock on a lock file that the process keeps open until it exits (the kernel
  frees it when the process dies, so a crashed run never leaves a stale lock). A second process is refused, not queued.
- mem_available_mb(): MemAvailable from /proc/meminfo (Linux). enough(floor_mb): True when at least that much is available; floor 0 = rule off.
  The harness checks before every task and exits with code 6 (nothing started) below the floor; the driver waits and starts again.
- rss_mb(): the current resident set size of this process; peak_rss_mb(): its high-water mark (reported in stats.json).
"""
import fcntl
import os
import resource
import sys

sys.dont_write_bytecode = True
_HELD = []          # keeps the lock files open for the life of the process


class LockBusy(RuntimeError):
    """Another process holds the lock."""


def hold_lock(path):
    path = str(path)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    f = open(path, "a+")
    try:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.seek(0)
        who = f.read().strip()
        f.close()
        raise LockBusy(f"{path} is held by another process{(' (pid ' + who + ')') if who else ''}") from None
    f.seek(0)
    f.truncate()
    f.write(str(os.getpid()))
    f.flush()
    _HELD.append(f)
    return f


def release_lock(f):
    """Tests and the driver (which takes its own lock for its whole life); the harness never releases, it exits."""
    try:
        fcntl.flock(f.fileno(), fcntl.LOCK_UN)
    finally:
        f.close()
        if f in _HELD:
            _HELD.remove(f)


def mem_available_mb(meminfo="/proc/meminfo"):
    try:
        with open(meminfo) as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) // 1024
    except (OSError, ValueError, IndexError):
        pass
    return None


def enough(floor_mb, meminfo="/proc/meminfo"):
    """True when the rule is off (floor <= 0), when memory cannot be read (never block on a missing number), or when at least floor_mb are available."""
    if not floor_mb or floor_mb <= 0:
        return True
    m = mem_available_mb(meminfo)
    return True if m is None else m >= floor_mb


def rss_mb():
    try:
        with open("/proc/self/statm") as f:
            return int(f.read().split()[1]) * os.sysconf("SC_PAGE_SIZE") // (1024 * 1024)
    except (OSError, ValueError, IndexError):
        return None


def peak_rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024        # kilobytes on Linux
