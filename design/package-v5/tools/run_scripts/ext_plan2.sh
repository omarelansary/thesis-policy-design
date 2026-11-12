#!/bin/bash
# Pilot extension, second part: what the first plan could not run because of the key's $60 limit (AUTH-039; EXTENSION-PROTOCOL.md). Usage: ext_plan2.sh PROGRESS_FILE
# Same rules as ext_plan.sh (clean stop on key headroom, one rerun after a provider-side error). Cumulative ledger cap 16.00 (AUTH-039: ledger 4.1183 at the start + at most 12.00 new spend, with reserve).
PROG=${1:-/tmp/ext_plan2.progress}
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=design/package-v5/tools/run_scripts/pilot_run.sh
HELP=design/package-v5/tools/ext_resume.py
CAP=16.00
MM="--model minimax/minimax-m3 --reasoning-enabled --price 0.24,0.048,0.96"
GLM="--model z-ai/glm-5.3 --reasoning-effort medium --price 0.70,0.13,2.2"
ALL=$(python3 -I -c "import json;print(' '.join(json.load(open('design/package-v5/inputs/pilot/PILOT-TASKS.json'))['tasks']))")
FIRST=${ALL%% *}; REST=${ALL#* }
note(){ echo "$(date -u +%FT%TZ) $*" >> $PROG; }
once(){ tag=$1; ids=$2; shift 2; $RUNNER --tag $tag "$@" --global-cap $CAP --ids $ids > /tmp/$tag.out 2>&1; rc=$?
  note "$tag exit $rc: $(grep -E 'finished|STOP' /tmp/$tag.out | tail -1 | cut -c1-190)"; $RUNNER --credit >> $PROG 2>&1; return $rc; }
go(){ tag=$1; ids=$2; shift 2
  once $tag "$ids" "$@" && return 0
  read kind rem < <(python3 -I $HELP $tag $ids)
  if [ "$kind" = infra ] && [ ! -e design/package-v5/inputs/pilot/local/runs/$tag-r2 ]; then
    note "$tag: provider-side error, rerunning the unfinished tasks once as $tag-r2 ($rem)"; once $tag-r2 "$rem" "$@" && return 0; fi
  note "STOP PLAN after $tag ($kind)"; exit 3; }
go x-mm-a1r2 "$ALL" --arm a1 $MM
go x-mm-car2 "$ALL" --arm ca $MM
go x-glm-ca-smoke "$FIRST" --arm ca $GLM
go x-glm-ca "$REST" --arm ca $GLM
go x-glm-a1r2 "$ALL" --arm a1 $GLM
for n in 60 120 250 30; do go x-glm-ks$n "$ALL" --arm ks --size $n $GLM; done
note "PLAN2 DONE"
