"""Pilot P, L3 (INT-T-156, INT-T-157): the run folder is backed up after each step of the run order. Offline; no model request; no network.
`sync(src, dst)` copies the files of the run folder (ledger, runs, state, reports) into a SECOND local folder, incrementally: a file is copied when it is missing there or
its size or modification time differs; nothing in the destination is ever deleted or overwritten with an older file. Lock files and temporary files are skipped. The result
records how many files were copied and the sha256 of the ledger and the driver state in both places, so a backup that differs from the source is noticed.
This is a local copy only (a second folder on the same machine or a mounted drive the human names); copying it elsewhere is the human's step.
"""
import hashlib
import json
import os
import shutil
import sys

sys.dont_write_bytecode = True
SKIP_NAMES = {"harness.lock", "driver.lock"}
SKIP_SUFFIX = (".tmp",)
KEY_FILES = ("ledger.jsonl", "driver-state.json")


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sync(src, dst):
    src, dst = os.path.abspath(src), os.path.abspath(dst)
    if src == dst or dst.startswith(src + os.sep):
        raise ValueError("the backup folder must be outside the run folder")
    if not os.path.isdir(src):
        raise ValueError("the run folder does not exist")
    copied = skipped = 0
    for root, dirs, files in os.walk(src):
        dirs.sort()
        rel = os.path.relpath(root, src)
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for fn in sorted(files):
            if fn in SKIP_NAMES or fn.endswith(SKIP_SUFFIX):
                continue
            a, b = os.path.join(root, fn), os.path.join(dst, rel, fn)
            if os.path.islink(a):
                continue
            sa = os.stat(a)
            if os.path.exists(b):
                sb = os.stat(b)
                if sb.st_size == sa.st_size and int(sb.st_mtime) == int(sa.st_mtime):
                    skipped += 1
                    continue
                if sb.st_mtime > sa.st_mtime + 1:                      # the copy is newer: never overwrite it with older data
                    skipped += 1
                    continue
            tmp = b + ".part"
            shutil.copy2(a, tmp)
            os.replace(tmp, b)
            copied += 1
    check = {}
    for fn in KEY_FILES:
        a, b = os.path.join(src, fn), os.path.join(dst, fn)
        if os.path.exists(a):
            check[fn] = {"source": _sha(a), "backup": _sha(b) if os.path.exists(b) else None}
            check[fn]["same"] = check[fn]["source"] == check[fn]["backup"]
    return {"copied": copied, "unchanged": skipped, "key_files": check, "all_key_files_same": all(v["same"] for v in check.values())}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", required=True)
    a = ap.parse_args()
    print(json.dumps(sync(a.src, a.dst), indent=1))
