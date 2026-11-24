#!/bin/bash
# D5 runs (DRAFT; AUTH-061 covers the preparation only, a run needs its own authorization): the held-out split on the university API with the D5 copy of the harness. Loads ONLY the ScaDS key and base URL into a scrubbed environment and runs the ScaDS harness; nothing is printed.
# Usage: design/package-v5/tools/run_scripts/pilot_run_scads_d5.sh --tag ... --arm k0|a1|ps|ca --model deepseek-ai/DeepSeek-V4.1-Flash --split test_normal [harness args]   (or --init-ledger)
cd /home/omar/Documents/thesis-policy-design || exit 2
KEY=$(set -a; . ~/r3-work/.env >/dev/null 2>&1; printf '%s' "$SCADS_API_KEY")
URL=$(set -a; . ~/r3-work/.env >/dev/null 2>&1; printf '%s' "$SCADS_BASE_URL")
[ -n "$KEY" ] && [ -n "$URL" ] || { echo "SCADS_API_KEY or SCADS_BASE_URL not found in the environment file; nothing was run"; exit 2; }
exec 9>/tmp/scads-d5.lock; flock -n 9 || { echo "another ScaDS run holds the lock (one request in flight at a time); nothing was run"; exit 6; }
exec env -i PATH="$PATH" HOME="$HOME" SCADS_API_KEY="$KEY" SCADS_BASE_URL="$URL" D5_STOP_FILE="${D5_STOP_FILE:-}" D5_DATA_ROOT="${D5_DATA_ROOT:-}" ~/r3-work/venv/bin/python design/package-v5/tools/v5_pilot_scads_d5.py "$@"
