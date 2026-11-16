#!/bin/bash
# DeepSeek-V4.1-Flash pilot on ScaDS (AUTH-042; design/package-v5/inputs/main/DEEPSEEK-PILOT-PROTOCOL.md). Usage: deepseek_pilot.sh PROGRESS_FILE
# Four cells, one at a time: A1 (its first task is the smoke test), PS, CA, K0; the 15 pilot tasks; one pass. Refuses to start without the recorded go-ahead (gate G0).
# A crashed task or a provider error: the unfinished tasks are rerun ONCE as -r2; a second stop ends the pilot. Whole script read before running (function wrapper).
main() {
PROG=${1:-/tmp/dsp.progress}
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=design/package-v5/tools/run_scripts/pilot_run_scads.sh
HELP=design/package-v5/tools/ext_resume.py
RUNS=design/package-v5/inputs/pilot/local/runs-scads
MODEL=deepseek-ai/DeepSeek-V4.1-Flash
IDS=$(python3 -I -c "import json;print(' '.join(json.load(open('design/package-v5/inputs/pilot/PILOT-TASKS.json'))['tasks']))")
note(){ echo "$(date -u +%FT%TZ) $*" >> $PROG; }
out=$(python3 -I design/package-v5/tools/plan_preflight.py g0 2>&1) || { note "$out"; echo "$out"; exit 5; }
once(){ local t=$1 i=$2 a=$3 rc; $RUNNER --tag $t --arm $a --model $MODEL --price 0.2,0.02,0.6 --global-cap 40 --min-interval 8 --out-tokens-per-min 7000 --max-requests-total 900 --ids $i > /tmp/$t.out 2>&1; rc=$?
  note "$t exit $rc: $(grep -E 'finished|STOP' /tmp/$t.out | tail -1 | cut -c1-190)"; return $rc; }
go(){ local arm=$1 tag=dsp-$1 rc kind rem kind2 rem2
  once $tag "$IDS" $arm; rc=$?
  read kind rem < <(MAIN_RUNS=$RUNS python3 -I $HELP $tag $IDS)
  if [ $rc -eq 0 ] && [ "$kind" = none ] && [ -z "$rem" ]; then return 0; fi
  if { [ "$kind" = infra ] || { [ $rc -eq 0 ] && [ "$kind" = none ] && [ -n "$rem" ]; }; } && [ ! -e $RUNS/$tag-r2 ]; then
    note "$tag: $kind: rerunning the $(echo $rem | wc -w) unfinished tasks once as $tag-r2 ($rem)"
    once $tag-r2 "$rem" $arm || { note "STOP PILOT after $tag-r2"; exit 3; }
    read kind2 rem2 < <(MAIN_RUNS=$RUNS python3 -I $HELP $tag-r2 "$rem")
    [ -n "$rem2" ] && note "MISSING after the rerun, listed and not hidden: $tag: $rem2"
    return 0
  fi
  note "STOP PILOT after $tag ($kind)"; exit 3; }
note "pilot started (G0 ok)"
for arm in a1 ps ca k0; do go $arm; done
note "DEEPSEEK PILOT DONE"
}
main "$@"; exit $?
