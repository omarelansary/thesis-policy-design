#!/bin/bash
# DeepSeek study driver (AUTH-044; design/package-v5/inputs/deepseek/DEEPSEEK-STUDY-PROTOCOL.md), adapted from main_plan.sh. Usage: deepseek_plan.sh PROGRESS_FILE [print]
# ScaDS only (free, reference units): one model, no funds gate; pacing and request/unit caps are enforced by the harness (AUTH-044).
# Pass 1: 3 chunks x 4 arms (A1, PS, CA and K0; rotated order); pass 2: 3 chunks x 3 arms (K0 only once). One process per cell. Rules of this driver:
#  - it refuses to start unless the human's go-ahead (gate G0) is recorded and the pinned files are unchanged (plan_preflight.py);
#  - only one copy can run (a lock); the whole script is read before it runs, so editing the file later cannot corrupt a running copy;
#  - a run starts only when the preflight passes (G0, pins, reference-unit ledger under the cap); the harness enforces the request cap, pacing and stops;
#  - a cell is marked done only when all its tasks are present: tasks that crashed, and runs cut by a provider-side error, are rerun ONCE as TAG-r2; tasks still
#    missing after that are listed (progress file and a .missing marker) and the cell is marked done so the study goes on;
#  - before the first pass-2 cell an automatic sanity check of pass 1 must pass (plan_preflight.py pass1ds);
#  - environment overrides (MAIN_RUNNER, MAIN_RUNS, MAIN_DONE, MAIN_LOCK, MAIN_CAP, MAIN_CELLS_LIMIT, MAIN_DIR, MAIN_LEDGER, MAIN_TASKS) exist for the offline tests only.
main() {
PROG=${1:-/tmp/deepseek_plan.progress}; MODE=$2
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=${MAIN_RUNNER:-design/package-v5/tools/run_scripts/pilot_run_scads.sh}
HELP=design/package-v5/tools/ext_resume.py
PRE=design/package-v5/tools/plan_preflight.py
TASKFILE=design/package-v5/inputs/main/MAIN-TASKS.json
RUNS=${MAIN_RUNS:-design/package-v5/inputs/pilot/local/runs-scads}
DONE=${MAIN_DONE:-design/package-v5/inputs/pilot/local/ds-done}
LOCK=${MAIN_LOCK:-/tmp/deepseek_plan.lock}
CAP=${MAIN_CAP:-150}
export MAIN_DIR=${MAIN_DIR:-design/package-v5/inputs/deepseek} MAIN_HARNESS=v5_pilot_scads.py MAIN_RUNS=$RUNS MAIN_LEDGER=${MAIN_LEDGER:-design/package-v5/inputs/pilot/local/ledger-scads.jsonl}
export MAIN_TASKS=${MAIN_TASKS:-$TASKFILE}
mkdir -p "$DONE"
FL="--model deepseek-ai/DeepSeek-V4.1-Flash --price 0.2,0.02,0.6 --min-interval 8 --out-tokens-per-min 7000 --max-requests-total 7500"
declare -A PT=( [a1]=0.03 [ps]=0.025 [ca]=0.015 [k0]=0.08 )   # reference units per task (pilot: 0.02 on average); only a coarse preflight estimate
declare -A ORD=( [1_0]="a1 ps ca k0" [1_1]="ps ca k0 a1" [1_2]="ca k0 a1 ps" [2_0]="ca ps a1" [2_1]="a1 ca ps" [2_2]="ps a1 ca" )
chunk_ids(){ python3 -I -c "import json,sys;print(' '.join(json.load(open('$TASKFILE'))['chunks'][int(sys.argv[1])]))" $1; }
note(){ echo "$(date -u +%FT%TZ) $*" >> $PROG; }
estimate(){ python3 -I -c "import sys;print(round(int(sys.argv[1])*float(sys.argv[2])*1.3,2))" $1 $2; }
once(){ local t=$1 i=$2; shift 2; $RUNNER --tag $t --task-file $TASKFILE "$@" --global-cap $CAP --ids $i > /tmp/$t.out 2>&1; local rc=$?
  note "$t exit $rc: $(grep -E 'finished|STOP' /tmp/$t.out | tail -1 | cut -c1-190)"; $RUNNER --credit >> $PROG 2>&1; return $rc; }
ready(){ local est=$1 out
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
  exec 9>"$LOCK"; flock -n 9 || { echo "another deepseek_plan.sh holds the lock; nothing was done"; exit 6; }
  out=$(python3 -I $PRE g0 2>&1) || { note "$out"; echo "$out"; exit 5; }
  out=$(python3 -I $PRE pins 2>&1) || { note "$out"; echo "$out"; exit 5; }
  note "DeepSeek driver started (G0 and pins ok)"
fi
count=0; P1CHECKED=0
for pass in 1 2; do for c in 0 1 2; do for a in ${ORD[${pass}_$c]}; do
  ids=$(chunk_ids $c); n=$(echo $ids | wc -w); est=$(estimate $n ${PT[$a]})
  tag=d$pass-ds-$a-c$c
  if [ "$MODE" = print ]; then echo "$tag arm=$a tasks=$n est=\$$est"; continue; fi
  if [ $pass -eq 2 ] && [ $P1CHECKED -eq 0 ]; then
    out=$(python3 -I $PRE pass1ds 2>&1) || { note "STOP PLAN: $out"; exit 7; }
    note "$out"; P1CHECKED=1
  fi
  go $tag "$ids" $est --arm $a $FL
  count=$((count+1)); [ -n "$MAIN_CELLS_LIMIT" ] && [ $count -ge $MAIN_CELLS_LIMIT ] && { note "cell limit reached (test)"; exit 0; }
done; done; done
[ "$MODE" = print ] || note "DEEPSEEK STUDY DONE"
}
main "$@"; exit $?
