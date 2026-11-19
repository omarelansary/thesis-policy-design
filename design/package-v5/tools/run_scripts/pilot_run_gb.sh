#!/bin/bash
# Group B runs (AUTH-047): the group-B copy of the harness (arm h added). Loads ONLY the OpenRouter key into a scrubbed environment and runs the harness; nothing is printed.
# Usage: design/package-v5/tools/run_scripts/pilot_run.sh --tag ... --arm k0|a1 --model ... [harness args]   (or --init-ledger)
cd /home/omar/Documents/thesis-policy-design || exit 2
KEY=$(set -a; . ~/r3-work/.env >/dev/null 2>&1; printf '%s' "$OPENROUTER_API_KEY")
[ -n "$KEY" ] || { echo "OPENROUTER_API_KEY not found in the environment file; nothing was run"; exit 2; }
exec env -i PATH="$PATH" HOME="$HOME" OPENROUTER_API_KEY="$KEY" ~/r3-work/venv/bin/python design/package-v5/tools/v5_pilot_gb.py "$@"
