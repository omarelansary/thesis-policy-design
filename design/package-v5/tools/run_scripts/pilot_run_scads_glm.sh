#!/bin/bash
# D4 runs (AUTH-060): GLM-5.3 on the university API with the D4 copy of the harness. Loads ONLY the ScaDS key and base URL into a scrubbed environment and runs the ScaDS harness; nothing is printed.
# Usage: design/package-v5/tools/run_scripts/pilot_run_scads.sh --tag ... --arm k0|a1|ps|ca --model deepseek-ai/DeepSeek-V4.1-Flash [harness args]   (or --init-ledger)
cd /home/omar/Documents/thesis-policy-design || exit 2
KEY=$(set -a; . ~/r3-work/.env >/dev/null 2>&1; printf '%s' "$SCADS_API_KEY")
URL=$(set -a; . ~/r3-work/.env >/dev/null 2>&1; printf '%s' "$SCADS_BASE_URL")
[ -n "$KEY" ] && [ -n "$URL" ] || { echo "SCADS_API_KEY or SCADS_BASE_URL not found in the environment file; nothing was run"; exit 2; }
exec 9>/tmp/scads-glm.lock; flock -n 9 || { echo "another ScaDS run holds the lock (one request in flight at a time); nothing was run"; exit 6; }
exec env -i PATH="$PATH" HOME="$HOME" SCADS_API_KEY="$KEY" SCADS_BASE_URL="$URL" D4_STOP_FILE="${D4_STOP_FILE:-}" ~/r3-work/venv/bin/python design/package-v5/tools/v5_pilot_scads_glm.py "$@"
