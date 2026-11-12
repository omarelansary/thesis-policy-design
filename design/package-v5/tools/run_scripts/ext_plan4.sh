#!/bin/bash
# Three more cheap studies on both models (AUTH-039 amended by INT-T-065; EXTENSION-PROTOCOL.md amendment of 2026-11-12). Usage: ext_plan4.sh PROGRESS_FILE
# A1X (cross-scenario seeds), PS repeat, A1M repeat; MiniMax then GLM. Clean stop on key headroom; one rerun after a provider-side error. Cumulative ledger cap 18.00.
PROG=${1:-/tmp/ext_plan4.progress}
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=design/package-v5/tools/run_scripts/pilot_run.sh
HELP=design/package-v5/tools/ext_resume.py
CAP=18.00
declare -A FL=( [mm]="--model minimax/minimax-m3 --reasoning-enabled --price 0.24,0.048,0.96" [glm]="--model z-ai/glm-5.3 --reasoning-effort medium --price 0.70,0.13,2.2" )
ALL=$(python3 -I -c "import json;print(' '.join(json.load(open('design/package-v5/inputs/pilot/PILOT-TASKS.json'))['tasks']))")
SIB="3ab5b8b_2 3ab5b8b_3 4fab96f_2 4fab96f_3 50e1ac9_2 50e1ac9_3 6171bbc_2 6171bbc_3 6c2c621_2 6c2c621_3"
X12=$(python3 -I -c "import json;print(' '.join(t for t in json.load(open('design/package-v5/inputs/pilot/PILOT-TASKS.json'))['tasks'] if not t.startswith('3ab5b8b_')))")
note(){ echo "$(date -u +%FT%TZ) $*" >> $PROG; }
once(){ tag=$1; ids=$2; shift 2; $RUNNER --tag $tag "$@" --global-cap $CAP --ids $ids > /tmp/$tag.out 2>&1; rc=$?
  note "$tag exit $rc: $(grep -E 'finished|STOP' /tmp/$tag.out | tail -1 | cut -c1-190)"; $RUNNER --credit >> $PROG 2>&1; return $rc; }
go(){ tag=$1; ids=$2; shift 2
  once $tag "$ids" "$@" && return 0
  read kind rem < <(python3 -I $HELP $tag $ids)
  if [ "$kind" = infra ] && [ ! -e design/package-v5/inputs/pilot/local/runs/$tag-r2 ]; then
    note "$tag: provider-side error, rerunning the unfinished tasks once as $tag-r2 ($rem)"; once $tag-r2 "$rem" "$@" && return 0; fi
  note "STOP PLAN after $tag ($kind)"; exit 3; }
for m in mm glm; do
  go x-$m-a1x "$X12" --arm a1m --memory-file design/package-v5/inputs/pilot/local/memory-seeds-cross-$m.json ${FL[$m]}
  go x-$m-psr2 "$ALL" --arm ps ${FL[$m]}
  go x-$m-a1mr2 "$SIB" --arm a1m --memory-file design/package-v5/inputs/pilot/local/memory-seeds-$m.json ${FL[$m]}
done
note "PLAN4 DONE"
