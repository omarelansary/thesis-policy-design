#!/bin/bash
# D6 agent (AUTH-069): one run of the note pilot P-C driver (round 2); loads ONLY the university API key and base URL into a scrubbed environment; one run at a time per tag (lock); nothing is printed.
# Usage: design/package-v5/tools/d6a_run.sh TAG --out DIR --model M --min-interval S [--reps 1] [--arms NOMXL] [--limit N]
TAG=$1; shift
cd /home/omar/Documents/thesis-d6 || exit 2
KEY=$(set -a; . ~/r3-work/.env >/dev/null 2>&1; printf '%s' "$SCADS_API_KEY")
URL=$(set -a; . ~/r3-work/.env >/dev/null 2>&1; printf '%s' "$SCADS_BASE_URL")
[ -n "$KEY" ] && [ -n "$URL" ] || { echo "SCADS_API_KEY or SCADS_BASE_URL not found; nothing was run"; exit 2; }
exec 9>/tmp/d6r2-$TAG.lock; flock -n 9 || { echo "another run with tag $TAG holds the lock; nothing was done"; exit 6; }
exec env -i PATH="$PATH" HOME="$HOME" SCADS_API_KEY="$KEY" SCADS_BASE_URL="$URL" D6_STOP_FILE="${D6_STOP_FILE:-}" ~/r3-work/venv/bin/python design/package-v5/tools/${D6R2_SCRIPT:-d6r2_pc.py} "$@"
