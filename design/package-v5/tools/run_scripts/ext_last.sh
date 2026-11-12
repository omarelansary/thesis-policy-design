#!/bin/bash
# The last runs the key's headroom allows (AUTH-039): the final KS-250 task on MiniMax, then the 1-task code-agent smoke test. Usage: ext_last.sh PROGRESS_FILE
PROG=${1:-/tmp/ext_last.progress}
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=design/package-v5/tools/run_scripts/pilot_run.sh
MM="--model minimax/minimax-m3 --reasoning-enabled --price 0.24,0.048,0.96"
note(){ echo "$(date -u +%FT%TZ) $*" >> $PROG; }
$RUNNER --tag x-mm-ks250-r3 --arm ks --size 250 $MM --global-cap 12.50 --key-headroom 0.12 --ids 6c2c621_3 > /tmp/x-mm-ks250-r3.out 2>&1; rc=$?
note "x-mm-ks250-r3 exit $rc: $(grep -E 'finished|STOP' /tmp/x-mm-ks250-r3.out | tail -1 | cut -c1-190)"; $RUNNER --credit >> $PROG 2>&1
[ $rc -ne 0 ] && { note "STOP (exit $rc)"; exit $rc; }
$RUNNER --tag x-mm-ca-smoke --arm ca $MM --global-cap 12.50 --key-headroom 0.12 --ids 3ab5b8b_1 > /tmp/x-mm-ca-smoke.out 2>&1; rc=$?
note "x-mm-ca-smoke exit $rc: $(grep -E 'finished|STOP' /tmp/x-mm-ca-smoke.out | tail -1 | cut -c1-190)"; $RUNNER --credit >> $PROG 2>&1
note "LAST DONE (exit $rc)"
