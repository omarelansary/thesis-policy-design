#!/bin/bash
# Pilot extension drivers (AUTH-039; EXTENSION-PROTOCOL.md). Usage: ext_phase.sh 2|3|4 PROGRESS_FILE
# Phase 2: catalogue-size sweep KS-N (N = 30, 60, 120, 250), MiniMax then GLM, all 15 pilot tasks, cumulative cap 9.50.
# Phase 3: PS, A1M (sibling tasks 2 and 3 only), A1 repeat; MiniMax then GLM; cumulative cap 12.50.
# Sequential; stops at the first non-zero exit (a harness stop condition); prints the ledger vs provider usage after every run.
PHASE=$1; PROG=${2:-/tmp/ext_phase$1.progress}
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=design/package-v5/tools/run_scripts/pilot_run.sh
declare -A FLAGS=( [mm]="--model minimax/minimax-m3 --reasoning-enabled --price 0.24,0.048,0.96" [glm]="--model z-ai/glm-5.3 --reasoning-effort medium --price 0.70,0.13,2.2" )
run(){ tag=$1; shift; $RUNNER --tag $tag "$@" > /tmp/$tag.out 2>&1; rc=$?
  echo "$(date -u +%FT%TZ) $tag exit $rc: $(grep -E 'finished|STOP' /tmp/$tag.out | tail -1 | cut -c1-200)" >> $PROG
  $RUNNER --credit >> $PROG 2>&1
  if [ $rc -ne 0 ]; then echo "STOP after $tag (exit $rc)" >> $PROG; exit $rc; fi; }
if [ "$PHASE" = 2 ]; then
  CAP=9.50
  for m in mm glm; do for n in 30 60 120 250; do
    run x-$m-ks$n --arm ks --size $n ${FLAGS[$m]} --global-cap $CAP
  done; done
elif [ "$PHASE" = 3 ]; then
  CAP=12.50
  for m in mm glm; do
    run x-$m-ps --arm ps ${FLAGS[$m]} --global-cap $CAP
    run x-$m-a1m --arm a1m --memory-file design/package-v5/inputs/pilot/local/memory-seeds-$m.json --ids 3ab5b8b_2 3ab5b8b_3 4fab96f_2 4fab96f_3 50e1ac9_2 50e1ac9_3 6171bbc_2 6171bbc_3 6c2c621_2 6c2c621_3 ${FLAGS[$m]} --global-cap $CAP
    run x-$m-a1r2 --arm a1 ${FLAGS[$m]} --global-cap $CAP
  done
elif [ "$PHASE" = 4 ]; then
  CAP=15.50
  IDS=$(python3 -I -c "import json;print(' '.join(json.load(open('design/package-v5/inputs/pilot/PILOT-TASKS.json'))['tasks']))")
  FIRST=${IDS%% *}; REST=${IDS#* }
  run x-mm-ca-smoke --arm ca ${FLAGS[mm]} --global-cap $CAP --ids $FIRST
  run x-mm-ca --arm ca ${FLAGS[mm]} --global-cap $CAP --ids $REST
  SPENT=$(python3 -I -c "import json;print(sum(json.load(open('design/package-v5/inputs/pilot/local/runs/'+t+'/stats.json')).get('spend',99) for t in ('x-mm-ca-smoke','x-mm-ca')))")
  python3 -I -c "import sys;sys.exit(0 if float('$SPENT')<=2.50 else 1)" && { run x-glm-ca-smoke --arm ca ${FLAGS[glm]} --global-cap $CAP --ids $FIRST; run x-glm-ca --arm ca ${FLAGS[glm]} --global-cap $CAP --ids $REST; } || echo "$(date -u +%FT%TZ) GLM CA skipped: the MiniMax CA arm cost $SPENT (> 2.50)" >> $PROG
else echo "usage: ext_phase.sh 2|3|4 PROGRESS_FILE"; exit 2; fi
echo "$(date -u +%FT%TZ) PHASE $PHASE DONE" >> $PROG
