#!/bin/bash
# Pilot stage 2, continuation after the stop of s2-glm-a1-6171bbc (PILOT-PROTOCOL.md amendment 3): rerun that run once, then the fifth scenario block.
PROG=${1:-/tmp/pilot_stage2b.progress}
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=design/package-v5/tools/run_scripts/pilot_run.sh
GLM="--model z-ai/glm-5.3 --reasoning-effort medium --price 0.70,0.13,2.2"; MM="--model minimax/minimax-m3 --reasoning-enabled --price 0.24,0.048,0.96"
run(){ tag=$1; arm=$2; shift 2; $RUNNER --tag $tag --arm $arm "$@" > /tmp/$tag.out 2>&1; rc=$?
  echo "$(date -u +%FT%TZ) $tag exit $rc: $(grep -E 'finished|STOP' /tmp/$tag.out | tail -1 | cut -c1-200)" >> $PROG
  $RUNNER --credit >> $PROG 2>&1
  if [ $rc -ne 0 ]; then echo "STOP after $tag (exit $rc)" >> $PROG; exit $rc; fi; }
run s2-glm-a1-6171bbc-r2 a1 $GLM --ids 6171bbc_1 6171bbc_2 6171bbc_3
ids="6c2c621_1 6c2c621_2 6c2c621_3"
run s2-mm-a1-6c2c621 a1 $MM --ids $ids
run s2-mm-k0-6c2c621 k0 $MM --ids $ids
run s2-glm-a1-6c2c621 a1 $GLM --ids $ids
run s2-glm-k0-6c2c621 k0 $GLM --ids $ids
echo "$(date -u +%FT%TZ) STAGE 2 DONE" >> $PROG
