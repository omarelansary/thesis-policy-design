#!/bin/bash
# Option A0 driver (AUTH-072, INT-T-113; design/package-v5/inputs/a0/A0-PROTOCOL.md), adapted from deepseek_plan.sh. Usage: a0_plan.sh PROGRESS_FILE [print]
# ScaDS only (free, reference units). Runs arm H (the staged stand-in S) for 2 passes on the 57 dev tasks in 3 chunks, and the A1 drift control (10 tasks, 1 pass) between
# chunks 1 and 2 of pass 1. Same rules as the DeepSeek driver: G0 and pins must pass; one copy only (a lock); a cell is marked done only when all its tasks are present; crashed tasks and
# provider-side cuts are rerun as -r2 (and -r3 once after 10 minutes); tasks still missing are listed, never hidden; an automatic sanity check of H pass 1 runs before pass 2
# (a0_preflight.py pass1). The harness enforces pacing, the reference-unit cap and the request ceiling of 2,400 (AUTH-072). Environment overrides exist for the offline tests only.
main() {
PROG=${1:-/tmp/deepseek_plan.progress}; MODE=$2
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=${MAIN_RUNNER:-design/package-v5/tools/run_scripts/pilot_run_scads_h.sh}
HELP=design/package-v5/tools/a0_resume.py
PRE=design/package-v5/tools/plan_preflight.py
PRE2=design/package-v5/tools/a0_preflight.py
CTLFILE=design/package-v5/inputs/a0/A0-CONTROL-TASKS.json
TASKFILE=design/package-v5/inputs/main/MAIN-TASKS.json
RUNS=${MAIN_RUNS:-design/package-v5/inputs/pilot/local/runs-scads}
DONE=${MAIN_DONE:-design/package-v5/inputs/pilot/local/a0-done}
LOCK=${MAIN_LOCK:-/tmp/a0_plan.lock}
CAP=${MAIN_CAP:-40}
export MAIN_DIR=${MAIN_DIR:-design/package-v5/inputs/a0} MAIN_HARNESS=v5_pilot_scads_h.py MAIN_RUNS=$RUNS MAIN_LEDGER=${MAIN_LEDGER:-design/package-v5/inputs/pilot/local/ledger-scads-h.jsonl}
export MAIN_TASKS=${MAIN_TASKS:-$TASKFILE}
T=design/package-v5/tools; export MAIN_PIN_EXTRA=${MAIN_PIN_EXTRA-a0_preflight.py=$T/a0_preflight.py,a0_resume.py=$T/a0_resume.py,a0_plan.sh=$T/run_scripts/a0_plan.sh,pilot_run_scads_h.sh=$T/run_scripts/pilot_run_scads_h.sh,a0_analyze.py=$T/a0_analyze.py,groupb_analyze.py=$T/groupb_analyze.py,plan_preflight.py=$T/plan_preflight.py,A0-CONTROL-TASKS.json=design/package-v5/inputs/a0/A0-CONTROL-TASKS.json,A0-PROTOCOL.md=design/package-v5/inputs/a0/A0-PROTOCOL.md}
mkdir -p "$DONE"
FL="--model deepseek-ai/DeepSeek-V4.1-Flash --price 0.2,0.02,0.6 --min-interval 8 --out-tokens-per-min 7000 --max-requests-total 2400"
declare -A PT=( [a1]=0.03 [h]=0.03 )   # reference units per task (pilot: 0.02 on average); only a coarse preflight estimate
ctl_ids(){ python3 -I -c "import json;print(' '.join(json.load(open('$CTLFILE'))['tasks']))"; }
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
  note "A0 driver started (G0 and pins ok)"
fi
count=0; P1CHECKED=0
# plan: pass 1 chunks 0, 1; the A1 control (10 tasks); pass 1 chunk 2; pass 2 chunks 0, 1, 2
CELLS="h1:0 h1:1 ctl:x h1:2 h2:0 h2:1 h2:2"
for cell in $CELLS; do
  kind=${cell%%:*}; c=${cell##*:}
  if [ "$kind" = ctl ]; then ids=$(ctl_ids); arm=a1; tag=hc-ds-a1-ctl; else ids=$(chunk_ids $c); arm=h; tag=$kind-ds-h-c$c; fi
  n=$(echo $ids | wc -w); est=$(estimate $n ${PT[$arm]})
  if [ "$MODE" = print ]; then echo "$tag arm=$arm tasks=$n est=$est"; continue; fi
  if [ "$kind" = h2 ] && [ $P1CHECKED -eq 0 ]; then
    out=$(python3 -I $PRE2 pass1 2>&1) || { note "STOP PLAN: $out"; exit 7; }
    note "$out"; P1CHECKED=1
  fi
  go $tag "$ids" $est --arm $arm $FL
  count=$((count+1)); [ -n "$MAIN_CELLS_LIMIT" ] && [ $count -ge $MAIN_CELLS_LIMIT ] && { note "cell limit reached (test)"; exit 0; }
done
[ "$MODE" = print ] || note "A0 DONE"
}
main "$@"; exit $?
