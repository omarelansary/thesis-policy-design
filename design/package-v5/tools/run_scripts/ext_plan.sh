#!/bin/bash
# Pilot extension, priority plan (AUTH-039, EXTENSION-PROTOCOL.md "Amendment: key limit and priority order"). Usage: ext_plan.sh PROGRESS_FILE
# Runs in value order until the key's own limit headroom is used (a clean stop inside the harness) or the plan ends.
# A provider-side error (finish_reason "error", cost 0) is infrastructure: the unfinished tasks of that run are rerun once under TAG-r2 (the stopped task included, once).
PROG=${1:-/tmp/ext_plan.progress}
cd /home/omar/Documents/thesis-policy-design || exit 2
RUNNER=design/package-v5/tools/run_scripts/pilot_run.sh
HELP=design/package-v5/tools/ext_resume.py
CAP=12.50
MM="--model minimax/minimax-m3 --reasoning-enabled --price 0.24,0.048,0.96"
GLM="--model z-ai/glm-5.3 --reasoning-effort medium --price 0.70,0.13,2.2"
ALL=$(python3 -I -c "import json;print(' '.join(json.load(open('design/package-v5/inputs/pilot/PILOT-TASKS.json'))['tasks']))")
SIB="3ab5b8b_2 3ab5b8b_3 4fab96f_2 4fab96f_3 50e1ac9_2 50e1ac9_3 6171bbc_2 6171bbc_3 6c2c621_2 6c2c621_3"
FIRST=${ALL%% *}; REST=${ALL#* }
note(){ echo "$(date -u +%FT%TZ) $*" >> $PROG; }
once(){ tag=$1; ids=$2; shift 2; $RUNNER --tag $tag "$@" --global-cap $CAP --ids $ids > /tmp/$tag.out 2>&1; rc=$?
  note "$tag exit $rc: $(grep -E 'finished|STOP' /tmp/$tag.out | tail -1 | cut -c1-190)"; $RUNNER --credit >> $PROG 2>&1; return $rc; }
go(){ tag=$1; ids=$2; shift 2
  once $tag "$ids" "$@" && return 0
  read kind rem < <(python3 -I $HELP $tag $ids)
  if [ "$kind" = infra ] && [ ! -e design/package-v5/inputs/pilot/local/runs/$tag-r2 ]; then
    note "$tag: provider-side error, rerunning the unfinished tasks once as $tag-r2 ($rem)"
    once $tag-r2 "$rem" "$@" && return 0
  fi
  note "STOP PLAN after $tag ($kind)"; exit 3; }
go x-mm-ps "$ALL" --arm ps $MM
go x-glm-ps "$ALL" --arm ps $GLM
go x-mm-a1m "$SIB" --arm a1m --memory-file design/package-v5/inputs/pilot/local/memory-seeds-mm.json $MM
go x-glm-a1m "$SIB" --arm a1m --memory-file design/package-v5/inputs/pilot/local/memory-seeds-glm.json $GLM
read kind rem < <(python3 -I $HELP x-mm-ks250 $ALL)
go x-mm-ks250-r2 "$rem" --arm ks --size 250 $MM
go x-mm-a1r2 "$ALL" --arm a1 $MM
go x-mm-ca-smoke "$FIRST" --arm ca $MM
go x-mm-ca "$REST" --arm ca $MM
go x-glm-a1r2 "$ALL" --arm a1 $GLM
for n in 120 60 250 30; do go x-glm-ks$n "$ALL" --arm ks --size $n $GLM; done
note "PLAN DONE"
