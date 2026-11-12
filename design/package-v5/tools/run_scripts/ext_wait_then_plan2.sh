#!/bin/bash
# Polls the API key's own limit (GET /key, no model request) every 10 minutes for up to 24 hours; when its headroom is at least $2.00 (the human raised the limit),
# starts ext_plan2.sh once. Spending stays bounded by the harness: ledger cap 16.00, per-task stop 0.75, stops on 401/402/403. Usage: ext_wait_then_plan2.sh PROGRESS_FILE
PROG=${1:-/tmp/ext_wait.progress}
cd /home/omar/Documents/thesis-policy-design || exit 2
for i in $(seq 1 144); do
  rem=$(design/package-v5/tools/run_scripts/pilot_run.sh --credit 2>&1 | grep -o "remaining [0-9.]*" | cut -d' ' -f2)
  if [ -n "$rem" ] && python3 -I -c "import sys;sys.exit(0 if float('$rem')>=2.0 else 1)"; then
    echo "$(date -u +%FT%TZ) key headroom $rem: starting ext_plan2.sh" >> $PROG
    exec design/package-v5/tools/run_scripts/ext_plan2.sh /home/omar/.claude/jobs/54b71024/tmp/ext_plan2.progress
  fi
  echo "$(date -u +%FT%TZ) poll $i: key headroom ${rem:-unknown}" >> $PROG
  sleep 600
done
echo "$(date -u +%FT%TZ) gave up after 24 hours without a raised key limit" >> $PROG
