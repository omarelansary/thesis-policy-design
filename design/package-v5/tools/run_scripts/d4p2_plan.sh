#!/bin/bash
# D4 PASS 2 driver (AUTH-063; design/package-v5/inputs/d4/D4-PASS2-PROTOCOL.md): the second pass of D4, same tasks, arms, harness, settings and pacing as pass 1 (a copy of d4_plan.sh; the pinned pass-1 driver is unchanged);
# 9 cells `d4p2-glm-<arm>-c<chunk>`, the arm order within each chunk reversed relative to pass 1.
# Usage: d4p2_plan.sh PROGRESS_FILE [print]      Resume after ANY interruption by running d4p2_resume.sh (or this script again): all state is in the run records and the done markers.
# Rules of this driver:
#  - RESUMABLE BY DESIGN. A killed driver or harness, a closed laptop, a network change or a reboot loses at most the task that was in flight. The state of a cell is recomputed from ALL its attempt folders
#    (d4_state.py): a task is done only if it is recorded without an exception AND scored; everything else is run again in a NEW attempt folder (CELL-r2, CELL-r3, ...), never in an old one.
#  - an interruption (a run that did not finish) costs nothing and is resumed at once; a provider or network failure waits (5 minutes, doubling to 30) and resumes, for up to 48 hours without any progress;
#    a task that crashes is rerun twice and then listed as missing (never hidden); anything else stops the plan with a report;
#  - a STOP FILE (D4_STOP_FILE, default design/package-v5/inputs/pilot/local/D4P2-STOP) ends the run cleanly between tasks: `touch` it to stop, delete it (or run d4p2_resume.sh) to continue;
#  - it refuses to start unless the human's go-ahead is recorded and the pinned files are unchanged (plan_preflight.py); only one copy runs (a lock); the whole script is read before it runs.
main() {
PROG=${1:-design/package-v5/inputs/pilot/local/d4p2.progress}; MODE=$2
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=${MAIN_RUNNER:-design/package-v5/tools/run_scripts/pilot_run_scads_glm.sh}
HELP=design/package-v5/tools/d4_state.py
PRE=design/package-v5/tools/plan_preflight.py
TASKFILE=design/package-v5/inputs/main/MAIN-TASKS.json
RUNS=${MAIN_RUNS:-design/package-v5/inputs/pilot/local/runs-scads}
DONE=${MAIN_DONE:-design/package-v5/inputs/pilot/local/d4p2-done}
LOCK=${MAIN_LOCK:-/tmp/d4p2_plan.lock}
STOPF=${D4_STOP_FILE:-design/package-v5/inputs/pilot/local/D4P2-STOP}
WAIT0=${D4_WAIT_START:-300}; WAITMAX=${D4_WAIT_MAX:-1800}; WAITTOTAL=${D4_WAIT_TOTAL_MAX:-172800}; NAPSTEP=${D4_NAP_STEP:-5}
export D4_STOP_FILE=$STOPF MAIN_DIR=${MAIN_DIR:-design/package-v5/inputs/d4p2} MAIN_HARNESS=v5_pilot_scads_glm.py MAIN_RUNS=$RUNS MAIN_TASKS=${MAIN_TASKS:-$TASKFILE}
export MAIN_PIN_EXTRA=${MAIN_PIN_EXTRA-d4_state.py=design/package-v5/tools/d4_state.py,d4p2_plan.sh=design/package-v5/tools/run_scripts/d4p2_plan.sh,pilot_run_scads_glm.sh=design/package-v5/tools/run_scripts/pilot_run_scads_glm.sh,plan_preflight.py=design/package-v5/tools/plan_preflight.py,fixed_surface.py=design/package-v5/tools/fixed_surface/fixed_surface.py}
FLAGS=${D4_FLAGS---model zai-org/GLM-5.3 --price 0.70,0.13,2.2 --min-interval 35 --out-tokens-per-min 2400 --max-requests-total 6000 --global-cap 100}
declare -A ORD=( [0]="ca ps a1" [1]="a1 ca ps" [2]="ps a1 ca" )      # pass 1 used a1 ps ca / ps ca a1 / ca a1 ps
mkdir -p "$DONE" "$(dirname "$PROG")"
chunk_ids(){ python3 -I -c "import json,sys;print(' '.join(json.load(open('$TASKFILE'))['chunks'][int(sys.argv[1])]))" $1; }
note(){ echo "$(date -u +%FT%TZ) $*" >> "$PROG"; }
CHILD=""
trap '[ -n "$CHILD" ] && kill $CHILD 2>/dev/null; note "driver terminated by a signal; the run in flight (if any) was stopped; resume with d4p2_resume.sh"; exit 130' TERM INT HUP
nap(){ local left=$1; while [ $left -gt 0 ]; do [ -e "$STOPF" ] && return 1; sleep $NAPSTEP; left=$((left-NAPSTEP)); done; return 0; }
once(){ local tag=$1 ids=$2 arm=$3 rc
  $RUNNER --tag $tag --arm $arm --task-file $TASKFILE $FLAGS --ids $ids > /tmp/$tag.out 2>&1 9>&- &      # fd 9 (the driver's lock) is closed for the child: the lock dies with the driver
  CHILD=$!; wait $CHILD; rc=$?; CHILD=""
  note "$tag exit $rc: $(grep -E 'finished|STOP' /tmp/$tag.out | tail -1 | cut -c1-190)"; return $rc; }
go(){ local cell=$1 ids=$2 arm=$3 kind n rem prev tag crash=0 streak=0 waited=0 backoff=$WAIT0 rc tries=0
  [ -e $DONE/$cell ] && return 0
  while true; do
    [ -e "$STOPF" ] && { note "STOPPED by the stop file before $cell continues; resume with d4p2_resume.sh"; exit 0; }
    tries=$((tries+1)); [ $tries -gt 400 ] && { note "STOP PLAN: $cell needed more than 400 attempts"; exit 3; }
    read kind n rem < <(python3 -I $HELP $cell $ids)
    if [ -z "$rem" ]; then touch $DONE/$cell; note "$cell complete"; return 0; fi
    case $kind in
      other|key) note "STOP PLAN: $cell: the last attempt ended in a way the driver does not resume ($kind)"; exit 3;;
      infra) waited=$((waited+backoff)); [ $waited -gt $WAITTOTAL ] && { note "STOP PLAN: $cell: no progress for $waited s of waiting"; exit 3; }
             note "$cell: the provider or the network failed; waiting $backoff s, then resuming the $(echo $rem | wc -w) unfinished tasks"
             nap $backoff || { note "STOPPED by the stop file while waiting; resume with d4p2_resume.sh"; exit 0; }
             backoff=$((backoff*2)); [ $backoff -gt $WAITMAX ] && backoff=$WAITMAX;;
      none) if [ "$n" -gt 0 ]; then crash=$((crash+1))
              if [ $crash -gt 2 ]; then note "MISSING after reruns, listed and not hidden: $cell: $rem"; echo "$rem" > $DONE/$cell.missing; touch $DONE/$cell; return 0; fi
              note "$cell: tasks ended by an exception; rerunning $(echo $rem | wc -w) (crash rerun $crash of 2)"; fi;;
      interrupted) note "$cell: the last attempt was interrupted (not finished); resuming the $(echo $rem | wc -w) unfinished tasks at once";;
      stopfile) note "$cell: resuming after a clean stop";;
    esac
    tag=$cell; [ "$n" -gt 0 ] && tag=$cell-r$((n+1))
    prev=$(echo $rem | wc -w)
    out=$(python3 -I $PRE g0 2>&1 && python3 -I $PRE pins 2>&1) || { note "STOP PLAN: preflight failed: $out"; exit 5; }
    once $tag "$rem" $arm; rc=$?
    case $rc in 2|5|6) note "STOP PLAN: the runner refused to start (exit $rc: credentials missing, a preflight check, or another run holds the lock)"; exit 3;; esac
    read kind n rem < <(python3 -I $HELP $cell $ids)
    if [ $(echo $rem | wc -w) -lt $prev ]; then waited=0; backoff=$WAIT0; fi
  done; }
if [ "$MODE" != print ]; then
  exec 9>"$LOCK"; flock -n 9 || { echo "another d4p2_plan.sh holds the lock; nothing was done"; exit 6; }
  out=$(python3 -I $PRE g0 2>&1) || { note "$out"; echo "$out"; exit 5; }
  out=$(python3 -I $PRE pins 2>&1) || { note "$out"; echo "$out"; exit 5; }
  note "D4 pass 2 driver started (G0 and pins ok); stop file $STOPF"
fi
count=0
for c in 0 1 2; do for a in ${ORD[$c]}; do
  cell=d4p2-glm-$a-c$c; ids=$(chunk_ids $c)
  if [ "$MODE" = print ]; then echo "$cell arm=$a tasks=$(echo $ids | wc -w)"; continue; fi
  go $cell "$ids" $a
  count=$((count+1)); [ -n "$MAIN_CELLS_LIMIT" ] && [ $count -ge $MAIN_CELLS_LIMIT ] && { note "cell limit reached (test)"; exit 0; }
done; done
[ "$MODE" = print ] || note "D4 PASS 2 DONE"
}
main "$@"; exit $?
