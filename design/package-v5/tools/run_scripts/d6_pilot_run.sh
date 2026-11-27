#!/bin/bash
# D6 pilot on ATRBench (AUTH-067): loads ONLY the university API key and base URL into a scrubbed environment; one run at a time (lock); nothing is printed.
# Usage: design/package-v5/tools/run_scripts/d6_pilot_run.sh --out DIR [--limit N]
cd /home/omar/Documents/thesis-policy-design || exit 2
KEY=$(set -a; . ~/r3-work/.env >/dev/null 2>&1; printf '%s' "$SCADS_API_KEY")
URL=$(set -a; . ~/r3-work/.env >/dev/null 2>&1; printf '%s' "$SCADS_BASE_URL")
[ -n "$KEY" ] && [ -n "$URL" ] || { echo "SCADS_API_KEY or SCADS_BASE_URL not found; nothing was run"; exit 2; }
exec 9>/tmp/d6-pilot.lock; flock -n 9 || { echo "another D6 pilot run holds the lock; nothing was done"; exit 6; }
exec env -i PATH="$PATH" HOME="$HOME" SCADS_API_KEY="$KEY" SCADS_BASE_URL="$URL" D6_STOP_FILE="${D6_STOP_FILE:-}" ~/r3-work/venv/bin/python design/package-v5/tools/d6_atr_pilot.py "$@"
