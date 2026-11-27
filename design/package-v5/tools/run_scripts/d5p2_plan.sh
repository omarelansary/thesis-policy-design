#!/bin/bash
# D5 PASS 2 driver (AUTH-067; design/package-v5/inputs/d5/D5-PASS2-PROTOCOL.md): the second pass of D5, same tasks, arms, harness, settings and pacing as pass 1, the arm order within each chunk reversed (a copy of d5_plan.sh; the pinned pass-1 driver is unchanged).
# It refuses to start until inputs/d5p2/G0.json names the human's go-ahead (plan_preflight.py g0). Cells `d5p2-ds-<arm>-c<chunk>`.
# Usage: d5p2_plan.sh PROGRESS_FILE [print]      Resume after ANY interruption by running d5p2_resume.sh (or this script again): all state is in the run records and the done markers.
# Rules of this driver:
#  - RESUMABLE BY DESIGN. A killed driver or harness, a closed laptop, a network change or a reboot loses at most the task that was in flight. The state of a cell is recomputed from ALL its attempt folders
#    (d5_state.py): a task is done only if it is recorded without an exception AND scored; everything else is run again in a NEW attempt folder (CELL-r2, CELL-r3, ...), never in an old one.
#  - an interruption (a run that did not finish) costs nothing and is resumed at once; a provider or network failure waits (5 minutes, doubling to 30) and resumes, for up to 48 hours without any progress;
#    a task that crashes is rerun twice and then listed as missing (never hidden); anything else stops the plan with a report;
#  - a STOP FILE (D5_STOP_FILE, default design/package-v5/inputs/pilot/local/D5P2-STOP) ends the run cleanly between tasks: `touch` it to stop, delete it (or run d5p2_resume.sh) to continue;
#  - it refuses to start unless the human's go-ahead is recorded and the pinned files are unchanged (plan_preflight.py); only one copy runs (a lock); the whole script is read before it runs.
main() {
PROG=${1:-design/package-v5/inputs/pilot/local/d5p2.progress}; MODE=$2
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=${MAIN_RUNNER:-design/package-v5/tools/run_scripts/pilot_run_scads_d5.sh}
HELP=design/package-v5/tools/d5_state.py
PRE=design/package-v5/tools/plan_preflight.py
TASKFILE=${D5_TASKFILE:-design/package-v5/inputs/d5/D5-TASKS.json}
RUNS=${MAIN_RUNS:-design/package-v5/inputs/pilot/local/runs-d5}
DONE=${MAIN_DONE:-design/package-v5/inputs/pilot/local/d5p2-done}
LOCK=${MAIN_LOCK:-/tmp/d5p2_plan.lock}
STOPF=${D5_STOP_FILE:-design/package-v5/inputs/pilot/local/D5P2-STOP}
WAIT0=${D5_WAIT_START:-300}; WAITMAX=${D5_WAIT_MAX:-1800}; WAITTOTAL=${D5_WAIT_TOTAL_MAX:-172800}; NAPSTEP=${D5_NAP_STEP:-5}
export D5_STOP_FILE=$STOPF MAIN_DIR=${MAIN_DIR:-design/package-v5/inputs/d5p2} MAIN_HARNESS=v5_pilot_scads_d5.py MAIN_RUNS=$RUNS MAIN_TASKS=${MAIN_TASKS:-$TASKFILE}
export MAIN_PIN_EXTRA=${MAIN_PIN_EXTRA-d5_state.py=design/package-v5/tools/d5_state.py,d5p2_plan.sh=design/package-v5/tools/run_scripts/d5p2_plan.sh,pilot_run_scads_d5.sh=design/package-v5/tools/run_scripts/pilot_run_scads_d5.sh,plan_preflight.py=design/package-v5/tools/plan_preflight.py,fixed_surface.py=design/package-v5/tools/fixed_surface/fixed_surface.py}
SPLIT=${D5_SPLIT:-test_normal}; ARMS=${D5_ARMS:-a1 ps ca}
FLAGS=${D5_FLAGS---model deepseek-ai/DeepSeek-V4.1-Flash --price 0.2,0.02,0.6 --min-interval 8 --out-tokens-per-min 7000 --max-requests-total 17500 --global-cap 150 --split $SPLIT --no-ground-truth}
mkdir -p "$DONE" "$(dirname "$PROG")"
chunk_ids(){ python3 -I -c "import json,sys;print(' '.join(json.load(open('$TASKFILE'))['chunks'][int(sys.argv[1])]))" $1; }
NCH=$(python3 -I -c "import json;print(len(json.load(open('$TASKFILE'))['chunks']))")
order(){ case $1 in 0) echo "ca ps a1";; 1) echo "a1 ca ps";; *) echo "ps a1 ca";; esac; }      # pass 1 used a1 ps ca / ps ca a1 / ca a1 ps
note(){ echo "$(date -u +%FT%TZ) $*" >> "$PROG"; }
CHILD=""
trap '[ -n "$CHILD" ] && kill $CHILD 2>/dev/null; note "driver terminated by a signal; the run in flight (if any) was stopped; resume with d5p2_resume.sh"; exit 130' TERM INT HUP
nap(){ local left=$1; while [ $left -gt 0 ]; do [ -e "$STOPF" ] && return 1; sleep $NAPSTEP; left=$((left-NAPSTEP)); done; return 0; }
once(){ local tag=$1 ids=$2 arm=$3 rc
  $RUNNER --tag $tag --arm $arm --task-file $TASKFILE $FLAGS --ids $ids > /tmp/$tag.out 2>&1 9>&- &      # fd 9 (the driver's lock) is closed for the child: the lock dies with the driver
  CHILD=$!; wait $CHILD; rc=$?; CHILD=""
  note "$tag exit $rc: $(grep -E 'finished|STOP' /tmp/$tag.out | tail -1 | cut -c1-190)"; return $rc; }
