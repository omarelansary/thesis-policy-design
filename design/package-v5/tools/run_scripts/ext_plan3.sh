#!/bin/bash
# The last run of the extension (AUTH-039; EXTENSION-PROTOCOL.md amendment of 2026-11-12): KS-30 on GLM. Usage: ext_plan3.sh PROGRESS_FILE
PROG=${1:-/tmp/ext_plan3.progress}
cd /home/omar/Documents/thesis-policy-design || exit 2
ALL=$(python3 -I -c "import json;print(' '.join(json.load(open('design/package-v5/inputs/pilot/PILOT-TASKS.json'))['tasks']))")
RUNNER=design/package-v5/tools/run_scripts/pilot_run.sh
GLM="--model z-ai/glm-5.3 --reasoning-effort medium --price 0.70,0.13,2.2"
$RUNNER --tag x-glm-ks30 --arm ks --size 30 $GLM --global-cap 16.00 --ids $ALL > /tmp/x-glm-ks30.out 2>&1; rc=$?
echo "$(date -u +%FT%TZ) x-glm-ks30 exit $rc: $(grep -E 'finished|STOP' /tmp/x-glm-ks30.out | tail -1 | cut -c1-190)" >> $PROG
if [ $rc -ne 0 ]; then
  read kind rem < <(python3 -I design/package-v5/tools/ext_resume.py x-glm-ks30 $ALL)
  if [ "$kind" = infra ]; then
    echo "$(date -u +%FT%TZ) provider-side error: rerunning the unfinished tasks once as x-glm-ks30-r2 ($rem)" >> $PROG
    $RUNNER --tag x-glm-ks30-r2 --arm ks --size 30 $GLM --global-cap 16.00 --ids $rem > /tmp/x-glm-ks30-r2.out 2>&1; rc=$?
    echo "$(date -u +%FT%TZ) x-glm-ks30-r2 exit $rc: $(grep -E 'finished|STOP' /tmp/x-glm-ks30-r2.out | tail -1 | cut -c1-190)" >> $PROG
  fi
fi
$RUNNER --credit >> $PROG 2>&1
echo "$(date -u +%FT%TZ) PLAN3 DONE (exit $rc)" >> $PROG
