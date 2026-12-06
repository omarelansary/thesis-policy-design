#!/bin/bash
# Run named Stage A plans of one model in order; stop at the first non-zero exit (429, 400/403/404, three failures, ceiling). Usage: run_plans.sh TAG PLAN [PLAN...]   e.g. run_plans.sh dsflash cal e1a-pilot
# Needs the human's phase authorisation file for the model (E_PROBE_AUTH_FILE defaults to ~/.e-probe/phaseA-TAG.json) and the key file. Sends nothing unless the gate accepts the plan.
TAG=$1; shift
R=/home/omar/Documents/thesis-policy-design/design/package-v5
export E_PROBE_AUTH_FILE=${E_PROBE_AUTH_FILE:-$HOME/.e-probe/phaseA-$TAG.json}
for P in "$@"; do
  echo "== $TAG $P $(date -u +%FT%TZ)"
  python3 -I $R/tools/e_probe.py run $R/inputs/e0e1a/plans/stageA/$TAG/$P.json --ledger $R/inputs/e0e1a/stageA/$TAG/ledger-$P.jsonl --key-file $HOME/.e-probe/scads.key || { echo "STOPPED at $P (exit $?)"; exit 1; }
  python3 -I $R/tools/e_probe.py analyze $R/inputs/e0e1a/plans/stageA/$TAG/$P.json $R/inputs/e0e1a/stageA/$TAG/ledger-$P.jsonl | head -1 | cut -c1-600
done
