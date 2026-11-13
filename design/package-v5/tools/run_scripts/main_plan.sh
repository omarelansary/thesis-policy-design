#!/bin/bash
# Main study driver (AUTH-040; design/package-v5/inputs/main/MAIN-STUDY-PROTOCOL.md). Usage: main_plan.sh PROGRESS_FILE [print]
# 2 passes x 3 chunks x 2 models x 3 arms (Latin-square arm order), one process per cell; a run starts only when the account balance and the key's limit headroom
# each cover its estimate plus $1.00 (otherwise it waits, polling, up to 72 hours); one rerun after a provider-side error; done markers make it restartable.
PROG=${1:-/tmp/main_plan.progress}
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=design/package-v5/tools/run_scripts/pilot_run.sh
HELP=design/package-v5/tools/ext_resume.py
TASKFILE=design/package-v5/inputs/main/MAIN-TASKS.json
RUNS=design/package-v5/inputs/pilot/local/runs
DONE=design/package-v5/inputs/pilot/local/main-done; mkdir -p $DONE
CAP=47.00
declare -A FL=( [mm]="--model minimax/minimax-m3 --reasoning-enabled --price 0.24,0.048,0.96" [glm]="--model z-ai/glm-5.3 --reasoning-effort medium --price 0.70,0.13,2.2" )
declare -A PT=( [mm_a1]=0.027 [mm_ps]=0.022 [mm_ca]=0.0135 [glm_a1]=0.05 [glm_ps]=0.07 [glm_ca]=0.023 )
declare -A ORD=( [1_0]="a1 ps ca" [1_1]="ps ca a1" [1_2]="ca a1 ps" [2_0]="ca ps a1" [2_1]="a1 ca ps" [2_2]="ps a1 ca" )
chunk_ids(){ python3 -I -c "import json,sys;print(' '.join(json.load(open('$TASKFILE'))['chunks'][int(sys.argv[1])]))" $1; }
note(){ echo "$(date -u +%FT%TZ) $*" >> $PROG; }
estimate(){ python3 -I -c "import sys;print(round(int(sys.argv[1])*float(sys.argv[2])*1.3,2))" $1 $2; }
funds_ok(){ est=$1; read -r _ bal _ hr < <($RUNNER --funds 2>/dev/null); python3 -I -c "
import sys
try: b=float('$bal'); h=float('$hr')
except Exception: sys.exit(1)
sys.exit(0 if b>=$est+1.0 and h>=$est+1.0 else 1)"; }
wait_funds(){ est=$1; for i in $(seq 1 432); do funds_ok $est && return 0; [ $((i % 6)) -eq 1 ] && note "waiting for funds: need balance and key headroom of at least $(python3 -I -c "print(round($est+1.0,2))") (poll $i): $($RUNNER --funds 2>/dev/null)"; sleep 600; done; return 1; }
once(){ tag=$1; ids=$2; shift 2; $RUNNER --tag $tag --task-file $TASKFILE "$@" --global-cap $CAP --ids $ids > /tmp/$tag.out 2>&1; rc=$?
  note "$tag exit $rc: $(grep -E 'finished|STOP' /tmp/$tag.out | tail -1 | cut -c1-190)"; $RUNNER --credit >> $PROG 2>&1; return $rc; }
go(){ tag=$1; ids=$2; est=$3; shift 3
  [ -e $DONE/$tag ] && return 0
  if [ -e $RUNS/$tag ]; then
    read kind rem < <(python3 -I $HELP $tag $ids)
    if [ "$kind" = none ] && [ -z "$rem" ]; then touch $DONE/$tag; return 0; fi
  else
    wait_funds $est || { note "STOP PLAN: funds not available within 72 hours (needed $est + 1.00)"; exit 4; }
    if once $tag "$ids" "$@"; then touch $DONE/$tag; return 0; fi
    read kind rem < <(python3 -I $HELP $tag $ids)
  fi
  if [ "$kind" = infra ] && [ ! -e $RUNS/$tag-r2 ]; then
    note "$tag: provider-side error, rerunning the unfinished tasks once as $tag-r2 ($(echo $rem | wc -w) tasks)"
    wait_funds $est || { note "STOP PLAN: funds for the rerun"; exit 4; }
    if once $tag-r2 "$rem" "$@"; then touch $DONE/$tag; return 0; fi
  fi
  note "STOP PLAN after $tag ($kind)"; exit 3; }
for pass in 1 2; do for c in 0 1 2; do for m in mm glm; do for a in ${ORD[${pass}_$c]}; do
  ids=$(chunk_ids $c); n=$(echo $ids | wc -w); est=$(estimate $n ${PT[${m}_$a]})
  tag=m$pass-$m-$a-c$c
  if [ "$2" = print ]; then echo "$tag arm=$a tasks=$n est=\$$est"; continue; fi
  go $tag "$ids" $est --arm $a ${FL[$m]}
done; done; done; done
[ "$2" = print ] || note "MAIN STUDY DONE"
