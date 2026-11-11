#!/bin/bash
# Pilot stage 2 (AUTH-038): the 14 remaining tasks per arm and model, in blocks by scenario with the arm order alternating,
# sequentially; stops at the first non-zero exit (a stop condition of the harness). Logs to the progress file given as $1.
PROG=${1:-/tmp/pilot_stage2.progress}
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=design/package-v5/tools/run_scripts/pilot_run.sh
blocks=("3ab5b8b|3ab5b8b_2 3ab5b8b_3" "4fab96f|4fab96f_1 4fab96f_2 4fab96f_3" "50e1ac9|50e1ac9_1 50e1ac9_2 50e1ac9_3" "6171bbc|6171bbc_1 6171bbc_2 6171bbc_3" "6c2c621|6c2c621_1 6c2c621_2 6c2c621_3")
i=0
for b in "${blocks[@]}"; do
  scen=${b%%|*}; ids=${b#*|}
  if [ $((i % 2)) -eq 0 ]; then order="a1 k0"; else order="k0 a1"; fi
  for model in mm glm; do
    if [ $model = mm ]; then m="minimax/minimax-m3"; flags="--reasoning-enabled --price 0.24,0.048,0.96"; else m="z-ai/glm-5.3"; flags="--reasoning-effort medium --price 0.70,0.13,2.2"; fi
    for arm in $order; do
      tag=s2-$model-$arm-$scen
      $RUNNER --tag $tag --arm $arm --model $m $flags --ids $ids > /tmp/$tag.out 2>&1; rc=$?
      echo "$(date -u +%FT%TZ) $tag exit $rc: $(grep -E 'finished|STOP' /tmp/$tag.out | tail -1 | cut -c1-200)" >> $PROG
      $RUNNER --credit >> $PROG 2>&1
      if [ $rc -ne 0 ]; then echo "STOP after $tag (exit $rc)" >> $PROG; exit $rc; fi
    done
  done
  i=$((i+1))
done
echo "$(date -u +%FT%TZ) STAGE 2 DONE" >> $PROG
