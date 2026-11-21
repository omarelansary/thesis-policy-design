#!/bin/bash
# Group B driver (AUTH-047; design/package-v5/inputs/groupb/GROUPB-PROTOCOL.md), adapted from main_plan.sh. Usage: groupb_plan.sh PROGRESS_FILE [print]
# 30 cells: H pass 1 (6), the H pass-1 sanity check, H pass 2 (6), memory seeds `m` (6), size sweep ks60 (6) and ks120 (6); one process per cell. Rules of this driver:
#  - it refuses to start unless the human's go-ahead (gate G0) is recorded and the pinned files are unchanged (plan_preflight.py);
#  - only one copy can run (a lock); the whole script is read before it runs, so editing the file later cannot corrupt a running copy;
#  - a run starts only when the account balance and the key's limit headroom each cover its estimate plus $1.00 (otherwise it waits, polling, up to 72 hours)
#    and the ledger plus the estimate fits under the cap;
#  - a cell is marked done only when all its tasks are present: tasks that crashed, and runs cut by a provider-side error, are rerun ONCE as TAG-r2; tasks still
#    missing after that are listed (progress file and a .missing marker) and the cell is marked done so the study goes on;
#  - before the first H pass-2 cell an automatic sanity check of H pass 1 must pass (plan_preflight.py pass1gb);
#  - environment overrides (MAIN_RUNNER, MAIN_RUNS, MAIN_DONE, MAIN_LOCK, MAIN_CAP, MAIN_CELLS_LIMIT, MAIN_FUNDS_WAIT_POLLS) exist for the offline tests only.
main() {
PROG=${1:-/tmp/groupb_plan.progress}; MODE=$2
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=${MAIN_RUNNER:-design/package-v5/tools/run_scripts/pilot_run_gb.sh}
HELP=design/package-v5/tools/ext_resume_gb.py
PRE=design/package-v5/tools/plan_preflight.py
TASKFILE=design/package-v5/inputs/main/MAIN-TASKS.json
RUNS=${MAIN_RUNS:-design/package-v5/inputs/pilot/local/runs}
DONE=${MAIN_DONE:-design/package-v5/inputs/pilot/local/gb-done}
LOCK=${MAIN_LOCK:-/tmp/groupb_plan.lock}
CAP=${MAIN_CAP:-74.00}
POLLS=${MAIN_FUNDS_WAIT_POLLS:-432}
export MAIN_DIR=${MAIN_DIR:-design/package-v5/inputs/groupb} MAIN_HARNESS=v5_pilot_gb.py MAIN_TASKS=${MAIN_TASKS:-$TASKFILE}
export MAIN_PIN_EXTRA=${MAIN_PIN_EXTRA-plan_preflight.py=design/package-v5/tools/plan_preflight.py,groupb_plan.sh=design/package-v5/tools/run_scripts/groupb_plan.sh,fixed_surface.py=design/package-v5/tools/fixed_surface/fixed_surface.py,ext_resume_gb.py=design/package-v5/tools/ext_resume_gb.py,memory-seeds-gb-mm.json=design/package-v5/inputs/pilot/local/memory-seeds-gb-mm.json,memory-seeds-gb-glm.json=design/package-v5/inputs/pilot/local/memory-seeds-gb-glm.json}   # unset: production default; empty: none (offline tests)
mkdir -p "$DONE"
declare -A FL=( [mm]="--model minimax/minimax-m3 --reasoning-enabled --price 0.24,0.048,0.96" [glm]="--model z-ai/glm-5.3 --reasoning-effort medium --price 0.70,0.13,2.2" )
declare -A PT=( [mm_h]=0.03 [glm_h]=0.05 [mm_m]=0.03 [glm_m]=0.05 [mm_ks60]=0.04 [glm_ks60]=0.065 [mm_ks120]=0.055 [glm_ks120]=0.09 )   # dollars per task (A1 cost 0.024 and 0.033 in the main study); a coarse preflight estimate
declare -A AF=( [h]="--arm h" [ks60]="--arm ks --size 60" [ks120]="--arm ks --size 120" )
chunk_ids(){ python3 -I -c "import json,sys;print(' '.join(json.load(open('$TASKFILE'))['chunks'][int(sys.argv[1])]))" $1; }
sib_ids(){ chunk_ids $1 | tr ' ' '\n' | grep -E '_[23]$' | tr '\n' ' '; }       # tasks 2 and 3 of each scenario in the chunk (memory seeds need an earlier sibling)
note(){ echo "$(date -u +%FT%TZ) $*" >> $PROG; }
estimate(){ python3 -I -c "import sys;print(round(int(sys.argv[1])*float(sys.argv[2])*1.3,2))" $1 $2; }
funds_ok(){ local est=$1 bal hr; read -r _ bal _ hr < <($RUNNER --funds 2>/dev/null); python3 -I -c "
import sys
try: b=float('$bal'); h=float('$hr')
except Exception: sys.exit(1)
sys.exit(0 if b>=$est+1.0 and h>=$est+1.0 else 1)"; }
wait_funds(){ local est=$1 i; for i in $(seq 1 $POLLS); do funds_ok $est && return 0; [ $((i % 6)) -eq 1 ] && note "waiting for funds: need balance and key headroom of at least $(python3 -I -c "print(round($est+1.0,2))") (poll $i): $($RUNNER --funds 2>/dev/null)"; sleep ${MAIN_POLL_SECONDS:-600}; done; return 1; }
once(){ local t=$1 i=$2; shift 2; $RUNNER --tag $t --task-file $TASKFILE "$@" --global-cap $CAP --ids $i > /tmp/$t.out 2>&1; local rc=$?
  note "$t exit $rc: $(grep -E 'finished|STOP' /tmp/$t.out | tail -1 | cut -c1-190)"; $RUNNER --credit >> $PROG 2>&1; return $rc; }
ready(){ local est=$1 out; wait_funds $est || { note "STOP PLAN: funds not available within the waiting time (needed $est + 1.00)"; exit 4; }
  out=$(python3 -I $PRE all $est $CAP 2>&1) || { note "STOP PLAN: preflight failed: $out"; exit 5; }; }
go(){ local tag=$1 ids=$2 est=$3 cur t suffix rc kind rem kind2 rem2 first=1; shift 3
  [ -e $DONE/$tag ] && return 0
  cur=$ids
  for suffix in "" -r2 -r3; do                                   # attempt 1, a rerun, and (only after a provider failure of the rerun) one more rerun
    t=$tag$suffix
    if [ -e $RUNS/$t ]; then                                     # a run folder exists (an earlier driver session): resume from what it holds
      rc=0; read kind rem < <(python3 -I $HELP $t $cur)
    else
      if [ -n "$suffix" ]; then
        note "$tag: ${kind:-?}: rerunning the $(echo $cur | wc -w) unfinished tasks as $t ($cur)"
        [ "$suffix" = -r3 ] && { note "$tag: the provider failed again during the rerun: waiting ${MAIN_RETRY_WAIT:-600} s before the last rerun"; sleep ${MAIN_RETRY_WAIT:-600}; }
      fi
      ready $est
      once $t "$cur" "$@"; rc=$?
      read kind rem < <(python3 -I $HELP $t $cur)
    fi
    if [ $rc -eq 0 ] && [ "$kind" = none ] && [ -z "$rem" ]; then touch $DONE/$tag; return 0; fi
    if [ "$kind" = infra ] && [ "$suffix" != -r3 ]; then cur=$rem; continue; fi                    # a provider-side failure: try the next rerun
    if [ $rc -eq 0 ] && [ "$kind" = none ] && [ -n "$rem" ] && [ -z "$suffix" ]; then cur=$rem; continue; fi   # tasks that crashed: rerun once
    if [ $rc -eq 0 ] && [ "$kind" = none ] && [ -n "$rem" ]; then                                  # still missing after the rerun: listed, never hidden
      note "MISSING after the rerun, listed and not hidden: $tag: $rem"; echo "$rem" > $DONE/$tag.missing; touch $DONE/$tag; return 0
    fi
    note "STOP PLAN after $t ($kind)"; exit 3
  done
  note "STOP PLAN after $tag-r3 (the last rerun stopped)"; exit 3; }
if [ "$MODE" != print ]; then
  exec 9>"$LOCK"; flock -n 9 || { echo "another main_plan.sh holds the lock; nothing was done"; exit 6; }
  out=$(python3 -I $PRE g0 2>&1) || { note "$out"; echo "$out"; exit 5; }
  out=$(python3 -I $PRE pins 2>&1) || { note "$out"; echo "$out"; exit 5; }
  note "driver started (G0 and pins ok)"
fi
count=0; P1CHECKED=0
cell(){ local tag=$1 ids=$2 m=$3 a=$4 flags=$5 n est; n=$(echo $ids | wc -w); est=$(estimate $n ${PT[${m}_$a]})
  if [ "$MODE" = print ]; then echo "$tag arm=$a tasks=$n est=\$$est"; return 0; fi
  go $tag "$ids" $est $flags ${FL[$m]}
  count=$((count+1)); [ -n "$MAIN_CELLS_LIMIT" ] && [ $count -ge $MAIN_CELLS_LIMIT ] && { note "cell limit reached (test)"; exit 0; }; return 0; }
for pass in 1 2; do for c in 0 1 2; do for m in mm glm; do
  if [ $pass -eq 2 ] && [ $P1CHECKED -eq 0 ] && [ "$MODE" != print ]; then
    out=$(python3 -I $PRE pass1gb 2>&1) || { note "STOP PLAN: $out"; exit 7; }
    note "$out"; P1CHECKED=1
  fi
  cell g$pass-$m-h-c$c "$(chunk_ids $c)" $m h "${AF[h]}"
done; done; done
for c in 0 1 2; do for m in mm glm; do cell g1-$m-m-c$c "$(sib_ids $c)" $m m "--arm a1m --memory-file design/package-v5/inputs/pilot/local/memory-seeds-gb-$m.json"; done; done
for sz in ks60 ks120; do for c in 0 1 2; do for m in mm glm; do cell g1-$m-$sz-c$c "$(chunk_ids $c)" $m $sz "${AF[$sz]}"; done; done; done
[ "$MODE" = print ] || note "GROUP B DONE"
}
main "$@"; exit $?
