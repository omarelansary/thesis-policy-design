#!/usr/bin/env python3
"""WS5: live launcher for the policy harness (the Python counterpart of tools/run_scripts/phasec_run.sh; it sends nothing itself).
  python3 -I tools/rq/run_launch.py --phase-file F [--key-file ~/.e-probe/scads.key] -- <harness arguments, without --model/--price>
Reads ONLY the key file the human made (mode 0600 or 0400) and the phase file F (model, base URL); never ~/r3-work/.env. Starts tools/v5_policy.py in the AppWorld venv with a scrubbed environment (PATH, HOME, SCADS_API_KEY,
SCADS_BASE_URL, E_PHASE_AUTH_FILE only). The harness' own gate then checks the phase file against the run (split, arm, model, base URL, ceiling, expiry, pinned task-file hash for held-out).
Not used by the offline tests (they set RQ_RUNNER in the driver)."""
import json, os, pathlib, stat, sys

PK = pathlib.Path(__file__).resolve().parents[2]
VENV_PY = os.path.expanduser("~/r3-work/venv/bin/python")


def main(argv):
    if "--" not in argv:
        sys.exit("usage: run_launch.py --phase-file F [--key-file K] [--price P] -- <harness args>; nothing was run")
    mine, rest = argv[:argv.index("--")], argv[argv.index("--") + 1:]
    opt = {mine[i]: mine[i + 1] for i in range(0, len(mine) - 1, 2)}
    pf = pathlib.Path(opt.get("--phase-file", ""))
    kf = pathlib.Path(opt.get("--key-file", os.path.expanduser("~/.e-probe/scads.key")))
    price = opt.get("--price", "0.2,0.02,0.6")
    if not pf.is_file() or not kf.is_file():
        sys.exit("key file or phase file missing; nothing was run")
    if stat.S_IMODE(kf.stat().st_mode) not in (0o600, 0o400):
        sys.exit("key file must be mode 0600 or 0400; nothing was run")
    cfg = json.load(open(pf))
    key = kf.read_text().strip()
    env = {"PATH": os.environ.get("PATH", ""), "HOME": os.environ.get("HOME", ""), "SCADS_API_KEY": key, "SCADS_BASE_URL": cfg["base_url"], "E_PHASE_AUTH_FILE": str(pf)}
    os.chdir(PK.parents[1])
    os.execve(VENV_PY, [VENV_PY, str(PK / "tools/v5_policy.py"), "--model", cfg["model"], "--price", price, *rest], env)


if __name__ == "__main__":
    main(sys.argv[1:])
