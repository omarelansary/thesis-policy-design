"""D6 round 3: fetch the PUBLIC FreeInference Agentic Trace release (CC-BY-4.0, ungated, 'No message text is released') over HTTPS with curl; resumable; verifies the LFS sha256 given by the Hugging Face tree listing.
Only the `processed/*` tables, `manifest.json`, README and `traces/*.jsonl.zst` are fetched (not the `viewer/` copy). Local, git-ignored folder: design/package-v5/inputs/pilot/local/freeinference/
Run: python3 -I design/package-v5/tools/d6r3_fetch_freeinference.py"""
import hashlib
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent / "inputs/pilot/local/freeinference"
BASE = "https://huggingface.co/datasets/harvardMadsys/freeinference_agentic_trace/resolve/main/"
tree = json.load(open(ROOT / "tree.json"))
files = [f for f in tree if f["type"] == "file" and (f["path"].startswith("release/") or f["path"] == "README.md")]
log = open(ROOT / "fetch.log", "a")
for f in files:
    dest = ROOT / f["path"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    size = (f.get("lfs") or {}).get("size") or f["size"]
    if dest.exists() and dest.stat().st_size == size:
        continue
    r = subprocess.run(["curl", "-sSL", "--retry", "5", "-C", "-", "-o", str(dest), BASE + f["path"]], capture_output=True, text=True)
    ok = dest.exists() and dest.stat().st_size == size
    oid = (f.get("lfs") or {}).get("oid")
    if ok and oid:
        h = hashlib.sha256()
        with open(dest, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        ok = h.hexdigest() == oid
    log.write(f"{f['path']} {size} {'OK' if ok else 'FAIL ' + r.stderr[:100]}\n")
    log.flush()
log.write("DONE\n")