go(){ local cell=$1 ids=$2 arm=$3 kind n rem prev tag crash=0 streak=0 waited=0 backoff=$WAIT0 rc tries=0
  [ -e $DONE/$cell ] && return 0
  while true; do
    [ -e "$STOPF" ] && { note "STOPPED by the stop file before $cell continues; resume with d5p2_resume.sh"; exit 0; }
    tries=$((tries+1)); [ $tries -gt 400 ] && { note "STOP PLAN: $cell needed more than 400 attempts"; exit 3; }
    read kind n rem < <(python3 -I $HELP $cell $ids)
    if [ -z "$rem" ]; then touch $DONE/$cell; note "$cell complete"; return 0; fi
    case $kind in
      other|key) note "STOP PLAN: $cell: the last attempt ended in a way the driver does not resume ($kind)"; exit 3;;
      infra) waited=$((waited+backoff)); [ $waited -gt $WAITTOTAL ] && { note "STOP PLAN: $cell: no progress for $waited s of waiting"; exit 3; }
             note "$cell: the provider or the network failed; waiting $backoff s, then resuming the $(echo $rem | wc -w) unfinished tasks"
             nap $backoff || { note "STOPPED by the stop file while waiting; resume with d5p2_resume.sh"; exit 0; }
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
  exec 9>"$LOCK"; flock -n 9 || { echo "another d5p2_plan.sh holds the lock; nothing was done"; exit 6; }
  out=$(python3 -I $PRE g0 2>&1) || { note "$out"; echo "$out"; exit 5; }
  out=$(python3 -I $PRE pins 2>&1) || { note "$out"; echo "$out"; exit 5; }
  note "D5 pass 2 driver started (G0 and pins ok); stop file $STOPF"
fi
count=0
for c in $(seq 0 $((NCH-1))); do for a in $(order $c); do
  cell=d5p2-ds-$a-c$c; ids=$(chunk_ids $c)
  if [ "$MODE" = print ]; then echo "$cell arm=$a tasks=$(echo $ids | wc -w)"; continue; fi
  go $cell "$ids" $a
  count=$((count+1)); [ -n "$MAIN_CELLS_LIMIT" ] && [ $count -ge $MAIN_CELLS_LIMIT ] && { note "cell limit reached (test)"; exit 0; }
done; done
[ "$MODE" = print ] || note "D5 PASS 2 DONE"
}
main "$@"; exit $?
